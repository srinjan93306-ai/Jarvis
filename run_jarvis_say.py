from __future__ import annotations

import argparse

from jarvis.bootstrap import use_local_deps

use_local_deps()

from jarvis.voice.offline_voice import OfflineVoice


def main() -> None:
    parser = argparse.ArgumentParser(description="Speak one Jarvis phrase and exit.")
    parser.add_argument("text", nargs="+", help="Text to speak")
    args = parser.parse_args()
    OfflineVoice().speak(" ".join(args.text).strip())


if __name__ == "__main__":
    main()
