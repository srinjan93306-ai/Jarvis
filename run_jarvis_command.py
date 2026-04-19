from __future__ import annotations

import argparse
import json
import sys

from jarvis.bootstrap import use_local_deps

use_local_deps()

from jarvis.agent.agent import JarvisAgent


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one Jarvis command and exit.")
    parser.add_argument("text", nargs="+", help="Command text")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    text = " ".join(args.text).strip()
    answer = JarvisAgent().handle(text)
    if args.json:
        sys.stdout.write(json.dumps({"user": text, "answer": answer}, ensure_ascii=True) + "\n")
    else:
        print(answer)


if __name__ == "__main__":
    main()
