import os
import sys
import platform  # Detects if we are running on Windows or Linux
import subprocess
import json #to save everything so that it doesn't go in a temp folder and disappear

# MULTI-PLATFORM ENVIRONMENTAL HANDLING
CURRENT_OS = platform.system().lower()  # Returns 'windows' or 'linux'

if CURRENT_OS == 'linux':
    keys_to_purge = ['LD_PRELOAD', 'GTK_PATH', 'LD_LIBRARY_PATH', 'BASH_FUNC_which%%']
    for key in keys_to_purge:
        os.environ.pop(key, None)
        
    os.environ['GTK_MODULES'] = ''  # Forces GTK to skip loading extra modules instead of falling back to X11 defaults
    os.environ['WEBKIT_DISABLE_COMPOSITING_MODE'] = '1'
    os.environ['GDK_BACKEND'] = 'x11'
    os.environ['LIBGL_ALWAYS_SOFTWARE'] = '1'



import time
import psutil
import webview
import threading

# ♥─────────────────────────────────────────────♥
#   Pyintaller resource and save path helpers
# ♥─────────────────────────────────────────────♥
def get_resource_path(relative_path):
    """Finds bundled assets (like the gui folder) inside PyInstaller."""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

def get_app_dir():
    """Finds the permanent folder where the app lives so scratchpad.txt persists."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

def speak_async(text):
    """Speaks text using offline neural Piper TTS (Alba) at a softer volume, with OS fallbacks."""
    def _run():
        try:
            model_path = get_resource_path(os.path.join('voices', 'en_GB-alba-medium.onnx'))
            print(f"[TTS Debug] Looking for model at: {model_path} (Exists: {os.path.exists(model_path)})")
            print(f"[TTS Debug] Using Python executable: {sys.executable}")

            if os.path.exists(model_path):
                import tempfile

                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_wav:
                    wav_path = tmp_wav.name

                # Run piper and capture stderr so we can see any error if it fails
                result = subprocess.run(
                    [sys.executable, "-m", "piper", "--model", model_path, "--output_file", wav_path],
                    input=text.encode("utf-8"),
                    capture_output=True
                )

                if result.returncode == 0 and os.path.exists(wav_path) and os.path.getsize(wav_path) > 0:
                    if CURRENT_OS == "linux":
                        subprocess.run(["paplay", "--volume=30000", wav_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    elif CURRENT_OS == "darwin":
                        subprocess.run(["afplay", "-v", "0.45", wav_path])
                    else:
                        ps_cmd = f"(New-Object Media.SoundPlayer '{wav_path}').PlaySync()"
                        subprocess.run(["powershell", "-c", ps_cmd], creationflags=subprocess.CREATE_NO_WINDOW)

                    os.remove(wav_path)
                    return
                else:
                    print(f"[Piper Error]: {result.stderr.decode('utf-8', errors='ignore')}")

            # Fallback if neural voice model isn't downloaded or failed
            if CURRENT_OS == "linux":
                subprocess.run(["espeak-ng", "-v", "en+f3", "-a", "60", "-s", "160", text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            elif CURRENT_OS == "darwin":
                subprocess.run(["say", "-v", "Samantha", text])
            else:
                import pyttsx3
                engine = pyttsx3.init()
                engine.setProperty('rate', 170)
                engine.setProperty('volume', 0.45)
                engine.say(text)
                engine.runAndWait()
                engine.stop()

        except Exception as e:
            print(f"[TTS Error]: {e}")

    threading.Thread(target=_run, daemon=True).start()



class LunaAPI:
    #to save the config.json permantely
    def __init__(self):
        self.config_path = os.path.join(get_app_dir(), 'config.json')
        self.initialize_default_config()

    def initialize_default_config(self):
        """Creates a default config.json file automatically on first launch."""
        if not os.path.exists(self.config_path):
            default_config = {
                "user_preferences": {
                    "title": "Ma'am",
                    "theme": "slate-lavender"
                },
                "audio_settings": {
                    "voice_enabled": True,
                    "sfx_enabled": True,
                },
                "layout_slots": {
                    "top-left": "telemetry",
                    "top-right": "chrono",
                    "bottom-left": "buffer",
                    "bottom-right": "terminal"
                },
                "pinned_files": [],
                "email_settings": {
                    "enabled": False,
                    "imap_server": "",
                    "email_address": "",
                    "app_password": ""
                },
                "custom_apps": {
                    "open github": {
                        "windows": "start https://github.com",
                        "linux": "xdg-open https://github.com",
                        "darwin": "open https://github.com"
                    }
                },
                "ai_configuration": {
                    "active_provider": "none",
                    "providers": {
                        "ollama": {"host_url": "http://localhost:11434", "model_name": "llama3.2:3b"},
                        "open_claw": {"endpoint_url": "http://localhost:8000/v1"},
                        "cloud_api": {"api_key": "", "model_name": ""}
                    }
                }
            }

            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(default_config, f, indent=4)

    #reads and returns what's in the config file
    def get_config(self):
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading config.json: {e}")
            return {}
        
    #writes the updated stuff to the json file
    def save_config(self, data):
        try: 
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4)
            return True
        except Exception as e:
                print(f"Error saving config.json: {e}")
                return False

    def toggle_widget(self, widget_name, state):
        """Pins or hides a dashboard widget and saves the preference."""
        config = self.get_config()
        widgets = config.setdefault("dashboard_widgets", {
            "monitor": True, "clock": True, "scratchpad": True, "terminal": True
        })
        
        if widget_name not in widgets:
            return None
            
        widgets[widget_name] = state
        self.save_config(config)
        return widgets


    def send_to_terminal(self, text):
        print(f"[UI Log]: {text}")
        return "Acknowledged, ma'am."

    def save_scratchpad(self, content):
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            with open(os.path.join(current_dir, 'scratchpad.txt'), 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        except Exception:
            return False

    def load_scratchpad(self):
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            file_path = os.path.join(current_dir, 'scratchpad.txt')
            return open(file_path, 'r', encoding='utf-8').read() if os.path.exists(file_path) else ""
        except Exception:
            return ""

        # ─────────────────────────────────────────────────────────
    #  UNIVERSAL TRIPLE-OS ACTION ROUTING & VOICE MATRIX
    # ─────────────────────────────────────────────────────────
    def execute_ui_command(self, raw_command):
        cmd = raw_command.lower().strip()
        config = self.get_config()
        user_title = config.get("user_preferences", {}).get("title", "Ma'am")
        audio_cfg = config.setdefault("audio_settings", {"voice_enabled": True, "sfx_enabled": True})

        print(f"[OS: {CURRENT_OS.upper()}] Routing action -> {cmd}")

        try:
            # ── 1. AUDIO & VOICE CONTROLS ──
            if cmd in ("voice on", "enable voice", "voice off", "disable voice"):
                enabled = "on" in cmd or "enable" in cmd
                audio_cfg["voice_enabled"] = enabled
                self.save_config(config)
                reply = f"Vocal synthesis online, {user_title}." if enabled else f"Vocal synthesis muted, {user_title}."
                if enabled:
                    speak_async(reply)
                return {"status": "success", "msg": reply}

            elif cmd in ("sfx on", "sfx off", "sound on", "sound off"):
                enabled = "on" in cmd
                audio_cfg["sfx_enabled"] = enabled
                self.save_config(config)
                reply = f"HUD audio chimes enabled, {user_title}." if enabled else f"HUD audio chimes muted, {user_title}."
                self.speak_text(reply)
                return {"status": "success", "msg": reply}

            # ── 2. USER PROFILE & AI BRAIN CONFIGURATION ──
            elif cmd.startswith("call me "):
                new_title = raw_command[8:].strip()
                if not new_title:
                    reply = f"Please specify a name or title, {user_title}."
                    self.speak_text(reply)
                    return {"status": "error", "msg": reply}
                config["user_preferences"]["title"] = new_title
                self.save_config(config)
                reply = f"Preferences updated. I will address you as {new_title} from now on."
                self.speak_text(reply)
                return {"status": "success", "msg": reply}

            elif cmd.startswith("set brain "):
                provider = cmd[10:].strip()
                valid_providers = config.get("ai_configuration", {}).get("providers", {}).keys()
                if provider not in valid_providers and provider != "none":
                    reply = f"Unknown provider '{provider}'. Available: {', '.join(valid_providers)}, or none."
                    self.speak_text(reply)
                    return {"status": "error", "msg": reply}
                config["ai_configuration"]["active_provider"] = provider
                self.save_config(config)
                reply = f"AI provider switched to {provider}, {user_title}."
                self.speak_text(reply)
                return {"status": "success", "msg": reply}

            # ── 3. DASHBOARD WIDGET VISIBILITY TOGGLES ──
            elif cmd.startswith(("pin ", "show ", "unpin ", "hide ")):
                parts = cmd.split(" ", 1)
                action = parts[0]
                target = parts[1].strip()

                if target == "terminal" and action in ("unpin", "hide"):
                    reply = f"Cannot hide the System Terminal, {user_title}."
                    self.speak_text(reply)
                    return {"status": "error", "msg": reply}

                new_state = action in ("pin", "show")
                updated_widgets = self.toggle_widget(target, new_state)

                if updated_widgets is not None:
                    status_word = "pinned to" if new_state else "hidden from"
                    reply = f"Widget '{target}' {status_word} your dashboard, {user_title}."
                    self.speak_text(reply)
                    return {
                        "status": "success",
                        "msg": reply,
                        "widgets": updated_widgets
                    }
                reply = f"Unknown widget '{target}'. Available: monitor, clock, scratchpad."
                self.speak_text(reply)
                return {"status": "error", "msg": reply}

            # ── 4. CUSTOM USER-DEFINED APP SHORTCUTS (config.json) ──
            custom_apps = config.get("custom_apps", {})
            if cmd in custom_apps:
                os_cmd = custom_apps[cmd].get(CURRENT_OS)
                if os_cmd:
                    subprocess.Popen(os_cmd, shell=True)
                    reply = f"Executing custom shortcut '{cmd}', {user_title}."
                    self.speak_text(reply)
                    return {"status": "success", "msg": reply}
                reply = f"No command mapped for {CURRENT_OS} under '{cmd}'."
                self.speak_text(reply)
                return {"status": "error", "msg": reply}

            # ── 5. BUILT-IN APP LAUNCHERS (Triple-OS) ──
            elif "open browser" in cmd or "launch web" in cmd:
                if CURRENT_OS == "windows":
                    os.system("start https://google.com")
                elif CURRENT_OS == "darwin":
                    subprocess.Popen(["open", "https://google.com"])
                else:
                    subprocess.Popen(["xdg-open", "https://google.com"])
                reply = f"Default browser matrix active, {user_title}."
                self.speak_text(reply)
                return {"status": "success", "msg": reply}

            elif "open code" in cmd or "launch vscode" in cmd:
                if CURRENT_OS == "windows":
                    subprocess.Popen(["cmd", "/c", "code"], shell=True)
                elif CURRENT_OS == "darwin":
                    subprocess.Popen(["open", "-a", "Visual Studio Code"])
                else:
                    subprocess.Popen(["code"])
                reply = f"VS Code workspace opened, {user_title}."
                self.speak_text(reply)
                return {"status": "success", "msg": reply}

             # ── 6. HARDWARE AUDIO CONTROLS (Triple-OS) ──
            elif "volume up" in cmd:
                if CURRENT_OS == "windows":
                    import ctypes
                    ctypes.windll.user32.keybd_event(0xAF, 0, 0, 0)
                elif CURRENT_OS == "darwin":
                    subprocess.run(["osascript", "-e", "set volume output volume ((output volume of (get volume settings)) + 6)"])
                else:
                    subprocess.run(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "10%+"])
                    subprocess.run(["notify-send", "L.U.N.A. Core", "Volume Increased [ +10% ]", "--icon=audio-volume-high", "-h", "string:x-canonical-private-synchronous:volume"])
                reply = "Master speaker matrix boosted."
                self.speak_text(reply)
                return {"status": "success", "msg": reply}

            elif "volume down" in cmd:
                if CURRENT_OS == "windows":
                    import ctypes
                    ctypes.windll.user32.keybd_event(0xAE, 0, 0, 0)
                elif CURRENT_OS == "darwin":
                    subprocess.run(["osascript", "-e", "set volume output volume ((output volume of (get volume settings)) - 6)"])
                else:
                    subprocess.run(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "10%-"])
                    subprocess.run(["notify-send", "L.U.N.A. Core", "Volume Decreased [ -10% ]", "--icon=audio-volume-low", "-h", "string:x-canonical-private-synchronous:volume"])
                reply = "Master speaker matrix attenuated."
                self.speak_text(reply)
                return {"status": "success", "msg": reply}

            elif "unmute volume" in cmd or "unmute" in cmd:
                if CURRENT_OS == "windows":
                    import ctypes
                    ctypes.windll.user32.keybd_event(0xAD, 0, 0, 0)
                    ctypes.windll.user32.keybd_event(0xAD, 0, 0x0002, 0)
                elif CURRENT_OS == "darwin":
                    subprocess.run(["osascript", "-e", "set volume without output muted"])
                else:
                    subprocess.run(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "0"])
                    subprocess.run(["notify-send", "L.U.N.A. Core", "Audio Output Active", "--icon=audio-volume-high", "-h", "string:x-canonical-private-synchronous:volume"])
                reply = "Master speaker unmuted."
                self.speak_text(reply)
                return {"status": "success", "msg": reply}

            elif "mute volume" in cmd or "mute" in cmd:
                if CURRENT_OS == "windows":
                    import ctypes
                    ctypes.windll.user32.keybd_event(0xAD, 0, 0, 0)
                    ctypes.windll.user32.keybd_event(0xAD, 0, 0x0002, 0)
                elif CURRENT_OS == "darwin":
                    subprocess.run(["osascript", "-e", "set volume with output muted"])
                else:
                    subprocess.run(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "1"])
                    subprocess.run(["notify-send", "L.U.N.A. Core", "Audio Output Muted", "--icon=audio-volume-muted", "-h", "string:x-canonical-private-synchronous:volume"])
                return {"status": "success", "msg": "Master speaker muted."}

            # ── 7. WORKSTATION SECURITY (Triple-OS) ──
            elif "lock system" in cmd or "lock screen" in cmd:
                reply = f"Security protocols active. Locking workstation, {user_title}."
                self.speak_text(reply)
                if CURRENT_OS == "windows":
                    import ctypes
                    ctypes.windll.user32.LockWorkStation()
                elif CURRENT_OS == "darwin":
                    subprocess.run(["open", "-a", "ScreenSaverEngine"])
                else:
                    subprocess.run(["xdg-screensaver", "lock"])
                return {"status": "success", "msg": reply}
            
            # ── 8. PROJECT SCAFFOLDING (Triple-OS) ──
            elif "create project" in cmd:
                project_name = raw_command[14:].strip().replace(" ", "_")
                if not project_name:
                    reply = f"Project identifier name required, {user_title}."
                    self.speak_text(reply)
                    return {"status": "error", "msg": reply}

                home_dir = os.path.expanduser("~")
                target_base = os.path.join(home_dir, "Documents", "LUNA_Projects")
                project_path = os.path.join(target_base, project_name)

                subfolders = ["src", "assets", "docs", "tests"]
                for folder in subfolders:
                    os.makedirs(os.path.join(project_path, folder), exist_ok=True)

                readme_path = os.path.join(project_path, "README.md")
                with open(readme_path, "w", encoding="utf-8") as f:
                    f.write(f"# {project_name.upper()}\n\nInitialized cross-platform by L.U.N.A.\n")

                if CURRENT_OS == "linux":
                    subprocess.run(["notify-send", "L.U.N.A. Core", f"Project Matrix Built:\n{project_name}", "--icon=folder-new"])

                reply = f"Workspace built for {project_name.replace('_', ' ')}, {user_title}."
                self.speak_text(reply)
                return {"status": "success", "msg": f"Workspace built at: Documents/LUNA_Projects/{project_name}"}

            # ── 9. PLUG-AND-PLAY AI ADAPTER ROUTING (Phase 5 Ready) ──
            active_brain = config.get("ai_configuration", {}).get("active_provider", "none")
            if active_brain != "none":
                reply = f"{active_brain} adapter routing ready for '{raw_command}', {user_title}."
                self.speak_text(reply)
                return {"status": "success", "msg": f"[{active_brain.upper()} Adapter]: {reply}"}

            reply = f"Command '{raw_command}' not recognized, {user_title}."
            self.speak_text(reply)
            return {"status": "unknown", "msg": reply}

        except Exception as e:
            return {"status": "error", "msg": f"Universal execution failure: {str(e)}"}


    def speak_text(self, text):
        config = self.get_config()
        if config.get("audio_settings", {}).get("voice_enabled", True):
            speak_async(text)
        return True

        

def track_hardware_metrics(window):
    time.sleep(2) 
    while True:
        try:
            #makes sure the window still exists before it sends anything
            if not window or window not in webview.windows:
                break

            current_url = window.get_current_url()
            if not current_url or "about:blank" in current_url:
                time.sleep(0.5)
                continue

            cpu = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory().percent
            battery_info = psutil.sensors_battery()
            battery = int(battery_info.percent) if battery_info else "100"

            js_code = f"if(window.updateHardwareMetrics) {{ window.updateHardwareMetrics({cpu}, {ram}, '{battery}'); }}"
            window.evaluate_js(js_code)

        except Exception as e:
            #should pause longer if the screen is locked or webkit is temp. suspended
            time.sleep(5)
            print(f"Metrics tracking error: {e}")


        time.sleep(2) #changed to 2s to prevent GTK thread queue congestion during idle

def main():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    gui_dir = get_resource_path(os.path.join('gui', 'index.html'))
    api = LunaAPI()
    
    window = webview.create_window(
        title="L.U.N.A. Dashboard", 
        url=gui_dir,
        js_api=api,
        width=1200,
        height=800,
        resizable=True,
        background_color='#1d2030'
    )
    
    webview.start(
        func=lambda w: threading.Thread(target=track_hardware_metrics, args=(w,), daemon=True).start(), 
        args=(window,), 
        debug=False
    )

if __name__ == '__main__':
    main()
