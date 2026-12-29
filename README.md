# ClosureLens Review Engine

**2.2.0 — standalone review engine + optional local MCP.** Original work licensed under Apache-2.0. Install from this repository; the package is not published to PyPI.

A deterministic, local Python library and CLI for reviewing normalized, time-bounded SOC closure evidence. It compares the original review cutoff with the current evidence cutoff, deduplicates facts by logical source and event ID, verifies citations and coverage, and exposes blockers for human review. No server, model, credentials, SIEM connection, or ticket automation is required.

## MCP + Agent Skill

**Optional event-driven lab:** [SOC Event Gateway v1.0.0](https://github.com/adrianckc/ClosureLens-Public/blob/soc-events-v1.0.0/soc_events/README.md) accepts signed, fixed synthetic events for the pinned standalone ClosureLens Review Engine engine via a shared local-only HTTP gateway, with persistent deduplication, bounded queue/retries and human review. It is a separate optional capability, not a live integration or operational approval; existing app/CLI/MCP behavior remains unchanged.

Version 2.2.0 adds a read-only local stdio MCP and the repository-scoped `soc-evidence-review` Skill. The existing CLI/library, Apache-2.0 terms, and default dependency boundary are unchanged. Default MCP accepts only six bundled synthetic demos; normalized case objects require explicit operator opt-in and authorized data. It cannot read arbitrary files, query a live SIEM or approve closure. [Install and verify the integration](docs/MCP.md).

## Quick start

Python 3.12+ is required; create a fresh virtual environment.

```sh
python -m pip install .
closurelens-review "examples/01 Late evidence.json"
python -m closurelens_review "examples/01 Late evidence.json"
```

The synthetic late-evidence example yields two claims, one supported, one changed, two blockers and a pending review. Exit 0 means the analysis completed, **not** that an incident is cleared. Invalid CLI input exits 2. Results are unmasked: keep actual case data private.

```python
from pathlib import Path
from closurelens_review import analyze
from closurelens_review.reader import read_case

report = analyze(read_case(Path("examples/01 Late evidence.json")))
print(report["metrics"], report["review"]["state"])
```

The six included examples cover late evidence, incomplete coverage, missing citations, brute force, phishing, and a clean control. See [engine semantics](docs/ENGINE.md) and [Hong Kong Traditional Chinese guide](README.zh-HK.md).

## Validation

```sh
python -W error -m unittest -v test_standalone test_examples
python -m pip wheel --no-deps --wheel-dir dist .
python verify_wheel.py dist
```

The engine cannot establish authenticity or completeness of external data, authenticate reviewers, or grant operational approval. Decisions are assertions, not signatures. It has no live data connector or network interface. The full ClosureLens dashboard is separate and is not included in this project.

Source origin: [ClosureLens-Public v2.1.0](https://github.com/adrianckc/ClosureLens-Public/tree/e9c2765113527e4aa65a8103ef7f431a1d02c240). This standalone release licenses only the included original work under [Apache-2.0](LICENSE). The full dashboard and other projects retain their existing terms. Third-party material retains its own licenses; see [NOTICE](NOTICE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
