import importlib.util
import base64
import mimetypes
import json
import os
import shutil
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.parse import quote

APP_DIR = Path(__file__).resolve().parent
PLUGIN_DIRS = [APP_DIR / "plugins", APP_DIR / "installed_plugins"]
CONFIG_PATH = APP_DIR / "steam_studio.json"

COLOR_OPTIONS = [
    ("accent", "Main accent", "#66c0f4"),
    ("text", "Main text", "#ffffff"),
    ("muted_text", "Secondary text", "#b8c5d3"),
    ("background_color", "Page background", "#171a21"),
    ("panel", "Panels / sidebars", "#202733"),
    ("card", "Game cards", "#252d3a"),
    ("game_tile", "Game tiles", "#26384b"),
    ("button", "Buttons", "#2a475e"),
    ("button_text", "Button text", "#ffffff"),
    ("button_hover", "Button hover", "#3b7195"),
    ("slider", "Sliders", "#66c0f4"),
    ("link", "Links", "#66c0f4"),
    ("border", "Borders", "#3b4655"),
    ("header", "Headers", "#dce7f2"),
    ("hover", "Hover highlights", "#34475c"),
    ("scrollbar", "Scrollbars", "#53677c"),
    ("scrollbar_track", "Scrollbar track", "#171a21"),
    ("success", "Success indicators", "#5ba86b"),
    ("warning", "Warning indicators", "#e5b454"),
    ("danger", "Error / danger", "#d95757"),
    ("tooltip", "Tooltips", "#101820"),
    ("tooltip_text", "Tooltip text", "#ffffff"),
    ("modal", "Pop-up windows", "#202733"),
    ("overlay", "Modal overlays", "#080c12"),
    ("navigation", "Navigation bar", "#18232f"),
    ("footer", "Footer areas", "#151b24"),
    ("progress", "Progress bars", "#66c0f4"),
    ("badge", "Badges", "#314c63"),
    ("notification", "Notifications", "#26384b"),
    ("input", "Input fields", "#1b2633"),
    ("input_text", "Input text", "#ffffff"),
    ("focus", "Focus outlines", "#8bd5ff"),
    ("selected", "Selected items", "#345a78"),
    ("disabled", "Disabled controls", "#59616b"),
    ("shadow", "Shadow tint", "#080c12"),
]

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
        self.geometry("1000x760")
        self.minsize(820, 620)
        self.config_data = load_config()
        self.steam_path = find_steam()
        self.background = self.config_data.get("background", "")
        self.colors = dict(self.config_data.get("colors", {}))
        self.colors.setdefault("accent", self.config_data.get("accent", "#66c0f4"))
        for key, _, default in COLOR_OPTIONS:
            self.colors.setdefault(key, default)
        self.effects = dict(self.config_data.get("effects", {}))
        self.effect_defaults = {"ui_scale": 100, "panel_opacity": 92, "wallpaper_dim": 28, "wallpaper_blur": 0, "corner_radius": 10, "compact_mode": 0, "saturation": 100}
        for key, value in self.effect_defaults.items():
            self.effects.setdefault(key, value)
        self.font_family = self.config_data.get("font_family", "Segoe UI")
        self.color_labels = {}
        self.plugins = []
        self._build_ui()
        self._load_plugins()
        # Reapply saved settings after Steam starts and whenever its UI reloads.
        self.after(1800, self._auto_apply)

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
        self.god_tab = ttk.Frame(self.notebook, padding=18)
        self.notebook.add(self.appearance_tab, text="Appearance")
        self.notebook.add(self.god_tab, text="GOD MODE")
        self.notebook.add(self.plugins_tab, text="Plugins")
        self.notebook.add(self.setup_tab, text="Steam Setup")
        self._build_appearance()
        self._build_god_mode()
        self._build_plugins()
        self._build_setup()

    def _build_appearance(self):
        f = self.appearance_tab
        ttk.Label(f, text="Live wallpaper", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        self.bg_label = ttk.Label(f, text=self.background or "No wallpaper selected")
        self.bg_label.pack(anchor="w", pady=(6, 8))
        bar = ttk.Frame(f)
        bar.pack(anchor="w")
        ttk.Button(bar, text="Choose wallpaper (image / GIF / video)", command=self.choose_background).pack(side="left")
        ttk.Button(bar, text="Remove wallpaper", command=self.remove_background).pack(side="left", padx=8)
        ttk.Label(f, text="Supports PNG, JPG, WEBP, BMP, animated GIF, MP4 and WEBM.", foreground="#777").pack(anchor="w", pady=(5, 12))
        ttk.Separator(f).pack(fill="x", pady=10)
        ttk.Label(f, text="Customize individual UI colors", font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(0, 8))
        outer = ttk.Frame(f)
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, highlightthickness=0)
        scroll = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        grid = ttk.Frame(canvas)
        grid.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=grid, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        for index, (key, label, _) in enumerate(COLOR_OPTIONS):
            row = ttk.Frame(grid, padding=(2, 5))
            row.grid(row=index // 2, column=index % 2, sticky="ew", padx=(0, 22), pady=2)
            grid.grid_columnconfigure(index % 2, weight=1)
            ttk.Label(row, text=label, width=22).pack(side="left")
            swatch = tk.Label(row, text=self.colors[key], bg=self.colors[key], fg=self._contrast(self.colors[key]), width=11, relief="ridge", padx=5, pady=4)
            swatch.pack(side="left", padx=6)
            ttk.Button(row, text="Pick", command=lambda k=key: self.choose_color(k)).pack(side="left")
            self.color_labels[key] = swatch
        effects_box = ttk.LabelFrame(f, text="More customization", padding=10)
        effects_box.pack(fill="x", pady=(10, 4))
        self.effect_vars = {}
        effect_rows = [
            ("ui_scale", "Steam UI scale", 75, 125, "%"),
            ("panel_opacity", "Panel opacity", 35, 100, "%"),
            ("wallpaper_dim", "Wallpaper dim", 0, 80, "%"),
            ("wallpaper_blur", "Wallpaper blur", 0, 20, "px"),
            ("corner_radius", "Corner roundness", 0, 24, "px"),
            ("saturation", "Color saturation", 0, 200, "%"),
        ]
        for idx, (key, label, low, high, unit) in enumerate(effect_rows):
            line = ttk.Frame(effects_box)
            line.grid(row=idx // 2, column=idx % 2, sticky="ew", padx=8, pady=3)
            effects_box.grid_columnconfigure(idx % 2, weight=1)
            ttk.Label(line, text=label, width=19).pack(side="left")
            var = tk.IntVar(value=int(self.effects.get(key, self.effect_defaults[key])))
            self.effect_vars[key] = var
            value_label = ttk.Label(line, text=f"{var.get()}{unit}", width=6)
            value_label.pack(side="right")
            scale = ttk.Scale(line, from_=low, to=high, variable=var, command=lambda value, k=key, lab=value_label, u=unit: self._effect_changed(k, value, lab, u))
            scale.pack(side="left", fill="x", expand=True, padx=6)
        font_line = ttk.Frame(effects_box)
        font_line.grid(row=3, column=0, sticky="ew", padx=8, pady=4)
        ttk.Label(font_line, text="Steam font", width=19).pack(side="left")
        self.font_var = tk.StringVar(value=self.font_family)
        font_pick = ttk.Combobox(font_line, textvariable=self.font_var, values=["Segoe UI", "Arial", "Verdana", "Tahoma", "Trebuchet MS", "Roboto", "Inter", "Georgia", "Consolas"], state="readonly", width=18)
        font_pick.pack(side="left", padx=6)
        font_pick.bind("<<ComboboxSelected>>", lambda event: self._save_effects())
        compact = tk.BooleanVar(value=bool(self.effects.get("compact_mode", 0)))
        self.effect_vars["compact_mode"] = compact
        ttk.Checkbutton(effects_box, text="Compact layout (tighter spacing)", variable=compact, command=self._save_effects).grid(row=3, column=1, sticky="w", padx=8)
        bottom = ttk.Frame(f)
        bottom.pack(fill="x", pady=(10, 0))
        ttk.Button(bottom, text="Reset colors", command=self.reset_colors).pack(side="left")
        ttk.Button(bottom, text="Apply to Steam", style="Accent.TButton", command=self.apply_to_steam).pack(side="right")
        ttk.Label(f, text="Steam must be started using the Steam Studio debugging launcher (port 8080).", foreground="#777").pack(anchor="w", pady=(8, 0))

    def _effect_changed(self, key, value, label, unit):
        try:
            self.effects[key] = int(float(value))
            label.config(text=f"{self.effects[key]}{unit}")
            self._save_effects()
        except Exception:
            pass

    def _save_effects(self):
        if hasattr(self, "effect_vars"):
            for key, var in self.effect_vars.items():
                self.effects[key] = int(var.get())
        if hasattr(self, "font_var"):
            self.font_family = self.font_var.get()
        self.config_data["effects"] = self.effects
        self.config_data["font_family"] = self.font_family
        self._save_settings()

    def _contrast(self, color):
        try:
            r, g, b = (int(color[i:i+2], 16) for i in (1, 3, 5))
            return "#000000" if (r * 299 + g * 587 + b * 114) / 1000 > 145 else "#ffffff"
        except Exception:
            return "#ffffff"

    def choose_background(self):
        path = filedialog.askopenfilename(
            title="Choose a live wallpaper",
            filetypes=[("Wallpaper media", "*.png *.jpg *.jpeg *.webp *.bmp *.gif *.mp4 *.webm"),
                       ("Images and animated GIFs", "*.png *.jpg *.jpeg *.webp *.bmp *.gif"),
                       ("Videos", "*.mp4 *.webm"), ("All files", "*.*")]
        )
        if not path:
            return
        assets = APP_DIR / "assets"
        assets.mkdir(exist_ok=True)
        source = Path(path)
        target = assets / source.name
        if source.resolve() != target.resolve():
            if target.exists():
                target = assets / (source.stem + "_" + str(os.getpid()) + source.suffix)
            shutil.copy2(source, target)
        self.background = str(target)
        self.bg_label.config(text=self.background)
        self._save_settings()

    def remove_background(self):
        self.background = ""
        self.bg_label.config(text="No wallpaper selected")
        self._save_settings()

    def choose_color(self, key):
        result = colorchooser.askcolor(color=self.colors[key], title="Choose " + dict((k, label) for k, label, _ in COLOR_OPTIONS)[key])
        if result and result[1]:
            self.colors[key] = result[1]
            self.color_labels[key].config(text=result[1], bg=result[1], fg=self._contrast(result[1]))
            self._save_settings()

    def reset_colors(self):
        for key, _, default in COLOR_OPTIONS:
            self.colors[key] = default
            self.color_labels[key].config(text=default, bg=default, fg=self._contrast(default))
        self._save_settings()

    def _save_settings(self):
        self.config_data.update({"background": self.background, "accent": self.colors["accent"], "colors": self.colors, "effects": self.effects, "font_family": self.font_family})
        save_config(self.config_data)

    def _make_css(self):
        c = self.colors
        rules = [
            f":root{{--steam-studio-accent:{c['accent']};--steam-studio-text:{c['text']};--steam-studio-panel:{c['panel']};--steam-studio-card:{c['card']};}}",
            f"html,body{{background-color:{c['background_color']} !important;color:{c['text']} !important;}}",
            f"body, ._2g5K_hJWc7j5T3p7G4g7, .appdetails_Glassy_2OOz5, .libraryhome_RecentGames, .libraryhomeshowcase_Container, .library_MainContents, .library_LeftListSizableArea{{color:{c['text']} !important;}}",
            f"button,.btn_green_steamui,.DialogButton,._3SFRzy9L4g2s7u5sV9Q8x{{background-color:{c['button']} !important;border-color:{c['border']} !important;color:{c['button_text']} !important;}}",
            f"button:hover,.btn_green_steamui:hover,.DialogButton:hover{{background-color:{c['button_hover']} !important;}}",
            f"a,.tab_item_name,.apphub_CardName{{color:{c['link']} !important;}}",
            f"input[type=range],input[type=checkbox]{{accent-color:{c['slider']} !important;}}",
            f"input,textarea,select,.DialogInput{{background-color:{c['panel']} !important;color:{c['text']} !important;border-color:{c['border']} !important;}}",
            f".gameListRow,.libraryhomeshowcase_Column,.Panel,.gameListRowItem,.appdetails_Glassy_2OOz5,.libraryhome_RecentGames .Panel{{background-color:{c['card']} !important;border-color:{c['border']} !important;}}",
            f".gameListRow:hover,.libraryhomeshowcase_Column:hover,.Panel:hover{{background-color:{c['hover']} !important;}}",
            f".libraryhome_RecentGames .gameListRow,.apphub_Card,.tab_item{{background-color:{c['game_tile']} !important;}}",
            f"h1,h2,h3,.pageheader,.sectionheader{{color:{c['header']} !important;}}",
            f"hr,.DialogBody,.Panel{{border-color:{c['border']} !important;}}",
            f"::-webkit-scrollbar-thumb{{background:{c['scrollbar']} !important;border-radius:{self.effects['corner_radius']}px !important;}}",
            f"::-webkit-scrollbar-track{{background:{c['scrollbar_track']} !important;}}",
            f".supernav_container,.steamdesktop_TopBar, ._3Z7VQ1IMk4n7yW4Yw6v1x{{background-color:{c['navigation']} !important;}}",
            f".footer,.Footer,.pagefooter{{background-color:{c['footer']} !important;}}",
            f".DialogBody,.ModalDialogContent,.DialogContent{{background-color:{c['modal']} !important;border-radius:{self.effects['corner_radius']}px !important;}}",
            f".DialogOverlay,.modalOverlay{{background-color:{c['overlay']} !important;}}",
            f".tooltip,.Tooltip,.tool-tip{{background-color:{c['tooltip']} !important;color:{c['tooltip_text']} !important;}}",
            f".badge,.status_badge,.app_tag{{background-color:{c['badge']} !important;}}",
            f".notification,.Toast,.toast{{background-color:{c['notification']} !important;}}",
            f"input,textarea,select,.DialogInput{{background-color:{c['input']} !important;color:{c['input_text']} !important;}}",
            f":focus-visible{{outline-color:{c['focus']} !important;}}",
            f".selected,.active,.Focusable:focus{{background-color:{c['selected']} !important;}}",
            f":disabled,.disabled{{opacity:.55 !important;color:{c['disabled']} !important;}}",
            f".progressbar,.progress_bar,._2o4W6-S8mZ7x4u6y5v3q1{{background-color:{c['progress']} !important;}}",
            f"html{{filter:saturate({self.effects['saturation']}%) !important;}}",
            (".Panel,.gameListRow,.tab_item{padding:4px !important;margin:2px !important;}" if self.effects["compact_mode"] else ""),
            f"body{{font-family:'{self.font_family}',sans-serif !important;zoom:{self.effects['ui_scale']}% !important;}}",
            f".Panel,.DialogContent,.gameListRow,.apphub_Card,.tab_item{{border-radius:{self.effects['corner_radius']}px !important;}}",
            f".Panel,.DialogContent,.gameListRow{{box-shadow:0 5px 18px {c['shadow']}55 !important;}}",
            f".Panel,.DialogContent,.libraryhomeshowcase_Column{{background-color:color-mix(in srgb,{c['panel']} {self.effects['panel_opacity']}%,transparent) !important;}}",
            f".gameListRow,.tab_item,.apphub_Card{{transition:background-color .18s ease,transform .18s ease !important;}}",
            f".gameListRow:hover,.tab_item:hover,.apphub_Card:hover{{transform:translateY(-1px);}}",
        ]
        if self.background and Path(self.background).exists():
            bg_path = Path(self.background)
            suffix = bg_path.suffix.lower()
            if suffix not in ('.mp4', '.webm'):
                mime = mimetypes.guess_type(bg_path.name)[0] or 'application/octet-stream'
                encoded = base64.b64encode(bg_path.read_bytes()).decode('ascii')
                uri = f'data:{mime};base64,{encoded}'
            else:
                uri = bg_path.resolve().as_uri()
            if suffix in (".mp4", ".webm"):
                rules.extend([
                    "html,body{background:transparent !important;}",
                    "#steam-studio-live-wallpaper{position:fixed;inset:0;width:100vw;height:100vh;object-fit:cover;z-index:0;pointer-events:none;opacity:1;}",
                    f"#steam-studio-wallpaper-shade{{position:fixed;inset:0;z-index:0;pointer-events:none;background:rgba(10,14,20,{self.effects['wallpaper_dim']/100});}}",
                    "body>*:not(#steam-studio-live-wallpaper):not(#steam-studio-wallpaper-shade){position:relative;z-index:1;}",
                ])
            else:
                rules.extend([
                "html,body{background:transparent !important;}",
                f"body:before{{content:'';position:fixed;inset:0;z-index:0;pointer-events:none;background-image:linear-gradient(rgba(10,14,20,{self.effects['wallpaper_dim']/100}),rgba(10,14,20,{self.effects['wallpaper_dim']/100})),url('{uri}');background-size:cover;background-position:center center;background-repeat:no-repeat;background-attachment:fixed;filter:blur({self.effects['wallpaper_blur']}px);transform:scale(1.04);}}",
                ".App, #root, .appdetails, .libraryhome_Container, .library_MainContents, .supernav_content, .DialogContent, .Panel{background-color:transparent !important;}",
                "body>*{position:relative;z-index:1;}",
            ])
        # Optional per-game rules activate only on matching Steam app detail URLs.
        drip = self.config_data.get("drip_effects", {})
        if drip.get("neon_glow"):
            rules.append(".Panel,.DialogContent,.gameListRow,.tab_item{box-shadow:0 0 12px " + c["accent"] + "88,0 0 28px " + c["accent"] + "33 !important;}")
        if drip.get("glass_panels"):
            rules.append(".Panel,.DialogContent,.libraryhomeshowcase_Column,.gameListRow{background:color-mix(in srgb," + c["panel"] + " 68%,transparent) !important;backdrop-filter:blur(18px) saturate(150%) !important;border:1px solid " + c["border"] + "99 !important;}")
        if drip.get("rgb_edges"):
            rules.append("@keyframes steamStudioRGB{0%{border-color:#ff3b8d;box-shadow:0 0 9px #ff3b8d66}33%{border-color:#45eaff;box-shadow:0 0 9px #45eaff66}66%{border-color:#a45bff;box-shadow:0 0 9px #a45bff66}100%{border-color:#ff3b8d;box-shadow:0 0 9px #ff3b8d66}} .Panel,.DialogContent,.gameListRow,.tab_item{border:1px solid !important;animation:steamStudioRGB 6s linear infinite;}")
        if drip.get("hover_lift"):
            rules.append(".gameListRow,.tab_item,.apphub_Card,.Panel{transition:transform .18s ease,filter .18s ease,box-shadow .18s ease !important;} .gameListRow:hover,.tab_item:hover,.apphub_Card:hover,.Panel:hover{transform:translateY(-3px) scale(1.008) !important;filter:brightness(1.12) !important;}")
        if drip.get("gradient_header"):
            rules.append("@keyframes steamStudioGradient{0%{background-position:0% 50%}100%{background-position:200% 50%}} h1,h2,h3,.pageheader,.sectionheader{background:linear-gradient(90deg," + c["accent"] + ",#b66cff,#ff65b5," + c["accent"] + ") !important;background-size:200% auto !important;background-clip:text !important;-webkit-background-clip:text !important;color:transparent !important;animation:steamStudioGradient 7s linear infinite;}")
        custom_css = self.config_data.get("custom_css", "")
        if custom_css:
            rules.append(custom_css)
        # Per-game CSS is selected against the actual Steam target URL during injection.
        hidden = self.config_data.get("hidden_sections", {})
        hide_selectors = {
            "community": ".community_home, a[href*='/community/']",
            "news": ".home_pagecontent, .recentnews",
            "recommendations": ".recommendation_body, .recommendation_section",
            "friends": ".friends list, #friendslist",
            "store_header": ".supernav_container",
        }
        for name, selector in hide_selectors.items():
            if hidden.get(name):
                rules.append(f"{selector}{{display:none !important;}}")
        if self.config_data.get("startup_animation", True):
            rules.append("@keyframes steamStudioEnter{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}} body>*{animation:steamStudioEnter .45s ease-out both;}")
        return "\n".join(rules)

    def _apply_to_target(self, target, css):
        import websocket
        page_url = target.get("url", "")
        for appid, game_css in self.config_data.get("per_game_css", {}).items():
            if f"/app/{appid}" in page_url:
                css += "\n" + game_css
        ws = websocket.create_connection(target["webSocketDebuggerUrl"], timeout=5, suppress_origin=True)
        try:
            media_js = ""
            if self.background and Path(self.background).exists() and Path(self.background).suffix.lower() in (".mp4", ".webm"):
                uri = Path(self.background).resolve().as_uri()
                media_js = (
                    "(()=>{let v=document.getElementById('steam-studio-live-wallpaper');"
                    "if(!v){v=document.createElement('video');v.id='steam-studio-live-wallpaper';"
                    "v.autoplay=true;v.muted=true;v.loop=true;v.playsInline=true;document.body.appendChild(v);}"
                    "v.src=" + json.dumps(uri) + ";v.play().catch(()=>{});"
                    "let s=document.getElementById('steam-studio-wallpaper-shade');"
                    "if(!s){s=document.createElement('div');s.id='steam-studio-wallpaper-shade';document.body.appendChild(s);}"
                    "return 'video wallpaper applied';})()"
                )
            nav_label = self.config_data.get("nav_button_label", "")
            nav_url = self.config_data.get("nav_button_url", "")
            custom_nav_js = ""
            if nav_label and nav_url:
                custom_nav_js = (
                    "(()=>{if(document.getElementById('steam-studio-custom-nav'))return;"
                    "const a=document.createElement('a');a.id='steam-studio-custom-nav';"
                    "a.textContent=" + json.dumps(nav_label) + ";a.href=" + json.dumps(nav_url) + ";"
                    "Object.assign(a.style,{position:'fixed',top:'18px',left:'22px',zIndex:'2147483646',"
                    "padding:'9px 14px',borderRadius:'7px',background:'#26384b',color:'#fff',"
                    "font:'600 13px Segoe UI,sans-serif',textDecoration:'none'});"
                    "document.body.appendChild(a);})();"
                )
            fullview_js = (
                "(()=>{if(document.getElementById('steam-studio-full-bg-button'))return;"
                "const b=document.createElement('button');b.id='steam-studio-full-bg-button';"
                "b.textContent='See full background';"
                "b.setAttribute('aria-label','See full background');"
                "Object.assign(b.style,{position:'fixed',top:'18px',right:'22px',zIndex:'2147483647',"
                "padding:'11px 18px',border:'1px solid rgba(255,255,255,.35)',borderRadius:'8px',"
                "background:'rgba(20,28,38,.92)',color:'#fff',font:'600 14px Segoe UI, sans-serif',"
                "cursor:'pointer',boxShadow:'0 3px 16px rgba(0,0,0,.4)'});"
                "let active=false, saved=[];"
                "const exit=()=>{if(!active)return;for(const [el,vis] of saved){if(el&&el.isConnected)el.style.visibility=vis;}"
                "saved=[];active=false;b.textContent='See full background';};"
                "b.addEventListener('click',()=>{if(active){exit();return;}active=true;saved=[];"
                "for(const el of Array.from(document.body.children)){"
                "if(el===b||el.id==='steam-studio-live-wallpaper'||el.id==='steam-studio-wallpaper-shade')continue;"
                "saved.push([el,el.style.visibility]);el.style.visibility='hidden';}"
                "b.textContent='Background view active — press Esc';});"
                "window.addEventListener('keydown',e=>{if(active&&e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();exit();}},true);"
                "document.body.appendChild(b);})();"
            )
            expression = (
                "(()=>{let s=document.getElementById('steam-studio-style');"
                "if(!s){s=document.createElement('style');s.id='steam-studio-style';document.head.appendChild(s);}"
                "s.textContent=" + json.dumps(css) + ";"
                + (media_js + ";" if media_js else "let v=document.getElementById('steam-studio-live-wallpaper');if(v)v.remove();let sh=document.getElementById('steam-studio-wallpaper-shade');if(sh)sh.remove();")
                + custom_nav_js + ";" + fullview_js + ";"
                + "if(!window.__steamStudioObserver){window.__steamStudioObserver=new MutationObserver(()=>{"
                + "if(!document.getElementById('steam-studio-style')){const st=document.createElement('style');st.id='steam-studio-style';st.textContent=" + json.dumps(css) + ";document.head.appendChild(st);}"
                + "if(!document.getElementById('steam-studio-full-bg-button')){" + fullview_js.slice(4,-1) + "}"
                + (custom_nav_js ? "if(!document.getElementById('steam-studio-custom-nav')){" + custom_nav_js.slice(4,-1) + "}" : "")
                + "});window.__steamStudioObserver.observe(document.documentElement,{childList:true,subtree:true});}"
                + "return 'applied';})()"
            )
            ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": expression}}))
            response = json.loads(ws.recv())
            if response.get("error"):
                raise RuntimeError(response["error"].get("message", "Steam rejected the CSS"))
        finally:
            ws.close()

    def _auto_apply(self):
        # Keep the theme alive across Steam page navigation and refreshes.
        try:
            self._apply_theme(show_messages=False)
        finally:
            self.after(5000, self._auto_apply)

    def apply_to_steam(self):
        self._apply_theme(show_messages=True)

    def _apply_theme(self, show_messages=False):
        try:
            req = Request("http://127.0.0.1:8080/json")
            targets = json.loads(urlopen(req, timeout=4).read().decode("utf-8"))
            pages = [x for x in targets if x.get("type") in ("page", "webview") and x.get("webSocketDebuggerUrl")]
            if not pages:
                raise RuntimeError("No Steam page targets found. Start Steam with the Steam Studio debugging launcher.")
            css = self._make_css()
            applied = 0
            errors = []
            for page in pages:
                try:
                    self._apply_to_target(page, css)
                    applied += 1
                except Exception as exc:
                    errors.append(str(exc))
            if not applied:
                raise RuntimeError(errors[0] if errors else "Steam did not accept the appearance changes.")
            self._save_settings()
            if show_messages:
                messagebox.showinfo("Steam Studio", f"Applied wallpaper and color theme to {applied} Steam page(s). Steam Studio will keep reapplying it after page refreshes.")
            return True
        except Exception as exc:
            if show_messages:
                messagebox.showerror("Could not apply", str(exc))
            return False

    def _build_god_mode(self):
        f = self.god_tab
        ttk.Label(f, text="STEAM STUDIO — GOD MODE", font=("Segoe UI", 17, "bold")).pack(anchor="w")
        ttk.Label(f, text="Presets, custom CSS, library tools, page controls and backups.", foreground="#777").pack(anchor="w", pady=(3, 12))
        preset_box = ttk.LabelFrame(f, text="One-click visual presets", padding=10)
        preset_box.pack(fill="x", pady=5)
        preset_bar = ttk.Frame(preset_box)
        preset_bar.pack(fill="x")
        for name in ("Cyberpunk", "OLED Black", "Arctic", "Emerald", "Sunset", "Classic Steam"):
            ttk.Button(preset_bar, text=name, command=lambda n=name: self.apply_preset(n)).pack(side="left", padx=3, pady=3)
        controls = ttk.LabelFrame(f, text="Steam page visibility", padding=10)
        controls.pack(fill="x", pady=8)
        self.hidden_vars = {}
        hidden = self.config_data.get("hidden_sections", {})
        for idx, (key, label) in enumerate([
            ("community", "Hide community links"),
            ("news", "Hide news panels"),
            ("recommendations", "Hide recommendations"),
            ("friends", "Hide friends list"),
            ("store_header", "Hide top navigation"),
        ]):
            var = tk.BooleanVar(value=bool(hidden.get(key, False)))
            self.hidden_vars[key] = var
            ttk.Checkbutton(controls, text=label, variable=var, command=self.save_visibility).grid(row=idx // 3, column=idx % 3, sticky="w", padx=8, pady=4)
        options = ttk.Frame(f)
        options.pack(fill="x", pady=5)
        self.animation_var = tk.BooleanVar(value=bool(self.config_data.get("startup_animation", True)))
        ttk.Checkbutton(options, text="Animated page entrance", variable=self.animation_var, command=self.save_visibility).pack(side="left")
        ttk.Button(options, text="Edit live CSS", command=self.open_css_editor).pack(side="left", padx=8)
        ttk.Button(options, text="Per-game CSS", command=self.open_game_css).pack(side="left")
        fx = ttk.LabelFrame(f, text="Extra drip effects", padding=8)
        fx.pack(fill="x", pady=5)
        self.drip_vars = {}
        drip_defaults = self.config_data.get("drip_effects", {})
        for idx, (key, label) in enumerate([
            ("neon_glow", "Neon glow"),
            ("glass_panels", "Glass panels"),
            ("rgb_edges", "Animated RGB edges"),
            ("hover_lift", "3D hover lift"),
            ("gradient_header", "Animated gradient headers"),
        ]):
            var = tk.BooleanVar(value=bool(drip_defaults.get(key, False)))
            self.drip_vars[key] = var
            ttk.Checkbutton(fx, text=label, variable=var, command=self.save_drip_effects).grid(row=idx // 3, column=idx % 3, sticky="w", padx=8, pady=4)
        ttk.Separator(f).pack(fill="x", pady=10)
        nav = ttk.LabelFrame(f, text="Add a custom Steam shortcut button", padding=10)
        nav.pack(fill="x", pady=5)
        navline = ttk.Frame(nav)
        navline.pack(fill="x")
        self.nav_label_var = tk.StringVar(value=self.config_data.get("nav_button_label", "My Shortcut"))
        self.nav_url_var = tk.StringVar(value=self.config_data.get("nav_button_url", "https://store.steampowered.com"))
        ttk.Label(navline, text="Button text").pack(side="left")
        ttk.Entry(navline, textvariable=self.nav_label_var, width=20).pack(side="left", padx=5)
        ttk.Label(navline, text="URL").pack(side="left")
        ttk.Entry(navline, textvariable=self.nav_url_var).pack(side="left", fill="x", expand=True, padx=5)
        ttk.Button(nav, text="Save shortcut button", command=self.save_nav_button).pack(anchor="e", pady=(7, 0))
        ttk.Separator(f).pack(fill="x", pady=10)
        files = ttk.LabelFrame(f, text="Theme backup and sharing", padding=10)
        files.pack(fill="x", pady=5)
        filebar = ttk.Frame(files)
        filebar.pack(fill="x")
        ttk.Button(filebar, text="Export theme", command=self.export_theme).pack(side="left", padx=3)
        ttk.Button(filebar, text="Import theme", command=self.import_theme).pack(side="left", padx=3)
        ttk.Button(filebar, text="Back up Steam settings", command=self.backup_steam).pack(side="left", padx=3)
        ttk.Button(filebar, text="Restore Steam Studio backup", command=self.restore_backup).pack(side="left", padx=3)
        ttk.Label(f, text="Per-game CSS uses Steam app IDs. Custom CSS is injected into Steam's web views and may need selector adjustments after Steam updates.", foreground="#777", wraplength=850).pack(anchor="w", pady=10)

    def apply_preset(self, name):
        presets = {
            "Cyberpunk": {"accent":"#ff2bd6","text":"#f4eaff","muted_text":"#c5a9d7","background_color":"#100b18","panel":"#21112d","card":"#291536","game_tile":"#351545","button":"#4b1760","button_text":"#ffffff","button_hover":"#8c1b91","link":"#ff64dc","border":"#733b83","header":"#ff9bf0","hover":"#492456","navigation":"#1a0e25"},
            "OLED Black": {"accent":"#65d6ff","text":"#ffffff","muted_text":"#b8b8b8","background_color":"#000000","panel":"#090909","card":"#111111","game_tile":"#151515","button":"#202020","button_text":"#ffffff","button_hover":"#303030","link":"#65d6ff","border":"#333333","header":"#ffffff","hover":"#252525","navigation":"#050505"},
            "Arctic": {"accent":"#75d7ff","text":"#eaf8ff","muted_text":"#b4d4e4","background_color":"#101d29","panel":"#193247","card":"#20415a","game_tile":"#28516d","button":"#28617d","button_text":"#ffffff","button_hover":"#388bad","link":"#8be1ff","border":"#47718a","header":"#d9f4ff","hover":"#315b72","navigation":"#142b3c"},
            "Emerald": {"accent":"#55e6a5","text":"#edfff6","muted_text":"#afd9c5","background_color":"#0c1913","panel":"#14291e","card":"#1a3527","game_tile":"#214633","button":"#20583c","button_text":"#ffffff","button_hover":"#2b8055","link":"#70f0b3","border":"#35694e","header":"#c5ffe1","hover":"#28533b","navigation":"#102219"},
            "Sunset": {"accent":"#ff9b62","text":"#fff4eb","muted_text":"#e3c0ad","background_color":"#21120f","panel":"#38201b","card":"#482922","game_tile":"#5b3024","button":"#8b452d","button_text":"#ffffff","button_hover":"#b85e39","link":"#ffb17e","border":"#81513f","header":"#ffe0c9","hover":"#68402e","navigation":"#2d1914"},
            "Classic Steam": {"accent":"#66c0f4","text":"#ffffff","muted_text":"#b8c5d3","background_color":"#171a21","panel":"#202733","card":"#252d3a","game_tile":"#26384b","button":"#2a475e","button_text":"#ffffff","button_hover":"#3b7195","link":"#66c0f4","border":"#3b4655","header":"#dce7f2","hover":"#34475c","navigation":"#18232f"},
        }
        for key, value in presets[name].items():
            self.colors[key] = value
            if key in self.color_labels:
                self.color_labels[key].config(text=value, bg=value, fg=self._contrast(value))
        self._save_settings()
        self.apply_to_steam()

    def save_drip_effects(self):
        self.config_data["drip_effects"] = {key: bool(var.get()) for key, var in self.drip_vars.items()}
        self._save_settings()
        self.apply_to_steam()

    def save_visibility(self):
        self.config_data["hidden_sections"] = {key: bool(var.get()) for key, var in self.hidden_vars.items()}
        self.config_data["startup_animation"] = bool(self.animation_var.get())
        self._save_settings()
        self.apply_to_steam()

    def save_nav_button(self):
        label = self.nav_label_var.get().strip()[:40]
        url = self.nav_url_var.get().strip()
        if not label or not (url.startswith("https://") or url.startswith("http://") or url.startswith("steam://")):
            messagebox.showerror("Invalid shortcut", "Enter button text and a valid https://, http:// or steam:// URL.")
            return
        self.config_data["nav_button_label"] = label
        self.config_data["nav_button_url"] = url
        self._save_settings()
        self.apply_to_steam()

    def open_css_editor(self):
        win = tk.Toplevel(self)
        win.title("Steam Studio — Live CSS")
        win.geometry("850x600")
        editor = tk.Text(win, wrap="none", undo=True, font=("Consolas", 10))
        editor.pack(fill="both", expand=True, padx=10, pady=10)
        editor.insert("1.0", self.config_data.get("custom_css", "/* Add custom CSS rules here */"))
        bar = ttk.Frame(win)
        bar.pack(fill="x", padx=10, pady=(0, 10))
        def save():
            self.config_data["custom_css"] = editor.get("1.0", "end-1c")
            self._save_settings()
            self.apply_to_steam()
        ttk.Button(bar, text="Save and apply CSS", command=save).pack(side="right")

    def open_game_css(self):
        win = tk.Toplevel(self)
        win.title("Steam Studio — Per-game CSS")
        win.geometry("760x500")
        top = ttk.Frame(win, padding=10)
        top.pack(fill="x")
        ttk.Label(top, text="Steam App ID").pack(side="left")
        appid = tk.StringVar()
        ttk.Entry(top, textvariable=appid, width=18).pack(side="left", padx=8)
        editor = tk.Text(win, wrap="none", font=("Consolas", 10))
        editor.pack(fill="both", expand=True, padx=10, pady=5)
        editor.insert("1.0", "/* CSS for this game's page */")
        def save():
            key = appid.get().strip()
            if not key.isdigit():
                messagebox.showerror("Invalid App ID", "Enter a numeric Steam App ID.")
                return
            games = self.config_data.setdefault("per_game_css", {})
            games[key] = editor.get("1.0", "end-1c")
            self._save_settings()
            self.apply_to_steam()
            win.destroy()
        ttk.Button(win, text="Save per-game CSS", command=save).pack(anchor="e", padx=10, pady=10)

    def export_theme(self):
        path = filedialog.asksaveasfilename(title="Export Steam Studio theme", defaultextension=".json", filetypes=[("Theme JSON", "*.json")])
        if not path:
            return
        data = dict(self.config_data)
        data.pop("background", None)
        Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")
        messagebox.showinfo("Theme exported", "Theme exported. Wallpaper media is not included; choose the wallpaper file separately on the other PC.")

    def import_theme(self):
        path = filedialog.askopenfilename(title="Import Steam Studio theme", filetypes=[("Theme JSON", "*.json")])
        if not path:
            return
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Theme file must contain a JSON object.")
            self.config_data.update(data)
            self.colors.update(data.get("colors", {}))
            self.effects.update(data.get("effects", {}))
            self.font_family = data.get("font_family", self.font_family)
            self._save_settings()
            messagebox.showinfo("Theme imported", "Imported theme settings. Reopen Steam Studio to refresh all editor controls, then apply.")
        except Exception as exc:
            messagebox.showerror("Import failed", str(exc))

    def backup_steam(self):
        if not self.steam_path:
            messagebox.showerror("Steam not found", "Locate steam.exe first.")
            return
        source = self.steam_path / "config"
        if not source.exists():
            messagebox.showerror("Steam config not found", "The Steam config folder does not exist.")
            return
        destination = filedialog.askdirectory(title="Choose backup destination")
        if not destination:
            return
        target = Path(destination) / "SteamStudio-SteamConfig-Backup"
        if target.exists():
            target = Path(destination) / ("SteamStudio-SteamConfig-Backup-" + str(os.getpid()))
        shutil.copytree(source, target)
        messagebox.showinfo("Backup complete", "Steam config backup saved to " + str(target))

    def restore_backup(self):
        source = filedialog.askdirectory(title="Select a Steam config backup folder")
        if not source:
            return
        if not self.steam_path:
            messagebox.showerror("Steam not found", "Locate steam.exe first.")
            return
        if not messagebox.askyesno("Restore Steam config", "This replaces Steam's current config folder. Continue?"):
            return
        target = self.steam_path / "config"
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(source, target)
        messagebox.showinfo("Restore complete", "Steam config restored from backup.")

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
        ttk.Label(f, text="Creates a launcher shortcut that starts Steam with port 8080 enabled.", wraplength=700).pack(anchor="w", pady=8)
        ttk.Button(f, text="Create Steam Studio launcher", command=self.create_launcher).pack(anchor="w")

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
