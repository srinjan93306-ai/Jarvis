from __future__ import annotations

from jarvis_core.assistant import Jarvis
from jarvis_core.speech import SpeechIO


def main() -> None:
    jarvis = Jarvis()
    speech = SpeechIO()
    status = speech.status()
    print("Jarvis Phase 2 voice mode.")
    print(f"TTS: {'on' if status.tts_available else 'off'}")
    print(f"Input: {status.stt_engine}")
    if status.note:
        print(status.note)
    speech.speak("Jarvis is online.")

    while True:
        user = speech.listen_once()
        if not user:
            print("Jarvis: I did not catch that.")
            continue
        if user.lower() in {"exit", "quit", "bye", "stop jarvis"}:
            speech.speak("Session closed.")
            print("Jarvis: Session closed.")
            return
        print(f"You: {user}")
        response = jarvis.handle(user)
        print(f"Jarvis: {response.message}")
        speech.speak(response.message)
        if response.data.get("url"):
            print(f"URL: {response.data['url']}")


if __name__ == "__main__":
    main()
