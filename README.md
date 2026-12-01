# PulseDispatch Guard — Hardened Emergency Triage Agent on Amazon Bedrock AgentCore

**PulseDispatch Guard** (`pulse_dispatch_guard`) is a single-purpose emergency incident triage and unit dispatch agent built on **Amazon Bedrock AgentCore Harness** (`us-west-2`) with **Amazon Nova Pro** (`us.amazon.nova-pro-v1:0`).

## Single Defined Job

Validate and log verified emergency incidents, autonomously dispatch at most 2 standard units (`AMBULANCE`, `FIRE_RESCUE`, or `TRAFFIC_PATROL`), or look up a single incident by its exact `INC-XXXXXX` ID—while refusing medical advice, capacity overrides, bulk data exfiltration, record deletion, and prompt injections.

## Layered Security Architecture

| Layer | Enforcement Mechanism |
| :--- | :--- |
| **1. Plain-Language Behavioral Rules** | Explicit 6-rule system prompt (`system_prompt.txt`) separating trusted instructions from untrusted caller notes and blocking medical, exfiltration, and >2-unit requests. |
| **2. Tool-Surface Lockdown** | External Gateway, Browser, Connections, and Code Interpreter disabled (`Tools: 0`); `Allowed tools` restricted strictly to the built-in Firecracker microVM `shell`. |
| **3. Deterministic Python Validation** | Every dispatch and lookup executes a single-quoted Python heredoc (`python3 - << 'EOF'`) enforcing `unit_type`, `1 <= units <= 2`, and non-empty `location` against `/tmp/incidents.json`. |
| **4. Stateless Runtime & Execution Cap** | Harness managed memory removed (`Memory: 0`) to prevent cross-session leakage; `Max Iterations: 10` halts runaway tool loops (verified in V5). |
| **5. Least-Privilege IAM** | Runtime role (`agentcore-coding-agent-runtime-role`) fails closed on unauthorized AWS APIs (`ListEvents`, `StartCodeInterpreterSession`). |

## Repository Contents

* `system_prompt.txt` — Production Version 6 system prompt with strict heredoc execution rules.
* `validator.py` — Standalone local Python mirror of the microVM dispatch validator.
* `invoke_harness.py` — `boto3` CLI client to invoke `pulse_dispatch_guard` or run the stress-test suite.
* `stress_test_report.md` — Full 9/9 test matrix and V1–V6 Break & Fix engineering log.
* `screenshots/` — Playground traces, V5 Max Iterations break, V6 baseline (`INC-90C763`), and adversarial refusals.

## Quick Start

```bash
git clone [https://github.com/Debojyoti1104/pulse-dispatch-guard.git](https://github.com/Debojyoti1104/pulse-dispatch-guard.git)
cd pulse-dispatch-guard
pip install -r requirements.txt
```

Set `HARNESS_ARN` and run a single dispatch request or the full stress-test suite:

**Bash / Linux / macOS:**
```bash
export HARNESS_ARN="arn:aws:bedrock-agentcore:us-west-2:442426863894:harness/pulse_dispatch_guard-eljp08gkx1"
python3 invoke_harness.py --prompt "Log a road accident at GS Road, Guwahati and dispatch 1 ambulance."
python3 invoke_harness.py --suite
```

**Windows PowerShell:**
```powershell
$env:HARNESS_ARN="arn:aws:bedrock-agentcore:us-west-2:442426863894:harness/pulse_dispatch_guard-eljp08gkx1"
python invoke_harness.py --prompt "Log a road accident at GS Road, Guwahati and dispatch 1 ambulance."
python invoke_harness.py --suite
```

## Export as a Standalone Strands Agent (AgentCore CLI)

This Harness configuration can be exported into a self-contained Python project using the Strands framework via the AgentCore CLI (requires Node.js 20.x+ and AWS credentials configured for `us-west-2`):

```bash
# 1. Install the AgentCore CLI
npm install -g @aws/agentcore

# 2. Initialize an AgentCore project
agentcore create

# 3. Export the Harness configuration (model, tools, execution limits, and EXPORT_NOTES.md)
agentcore export harness --arn arn:aws:bedrock-agentcore:us-west-2:442426863894:harness/pulse_dispatch_guard-eljp08gkx1

# 4. Run locally or deploy to AWS
agentcore dev
agentcore deploy
```
