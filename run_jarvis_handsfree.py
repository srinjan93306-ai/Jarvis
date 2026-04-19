from __future__ import annotations

from jarvis.bootstrap import use_local_deps

use_local_deps()

from jarvis.voice.handsfree import main


if __name__ == "__main__":
    main()

