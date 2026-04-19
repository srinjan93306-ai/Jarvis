# Multimodal AI Studio

This project now acts as a local Jarvis-style MVP with:

- natural-language command center
- conversational voice replies for normal phrases such as `how are you`
- modular Jarvis core in `jarvis_core/` for text, voice, system control, math, and vision
- voice language selection for English, Hindi, Bengali, and other common browser speech languages
- Google search and website opening from spoken requests
- allowlisted local app launching from voice
- optional OpenAI language-model brain for colloquial ChatGPT-style understanding
- local Ollama LLM support with `gpt-oss:20b`
- browser camera snapshots for photo analysis and handwriting reading
- OpenCV camera tools for face/eye boxes, body/person candidates, edge view, paint overlay, and visual screening helpers
- screenshot, volume, brightness, close-app, and safe file/folder controls in the modular assistant
- image detection
- handwriting reading
- text to image
- voice to image
- text to video
- text to voice
- text to song
- product idea generation
- lightweight memory and history
- safe math answers for expressions such as `calculate 42 multiplied by 19`

It is designed to run on a basic local machine with graceful fallbacks:

- If `transformers` models are available, image detection, speech transcription, and handwriting OCR use them.
- If `diffusers` and a Stable Diffusion checkpoint are available, text-to-image uses them.
- If those model dependencies are missing, the app still runs with offline fallback outputs so the interface remains usable.

## Project Structure

```text
multimodal_studio/
|-- app.py
|-- run_jarvis_text.py
|-- run_jarvis_voice.py
|-- requirements.txt
|-- .env.example
|-- README.md
|-- docs/
|   |-- JARVIS_ARCHITECTURE.md
|   `-- CURRENT_PRODUCT.md
|-- jarvis_core/
|   |-- assistant.py
|   |-- intent.py
|   |-- llm.py
|   |-- math_engine.py
|   |-- speech.py
|   |-- system_control.py
|   `-- vision.py
`-- studio/
    |-- assistant_engine.py
    |-- config.py
    |-- memory.py
    `-- services/
        |-- image_tools.py
        |-- speech_tools.py
        `-- video_tools.py
```

## Setup

```powershell
cd "C:\Users\KIIT\OneDrive\Desktop\ai types\multimodal_studio"
.\launch_jarvis.ps1
```

If you want to verify that it is live:

```powershell
.\check_jarvis.ps1
```

This project uses:

- `launch_jarvis.ps1` for the working Python 3.13 interpreter on this machine
- `.deps` for the local runtime packages
- `JARVIS_PORT` if you want to run a second copy, for example:

```powershell
$env:JARVIS_PORT = "7861"
.\launch_jarvis.ps1
```

If you want stronger model-backed outputs later, install the optional dependencies from `requirements.txt`.

## Talking LLM Brain

The app now supports a no-API local LLM through Ollama. This machine already has Ollama installed with `gpt-oss:20b`, so the default `LLM_PROVIDER=auto` uses that model first.

```powershell
$env:LLM_PROVIDER = "ollama"
$env:OLLAMA_MODEL = "gpt-oss:20b"
.\launch_jarvis.ps1
```

The local LLM understands colloquial language much better than the old rule-based fallback, but it can be slower because it runs on your computer.

### Optional OpenAI API

```powershell
$env:OPENAI_API_KEY = "your_api_key_here"
$env:OPENAI_MODEL = "gpt-5-mini"
.\launch_jarvis.ps1
```

Or put the same values in a local `.env` file:

```text
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-5-mini
```

With either local Ollama or the optional API enabled, Jarvis asks the model to interpret natural speech and choose one of the safe local actions: chat, clarify, Google search, open website, open app, generate image/video/audio, use files, make notes, answer math, or use memory. The model does not receive unrestricted system control.

Note: ChatGPT Plus/Pro in the browser is separate from API billing. This app can use a local Ollama model without an API key; API use is optional.

Jarvis answers normal questions inside its own assistant window. It opens Google only when you explicitly ask it to search, look something up, open Google, or browse the web.

To open Jarvis like a desktop assistant window:

```powershell
.\start_jarvis_assistant.ps1 -OpenBrowser
```

## Jarvis Commands

The landing page includes one natural-language command box. Example commands:

- `read handwriting from C:\notes\page1.png`
- `analyze image C:\photos\cat.png`
- `analyze the camera photo`
- `read handwriting from the camera`
- `how are you`
- `तुम कैसे हो`
- `তুমি কেমন আছো`
- `talk to me`
- `search Google for AI news today`
- `गूगल पर क्रिकेट खोजो`
- `গুগলে আবহাওয়া খোঁজো`
- `open YouTube`
- `यूट्यूब खोलो`
- `ইউটিউব খোলো`
- `open calculator`
- `कैलकुलेटर खोलो`
- `generate image of a futuristic study desk`
- `make video of robots building a city`
- `speak welcome to my jarvis system`
- `make song about building the future`
- `voice to image from C:\voice.wav`
- `calculate 42 multiplied by 19`
- `brainstorm jarvis ideas for students`
- `show memory`

## Runtime Notes

- The Windows Store `python.exe` alias is broken on this machine, so use `launch_jarvis.ps1`.
- The current app serves locally on `http://127.0.0.1:7860/`.
- If an older server is already using port 7860, run the updated app with `JARVIS_PORT=7861` and open `http://127.0.0.1:7861/`.
- Recent memory and ideas are stored in `outputs/jarvis_memory.json`.

## Capabilities

### Image Detection

Uses a Hugging Face `transformers` image classification pipeline when available. Without model weights, it returns image metadata and a fallback note.

### Handwriting Reading

Uses a TrOCR handwritten-text pipeline when available. Without model weights, the app still returns a status preview plus a clear reason.

### Camera Snapshots

Uses the browser camera for a live preview, then sends selected frames to the existing image detection or handwriting reader. Auto watch sends one frame about every eight seconds.

### OpenCV Camera Tools

The camera panel includes Face/Eyes, Body, Edges, Eye Screen, Skin Screen, and Paint mode. Full detection requires `opencv-python`. Eye Screen and Skin Screen are visual helpers only; they cannot diagnose eye power, prescribe glasses, confirm skin disease, or replace an optometrist/ophthalmologist/dermatologist.

### Text To Image

Uses `diffusers` if the configured model can be loaded. Otherwise it creates a styled fallback poster from the prompt.

### Voice To Image

Transcribes uploaded audio and forwards the transcript into the text-to-image pipeline.

### Text To Video

Builds an animated GIF by generating prompt artwork and applying camera-motion style animation plus captions.

### Text To Voice

Uses offline `pyttsx3` when available and a generated tone fallback otherwise.

### Text To Song

Generates a lightweight synthetic melody and optional voice-like layer. It is functional, but it is not a studio-quality music model.

### Memory And Ideas

The assistant stores recent actions and saved product ideas in `outputs/jarvis_memory.json`.

### Voice Assistant Actions

Jarvis can search Google, open common websites, and launch a small allowlist of local apps from speech. The current app allowlist is calculator, notepad, paint, camera, and task manager. It does not run arbitrary shell commands from voice.

### Multilingual Speech

Use the Voice Language selector before pressing Start Listening. Browser speech recognition works best when the selected language matches what you are speaking. Jarvis has direct phrase support for English, Hindi, and Bengali, and falls back to Google search for unsupported spoken phrases instead of treating them as command errors.

## Roadmap For A Stronger Jarvis

If you want production-grade results, replace the service methods with dedicated providers:

- `ImageStudio.detect_image`: object detection or multimodal vision model
- `ImageStudio.read_handwriting`: stronger OCR or document understanding model
- `ImageStudio.text_to_image`: stronger image generation backend
- `SpeechStudio.transcribe`: dedicated ASR model
- `SpeechStudio.text_to_song`: music generation API or local music model
- `VideoStudio.text_to_video`: real video generation model instead of animated fallback frames
- `JarvisAssistant`: tool plugins, desktop automation, browser control, and longer-term planning

The code is already split by service so those upgrades stay isolated.

## Current Product Snapshot

Open `docs/CURRENT_PRODUCT.md` for the demo-ready summary of what Jarvis can do right now and the exact run commands.

## Offline Jarvis Phase 1

The clean no-paid-API implementation is in `jarvis/` and runs with Ollama only.

One-command launcher:

```powershell
.\launch_jarvis_offline.ps1
```

Text mode:

```powershell
$env:PYTHONPATH = ".deps;."
& "C:\Users\KIIT\AppData\Local\Programs\Python\Python313\python.exe" run_jarvis_local.py
```

Voice mode:

```powershell
$env:PYTHONPATH = ".deps;."
& "C:\Users\KIIT\AppData\Local\Programs\Python\Python313\python.exe" run_jarvis_voice_local.py
```

Vision mode:

```powershell
$env:PYTHONPATH = ".deps;."
& "C:\Users\KIIT\AppData\Local\Programs\Python\Python313\python.exe" run_jarvis_vision.py
```

Floating UI:

```powershell
$env:PYTHONPATH = ".deps;."
& "C:\Users\KIIT\AppData\Local\Programs\Python\Python313\python.exe" run_jarvis_ui.py
```

Iron Man HUD:

```powershell
.\launch_jarvis_hud.ps1
```

See `docs/OFFLINE_JARVIS_ALL_PHASES.md` for setup, structure, and examples.
