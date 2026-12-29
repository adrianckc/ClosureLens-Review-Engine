"""Exercise the MCP extra installed from the exact wheel, outside checkout."""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from verify_wheel import check_contents

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--wheelhouse", type=Path)
    args = parser.parse_args()
    wheels = list(args.directory.glob("*.whl"))
    if len(wheels) != 1:
        parser.error("Use one verified local wheel")
    wheel = wheels[0].resolve()
    check_contents(wheel)
    env = {k: v for k, v in os.environ.items() if k not in {"PYTHONPATH", "PYTHONHOME", "SOC_LOCAL_MODEL"}}
    env["PYTHONNOUSERSITE"] = "1"
    with TemporaryDirectory(prefix="closurelens-mcp-test-") as tmp:
        folder = Path(tmp)
        def run(*argv):
            subprocess.run(argv, cwd=folder, env=env, check=True)
        run(sys.executable, "-I", "-m", "venv", "env")
        scripts = folder / "env" / ("Scripts" if os.name == "nt" else "bin")
        python = scripts / ("python.exe" if os.name == "nt" else "python")
        cli = scripts / ("closurelens-review-mcp.exe" if os.name == "nt" else "closurelens-review-mcp")
        offline = ["--no-index", "--find-links", str(args.wheelhouse.resolve())] if args.wheelhouse else []
        run(python, "-I", "-m", "pip", "install", "--only-binary=:all:", *offline, f"{wheel}[mcp]")
        run(python, "-I", "-m", "pip", "check")
        shutil.copyfile(ROOT / "test_mcp.py", folder / "test_mcp.py")
        shutil.copytree(ROOT / "examples", folder / "examples")
        run(cli, "--help")
        run(python, "-I", "test_mcp.py", "-v")
    print("Verified installed MCP extra outside checkout using actual stdio protocol.")


if __name__ == "__main__":
    main()
