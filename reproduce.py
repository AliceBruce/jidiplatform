"""Validate the release, rerun the paper analyses and test the generated results."""
import argparse
import hashlib
import importlib.metadata
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def verify_files():
    seen = set()
    for line in (ROOT / "SHA256SUMS").read_text(encoding="utf8").splitlines():
        digest, name = line.split("  ", 1)
        path = ROOT / name
        if (name in seen or path.is_symlink() or ROOT not in path.resolve().parents
                or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest):
            raise SystemExit(f"Checksum failed: {name}. Start with a fresh copy of this version.")
        seen.add(name)
    if not {"analysis/verify.py", "analysis/replay/inputs/draws.npz",
            "analysis/data/ranking.json", "analysis/reference_deletions.py", "analysis/periods/periods.py",
            "analysis/ranking/draws.npz", "analysis/periods/periods.json",
            "analysis/elo/updates.csv", "analysis/structure/data/expected.csv",
            "check_examples.py", "analysis/panels/paired/changes.csv",
            "CITATION.cff", "README.md", "CHANGES.md", "published_checks.py", "appendix.pdf"} <= seen:
        raise SystemExit("Incomplete release manifest.")
    if ('version: "1.3.0"' not in (ROOT/"CITATION.cff").read_text(encoding="utf8").splitlines()
            or "## Version 1.3.0" not in (ROOT/"README.md").read_text(encoding="utf8").splitlines()):
        raise SystemExit("Expected the paper companion release 1.3.0.")
    print(f"PASS {len(seen)} release file checksums. Jidi 1.3.0.", flush=True)
    return seen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check-files", action="store_true", help="Verify release files only.")
    group.add_argument("--quick", action="store_true", help="Standard-library subset only.")
    group.add_argument("--no-figures", action="store_true", help="Run numeric checks without graphics.")
    args = parser.parse_args()
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        raise SystemExit("Keep assertions enabled. Remove -O and PYTHONOPTIMIZE.")
    files = verify_files()
    if args.check_files:
        return
    if not args.quick:
        if sys.version_info[:2] != (3, 12):
            raise SystemExit("Use Python 3.12 for the full run, or pass --quick.")
        for line in (ROOT/"requirements.txt").read_text().splitlines():
            package, pinned = line.split("==")
            try:
                installed = importlib.metadata.version(package)
            except importlib.metadata.PackageNotFoundError:
                installed = "missing"
            if installed != pinned:
                raise SystemExit(f"Expected {line}, found {installed}. Install requirements.txt in a new environment.")
    env = dict(os.environ, PYTHONUTF8="1", PYTHONNOUSERSITE="1", MPLBACKEND="Agg")
    env.pop("PYTHONPATH", None)
    # Start from inputs only. Earlier exports cannot satisfy this run's checks.
    with tempfile.TemporaryDirectory(prefix="jidi-replay-") as tmp:
        work = Path(tmp)
        for name in sorted(files):
            if name.startswith("analysis/") or name in ("published_checks.py", "check_examples.py"):
                dest = work/name
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT/name, dest)
        def run(*parts):
            subprocess.run([sys.executable, "-B", *parts], check=True, env=env, cwd=work)
        run("check_examples.py")
        if args.quick:
            for name in ("run.py", "reference_deletions.py", "service_checks.py", "panels/run.py",
                         "reading_checks.py", "evidence_checks.py", "periods/periods.py", "replay/duration.py"):
                run("analysis/" + name)
            run("analysis/panels/paired/rebuild.py", "--no-figure")
            print("PASS Quick checks only. Run without --quick to regenerate replay results and plots.")
            return
        flags = ["--no-figures"] if args.no_figures else []
        run("analysis/verify.py", *flags)
        run("published_checks.py", *flags)
        source = work/"analysis/output"
        target = ROOT/"analysis/output"
        for p in source.rglob("*"):
            rel = p.relative_to(source)
            if "font-cache" in rel.parts or not p.is_file():
                continue
            dest = target/rel
            if ROOT not in dest.resolve().parents:
                raise SystemExit("The output directory must be inside this checkout.")
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dest)
        print("PASS Jidi reproduction" + (" (numeric only)." if flags else " including five figures."))
        print("Results: analysis/output/")

if __name__ == "__main__":
    main()
