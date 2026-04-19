from __future__ import annotations

import html
import json
import mimetypes
import urllib.parse
import base64
import os
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from studio.assistant_engine import JarvisAssistant
from studio.config import settings
from studio.memory import MemoryStore
from studio.services.action_tools import ActionStudio
from studio.services.image_tools import ImageStudio
from studio.services.opencv_tools import OpenCVStudio
from studio.services.speech_tools import SpeechStudio
from studio.services.video_tools import VideoStudio


image_studio = ImageStudio()
opencv_studio = OpenCVStudio()
speech_studio = SpeechStudio(image_studio=image_studio)
video_studio = VideoStudio(image_studio=image_studio)
action_studio = ActionStudio(workspace_root=Path.cwd())
memory_store = MemoryStore()
assistant = JarvisAssistant(
    image_studio=image_studio,
    speech_studio=speech_studio,
    video_studio=video_studio,
    action_studio=action_studio,
    memory=memory_store,
)

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = settings.ensure_output_dir().resolve()
SERVER_HOST = "127.0.0.1"
SERVER_PORT = int(os.getenv("JARVIS_PORT", "7860"))


def render_page(
    message: str = "",
    output_path: str = "",
    transcript: str = "",
    memory_summary: str = "",
) -> str:
    brain_status = _brain_status()
    output_meta = _output_payload(output_path)
    output_link = ""
    output_preview = ""
    if output_meta["output_url"]:
        output_link = (
            f"<p><strong>Output:</strong> <a href=\"{html.escape(output_meta['output_url'])}\" target=\"_blank\">"
            f"{html.escape(output_meta['output_name'])}</a></p>"
        )
        output_preview = _output_preview_html(output_meta["output_url"], output_meta["output_type"])

    transcript_block = ""
    if transcript:
        transcript_block = "<h3>Transcript</h3>" f"<pre>{html.escape(transcript)}</pre>"

    message_block = f"<pre>{html.escape(message)}</pre>" if message else ""
    memory_block = f"<pre>{html.escape(memory_summary)}</pre>" if memory_summary else ""
    result_body = transcript_block + output_link + output_preview
    if not result_body:
        result_body = '<p class="tip">Outputs, camera snapshots, and transcripts appear here.</p>'

    return f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(settings.app_title)}</title>
  <style>
    :root {{
      color-scheme: dark;
      --page: #05060a;
      --ink: #f6fbff;
      --muted: #9fb0c2;
      --panel: rgba(12, 18, 32, 0.72);
      --line: rgba(125, 246, 255, 0.18);
      --cyan: #38f8ff;
      --lime: #9dff45;
      --pink: #ff4fd8;
      --violet: #8d6cff;
      --amber: #ffd166;
      --danger: #ff4b6a;
      --soft: rgba(255, 255, 255, 0.06);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      font-family: Segoe UI, system-ui, sans-serif;
      margin: 0;
      background:
        linear-gradient(135deg, rgba(56,248,255,0.10), transparent 28%),
        linear-gradient(225deg, rgba(255,79,216,0.12), transparent 30%),
        radial-gradient(circle at 50% -10%, rgba(157,255,69,0.10), transparent 34%),
        var(--page);
      color: var(--ink);
      min-height: 100vh;
      overflow-x: hidden;
    }}
    body::before {{
      content: "";
      position: fixed;
      inset: 0;
      pointer-events: none;
      background-image:
        linear-gradient(rgba(56,248,255,0.055) 1px, transparent 1px),
        linear-gradient(90deg, rgba(56,248,255,0.045) 1px, transparent 1px);
      background-size: 44px 44px;
      mask-image: linear-gradient(to bottom, rgba(0,0,0,0.82), rgba(0,0,0,0.15));
    }}
    body::after {{
      content: "";
      position: fixed;
      inset: 0;
      pointer-events: none;
      background: repeating-linear-gradient(
        to bottom,
        rgba(255,255,255,0.025) 0,
        rgba(255,255,255,0.025) 1px,
        transparent 1px,
        transparent 5px
      );
      opacity: 0.28;
    }}
    main {{ max-width: 1280px; margin: 0 auto; padding: 24px; position: relative; z-index: 1; }}
    h1 {{
      margin: 0;
      font-size: 52px;
      letter-spacing: 0;
      line-height: 1;
      color: var(--ink);
      text-shadow: 0 0 18px rgba(56,248,255,0.48), 0 0 36px rgba(255,79,216,0.22);
    }}
    h2 {{ margin: 0 0 12px; font-size: 20px; letter-spacing: 0; color: #ffffff; }}
    h3 {{ margin: 14px 0 8px; }}
    p {{ color: var(--muted); margin: 8px 0; }}
    .topbar {{
      display: grid;
      grid-template-columns: 1fr auto;
      gap: 18px;
      align-items: end;
      border: 1px solid var(--line);
      background: linear-gradient(135deg, rgba(255,255,255,0.09), rgba(255,255,255,0.035));
      border-radius: 8px;
      padding: 18px;
      margin-bottom: 18px;
      box-shadow: 0 18px 60px rgba(0,0,0,0.28), inset 0 0 24px rgba(56,248,255,0.035);
      backdrop-filter: blur(18px);
    }}
    .subtitle {{ max-width: 760px; font-size: 16px; line-height: 1.5; }}
    .chips {{ display: flex; gap: 8px; flex-wrap: wrap; margin-top: 12px; }}
    .chip {{
      border: 1px solid rgba(255,255,255,0.13);
      background: rgba(255,255,255,0.06);
      color: #dffcff;
      border-radius: 8px;
      padding: 7px 10px;
      font-size: 13px;
      font-weight: 700;
    }}
    .status-pill {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      border: 1px solid rgba(157,255,69,0.34);
      background: rgba(157,255,69,0.09);
      padding: 9px 12px;
      border-radius: 8px;
      font-weight: 700;
      white-space: nowrap;
      color: #eaffda;
      box-shadow: 0 0 24px rgba(157,255,69,0.18);
    }}
    .dot {{
      width: 10px;
      height: 10px;
      background: var(--lime);
      border-radius: 50%;
      box-shadow: 0 0 12px var(--lime), 0 0 24px rgba(157,255,69,0.48);
    }}
    .workspace {{
      display: grid;
      grid-template-columns: minmax(0, 1.1fr) minmax(360px, 0.9fr);
      gap: 18px;
      align-items: start;
    }}
    .stack {{ display: grid; gap: 18px; }}
    .panel {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 18px;
      box-shadow: 0 16px 44px rgba(0,0,0,0.30), inset 0 0 28px rgba(56,248,255,0.035);
      backdrop-filter: blur(18px);
      position: relative;
      overflow: hidden;
    }}
    .panel::before {{
      content: "";
      position: absolute;
      left: 0;
      right: 0;
      top: 0;
      height: 2px;
      background: linear-gradient(90deg, var(--cyan), var(--pink), var(--lime));
      opacity: 0.78;
    }}
    .command-form {{ display: grid; grid-template-columns: 1fr auto; gap: 10px; }}
    .hidden {{ display: none; }}
    input[type="text"], select {{
      width: 100%;
      min-height: 46px;
      border: 1px solid rgba(56,248,255,0.24);
      border-radius: 8px;
      padding: 0 12px;
      font: inherit;
      background: rgba(3, 7, 15, 0.72);
      color: var(--ink);
      outline: none;
    }}
    input[type="text"]:focus, select:focus {{
      border-color: var(--cyan);
      box-shadow: 0 0 0 3px rgba(56,248,255,0.14);
    }}
    .field-row {{ display: grid; grid-template-columns: minmax(180px, 280px) 1fr; gap: 10px; align-items: end; margin-top: 12px; }}
    label {{ display: grid; gap: 6px; font-weight: 700; color: #d7fbff; }}
    button {{
      min-height: 42px;
      padding: 10px 14px;
      border: 0;
      background: linear-gradient(135deg, var(--cyan), var(--violet));
      color: #061018;
      border-radius: 8px;
      cursor: pointer;
      font-weight: 700;
      font: inherit;
      box-shadow: 0 10px 24px rgba(56,248,255,0.18);
      transition: transform 0.16s ease, filter 0.16s ease, box-shadow 0.16s ease;
    }}
    button:hover {{ transform: translateY(-1px); filter: brightness(1.08); box-shadow: 0 14px 28px rgba(56,248,255,0.26); }}
    button.secondary {{ background: linear-gradient(135deg, var(--lime), var(--cyan)); }}
    button.warn {{ background: linear-gradient(135deg, var(--amber), var(--pink)); color: #110810; }}
    button.danger {{ background: linear-gradient(135deg, var(--danger), var(--violet)); color: #ffffff; }}
    button:disabled {{ opacity: 0.55; cursor: not-allowed; }}
    .controls {{ display: flex; gap: 10px; flex-wrap: wrap; margin-top: 12px; }}
    .avatar-stage {{
      min-height: 250px;
      display: grid;
      place-items: center;
      padding: 20px;
      background:
        radial-gradient(circle at 50% 35%, rgba(56,248,255,0.18), transparent 34%),
        radial-gradient(circle at 60% 60%, rgba(255,79,216,0.14), transparent 38%),
        rgba(0,0,0,0.24);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: inset 0 0 36px rgba(56,248,255,0.08);
      position: relative;
      overflow: hidden;
    }}
    .avatar-stage::before {{
      content: "";
      position: absolute;
      width: 310px;
      height: 310px;
      border: 1px solid rgba(56,248,255,0.20);
      border-radius: 50%;
      animation: orbit 8s linear infinite;
    }}
    .avatar-stage::after {{
      content: "";
      position: absolute;
      inset: 18px;
      border: 1px solid rgba(255,79,216,0.12);
      border-radius: 8px;
    }}
    .ai-avatar {{
      width: min(230px, 70vw);
      aspect-ratio: 1;
      position: relative;
      display: grid;
      place-items: center;
      animation: floaty 4s ease-in-out infinite;
      z-index: 1;
    }}
    .halo {{
      position: absolute;
      inset: 8%;
      border-radius: 50%;
      background: conic-gradient(from 90deg, var(--cyan), var(--pink), var(--lime), var(--violet), var(--cyan));
      filter: blur(10px);
      opacity: 0.44;
      animation: spin 6s linear infinite;
    }}
    .head {{
      width: 72%;
      aspect-ratio: 1;
      border-radius: 35%;
      background:
        radial-gradient(circle at 32% 26%, rgba(255,255,255,0.42), transparent 12%),
        linear-gradient(145deg, rgba(56,248,255,0.36), rgba(141,108,255,0.30) 48%, rgba(255,79,216,0.30));
      border: 1px solid rgba(255,255,255,0.24);
      box-shadow: 0 0 34px rgba(56,248,255,0.28), inset 0 0 34px rgba(0,0,0,0.28);
      position: relative;
      display: grid;
      place-items: center;
    }}
    .face {{
      width: 72%;
      height: 46%;
      border-radius: 8px;
      background: rgba(2, 7, 18, 0.74);
      border: 1px solid rgba(56,248,255,0.26);
      box-shadow: inset 0 0 24px rgba(56,248,255,0.10);
      position: relative;
    }}
    .eye {{
      position: absolute;
      top: 28%;
      width: 20%;
      height: 18%;
      border-radius: 999px;
      background: var(--cyan);
      box-shadow: 0 0 14px var(--cyan);
      animation: blink 5s infinite;
    }}
    .eye.left {{ left: 18%; }}
    .eye.right {{ right: 18%; }}
    .mouth {{
      position: absolute;
      left: 31%;
      right: 31%;
      bottom: 22%;
      height: 10%;
      border-radius: 999px;
      background: var(--pink);
      box-shadow: 0 0 14px var(--pink);
      transform-origin: center;
    }}
    .node {{
      position: absolute;
      width: 11px;
      height: 11px;
      border-radius: 50%;
      background: var(--lime);
      box-shadow: 0 0 12px var(--lime);
    }}
    .node.n1 {{ top: 8%; left: 28%; }}
    .node.n2 {{ right: 10%; top: 42%; background: var(--cyan); box-shadow: 0 0 12px var(--cyan); }}
    .node.n3 {{ left: 14%; bottom: 20%; background: var(--pink); box-shadow: 0 0 12px var(--pink); }}
    .avatar-label {{
      position: absolute;
      bottom: 14px;
      left: 14px;
      right: 14px;
      color: #dffcff;
      font-size: 13px;
      text-align: center;
      font-weight: 700;
      letter-spacing: 0;
    }}
    .avatar-stage.listening .halo {{ opacity: 0.72; }}
    .avatar-stage.listening .head {{ animation: listenPulse 1.2s ease-in-out infinite; }}
    .avatar-stage.thinking .halo {{ animation-duration: 1.5s; opacity: 0.82; }}
    .avatar-stage.thinking .head {{ animation: thinkTilt 1.1s ease-in-out infinite; }}
    .avatar-stage.speaking .mouth {{ animation: talkMouth 0.22s infinite alternate; }}
    .avatar-stage.speaking .eye {{ background: var(--lime); box-shadow: 0 0 14px var(--lime); }}
    @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
    @keyframes orbit {{ to {{ transform: rotate(360deg); }} }}
    @keyframes floaty {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-8px); }} }}
    @keyframes blink {{ 0%, 94%, 100% {{ transform: scaleY(1); }} 96% {{ transform: scaleY(0.12); }} }}
    @keyframes listenPulse {{ 0%, 100% {{ transform: scale(1); }} 50% {{ transform: scale(1.035); }} }}
    @keyframes thinkTilt {{ 0%, 100% {{ transform: rotate(-1deg); }} 50% {{ transform: rotate(2deg); }} }}
    @keyframes talkMouth {{ from {{ transform: scaleY(0.75) scaleX(0.85); }} to {{ transform: scaleY(3.8) scaleX(1.15); }} }}
    .status {{ font-size: 15px; font-weight: 700; color: var(--lime); margin: 12px 0 4px; }}
    .live-box {{
      background: rgba(2, 7, 18, 0.68);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 12px;
      min-height: 92px;
      white-space: pre-wrap;
      overflow-wrap: anywhere;
      color: #ecfbff;
      box-shadow: inset 0 0 22px rgba(56,248,255,0.035);
    }}
    .result {{
      margin-top: 12px;
      border-left: 5px solid var(--pink);
      background: rgba(2, 7, 18, 0.58);
      padding: 12px;
      border-radius: 0 8px 8px 0;
      color: #ecfbff;
    }}
    .media-preview {{ width: 100%; margin-top: 10px; border-radius: 8px; background: #111; }}
    .camera-view {{
      width: 100%;
      aspect-ratio: 16 / 9;
      background: #111;
      border-radius: 8px;
      object-fit: cover;
      display: block;
      border: 1px solid rgba(255,79,216,0.28);
      box-shadow: 0 0 30px rgba(255,79,216,0.10);
    }}
    .camera-stack {{ position: relative; }}
    .paint-layer {{
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      border-radius: 8px;
      pointer-events: none;
    }}
    .paint-on .paint-layer {{ pointer-events: auto; cursor: crosshair; }}
    .examples {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
      gap: 10px;
    }}
    .example {{
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 10px;
      background: #fbfcfa;
      color: var(--ink);
      font-size: 14px;
      line-height: 1.35;
    }}
    pre {{
      white-space: pre-wrap;
      background: rgba(0,0,0,0.48);
      padding: 12px;
      border-radius: 8px;
      color: #f7fff7;
      overflow-wrap: anywhere;
    }}
    .tip {{ font-size: 14px; color: var(--muted); line-height: 1.45; }}
    .small {{ font-size: 13px; }}
    a {{ color: var(--cyan); }}
    @media (max-width: 980px) {{
      main {{ padding: 16px; }}
      .topbar, .workspace {{ grid-template-columns: 1fr; }}
      h1 {{ font-size: 34px; }}
      .command-form, .field-row {{ grid-template-columns: 1fr; }}
      .status-pill {{ justify-content: center; }}
      .avatar-stage {{ min-height: 220px; }}
    }}
  </style>
</head>
<body>
  <main>
    <header class="topbar">
      <div>
        <h1>JARVIS</h1>
        <p class="subtitle">Tap in once, then talk naturally. Jarvis listens, replies, searches, opens safe apps, creates media, watches through the camera, and handles files when you give a path.</p>
        <div class="chips">
          <span class="chip">voice first</span>
          <span class="chip">local LLM</span>
          <span class="chip">camera ready</span>
          <span class="chip">safe actions</span>
        </div>
      </div>
      <div class="status-pill"><span class="dot"></span><span id="topStatus">{html.escape(brain_status)}</span></div>
    </header>

    <div class="workspace">
      <div class="stack">
        <section class="panel hidden" aria-hidden="true">
          <h2>Optional Text Fallback</h2>
          <form id="commandForm" class="command-form">
            <input id="textCommand" type="text" autocomplete="off" placeholder="Voice is primary. Type only if your microphone is not available.">
            <button type="submit">Send</button>
          </form>
          <p class="tip">System actions are voice-ready but allowlisted: Google search, common websites, calculator, notepad, paint, camera, task manager, and explicit local file paths.</p>
        </section>

        <section class="panel">
          <h2>Voice</h2>
          <div id="signal" class="avatar-stage" aria-hidden="true">
            <div class="ai-avatar">
              <div class="halo"></div>
              <div class="head">
                <div class="face">
                  <span class="eye left"></span>
                  <span class="eye right"></span>
                  <span class="mouth"></span>
                </div>
              </div>
              <span class="node n1"></span>
              <span class="node n2"></span>
              <span class="node n3"></span>
            </div>
            <div id="avatarLabel" class="avatar-label">idle</div>
          </div>
          <div class="field-row">
            <label>
              Voice Language
              <select id="voiceLang">
                <option value="en-US">English</option>
                <option value="hi-IN">Hindi</option>
                <option value="bn-IN">Bengali</option>
                <option value="ur-IN">Urdu</option>
                <option value="ta-IN">Tamil</option>
                <option value="te-IN">Telugu</option>
                <option value="mr-IN">Marathi</option>
                <option value="gu-IN">Gujarati</option>
                <option value="kn-IN">Kannada</option>
                <option value="ml-IN">Malayalam</option>
                <option value="es-ES">Spanish</option>
                <option value="fr-FR">French</option>
                <option value="de-DE">German</option>
                <option value="ar-SA">Arabic</option>
                <option value="ja-JP">Japanese</option>
                <option value="ko-KR">Korean</option>
                <option value="zh-CN">Chinese</option>
              </select>
            </label>
            <p class="tip">Choose the language you will speak before pressing Start Listening.</p>
          </div>
          <div class="controls">
            <button id="startBtn" type="button">Start Listening</button>
            <button id="stopBtn" class="secondary" type="button">Stop Listening</button>
            <button id="muteBtn" class="warn" type="button">Mute Voice Reply</button>
          </div>
          <div class="status" id="status">Idle</div>
          <p class="tip">Chrome and Edge support browser speech recognition. Voice replies use the browser speaker.</p>
        </section>

        <section class="panel">
          <h2>Camera</h2>
          <div id="cameraStack" class="camera-stack">
            <video id="cameraVideo" class="camera-view" autoplay playsinline muted></video>
            <canvas id="paintCanvas" class="paint-layer"></canvas>
          </div>
          <canvas id="snapshotCanvas" hidden></canvas>
          <div class="controls">
            <button id="cameraBtn" type="button">Start Camera</button>
            <button id="analyzePhotoBtn" class="secondary" type="button">Analyze Photo</button>
            <button id="readPhotoBtn" class="warn" type="button">Read Handwriting</button>
            <button id="faceEyeBtn" type="button">Face/Eyes</button>
            <button id="bodyBtn" class="secondary" type="button">Body</button>
            <button id="edgesBtn" class="warn" type="button">Edges</button>
            <button id="eyeScreenBtn" type="button">Eye Screen</button>
            <button id="skinScreenBtn" class="secondary" type="button">Skin Screen</button>
            <button id="paintBtn" class="warn" type="button">Paint: Off</button>
            <button id="clearPaintBtn" class="danger" type="button">Clear Paint</button>
            <button id="autoWatchBtn" class="danger" type="button">Auto Watch: Off</button>
          </div>
          <p class="tip">OpenCV modes are visual tools, not medical diagnosis. Eye power and skin disease cannot be confirmed from webcam images.</p>
        </section>

      </div>

      <aside class="stack">
        <section class="panel">
          <h2>Live Transcript</h2>
          <div id="transcriptBox" class="live-box">Waiting for your voice or text.</div>
        </section>

        <section class="panel">
          <h2>Jarvis Reply</h2>
          <div id="replyBox" class="live-box">{html.escape(message or "Jarvis is ready.")}</div>
          <div id="resultBox" class="result">{result_body}</div>
        </section>

        <section class="panel">
          <h2>Memory</h2>
          {memory_block}
        </section>
      </aside>
    </div>
  </main>
  <script>
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const startBtn = document.getElementById("startBtn");
    const stopBtn = document.getElementById("stopBtn");
    const muteBtn = document.getElementById("muteBtn");
    const voiceLang = document.getElementById("voiceLang");
    const commandForm = document.getElementById("commandForm");
    const textCommand = document.getElementById("textCommand");
    const topStatus = document.getElementById("topStatus");
    const statusBox = document.getElementById("status");
    const transcriptBox = document.getElementById("transcriptBox");
    const replyBox = document.getElementById("replyBox");
    const resultBox = document.getElementById("resultBox");
    const signal = document.getElementById("signal");
    const avatarLabel = document.getElementById("avatarLabel");
    const cameraVideo = document.getElementById("cameraVideo");
    const cameraStack = document.getElementById("cameraStack");
    const paintCanvas = document.getElementById("paintCanvas");
    const cameraBtn = document.getElementById("cameraBtn");
    const analyzePhotoBtn = document.getElementById("analyzePhotoBtn");
    const readPhotoBtn = document.getElementById("readPhotoBtn");
    const faceEyeBtn = document.getElementById("faceEyeBtn");
    const bodyBtn = document.getElementById("bodyBtn");
    const edgesBtn = document.getElementById("edgesBtn");
    const eyeScreenBtn = document.getElementById("eyeScreenBtn");
    const skinScreenBtn = document.getElementById("skinScreenBtn");
    const paintBtn = document.getElementById("paintBtn");
    const clearPaintBtn = document.getElementById("clearPaintBtn");
    const autoWatchBtn = document.getElementById("autoWatchBtn");
    const snapshotCanvas = document.getElementById("snapshotCanvas");
    let recognition = null;
    let manualStop = true;
    let muted = false;
    let isProcessing = false;
    let pauseForProcessing = false;
    let cameraStream = null;
    let autoWatchTimer = null;
    let paintMode = false;
    let painting = false;

    function setStatus(text, state=false) {{
      statusBox.textContent = text;
      topStatus.textContent = text;
      signal.classList.remove("listening", "thinking", "speaking");
      const visualState = state === true ? "listening" : (typeof state === "string" ? state : "");
      if (visualState) {{
        signal.classList.add(visualState);
      }}
      avatarLabel.textContent = visualState || "idle";
    }}

    function speakReply(text) {{
      return new Promise((resolve) => {{
        if (muted || !("speechSynthesis" in window) || !text) {{
          resolve();
          return;
        }}
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.rate = 1.02;
        utterance.pitch = 1.0;
        setStatus("Speaking", "speaking");
        utterance.onend = () => {{
          setStatus("Ready", false);
          resolve();
        }};
        utterance.onerror = () => {{
          setStatus("Ready", false);
          resolve();
        }};
        window.speechSynthesis.speak(utterance);
      }});
    }}

    function pauseListening() {{
      if (!recognition || manualStop) {{
        return;
      }}
      pauseForProcessing = true;
      try {{
        recognition.stop();
      }} catch (error) {{
        // Browser may already be stopped between speech events.
      }}
    }}

    function resumeListeningSoon() {{
      if (!recognition || manualStop) {{
        return;
      }}
      pauseForProcessing = false;
      window.setTimeout(() => {{
        try {{
          recognition.lang = voiceLang.value;
          recognition.start();
        }} catch (error) {{
          setStatus("Tap Start Listening to continue", false);
        }}
      }}, 450);
    }}

    function escapeHtml(text) {{
      return String(text)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#39;");
    }}

    function renderResult(data) {{
      const parts = [];
      if (data.transcript) {{
        parts.push("<h3>Transcript</h3><pre>" + escapeHtml(data.transcript) + "</pre>");
      }}
      if (data.output_url) {{
        const safeUrl = encodeURI(data.output_url);
        parts.push(
          '<p><strong>Output:</strong> <a href="' + safeUrl + '" target="_blank">' +
          escapeHtml(data.output_name || data.output_path || "Open output") +
          "</a></p>"
        );
        if (data.output_type === "image") {{
          parts.push('<img class="media-preview" src="' + safeUrl + '" alt="Jarvis output" />');
        }} else if (data.output_type === "audio") {{
          parts.push('<audio class="media-preview" controls src="' + safeUrl + '"></audio>');
        }} else if (data.output_type === "video") {{
          parts.push('<video class="media-preview" controls src="' + safeUrl + '"></video>');
        }}
      }}
      if (data.open_url) {{
        const safeOpenUrl = encodeURI(data.open_url);
        parts.push(
          '<p><strong>Opened:</strong> <a href="' + safeOpenUrl + '" target="_blank" rel="noopener">' +
          escapeHtml(data.open_url) + "</a></p>"
        );
      }}
      if (!parts.length) {{
        parts.push('<p class="tip">No file output for this command.</p>');
      }}
      resultBox.innerHTML = parts.join("");
    }}

    function openExternalUrl(url) {{
      if (!url) {{
        return;
      }}
      try {{
        const opened = window.open(url, "_blank", "noopener");
        if (!opened) {{
          resultBox.innerHTML += '<p class="tip">Your browser blocked the new tab. Use the opened link above.</p>';
        }}
      }} catch (error) {{
        resultBox.innerHTML += '<p class="tip">Use the opened link above.</p>';
      }}
    }}

    async function sendCommand(commandText) {{
      const clean = String(commandText || "").trim();
      if (!clean) {{
        return;
      }}
      if (isProcessing) {{
        transcriptBox.textContent = clean;
        replyBox.textContent = "One moment. I am finishing your last request.";
        return;
      }}
      isProcessing = true;
      pauseListening();
      transcriptBox.textContent = clean;
      if (looksLikeCameraCommand(clean)) {{
        const mode = /handwriting|written|writing|note/i.test(clean) ? "read_handwriting" : "detect_image";
        try {{
          await sendCameraFrame(mode);
        }} finally {{
          isProcessing = false;
          resumeListeningSoon();
        }}
        return;
      }}
      replyBox.textContent = "I heard you. Working on it...";
      setStatus("Thinking", "thinking");
      try {{
        const response = await fetch("/api/command", {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ command: clean }})
        }});
        const data = await response.json();
        replyBox.textContent = data.message || "Done.";
        renderResult(data);
        openExternalUrl(data.open_url || "");
        await speakReply(data.spoken_reply || data.message || "");
        setStatus("Ready", false);
      }} catch (error) {{
        replyBox.textContent = "Failed to contact Jarvis.";
        resultBox.innerHTML = '<p class="tip">Jarvis could not return an output.</p>';
        setStatus("Error", false);
      }} finally {{
        isProcessing = false;
        resumeListeningSoon();
      }}
    }}

    function looksLikeCameraCommand(text) {{
      return /camera|webcam|live photo|snapshot|frame|कैमरा|कॅमेरा|तस्वीर|फोटो|ছবি|ক্যামেরা/i.test(text) &&
        /analyze|detect|describe|read|handwriting|photo|image|look|देख|पढ़|लिखावट|फोटो|ছবি|দেখ|পড়|হাতের লেখা/i.test(text);
    }}

    async function startCamera() {{
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {{
        replyBox.textContent = "Camera is not available in this browser.";
        return;
      }}
      if (cameraStream) {{
        return;
      }}
      try {{
        cameraStream = await navigator.mediaDevices.getUserMedia({{ video: true, audio: false }});
        cameraVideo.srcObject = cameraStream;
        cameraVideo.onloadedmetadata = resizePaintCanvas;
        cameraBtn.textContent = "Camera On";
        setStatus("Camera ready", false);
      }} catch (error) {{
        replyBox.textContent = "Camera permission was not granted.";
        setStatus("Camera blocked", false);
      }}
    }}

    function captureFrame() {{
      if (!cameraStream || !cameraVideo.videoWidth) {{
        throw new Error("Start the camera first.");
      }}
      snapshotCanvas.width = cameraVideo.videoWidth;
      snapshotCanvas.height = cameraVideo.videoHeight;
      const context = snapshotCanvas.getContext("2d");
      context.drawImage(cameraVideo, 0, 0, snapshotCanvas.width, snapshotCanvas.height);
      if (paintCanvas.width && paintCanvas.height) {{
        context.drawImage(paintCanvas, 0, 0, snapshotCanvas.width, snapshotCanvas.height);
      }}
      return snapshotCanvas.toDataURL("image/png");
    }}

    function resizePaintCanvas() {{
      paintCanvas.width = cameraVideo.videoWidth || cameraStack.clientWidth;
      paintCanvas.height = cameraVideo.videoHeight || Math.round(cameraStack.clientWidth * 9 / 16);
    }}

    function paintPoint(event) {{
      if (!paintMode || !painting) return;
      const rect = paintCanvas.getBoundingClientRect();
      const x = (event.clientX - rect.left) * (paintCanvas.width / rect.width);
      const y = (event.clientY - rect.top) * (paintCanvas.height / rect.height);
      const ctx = paintCanvas.getContext("2d");
      ctx.fillStyle = "#ff4fd8";
      ctx.shadowColor = "#ff4fd8";
      ctx.shadowBlur = 10;
      ctx.beginPath();
      ctx.arc(x, y, 7, 0, Math.PI * 2);
      ctx.fill();
    }}

    async function sendCameraFrame(mode) {{
      try {{
        await startCamera();
        const imageData = captureFrame();
        transcriptBox.textContent = mode === "read_handwriting" ? "Read handwriting from camera." : "Analyze camera photo.";
        replyBox.textContent = "I am looking at the camera frame...";
        setStatus("Looking", "thinking");
        const response = await fetch("/api/camera-frame", {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ image_data: imageData, mode }})
        }});
        const data = await response.json();
        replyBox.textContent = data.message || "Done.";
        renderResult(data);
        await speakReply(data.spoken_reply || data.message || "");
        setStatus("Ready", false);
      }} catch (error) {{
        replyBox.textContent = error.message || "Camera frame failed.";
        resultBox.innerHTML = '<p class="tip">No camera output was created.</p>';
        setStatus("Camera error", false);
      }}
    }}

    async function sendOpenCVFrame(mode) {{
      try {{
        await startCamera();
        const imageData = captureFrame();
        transcriptBox.textContent = "OpenCV " + mode.replace("_", " ");
        replyBox.textContent = "Running OpenCV vision...";
        setStatus("Looking", "thinking");
        const response = await fetch("/api/opencv-frame", {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ image_data: imageData, mode }})
        }});
        const data = await response.json();
        replyBox.textContent = data.message || "Done.";
        renderResult(data);
        await speakReply(data.spoken_reply || data.message || "");
        setStatus("Ready", false);
      }} catch (error) {{
        replyBox.textContent = error.message || "OpenCV frame failed.";
        resultBox.innerHTML = '<p class="tip">No OpenCV output was created.</p>';
        setStatus("OpenCV error", false);
      }}
    }}

    if (!SpeechRecognition) {{
      setStatus("Browser speech recognition is not available. Use Chrome or Edge.", false);
      startBtn.disabled = true;
      stopBtn.disabled = true;
    }} else {{
      recognition = new SpeechRecognition();
      recognition.continuous = true;
      recognition.interimResults = true;
      recognition.lang = voiceLang.value;

      recognition.onstart = () => setStatus("Listening", "listening");
      recognition.onerror = (event) => setStatus("Voice error: " + event.error, false);
      recognition.onend = () => {{
        if (pauseForProcessing && !manualStop) {{
          setStatus("Thinking", "thinking");
          return;
        }}
        setStatus(manualStop ? "Stopped" : "Listening will restart...", false);
        if (!manualStop) {{
          window.setTimeout(() => {{
            try {{
              recognition.lang = voiceLang.value;
              recognition.start();
            }} catch (error) {{
              setStatus("Microphone restart failed", false);
            }}
          }}, 800);
        }}
      }};

      recognition.onresult = (event) => {{
        let interim = "";
        let finalText = "";
        for (let i = event.resultIndex; i < event.results.length; i += 1) {{
          const chunk = event.results[i][0].transcript.trim();
          if (event.results[i].isFinal) {{
            finalText += chunk + " ";
          }} else {{
            interim += chunk + " ";
          }}
        }}
        transcriptBox.textContent = (finalText + interim).trim() || "Listening...";
        if (finalText.trim()) {{
          pauseListening();
          sendCommand(finalText.trim());
        }}
      }};
    }}

    commandForm.addEventListener("submit", (event) => {{
      event.preventDefault();
      const command = textCommand.value;
      textCommand.value = "";
      sendCommand(command);
    }});

    startBtn.addEventListener("click", () => {{
      if (!recognition) return;
      manualStop = false;
      transcriptBox.textContent = "Listening...";
      recognition.lang = voiceLang.value;
      recognition.start();
    }});

    voiceLang.addEventListener("change", () => {{
      setStatus("Voice language set to " + voiceLang.options[voiceLang.selectedIndex].text, false);
    }});

    stopBtn.addEventListener("click", () => {{
      manualStop = true;
      if (recognition) {{
        recognition.stop();
      }}
      window.speechSynthesis.cancel();
      setStatus("Stopped", false);
    }});

    muteBtn.addEventListener("click", () => {{
      muted = !muted;
      muteBtn.textContent = muted ? "Unmute Voice Reply" : "Mute Voice Reply";
      if (muted) {{
        window.speechSynthesis.cancel();
      }}
    }});

    cameraBtn.addEventListener("click", startCamera);
    analyzePhotoBtn.addEventListener("click", () => sendCameraFrame("detect_image"));
    readPhotoBtn.addEventListener("click", () => sendCameraFrame("read_handwriting"));
    faceEyeBtn.addEventListener("click", () => sendOpenCVFrame("face_eye"));
    bodyBtn.addEventListener("click", () => sendOpenCVFrame("body"));
    edgesBtn.addEventListener("click", () => sendOpenCVFrame("edges"));
    eyeScreenBtn.addEventListener("click", () => sendOpenCVFrame("eye_screen"));
    skinScreenBtn.addEventListener("click", () => sendOpenCVFrame("skin_screen"));
    paintBtn.addEventListener("click", () => {{
      resizePaintCanvas();
      paintMode = !paintMode;
      cameraStack.classList.toggle("paint-on", paintMode);
      paintBtn.textContent = paintMode ? "Paint: On" : "Paint: Off";
    }});
    clearPaintBtn.addEventListener("click", () => {{
      const ctx = paintCanvas.getContext("2d");
      ctx.clearRect(0, 0, paintCanvas.width, paintCanvas.height);
    }});
    paintCanvas.addEventListener("pointerdown", (event) => {{
      painting = true;
      paintCanvas.setPointerCapture(event.pointerId);
      paintPoint(event);
    }});
    paintCanvas.addEventListener("pointermove", paintPoint);
    paintCanvas.addEventListener("pointerup", () => painting = false);
    paintCanvas.addEventListener("pointercancel", () => painting = false);
    autoWatchBtn.addEventListener("click", () => {{
      if (autoWatchTimer) {{
        window.clearInterval(autoWatchTimer);
        autoWatchTimer = null;
        autoWatchBtn.textContent = "Auto Watch: Off";
        setStatus("Ready", false);
        return;
      }}
      sendCameraFrame("detect_image");
      autoWatchTimer = window.setInterval(() => sendCameraFrame("detect_image"), 8000);
      autoWatchBtn.textContent = "Auto Watch: On";
    }});
  </script>
</body>
</html>"""


class StudioHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/":
            self._send_html(render_page(memory_summary=memory_store.summary()))
            return

        if parsed.path == "/action":
            params = urllib.parse.parse_qs(parsed.query)
            mode = params.get("mode", [""])[0]
            try:
                message, output_path, transcript = self._handle_action(mode, params)
            except Exception as exc:
                message, output_path, transcript = (f"Error: {exc}", "", "")
            self._send_html(
                render_page(
                    message=message,
                    output_path=output_path,
                    transcript=transcript,
                    memory_summary=memory_store.summary(),
                )
            )
            return

        self._serve_static(parsed.path)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path not in {"/api/command", "/api/camera-frame", "/api/opencv-frame"}:
            self.send_error(404, "Not found")
            return

        length = int(self.headers.get("Content-Length", "0"))
        payload = self.rfile.read(length).decode("utf-8")
        try:
            data = json.loads(payload or "{}")
            if parsed.path == "/api/camera-frame":
                response = self._handle_camera_frame(data)
                self._send_json(response)
                return
            if parsed.path == "/api/opencv-frame":
                response = self._handle_opencv_frame(data)
                self._send_json(response)
                return

            command = str(data.get("command", "")).strip()
            result = assistant.handle_command(command)
            output_meta = _output_payload(result.output_path)
            response = {
                "message": result.message,
                "spoken_reply": _spoken_reply(result.message),
                "output_path": output_meta["output_path"],
                "output_url": output_meta["output_url"],
                "output_name": output_meta["output_name"],
                "output_type": output_meta["output_type"],
                "transcript": result.transcript,
                "action": result.action,
                "open_url": result.open_url,
            }
            self._send_json(response)
        except Exception as exc:
            self._send_json({"message": f"Error: {exc}", "spoken_reply": "I hit an error."}, status_code=500)

    def _handle_camera_frame(self, data: dict[str, object]) -> dict[str, object]:
        mode = str(data.get("mode", "detect_image")).strip()
        image_data = str(data.get("image_data", "")).strip()
        image_path = _save_camera_frame(image_data)

        if mode == "read_handwriting":
            message, output_path = image_studio.read_handwriting(image_path)
            action = "camera_read_handwriting"
            user_input = f"read handwriting from camera frame {image_path}"
        else:
            message, output_path = image_studio.detect_image(image_path)
            action = "camera_detect_image"
            user_input = f"analyze camera frame {image_path}"

        memory_store.add_event(action, user_input, message, output_path)
        output_meta = _output_payload(output_path)
        return {
            "message": message,
            "spoken_reply": _spoken_reply(message),
            "output_path": output_meta["output_path"],
            "output_url": output_meta["output_url"],
            "output_name": output_meta["output_name"],
            "output_type": output_meta["output_type"],
            "transcript": user_input,
            "action": action,
        }

    def _handle_opencv_frame(self, data: dict[str, object]) -> dict[str, object]:
        mode = str(data.get("mode", "face_eye")).strip()
        image_data = str(data.get("image_data", "")).strip()
        image_path = _save_camera_frame(image_data)
        message, output_path = opencv_studio.analyze_frame(image_path, mode)
        action = f"opencv_{mode}"
        user_input = f"opencv {mode} from camera frame {image_path}"
        memory_store.add_event(action, user_input, message, output_path)
        output_meta = _output_payload(output_path)
        return {
            "message": message,
            "spoken_reply": _spoken_reply(message),
            "output_path": output_meta["output_path"],
            "output_url": output_meta["output_url"],
            "output_name": output_meta["output_name"],
            "output_type": output_meta["output_type"],
            "transcript": user_input,
            "action": action,
        }

    def _handle_action(self, mode: str, params: dict[str, list[str]]) -> tuple[str, str, str]:
        if mode == "jarvis_command":
            command = params.get("command", [""])[0]
            result = assistant.handle_command(command)
            return result.message, result.output_path, result.transcript
        if mode == "detect_image":
            image_path = params.get("image_path", [""])[0]
            message, output_path = image_studio.detect_image(image_path)
            memory_store.add_event(mode, image_path, message, output_path)
            return message, output_path, ""
        if mode == "read_handwriting":
            image_path = params.get("image_path", [""])[0]
            message, output_path = image_studio.read_handwriting(image_path)
            memory_store.add_event(mode, image_path, message, output_path)
            return message, output_path, ""
        if mode == "text_to_image":
            prompt = params.get("prompt", [""])[0]
            message, output_path = image_studio.text_to_image(prompt)
            memory_store.add_event(mode, prompt, message, output_path)
            return message, output_path, ""
        if mode == "voice_to_image":
            audio_path = params.get("audio_path", [""])[0]
            transcript, message, output_path = speech_studio.voice_to_image(audio_path)
            memory_store.add_event(mode, audio_path, message, output_path)
            return message, output_path, transcript
        if mode == "text_to_video":
            prompt = params.get("prompt", [""])[0]
            seconds = int(params.get("seconds", ["6"])[0])
            message, output_path = video_studio.text_to_video(prompt, seconds)
            memory_store.add_event(mode, prompt, message, output_path)
            return message, output_path, ""
        if mode == "text_to_voice":
            script = params.get("script", [""])[0]
            message, output_path = speech_studio.text_to_voice(script)
            memory_store.add_event(mode, script, message, output_path)
            return message, output_path, ""
        if mode == "text_to_song":
            lyrics = params.get("lyrics", [""])[0]
            message, output_path = speech_studio.text_to_song(lyrics, include_voice=True)
            memory_store.add_event(mode, lyrics, message, output_path)
            return message, output_path, ""
        if mode == "brainstorm_ideas":
            brief = params.get("brief", [""])[0]
            ideas = assistant.generate_ideas(brief)
            memory_store.save_ideas(ideas)
            message = "Saved product ideas:\n" + "\n".join(f"- {idea}" for idea in ideas)
            memory_store.add_event(mode, brief, message)
            return message, "", ""
        raise ValueError("Unknown action.")

    def _serve_static(self, raw_path: str) -> None:
        local_path = (BASE_DIR / raw_path.lstrip("/")).resolve()
        if not str(local_path).startswith(str(BASE_DIR)) or not local_path.exists():
            self.send_error(404, "Not found")
            return

        mime_type = mimetypes.guess_type(str(local_path))[0] or "application/octet-stream"
        self.send_response(200)
        self.send_header("Content-Type", mime_type)
        self.end_headers()
        with open(local_path, "rb") as file_obj:
            self.wfile.write(file_obj.read())

    def _send_html(self, body: str) -> None:
        content = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _send_json(self, payload: dict[str, object], status_code: int = 200) -> None:
        content = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, format: str, *args: object) -> None:
        return


def main() -> None:
    server = ThreadingHTTPServer((SERVER_HOST, SERVER_PORT), StudioHandler)
    print(f"Running {settings.app_title} at http://{SERVER_HOST}:{SERVER_PORT}")
    server.serve_forever()


def _brain_status() -> str:
    provider = settings.llm_provider.strip().lower()
    if provider in {"auto", "ollama", "local", "local_ollama"}:
        return f"Local LLM: {settings.ollama_model}"
    if provider == "openai" and settings.openai_api_key:
        return f"OpenAI LLM: {settings.openai_model}"
    if settings.openai_api_key:
        return f"OpenAI LLM: {settings.openai_model}"
    return "Local rules active"


def _save_camera_frame(image_data: str) -> str:
    if not image_data.startswith("data:image/"):
        raise ValueError("Camera frame must be a browser image data URL.")

    try:
        header, encoded = image_data.split(",", 1)
    except ValueError as exc:
        raise ValueError("Camera frame is missing image data.") from exc

    if ";base64" not in header:
        raise ValueError("Camera frame must be base64 encoded.")

    raw = base64.b64decode(encoded, validate=True)
    if len(raw) > 8 * 1024 * 1024:
        raise ValueError("Camera frame is too large.")

    output_dir = settings.ensure_output_dir()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = output_dir / f"camera_frame_{stamp}.png"
    path.write_bytes(raw)
    return str(path)


def _output_payload(output_path: str) -> dict[str, str]:
    if not output_path:
        return {
            "output_path": "",
            "output_url": "",
            "output_name": "",
            "output_type": "",
        }

    resolved = Path(output_path).resolve()
    output_url = ""
    output_name = resolved.name
    try:
        rel = resolved.relative_to(BASE_DIR)
        output_url = "/" + str(rel).replace("\\", "/")
        output_name = str(rel).replace("\\", "/")
    except ValueError:
        output_name = resolved.name

    mime_type = mimetypes.guess_type(str(resolved))[0] or ""
    suffix = resolved.suffix.lower()
    if mime_type.startswith("image/") or suffix in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"}:
        output_type = "image"
    elif mime_type.startswith("audio/") or suffix in {".wav", ".mp3", ".ogg", ".m4a", ".flac"}:
        output_type = "audio"
    elif mime_type.startswith("video/") or suffix in {".mp4", ".webm", ".mov", ".avi"}:
        output_type = "video"
    else:
        output_type = "file"

    return {
        "output_path": str(resolved),
        "output_url": output_url,
        "output_name": output_name,
        "output_type": output_type,
    }


def _output_preview_html(output_url: str, output_type: str) -> str:
    escaped_url = html.escape(output_url)
    if output_type == "image":
        return f'<img class="media-preview" src="{escaped_url}" alt="Jarvis output">'
    if output_type == "audio":
        return f'<audio class="media-preview" controls src="{escaped_url}"></audio>'
    if output_type == "video":
        return f'<video class="media-preview" controls src="{escaped_url}"></video>'
    return ""


def _spoken_reply(message: str) -> str:
    trimmed = " ".join(message.split())
    if len(trimmed) <= 260:
        return trimmed
    return trimmed[:257] + "..."


if __name__ == "__main__":
    main()
