import os
import shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

def register(app):
    tab = ttk.Frame(app.notebook, padding=18)
    app.notebook.add(tab, text="Game Copier")
    ttk.Label(tab, text="Game Library Copier", font=("Segoe UI", 15, "bold")).pack(anchor="w")
    ttk.Label(tab, text="Copies a game folder into a Steam library and registers its executable as a non-Steam shortcut.", wraplength=700).pack(anchor="w", pady=(6, 14))
    source_var = tk.StringVar()
    library_var = tk.StringVar(value=str(app.steam_path / "steamapps" / "common") if app.steam_path else "")
    exe_var = tk.StringVar()
    name_var = tk.StringVar()

    def choose_source():
        p = filedialog.askdirectory(title="Choose the game folder")
        if p:
            source_var.set(p)
            name_var.set(Path(p).name)

    def choose_library():
        p = filedialog.askdirectory(title="Choose Steam library steamapps/common folder")
        if p:
            library_var.set(p)

    def choose_exe():
        p = filedialog.askopenfilename(initialdir=source_var.get() or None, title="Choose game's executable", filetypes=[("Applications", "*.exe")])
        if p:
            exe_var.set(p)

    def copy_game():
        source = Path(source_var.get())
        library = Path(library_var.get())
        name = name_var.get().strip()
        exe = Path(exe_var.get())
        if not source.is_dir() or not library.is_dir() or not name or not exe.is_file():
            messagebox.showerror("Missing information", "Choose the source folder, Steam library folder, game executable, and game name.")
            return
        try:
            rel_exe = exe.resolve().relative_to(source.resolve())
        except ValueError:
            messagebox.showerror("Executable location", "The selected executable must be inside the source game folder.")
            return
        destination = library / name
        if destination.exists():
            messagebox.showerror("Destination exists", "That game folder already exists in the selected Steam library.")
            return
        try:
            shutil.copytree(source, destination)
            copied_exe = destination / rel_exe
            add_shortcut(name, copied_exe, destination)
            messagebox.showinfo("Finished", "Game copied and a non-Steam shortcut was added. Restart Steam to refresh the library.")
        except Exception as exc:
            messagebox.showerror("Copy failed", str(exc))

    def add_shortcut(name, exe, start_dir):
        try:
            import vdf
        except ImportError:
            raise RuntimeError("Install the vdf dependency using the Steam Studio installer.")
        userdata = app.steam_path / "userdata"
        accounts = [p for p in userdata.iterdir() if p.is_dir()] if userdata.exists() else []
        if not accounts:
            raise RuntimeError("No Steam userdata account folder was found.")
        account = max(accounts, key=lambda p: (p / "config" / "shortcuts.vdf").exists())
        config = account / "config"
        config.mkdir(parents=True, exist_ok=True)
        file_path = config / "shortcuts.vdf"
        if file_path.exists():
            with file_path.open("rb") as f:
                data = vdf.binary_load(f)
        else:
            data = {"shortcuts": {}}
        shortcuts = data.setdefault("shortcuts", {})
        indexes = [int(k) for k in shortcuts.keys() if str(k).isdigit()]
        index = str(max(indexes, default=-1) + 1)
        shortcuts[index] = {
            "appid": 0,
            "AppName": name,
            "Exe": '"' + str(exe) + '"',
            "StartDir": '"' + str(start_dir) + '"',
            "icon": "",
            "ShortcutPath": "",
            "LaunchOptions": "",
            "IsHidden": 0,
            "AllowDesktopConfig": 1,
            "AllowOverlay": 1,
            "OpenVR": 0,
            "Devkit": 0,
            "DevkitGameID": "",
            "LastPlayTime": 0,
            "FlatpakAppID": "",
            "tags": {}
        }
        temp = file_path.with_suffix(".vdf.tmp")
        with temp.open("wb") as f:
            vdf.binary_dump(data, f)
        if file_path.exists():
            backup = file_path.with_suffix(".vdf.backup")
            shutil.copy2(file_path, backup)
        temp.replace(file_path)

    fields = [
        ("Source game folder", source_var, choose_source),
        ("Steam library common folder", library_var, choose_library),
        ("Game executable", exe_var, choose_exe),
    ]
    for label, variable, command in fields:
        ttk.Label(tab, text=label).pack(anchor="w")
        row = ttk.Frame(tab)
        row.pack(fill="x", pady=(3, 10))
        ttk.Entry(row, textvariable=variable).pack(side="left", fill="x", expand=True)
        ttk.Button(row, text="Browse", command=command).pack(side="left", padx=(8, 0))
    ttk.Label(tab, text="Name shown in Steam").pack(anchor="w")
    ttk.Entry(tab, textvariable=name_var).pack(fill="x", pady=(3, 14))
    ttk.Button(tab, text="Copy game and add Steam shortcut", command=copy_game).pack(anchor="w")
