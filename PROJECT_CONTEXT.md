# NetOps Automation Toolkit — Project Context & Master Plan

## Vision
**NetOps Automation Toolkit** is a production-quality, open-source CLI toolkit for **Cisco Modeling Labs (CML)**.

The goal is **not** to replace Cisco NSO, pyATS, Catalyst Center, or enterprise automation platforms.

Instead, the goal is to build a lightweight, modular, installable tool that allows **any CML user** to automate common network operations through a single CLI.

The toolkit should feel similar to tools like:

- `docker`
- `kubectl`
- `terraform`
- `ansible`

where the user simply installs the tool, configures credentials once, and runs CLI commands.

---

## Primary Goal
A user should be able to install the toolkit and use it **without modifying Python code**.

```bash
pip install netops-toolkit
# or
git clone ...
pip install -e .
```

Configure `.env` and `inventory.yaml`, then simply execute:

```bash
netops connect
netops collect
netops validate
netops backup
netops report
```

Everything happens from the CLI.

---

## Problem Statement
Given an existing Cisco Modeling Labs topology, the toolkit should:

- connect to CML
- access Cisco devices
- collect operational data
- validate network health
- backup configurations
- generate reports

...without manually logging into every router and switch.

---

## Scope
The project focuses **only on Cisco Modeling Labs (CML)**.

- No GNS3
- No Packet Tracer
- No EVE-NG
- No direct SSH to production devices in Version 1

Future versions may support those, but the architecture should already allow it.

---

## Architecture

```
CLI
 ↓
Commands
 ↓
Services
 ↓
Connection Layer
 ↓
CML SDK
 ↓
Netmiko Terminal Session
 ↓
Collectors
 ↓
Validators
 ↓
Reports
```

Each layer has a single responsibility.

---

## Folder Structure

```
netops-toolkit/
netops/
├── main.py
├── commands/
│   ├── connect.py
│   ├── inventory.py
│   ├── collect.py
│   ├── validate.py
│   ├── backup.py
│   └── report.py
├── services/
│   ├── cml_service.py
│   ├── collector_service.py
│   ├── validator_service.py
│   ├── backup_service.py
│   └── report_service.py
├── connection/
│   ├── cml.py
│   ├── console.py
│   └── session.py
├── collectors/
│   ├── router.py
│   └── switch.py
├── validators/
│   ├── interfaces.py
│   ├── vlan.py
│   ├── trunk.py
│   ├── ospf.py
│   ├── stp.py
│   └── cdp.py
├── reports/
│   ├── html.py
│   └── templates/
├── inventory/
│   ├── loader.py
│   └── inventory.yaml
├── utils/
└── cli/
backups/
output/
logs/
tests/
.env.example
README.md
pyproject.toml
```

---

## Development Philosophy
The toolkit must be:

- CLI First
- Modular
- Extensible
- Production-quality
- Clean architecture
- Easy to test
- Easy to extend
- No duplicated code

Business logic should **never** live inside CLI commands. CLI commands only invoke services.

---

## Responsibility of Each Layer

### main.py
Only registers Typer commands. Nothing else.

### commands/
CLI entry points. Example: `netops validate` calls `validator_service.run()`. Nothing more.

### services/
Contains workflow/business logic. Example:

```
validate
 ↓ connect to CML
 ↓ open consoles
 ↓ call collectors
 ↓ call validators
 ↓ return report
```

### connection/
Responsible only for:

- authenticating with CML
- opening console sessions
- returning Cisco IOS Netmiko sessions

Collectors should never know how the connection happened.

### collectors/
Responsible for executing show commands.

**Router collector**

```
show version
show ip interface brief
show ip route
show ip arp
show cdp neighbors
```

**Switch collector**

```
show vlan brief
show interfaces trunk
show spanning-tree
show mac address-table
show cdp neighbors
```

No validation here. Only collection.

### validators/
Consumes collector outputs:

- interface validation
- VLAN validation
- trunk validation
- OSPF validation
- STP validation
- CDP validation

### reports/
Generates:

- HTML
- PDF (future)

---

## Configuration
Credentials should never be stored inside code. Use `.env`:

```
CML_HOST=
CML_USERNAME=
CML_PASSWORD=
```

Inventory should contain:

```yaml
lab:
  name:
```

Future versions can support multiple labs.

---

## CLI Commands (Version 1)

```
netops inventory
netops connect
netops collect
netops validate
netops backup
netops report
```

---

## Version 1 Features

### inventory
Reads configuration. Displays selected lab.

### connect
Authenticate to CML. Locate configured lab. List devices. Open console session.

### collect
Collect operational data.

- **Router:** show version, show ip interface brief, show ip route, show ip arp, show cdp neighbors
- **Switch:** show vlan brief, show interfaces trunk, show spanning-tree, show mac address-table, show cdp neighbors

Save raw outputs.

### validate
Validate: interface status, VLAN existence, trunk state, OSPF neighbors, STP, CDP.
Generate: PASS / WARNING / FAIL.

### backup
Download `show running-config`. Save to `backups/R1.cfg`, `backups/SW1.cfg`.

### report
Generate HTML report. Display: Overall Health, Interfaces, VLANs, Warnings, Failures.

---

## Version 2
Configuration Drift · Topology Discovery · Multithreading · Better Reports · Additional Validators

## Version 3
CML SDK Lab Management:

```
netops lab list
netops lab start
netops lab stop
netops lab create
netops lab delete
```

Future: `netops deploy topology.yaml`

## Version 4
Continuous Monitoring · REST API · Docker · GitHub Actions · Dashboard

---

## Development Rules

1. Only implement one feature at a time.
2. Every feature follows: **Code → Test → Fix → Git Commit → Next Feature**
3. Never continue if the current feature is broken.
4. Every sprint ends with a working command.

---

## Git Strategy
Every checkpoint gets a commit:

```
Initial CLI → Inventory Module → CML Connection → Console Session →
Collectors → Validators → Backup → HTML Report
```

No massive commits.

---

## Immediate Roadmap

### Sprint 1 — `netops connect`
```
Read configuration → Connect to CML → Find configured lab → List devices → Ready
```
Commit.

### Sprint 2
Open Cisco console. Run `show version`. Commit.

### Sprint 3
Implement collectors. Commit.

### Sprint 4
Implement validators. Commit.

### Sprint 5
Implement backups. Commit.

### Sprint 6
Generate HTML report. Commit.

---

## Resume Description (Final Vision)
**NetOps Automation Toolkit | Python, Cisco Modeling Labs (CML) SDK, Netmiko, TextFSM, PyYAML, Jinja2, ReportLab, Rich, GitHub**

- Developed a production-style CLI toolkit for Cisco Modeling Labs (CML) that automates Cisco network operations, validation, configuration backup, and infrastructure health reporting from a unified command-line interface.
- Integrated the Cisco Modeling Labs SDK and Netmiko to automate lab connectivity, operational data collection, network state validation (interfaces, OSPF, VLANs, STP, trunks, CDP), and configuration management using YAML-driven configuration.
- Built a modular, extensible architecture featuring reusable connection management, structured logging, multithreaded device execution, and automated HTML/PDF report generation for scalable network automation workflows.

---

## Final Commitment
From this point onward:

- **No more redesigning the architecture.**
- **No more changing folder names.**
- **No more adding features to Version 1.**

Every coding session answers only one question:

> **"Which command are we implementing next?"**

That discipline is what will get Version 1 finished, polished, and ready to showcase.
