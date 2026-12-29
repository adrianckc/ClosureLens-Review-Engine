# ClosureLens local MCP + SOC evidence-review Skill

Version 2.2.0 adds a **read-only, local stdio-only** MCP adapter around the existing deterministic Review Engine. No model, API key, network listener, live SIEM, arbitrary file access, ticket/response actions or operational approval are provided. The base Python library and CLI are unchanged except release metadata; MCP dependencies are optional. This repository and the original code continue to use Apache-2.0. The separate full ClosureLens dashboard is not included.

## Install in an isolated environment

From a trusted checkout of this repository:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install ".[mcp]"
.\.venv\Scripts\python.exe -m closurelens_review.mcp_server --help
```

Linux/macOS: use `.venv/bin/python`. The optional extra pins the official MCP Python SDK 1.30.0 (v1 protocol/client compatibility); installations initially require an authorized dependency source or wheelhouse. Ordinary `pip install .` and `closurelens-review` retain the Pydantic-only base dependency; invoking the MCP entrypoint without the extra fails with a setup hint.

### Local Codex configuration

Use a trusted local Codex environment. In a user-approved project configuration, add only the following server (replace the path with the actual **absolute** virtual-environment Python path):

```toml
[mcp_servers.closurelens_review]
command = "C:/path/to/ClosureLens-Review-Engine/.venv/Scripts/python.exe"
args = ["-I", "-m", "closurelens_review.mcp_server"]
```

Linux/macOS: use the absolute `.venv/bin/python` path. Alternatively use the Codex MCP registration interface if you explicitly want permanent registration. The repository does not modify your global or project MCP configuration automatically. See [Codex MCP documentation](https://developers.openai.com/codex/mcp).

The [soc-evidence-review Skill](../.agents/skills/soc-evidence-review/SKILL.md) is repository-scoped under `.agents/skills/`. It teaches the agent to confirm scope, call the server, distinguish the cutoffs, review citations and report blockers. In other supported clients copy or install the complete Skill folder, including its reference, according to that client's actual skill mechanism. No separate remote server or global installation is needed. In Codex from the trusted checkout, explicitly invoke the skill: `$soc-evidence-review Review the late-evidence example using the local closurelens_review MCP tools only. Explain why the case is not cleared, with exact evidence IDs.`

### Tools

| Name | Input | Output |
| --- | --- | --- |
| `list_demo_cases` | none | Six bundled demo IDs and operator mode |
| `review_case` | exactly one of example ID or authorized normalized case object | metrics, claims, gates, holds, recorded review state |
| `compare_cutoffs` | same | previous/current claims, changed judgments, later receipt IDs |
| `list_blockers` | same | previous/current blockers, missing checks, coverage gaps and holds |
| `verify_citations` | same | citation judgments, receipts, deduplicated facts, invalid/uncited references and gaps |

Exactly one of `example` or `case` must be supplied to each review tool. Each invocation recomputes from the same case; no persisted state or file writes. For example, `{"example":"late-evidence"}` yields two claims, one supported (C1), one changed (C0), two blockers and pending recorded review. The late receipt E2 changes C0 from SUPPORTED to CONTRADICTED. Candidate judgments never confer operational approval. Every response explicitly states that human approval is required and no operational approval was granted.

### Explicit operator opt-in for case objects

Default mode accepts only bundled synthetic IDs. For authorized, normalized JSON objects, an operator may add `"--allow-case-json"` to the server's args and restart it. No file names/paths/URLs, raw logs or vendor import routines are accepted. The same core input validation applies, including scoped time windows and existing evidence/event/claim caps. Adapter limits: canonical serialized input JSON ≤4,000,000 bytes; output JSON ≤256,000 bytes (fail closed without silent truncation). This is an application-level cap after protocol JSON decoding, not a transport quota. Never send real employer/customer or personal data to an unapproved client.

Evidence text and IDs in responses are untrusted data. Do not pass secrets or raw evidence to an AI client even if the server runs locally: the client may send tool inputs and outputs to its model provider. Use the bundled examples or a separately approved sanitized case. Core validation failures use generic messages instead of echoing evidence; malformed protocol requests may be handled at the SDK/client layer, so do not treat error messages as a confidentiality boundary. The engine cannot authenticate evidence, reviewers or source completeness. It cannot invoke the network, execute shell commands, approve closure, create tickets, block or modify systems. MCP read-only annotations are descriptions, not a sandbox. Don't expose this trusted-local adapter through a public network proxy.

## Reproduce acceptance

From the isolated `.[mcp]` installation:

```sh
python -m unittest -v test_standalone test_examples test_mcp
python -m pip check
```

`test_mcp.py` starts the real installed server over stdio through the official MCP client, performs handshake and tool listing, checks all six examples against the separately invoked deterministic engine, verifies exact citation/coverage results, opt-in mode, limits, path refusal and no approval. It also validates the bundle against the original JSON. CI checks source/wheel manifests, the original base installation without MCP/HTTP dependencies, optional installed MCP in a separate environment on Windows/Linux, and dependency audits. See GitHub Actions for observed CI results. A separate [actual Codex MCP smoke test](CODEX_SMOKE.md) records five successful tool invocations.

Use the original CLI as a parity reference: `python -m closurelens_review "examples/01 Late evidence.json"`. The CLI output is unmasked. To roll back, disable/remove just this MCP registration or omit the optional extra; the existing CLI and library remain available. Use v2.1.1 if a prior engine version is required.

## 香港繁體中文摘要

本機 stdio MCP 預設只接受六個合成案例，唔需要 AI 模型、SIEM 或 API Key。Skill 教 AI 依照「核對個案範圍 → 覆核 → 比較新舊截點 → 列出阻礙 → 核實引用」完成工作。結果仍須人手核實，程式唔會批准結案、查詢真實 SIEM 或改動任何外部系統。操作員明確啟用 `--allow-case-json` 先可以傳入已授權及正規化的個案物件；留意 AI Client 可能將輸入／輸出交俾模型服務。
