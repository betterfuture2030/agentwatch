#!/usr/bin/env python3
"""Build a throw-away copy of the site with every proposal applied, for owner review.

Copyright (c) 2026 Social Impact Enterprises LLC. Code: MIT License.

    python3 scripts/preview_proposals.py /tmp/agentwatch-preview
    cd /tmp/agentwatch-preview && python3 -m http.server 8000

Nothing in this repository is changed. The preview shows what the site would say if the owner
approved every row of every file in proposals/ and adopted the new evidence and severity models.
"""
import glob
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model  # noqa: E402
import apply_proposals  # noqa: E402
import threat_level  # noqa: E402


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    out = os.path.abspath(sys.argv[1])
    if os.path.commonpath([out, model.ROOT]) == model.ROOT:
        raise SystemExit("choose a folder outside the repository")
    if os.path.exists(out):
        shutil.rmtree(out)
    shutil.copytree(model.ROOT, out, ignore=shutil.ignore_patterns(".git", "__pycache__", "node_modules"))
    files = sorted(glob.glob(os.path.join(out, "proposals", "*.csv")))
    n = apply_proposals.apply(out, files, take_all=True, adopt=("evidence_model", "severity_model"))
    threat_level.run(out)
    print(f"preview built in {out} with {n} proposed changes from {len(files)} proposal files")


if __name__ == "__main__":
    main()
