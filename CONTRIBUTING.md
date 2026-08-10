# Contributing

Contributions are welcome, especially replayable checks, EDA adapters, and
clearer evidence gates.

## Principles

- Do not weaken a safety or human-approval gate to make a workflow pass.
- Keep project-specific prices, account data, board names, and private evidence
  out of the generic plugin.
- Prefer manufacturer and supplier primary evidence for component claims.
- Treat a substitution rule as provisional until it has replayable evidence.
- Preserve native design authority; renders and prose are supporting evidence.

## Development workflow

1. Open an issue describing the observed problem and acceptance criteria.
2. Create a focused branch.
3. Update the smallest relevant skill, reference, script, or adapter.
4. Add replayable validation or a bounded example when possible.
5. Run:

   ```powershell
   python scripts/validate_repo.py
   node --check mcp/server.mjs
   python -m compileall -q skills scripts
   ```

6. Open a pull request with the evidence, limitations, and gate impact.

Never include customer designs, credentials, supplier-account screenshots, or
unredacted order data in an issue or pull request.
