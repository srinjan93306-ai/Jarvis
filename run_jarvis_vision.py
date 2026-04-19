from __future__ import annotations

from jarvis.bootstrap import use_local_deps

use_local_deps()

from jarvis.vision.opencv_vision import VisionSystem


def main() -> None:
    vision = VisionSystem()
    print("Jarvis Offline Phase 3 Vision")
    print(vision.status())
    print("Commands: camera [face|eyes|body|objects|edges], paint, image <path> [mode], exit")
    while True:
        user = input("Vision: ").strip()
        if user.lower() in {"exit", "quit", "bye"}:
            print("Closed vision mode.")
            return
        parts = user.split()
        if not parts:
            continue
        command = parts[0].lower()
        if command == "camera":
            mode = parts[1] if len(parts) > 1 else "face"
            print(vision.open_camera(mode))
        elif command == "paint":
            print(vision.open_paint_canvas())
        elif command == "image":
            if len(parts) < 2:
                print("Use: image <path> [mode]")
                continue
            mode = parts[-1] if len(parts) > 2 else "face"
            path = " ".join(parts[1:-1] if len(parts) > 2 else parts[1:])
            print(vision.analyze_image(path, mode))
        else:
            print("Unknown vision command.")


if __name__ == "__main__":
    main()
