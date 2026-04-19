from __future__ import annotations

from jarvis_core.assistant import Jarvis


def main() -> None:
    jarvis = Jarvis()
    print("Jarvis Phase 1 text mode. Type 'exit' to stop.")
    while True:
        user = input("You: ").strip()
        if user.lower() in {"exit", "quit", "bye"}:
            print("Jarvis: Session closed.")
            return
        response = jarvis.handle(user)
        print(f"Jarvis: {response.message}")
        if response.data.get("url"):
            print(f"URL: {response.data['url']}")


if __name__ == "__main__":
    main()
