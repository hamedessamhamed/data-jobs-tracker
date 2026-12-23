"""Run the four stages in order on any operating system.

    python -m jobs_tracker.run
    python -m jobs_tracker.run --source remoteok
    python -m jobs_tracker.run --skip-ingest      # use saved data, no network needed
"""
from __future__ import annotations

import subprocess
import sys

from . import config


def main() -> None:
    args = sys.argv[1:]
    stages = ["ingest", "transform", "load", "report"]
    if "--skip-ingest" in args:
        args.remove("--skip-ingest")
        stages.remove("ingest")

    for stage in stages:
        extra = args if stage == "ingest" else []
        result = subprocess.run([sys.executable, "-X", "utf8", "-m", f"jobs_tracker.{stage}", *extra], cwd=config.ROOT_DIR)
        if result.returncode:
            raise SystemExit(f"Stage {stage} failed. See the error above.")


if __name__ == "__main__":
    main()
