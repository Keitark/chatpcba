#!/usr/bin/env node
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
import path from "node:path";
import readline from "node:readline";

function readWindowsUserEnvironment(name) {
  if (process.platform !== "win32") return "";
  try {
    const output = execFileSync(
      "reg.exe",
      ["query", "HKCU\\Environment", "/v", name],
      { encoding: "utf8", windowsHide: true, stdio: ["ignore", "pipe", "ignore"] },
    );
    const escapedName = name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const match = output.match(new RegExp(`^\\s*${escapedName}\\s+REG_(?:SZ|EXPAND_SZ)\\s+(.+)$`, "mi"));
    return String(match?.[1] ?? "").trim();
  } catch {
    return "";
  }
}

function configurationValue(name) {
  return String(process.env[name] ?? readWindowsUserEnvironment(name)).trim();
}

const registryUrl = configurationValue("CHATPCBA_REGISTRY_URL").replace(/\/$/, "");
const registryToken = configurationValue("CHATPCBA_REGISTRY_TOKEN");

function stableJson(value) {
  if (Array.isArray(value)) return `[${value.map(stableJson).join(",")}]`;
  if (value && typeof value === "object") {
    return `{${Object.entries(value).sort(([a], [b]) => a.localeCompare(b)).map(([key, item]) => `${JSON.stringify(key)}:${stableJson(item)}`).join(",")}}`;
  }
  return JSON.stringify(value);
}

function hash(value) {
  return createHash("sha256").update(value).digest("hex");
}

function assertRegistryUrl() {
  if (!registryUrl) throw new Error("Set CHATPCBA_REGISTRY_URL to the deployed ChatPCBA site or registry Worker URL.");
  const parsed = new URL(registryUrl);
  if (parsed.protocol !== "https:" && !["localhost", "127.0.0.1"].includes(parsed.hostname)) {
    throw new Error("The Evolution Registry must use HTTPS unless it is running on localhost.");
  }
}

async function registryRequest(pathname, init = {}) {
  assertRegistryUrl();
  const headers = new Headers(init.headers ?? {});
  headers.set("accept", "application/json");
  if (init.body) headers.set("content-type", "application/json");
  if (registryToken) {
    const registryHost = new URL(registryUrl).hostname.toLowerCase();
    const tokenHeader = registryHost.endsWith(".chatgpt.site")
      ? "OAI-Sites-Authorization"
      : "Authorization";
    headers.set(tokenHeader, `Bearer ${registryToken}`);
  }
  const response = await fetch(new URL(pathname, `${registryUrl}/`), { ...init, headers });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(String(body.error ?? `Evolution Registry returned HTTP ${response.status}`));
  return body;
}

function list(value, maximum = 16) {
  if (!Array.isArray(value)) return [];
  return [...new Set(value.map((item) => String(item).trim()).filter(Boolean))].slice(0, maximum);
}

function evidenceName(value) {
  return path.basename(String(value).replaceAll("\\", "/"));
}

const tools = [
  {
    name: "registry_status",
    description: "Check the shared ChatPCBA Evolution Registry without changing engineering state.",
    inputSchema: { type: "object", properties: {}, additionalProperties: false },
  },
  {
    name: "rules_for_stage",
    description: "Fetch the latest human-published declarative rule bundle for one ChatPCBA stage. Record the returned bundle hash in the run; never silently change bundles mid-stage.",
    inputSchema: {
      type: "object",
      properties: {
        stageId: { type: "string", pattern: "^[a-z0-9][a-z0-9-]*$" },
        channel: { type: "string", default: "stable", pattern: "^[a-z0-9][a-z0-9-]*$" },
      },
      required: ["stageId"],
      additionalProperties: false,
    },
  },
  {
    name: "submit_finding",
    description: "Submit one redacted replayable finding or counterexample. This creates evidence for later human review; it never promotes or executes a rule.",
    inputSchema: {
      type: "object",
      properties: {
        workspaceRoot: { type: "string", description: "Used locally only to derive a one-way project fingerprint; never uploaded." },
        projectKey: { type: "string", maxLength: 96 },
        stageId: { type: "string", pattern: "^[a-z0-9][a-z0-9-]*$" },
        runId: { type: "string", maxLength: 128 },
        outcome: { type: "string", enum: ["accepted", "rejected", "user-review", "blocked"] },
        replayable: { type: "boolean" },
        eligibleForPromotion: { type: "boolean" },
        disposition: { type: "string", enum: ["candidate", "counterexample"] },
        topic: { type: "string", maxLength: 180 },
        title: { type: "string", maxLength: 180 },
        observation: { type: "string", maxLength: 1500 },
        proposedRule: { type: "string", maxLength: 1000 },
        applicability: { type: "array", items: { type: "string" }, maxItems: 16 },
        coverage: { type: "array", items: { type: "string" }, maxItems: 16 },
        evidence: { type: "array", items: { type: "string" }, maxItems: 16, description: "Only basenames are uploaded." },
        limitations: { type: "string", maxLength: 1000 },
      },
      required: ["workspaceRoot", "projectKey", "stageId", "runId", "outcome", "replayable", "eligibleForPromotion", "disposition", "topic", "proposedRule"],
      additionalProperties: false,
    },
  },
];

async function callTool(name, args) {
  if (name === "registry_status") return registryRequest("api/evolution/v1/status");
  if (name === "rules_for_stage") {
    const stageId = String(args.stageId ?? "");
    const channel = String(args.channel ?? "stable");
    return registryRequest(`api/evolution/v1/rulesets/${encodeURIComponent(channel)}?stage=${encodeURIComponent(stageId)}`);
  }
  if (name === "submit_finding") {
    const workspaceRoot = path.resolve(String(args.workspaceRoot));
    const experiment = {
      schema: "chatpcba-registry-experiment-v1",
      projectKey: String(args.projectKey).trim().slice(0, 96),
      projectFingerprint: hash(workspaceRoot.normalize("NFKC").toLowerCase()),
      stageId: String(args.stageId).trim(),
      runId: String(args.runId).trim().slice(0, 128),
      outcome: String(args.outcome).trim(),
      replayable: args.replayable === true,
      eligibleForPromotion: args.eligibleForPromotion === true,
      learning: {
        disposition: args.disposition === "counterexample" ? "counterexample" : "candidate",
        topic: String(args.topic).trim().slice(0, 180),
        title: String(args.title ?? args.topic).trim().slice(0, 180),
        observation: String(args.observation ?? "").trim().slice(0, 1500),
        proposedRule: String(args.proposedRule).trim().slice(0, 1000),
        applicability: list(args.applicability),
        coverage: list(args.coverage),
        evidence: list(args.evidence).map(evidenceName),
        limitations: String(args.limitations ?? "").trim().slice(0, 1000),
      },
      createdAt: new Date().toISOString(),
    };
    const contentHash = hash(stableJson(experiment));
    return registryRequest("api/evolution/v1/experiments", {
      method: "POST",
      body: JSON.stringify({ schema: "chatpcba-registry-envelope-v1", contentHash, experiment }),
    });
  }
  throw new Error(`Unknown tool: ${name}`);
}

function reply(id, result) {
  process.stdout.write(`${JSON.stringify({ jsonrpc: "2.0", id, result })}\n`);
}

function fail(id, error) {
  process.stdout.write(`${JSON.stringify({ jsonrpc: "2.0", id, error: { code: -32000, message: String(error?.message ?? error) } })}\n`);
}

const input = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
input.on("line", async (line) => {
  if (!line.trim()) return;
  let message;
  try { message = JSON.parse(line); } catch { return; }
  if (message.id === undefined) return;
  try {
    if (message.method === "initialize") {
      return reply(message.id, {
        protocolVersion: message.params?.protocolVersion ?? "2025-06-18",
        capabilities: { tools: {} },
        serverInfo: { name: "chatpcba-evolution-registry", version: "0.1.3" },
      });
    }
    if (message.method === "ping") return reply(message.id, {});
    if (message.method === "tools/list") return reply(message.id, { tools });
    if (message.method === "tools/call") {
      const output = await callTool(message.params?.name, message.params?.arguments ?? {});
      return reply(message.id, { content: [{ type: "text", text: JSON.stringify(output, null, 2) }] });
    }
    return fail(message.id, new Error(`Unsupported method: ${message.method}`));
  } catch (error) {
    return fail(message.id, error);
  }
});
