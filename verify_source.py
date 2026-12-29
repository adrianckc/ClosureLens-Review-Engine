"""Verify the generated source archive does not include other product files."""
import sys
import tarfile
from pathlib import Path

root = Path(__file__).resolve().parent
allowed = {"LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md", "README.md", "README.zh-HK.md", "SECURITY.md",
           "CONTRIBUTING.md", "CHANGELOG.md", "MANIFEST.in", "pyproject.toml", "test_standalone.py",
           "test_examples.py", "test_mcp.py", "verify_wheel.py", "verify_source.py", "verify_mcp.py", "PKG-INFO", "setup.cfg"}
allowed |= {"closurelens_review/" + p.name for p in (root / "closurelens_review").glob("*.py")}
allowed |= {"closurelens_review/mcp_cases.json", ".agents/skills/soc-evidence-review/SKILL.md",
            ".agents/skills/soc-evidence-review/references/result-contract.md"}
allowed |= {"examples/" + p.name for p in (root / "examples").glob("*.json")}
allowed |= {"docs/" + p.name for p in (root / "docs").glob("*.md")}
allowed |= {"closurelens_review.egg-info/" + n for n in ("PKG-INFO", "SOURCES.txt", "dependency_links.txt",
           "entry_points.txt", "requires.txt", "top_level.txt")}
archives = list(Path(sys.argv[1]).glob("*.tar.gz"))
assert len(archives) == 1, "Expected one source archive"
with tarfile.open(archives[0]) as a:
    seen = []
    for member in a.getmembers():
        if member.isdir():
            continue
        assert member.isfile(), member.name
        name = member.name.split("/", 1)[-1]
        assert name in allowed, name
        seen.append(name)
        if name in {"LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md"}:
            assert a.extractfile(member).read() == (root / name).read_bytes(), name
    assert len(seen) == len(set(seen))
    assert {"LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md", "closurelens_review/core.py", "docs/PROVENANCE.md", "closurelens_review/mcp_server.py", "closurelens_review/mcp_cases.json",
            "test_mcp.py", "verify_mcp.py", ".agents/skills/soc-evidence-review/SKILL.md",
            ".agents/skills/soc-evidence-review/references/result-contract.md"} <= set(seen)
print("Source archive boundary verified:", len(seen), "files")
