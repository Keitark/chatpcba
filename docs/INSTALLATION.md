# Installation

## Requirements

- Codex CLI with `codex plugin` support
- Git
- Node.js 18 or newer for the optional Evolution Registry adapter
- Python 3.10 or newer to run the repository validation tools

Check the local tools:

```powershell
codex --version
git --version
node --version
python --version
```

## Install in the personal marketplace

Clone the repository into the standard personal plugin directory.

### Windows PowerShell

```powershell
git clone https://github.com/Keitark/chatpcba "$env:USERPROFILE\plugins\chatpcba"
```

### macOS or Linux

```bash
git clone https://github.com/Keitark/chatpcba "$HOME/plugins/chatpcba"
```

Codex discovers the personal marketplace at
`~/.agents/plugins/marketplace.json`. If it already exists, add the following
object to its `plugins` array without deleting existing entries:

```json
{
  "name": "chatpcba",
  "source": {
    "source": "local",
    "path": "./plugins/chatpcba"
  },
  "policy": {
    "installation": "AVAILABLE",
    "authentication": "ON_INSTALL"
  },
  "category": "Productivity"
}
```

For a new personal marketplace, the complete file is:

```json
{
  "name": "personal",
  "interface": {
    "displayName": "Personal"
  },
  "plugins": [
    {
      "name": "chatpcba",
      "source": {
        "source": "local",
        "path": "./plugins/chatpcba"
      },
      "policy": {
        "installation": "AVAILABLE",
        "authentication": "ON_INSTALL"
      },
      "category": "Productivity"
    }
  ]
}
```

Install and verify:

```powershell
codex plugin add chatpcba@personal
codex plugin list
```

Start a new Codex thread after installation. Existing threads retain the skill
and tool inventory with which they started.

## Update

Pull the latest source and reinstall from the same marketplace:

```powershell
Set-Location "$env:USERPROFILE\plugins\chatpcba"
git pull --ff-only
codex plugin add chatpcba@personal
```

## Optional Evolution Registry

The engineering skills work without a registry. To enable registry reads or
redacted finding submission, set the registry URL before starting Codex.

```powershell
[Environment]::SetEnvironmentVariable(
  "CHATPCBA_REGISTRY_URL",
  "https://your-registry.example",
  "User"
)
```

Set `CHATPCBA_REGISTRY_TOKEN` in the same way only if write access has been
issued to you. Never place the token in the repository, a design file, a
receipt, or a support request.

## Uninstall

```powershell
codex plugin remove chatpcba@personal
```

Removing the plugin from Codex does not delete the cloned source directory or
project-local `.pcba-workflow` evidence.
