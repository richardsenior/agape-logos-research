from __future__ import annotations

import argparse
import json
from pathlib import Path

from .report import build_report, write_reports
from .serialization import plain


def main() -> None:
    parser = argparse.ArgumentParser(description="RNQL v0.8 continuous motor-trace witness")
    parser.add_argument("command", nargs="?", choices=("report", "write-reports"), default="report")
    parser.add_argument("--root", default=".", help="project root for write-reports")
    arguments = parser.parse_args()
    if arguments.command == "write-reports":
        result = write_reports(Path(arguments.root).resolve())
    else:
        result = build_report()
    print(json.dumps(plain(result), ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
