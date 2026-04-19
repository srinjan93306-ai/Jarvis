from __future__ import annotations

from jarvis.bootstrap import use_local_deps

use_local_deps()

from jarvis.agent.agent import JarvisAgent
from jarvis.voice.offline_voice import OfflineVoice


def main() -> None:
    agent = JarvisAgent()
    voice = OfflineVoice()
    status = voice.status()
    print("Jarvis Offline Phase 2 Voice")
    print(f"Ollama model: {agent.brain.model}")
    print(f"TTS: {'on' if status.tts else 'off'}")
    print(f"Input: {status.engine}")
    if status.note:
        print(status.note)
    voice.speak("Jarvis is online.")

    while True:
        user = voice.listen_once(typed_fallback=True)
        if user.lower() in {"exit", "quit", "bye", "stop"}:
            print("Jarvis: Session closed.")
            voice.speak("Session closed.")
            return
        if not user:
            print("Jarvis: I did not catch that.")
            continue
        answer = agent.handle(user)
        print(f"Jarvis: {answer}")
        voice.speak(answer)


if __name__ == "__main__":
    main()
