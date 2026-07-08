# NetOps Automation Toolkit

A lightweight, modular CLI toolkit for **Cisco Modeling Labs (CML)**. Install it
once, configure your credentials and inventory, then automate network operations
from a single command line — connect, collect, validate, back up, and report.

See [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) for the full vision and roadmap.

## Install

```bash
git clone <repo-url>
cd "NetOps Toolkit"
python -m venv .venv
.\.venv\Scripts\activate      # Windows PowerShell
pip install -e .
```

Requires Python 3.10+.

## Configure

1. Copy `.env.example` to `.env` and fill in your CML controller details:

   ```
   CML_HOST=your-cml-host
   CML_USERNAME=admin
   CML_PASSWORD=your-password
   CML_VERIFY_SSL=false

   DEVICE_USERNAME=cisco
   DEVICE_PASSWORD=cisco
   DEVICE_SECRET=cisco
   ```

   Credentials live in `.env` only and are never committed (see `.gitignore`).

2. Edit `inventory.yaml` to select your lab and list its devices:

   ```yaml
   lab:
     name: InterVlan

   devices:
     - label: R1
       role: router
     - label: SW1
       role: switch
   ```

## Usage

```bash
netops inventory   # show the configured lab and devices
netops connect     # authenticate to CML and list the lab's nodes
netops collect     # gather show-command output (saved under output/)
netops validate    # run health checks (PASS / WARNING / FAIL)
netops backup      # save running configs to backups/<label>.cfg
netops report      # generate an HTML health report under output/
```

## Architecture

```
CLI (main.py) -> commands/ -> services/ -> connection/ -> CML SDK / Netmiko
                                        -> collectors/ -> validators/ -> reports/
```

Each layer has a single responsibility: commands are thin wrappers, all workflow
logic lives in `services/`, and credentials come from `.env`.

## Development

```bash
pip install -e ".[dev]"
pytest
```
