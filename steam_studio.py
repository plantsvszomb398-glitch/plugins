import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
from pathlib import Path
from urllib.request import urlopen, Request

APP_DIR = Path(__file__).resolve().parent
PLUGIN_DIRS = [APP_DIR / "plugins", APP_DIR / "installed_plugins"]
CONFIG_PATH = APP_DIR / "steam_studio.json"

def load_config():
    try:
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}

def save_config(data):
    CONFIG_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")

def find_steam():
    candidates = [
        Path(os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)")) / "Steam",
        Path(os.environ.get("PROGRAMFILES", "C:/Program Files")) / "Steam",
        Path.home() / "AppData/Local/Programs/Steam",
    ]
    for path in candidates:
        if (path / "steam.exe").exists():
            return path
    return None

class SteamStudio(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Steam Studio")
        self.geometry("900x650")
        self.minsize(760, 520)
        self.config_data = load_config()
        self.steam_path = find_steam()
        self.background = self.config_data.get("background", "")
        self.accent = self.config_data.get("accent", "#66c0f4")
        self.plugins = []
        self._build_ui()
        self._load_plugins()

    def _build_ui(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook.Tab", padding=(16, 9))
        style.configure("Accent.TButton", padding=8)
        header = ttk.Frame(self, padding=(18, 14))
        header.pack(fill="x")
        ttk.Label(header, text="STEAM STUDIO", font=("Segoe UI", 20, "bold")).pack(side="left")
        ttk.Label(header, text="Customize your Steam client", font=("Segoe UI", 10)).pack(side="left", padx=16, pady=8)
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.appearance_tab = ttk.Frame(self.notebook, padding=18)
        self.plugins_tab = ttk.Frame(self.notebook, padding=18)
        self.setup_tab = ttk.Frame(self.notebook, padding=18)
        self.notebook.add(self.appearance_tab, text="Appearance")
        self.notebook.add(self.plugins_tab, text="Plugins")
        self.notebook.add(self.setup_tab, text="Steam Setup")
        self._build_appearance()
        self._build_plugins()
        self._build_setup()

    def _build_appearance(self):
        f = self.appearance_tab
        ttk.Label(f, text="Steam background", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        self.bg_label = ttk.Label(f, text=self.background or "No background selected")
        self.bg_label.pack(anchor="w", pady=(8, 12))
        ttk.Button(f, text="Choose background image", command=self.choose_background).pack(anchor="w")
        ttk.Separator(f).pack(fill="x", pady=20)
        ttk.Label(f, text="Accent color", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        self.color_label = ttk.Label(f, text=self.accent)
        self.color_label.pack(anchor="w", pady=(8, 12))
        ttk.Button(f, text="Choose accent color", command=self.choose_color).pack(anchor="w")
        ttk.Separator(f).pack(fill="x", pady=20)
        ttk.Button(f, text="Apply to Steam", style="Accent.TButton", command=self.apply_to_steam).pack(anchor="w")
        ttk.Label(f, text="Steam must be running with CEF remote debugging enabled.", foreground="#777").pack(anchor="w", pady=8)

    def _build_plugins(self):
        f = self.plugins_tab
        ttk.Label(f, text="Installed plugins", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        self.plugin_list = tk.Listbox(f, height=14)
        self.plugin_list.pack(fill="both", expand=True, pady=10)
        bar = ttk.Frame(f)
        bar.pack(fill="x")
        ttk.Button(bar, text="Import plugin folder", command=self.import_plugin).pack(side="left")
        ttk.Button(bar, text="Reload plugins", command=self.reload_plugins).pack(side="left", padx=8)
        ttk.Label(f, text="A plugin folder must contain plugin.json and plugin.py.", foreground="#777").pack(anchor="w", pady=8)

    def _build_setup(self):
        f = self.setup_tab
        ttk.Label(f, text="Steam installation", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        self.steam_label = ttk.Label(f, text=str(self.steam_path or "Steam not found"))
        self.steam_label.pack(anchor="w", pady=8)
        ttk.Button(f, text="Locate steam.exe", command=self.locate_steam).pack(anchor="w")
        ttk.Separator(f).pack(fill="x", pady=18)
        ttk.Label(f, text="Enable CEF remote debugging", font=("Segoe UI", 13, "bold")).pack(anchor="w")
        ttk.Label(f, text="This creates a launcher shortcut that starts Steam with port 8080 enabled.", wraplength=700).pack(anchor="w", pady=8)
        ttk.Button(f, text="Create Steam Studio launcher", command=self.create_launcher).pack(anchor="w")

    def choose_background(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.webp *.bmp")])
        if not path:
            return
        assets = APP_DIR / "assets"
        assets.mkdir(exist_ok=True)
        source = Path(path)
        target = assets / source.name
        if source.resolve() != target.resolve():
            shutil.copy2(source, target)
        self.background = str(target)
        self.bg_label.config(text=self.background)
        self._save_settings()

    def choose_color(self):
        result = colorchooser.askcolor(color=self.accent, title="Choose Steam accent")
        if result and result[1]:
            self.accent = result[1]
            self.color_label.config(text=self.accent)
            self._save_settings()

    def _save_settings(self):
        self.config_data.update({"background": self.background, "accent": self.accent})
        save_config(self.config_data)

    def apply_to_steam(self):
        try:
            req = Request("http://127.0.0.1:8080/json")
            targets = json.loads(urlopen(req, timeout=3).read().decode("utf-8"))
            page = next((x for x in targets if x.get("type") == "page" and x.get("webSocketDebuggerUrl")), None)
            if not page:
                raise RuntimeError("No Steam page target found on port 8080.")
            try:
                import websocket
            except ImportError:
                raise RuntimeError("Install dependencies by running install.bat.")
            css = f":root{{--steam-studio-accent:{self.accent};}} button, .btn_green_steamui {{border-color:{self.accent} !important;}}"
            if self.background and Path(self.background).exists():
                css += f" body {{background-image:linear-gradient(#10182099,#10182099),url('file:///{self.background.replace(chr(92), '/')}') !important;background-size:cover !important;background-attachment:fixed !important;}}"
            ws = websocket.create_connection(page["webSocketDebuggerUrl"], timeout=5, suppress_origin=True)
            expression = "(()=>{let s=document.getElementById('steam-studio-style');if(!s){s=document.createElement('style');s.id='steam-studio-style';document.head.appendChild(s);}s.textContent=" + json.dumps(css) + ";return 'applied';})()"
            ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": expression}}))
            ws.close()
            messagebox.showinfo("Steam Studio", "Appearance CSS was sent to the Steam client.")
        except Exception as exc:
            messagebox.showerror("Could not apply", str(exc))

    def locate_steam(self):
        selected = filedialog.askopenfilename(filetypes=[("Steam executable", "steam.exe")])
        if selected:
            self.steam_path = Path(selected).parent
            self.steam_label.config(text=str(self.steam_path))

    def create_launcher(self):
        if not self.steam_path or not (self.steam_path / "steam.exe").exists():
            messagebox.showerror("Steam not found", "Locate steam.exe first.")
            return
        target = APP_DIR / "Start Steam with Studio Debugging.bat"
        target.write_text('@echo off\r\nstart "" "' + str(self.steam_path / "steam.exe") + '" -cef-enable-debugging -cef-debugging-port=8080\r\n', encoding="utf-8")
        messagebox.showinfo("Created", "Created: " + str(target))

    def import_plugin(self):
        folder = filedialog.askdirectory(title="Select plugin folder")
        if not folder:
            return
        src = Path(folder)
        if not (src / "plugin.json").exists() or not (src / "plugin.py").exists():
            messagebox.showerror("Invalid plugin", "The folder needs plugin.json and plugin.py.")
            return
        dest_root = APP_DIR / "installed_plugins"
        dest_root.mkdir(exist_ok=True)
        dest = dest_root / src.name
        if dest.exists():
            messagebox.showerror("Already exists", "A plugin with that folder name is already installed.")
            return
        shutil.copytree(src, dest)
        self.reload_plugins()

    def reload_plugins(self):
        for child in self.plugins_tab.winfo_children():
            if isinstance(child, ttk.Notebook):
                child.destroy()
        self._load_plugins()

    def _load_plugins(self):
        self.plugin_list.delete(0, "end")
        self.plugins = []
        for root in PLUGIN_DIRS:
            if not root.exists():
                continue
            for manifest in root.glob("*/plugin.json"):
                try:
                    meta = json.loads(manifest.read_text(encoding="utf-8"))
                    module_path = manifest.parent / "plugin.py"
                    spec = importlib.util.spec_from_file_location("steam_studio_plugin_" + manifest.parent.name, module_path)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    self.plugins.append((meta, module, manifest.parent))
                    self.plugin_list.insert("end", meta.get("name", manifest.parent.name))
                    if hasattr(module, "register"):
                        module.register(self)
                except Exception as exc:
                    self.plugin_list.insert("end", manifest.parent.name + " (load error: " + str(exc) + ")")

if __name__ == "__main__":
    SteamStudio().mainloop()
