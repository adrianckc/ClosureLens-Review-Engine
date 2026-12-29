# Actual Codex MCP smoke test

**Observed 29 December 2026 (HKT)** — Windows, Python 3.14.0, Codex CLI 0.180.0, runtime-reported GPT-6.3 Astra, MCP SDK 1.30.0.

One ephemeral, read-only local Codex invocation was configured for the candidate MCP via an explicit per-run stdio command. The invocation ignored user configuration and memories, did not enable web search, and requested only the bundled late-evidence case. No persistent MCP registration was created.

The event stream recorded successful completion of the five actual MCP calls below, each with no tool error. The agent turn completed and the CLI exited zero.

| MCP tool | Argument | Observed evidence |
| --- | --- | --- |
| list_demo_cases | none | Six example IDs; arbitrary case JSON disabled |
| review_case | late-evidence | LAB-001; 2 claims, 1 supported, 1 changed, 2 blockers; mode Review required; recorded state pending |
| compare_cutoffs | late-evidence | C0 SUPPORTED → CONTRADICTED; C1 stayed SUPPORTED; later receipt E2 |
| list_blockers | late-evidence | C0 contradicted; observed authentication success requires review |
| verify_citations | late-evidence | C0 cited E0; EV-01 uncited; EV-01 linked to later receipt E2; C1 supported |

The outputs are deterministic synthetic data from the installed candidate engine and match the protocol regression tests. Each review result explicitly required human approval and granted no operational approval. The prompt explicitly referenced the repository Skill and requested its tool sequence; the event records prove the five MCP calls, not automatic skill discovery or a language-model accuracy measure. It is a one-session integration check, not a guarantee that other Codex versions or clients behave identically. Raw CLI logs, account identifiers and local paths are not published.

[Setup and reproduction](MCP.md)
