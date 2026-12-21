"""Launch the furnished room with a local walking policy and terminal controls."""

import argparse
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--walking", type=Path, help="Walking ONNX (default: latest local velocity run)")
    args = parser.parse_args()
    policy = args.walking
    if policy is None:
        runs = ROOT / "logs/rsl_rl/velocity"
        policy = max(runs.glob("*/*.onnx"), key=lambda p: p.stat().st_mtime, default=None)
    if policy is None or not policy.is_file():
        parser.error("Provide a local policy with --walking path/to/policy.onnx")

    python = Path(sys.executable)
    if sys.platform == "darwin":
        # mjpython loads Python from its own app bundle. uv's standalone
        # Python needs the base interpreter's lib directory on the search path.
        python = python.with_name("mjpython")
        key = "DYLD_FALLBACK_LIBRARY_PATH"
        os.environ[key] = os.pathsep.join(filter(None, (str(Path(sys.base_prefix) / "lib"), os.getenv(key))))

    policy = policy.resolve()
    os.chdir(ROOT)
    os.execv(python, [str(python), "scripts/infer_policy.py", "--scene", "living-room",
                      "--new-cmd-obs", "--walking", str(policy)])


if __name__ == "__main__":
    main()
