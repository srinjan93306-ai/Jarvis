from __future__ import annotations

from jarvis.bootstrap import use_local_deps

use_local_deps()

from jarvis.agent.agent import JarvisAgent


def main() -> None:
    jarvis = JarvisAgent()
    print("Jarvis Offline Phase 1")
    print(f"Ollama model: {jarvis.brain.model}")
    print("Type 'exit' to stop.")
    while True:
        user = input("You: ").strip()
        if user.lower() in {"exit", "quit", "bye", "stop"}:
            print("Jarvis: Session closed.")
            return
        print(f"Jarvis: {jarvis.handle(user)}")


if __name__ == "__main__":
    main()
