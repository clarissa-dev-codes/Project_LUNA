# L.U.N.A. — Local User Network Assistant

**A modular, cross-platform desktop HUD and operating system automation shell.**

L.U.N.A. is a lightweight, JARVIS-inspired command center built to bridge sleek visual telemetry with native system control, offline neural voice synthesis, and tactical audio feedback. Designed with an **AI-agnostic architecture**, L.U.N.A. runs out of the box as a responsive desktop automation hub while allowing users to plug in their preferred intelligence engine—whether running 100% offline via **Ollama** and **OpenClaw**, or connecting a personal cloud API key.

---

## Core Features

### Unified Tactical HUD
* **Live System Telemetry:** Real-time rotating SVG radial gauges monitoring CPU load and memory allocation, paired with a live scrolling CPU thread waveform and 12-segment power cell meter.
* **Chronometer & Uplink:** Precision 24-hour clock with live seconds, date matrix, and local engine status indicators.
* **Persistent Data Buffer:** Auto-saving local scratchpad (`scratchpad.txt`) with live character counting and sync status telemetry.
* **Interactive Orbital Core:** Central pulsing lunar core with active listening states, orbital reticle rings, and personalized user greetings.
* **Modular Visibility Toggles:** Show or hide individual dashboard cards via console commands while preserving the responsive 4-corner grid.

### Offline Neural Voice & Synth Chimes
* **Neural Voice Synthesis (TTS):** Powered locally by **Piper TTS** (`en_GB-alba-medium`) with automatic OS-native speech fallbacks (`espeak-ng`, macOS `say`, Windows SAPI5).
* **Built-In Web Audio Chimes:** Zero-dependency sci-fi synth sound effects synthesized in real time for activation, standby, and command confirmation.

### Triple-OS Action Dispatcher
L.U.N.A. automatically detects your operating system (**Windows**, **Ubuntu/Linux**, or **macOS**) and routes terminal directives to native system utilities:
* **Audio Matrix Control:** Boost, attenuate, mute, and unmute master system volume with native desktop HUD notifications.
* **Application Launching:** Launch web browsers, code editors, and user-defined custom shortcuts from `config.json`.
* **Workstation Security:** Lock your screen immediately from the command console.
* **Project Scaffolding:** Generate standardized developer workspace directories (`src`, `assets`, `docs`, `tests`, `README.md`) with a single command.

### Plug-and-Play AI Architecture
Built for privacy, flexibility, and zero vendor lock-in. Through `config.json`, users can switch between local and cloud backends without modifying source code:
* **Local Offline Models:** Ready for **Ollama** (e.g., Llama 3.2, Phi-3.5, Qwen 2.5).
* **Agentic Tool Orchestration:** Built to integrate with **OpenClaw** for autonomous multi-step workflows.
* **Cloud APIs:** Compatible with external API keys for low-spec hardware setups.

---

## Built-In Console Directives

Type any of the following commands into the **Command Console** widget:

| Command | Action |
| :--- | :--- |
| `open browser` / `launch web` | Opens your default system web browser |
| `open code` / `launch vscode` | Launches Visual Studio Code |
| `volume up` / `volume down` | Adjusts system master volume |
| `mute` / `unmute` | Mutes or unmutes system audio output |
| `voice on` / `voice off` | Enables or mutes L.U.N.A.'s spoken voice responses |
| `sfx on` / `sfx off` | Enables or mutes HUD synth sound effects |
| `lock screen` / `lock system` | Locks your workstation immediately |
| `create project [name]` | Creates a structured project folder in `Documents/LUNA_Projects/` |
| `call me [name/title]` | Updates how L.U.N.A. addresses you and saves it to `config.json` |
| `hide [widget]` / `pin [widget]` | Toggles visibility for `monitor`, `clock`, or `scratchpad` |
| `set brain [provider]` | Switches the active AI adapter (`ollama`, `open_claw`, `cloud_api`, `none`) |

---

## Quick Start & Installation

### 1. Prerequisites
Ensure **Python 3.10+** is installed on your machine.

**Ubuntu / Debian:**
```bash
sudo apt update && sudo apt install python3-pip python3-venv python3-gi python3-webview python3-psutil pulseaudio-utils xdg-utils espeak-ng -y
```

**Windows / macOS:**
```bash
pip install pywebview psutil piper-tts pyttsx3
```

### 2. Set Up Virtual Environment & Voice Model (Ubuntu / Linux)
```bash
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install piper-tts

# Download the free Alba neural voice model
mkdir -p voices
python3 -m piper.download_voices --download-dir voices en_GB-alba-medium
```

### 3. Launch L.U.N.A.
```bash
./.venv/bin/python app.py
```
*(On first launch, L.U.N.A. will automatically generate a local `config.json` and `scratchpad.txt` in the application directory).*

---

## Project Structure

```text
Project_LUNA/
├── app.py              # Core Python backend, Triple-OS dispatcher, & Piper TTS engine
├── config.json         # Auto-generated user preferences, audio toggles, & AI settings
├── scratchpad.txt      # Auto-generated persistent Data Buffer storage
├── README.md           # Project documentation
├── voices/             # Local offline Piper TTS voice models (.onnx)
└── gui/
    ├── index.html      # Unified HUD layout & SVG telemetry structures
    ├── style.css       # Obsidian & Slate-Lavender theme, animations, & responsive grid
    └── script.js       # Frontend telemetry rendering, Web Audio chimes, & Python bridge
```

---

## Development Roadmap

- [x] **Phase 1:** Modular UI Shell, Triple-OS Compatibility, & Live Hardware Telemetry
- [x] **Phase 2:** Native OS Action Dispatcher (Audio, App Launchers, Security, Project Scaffolding)
- [x] **Phase 3:** Local Configuration Engine (`config.json`), Widget Toggles, & Standalone Packaging
- [x] **Phase 4:** Offline Neural Voice Synthesis (Piper TTS) & Web Audio Synth Chimes
- [ ] **Phase 5:** Live AI Adapter Integration (Ollama, OpenClaw, & Cloud APIs)

---

## License

This project is proprietary software. All rights reserved.
