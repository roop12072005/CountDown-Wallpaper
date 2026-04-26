from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from PIL import ImageTk

from main import (
    CONFIG_PATH,
    DEFAULT_ELEMENT_POSITIONS,
    DEFAULT_ELEMENT_SIZES,
    DEFAULT_ELEMENT_VISIBILITY,
    DEFAULT_PANEL_LAYOUT,
    DEFAULT_SUBJECT_LAYOUT,
    THEMES,
    config_from_dict,
    render_wallpaper,
    save_config_data,
    save_export,
    save_wallpaper,
    load_config_data,
    set_windows_wallpaper,
)
from scheduler import install_daily_task, is_task_installed, remove_daily_task, validate_time


class CountdownApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Countdown Wallpaper Maker")
        self.geometry("1120x780")
        self.minsize(980, 720)

        self.preview_image: ImageTk.PhotoImage | None = None
        self.preview_path: Path | None = None

        self.title_var = tk.StringVar()
        self.start_date_var = tk.StringVar()
        self.total_days_var = tk.StringVar()
        self.goal_text_var = tk.StringVar()
        self.theme_var = tk.StringVar()
        self.width_var = tk.StringVar()
        self.height_var = tk.StringVar()
        self.background_image_var = tk.StringVar()
        self.use_background_image_var = tk.BooleanVar()
        self.shuffle_theme_daily_var = tk.BooleanVar()
        self.auto_update_time_var = tk.StringVar()
        self.set_wallpaper_var = tk.BooleanVar()
        self.show_panel_var = tk.BooleanVar()
        self.show_lines_var = tk.BooleanVar()
        self.show_guides_var = tk.BooleanVar(value=True)
        self.use_subject_overlay_var = tk.BooleanVar()
        self.subject_image_var = tk.StringVar()
        self.panel_opacity_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready")

        self.position_vars: dict[str, dict[str, tk.StringVar]] = {}
        self.show_element_vars: dict[str, tk.BooleanVar] = {}
        self.size_vars: dict[str, dict[str, tk.StringVar]] = {}
        self.panel_layout_vars: dict[str, tk.StringVar] = {}
        self.subject_layout_vars: dict[str, tk.StringVar] = {}
        self.reset_positions: dict = {}
        self.reset_sizes: dict = {}
        self.reset_panel_layout: dict = {}
        self.preview_update_job: str | None = None
        self.canvas_state: dict[tk.Canvas, dict] = {}
        self.fullscreen_window: tk.Toplevel | None = None
        self.fullscreen_canvas: tk.Canvas | None = None
        self.dragging_element: str | None = None
        self.dragging_mode: str | None = None
        self.resize_start: dict | None = None
        self.selected_element: str | None = None
        self.loading = True

        self._build_layout()
        self._load_config_into_form()
        self._register_live_updates()
        self.loading = False

    def _build_layout(self) -> None:
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        settings = ttk.Frame(self, padding=16)
        settings.grid(row=0, column=0, sticky="ns")

        preview = ttk.Frame(self, padding=(0, 16, 16, 16))
        preview.grid(row=0, column=1, sticky="nsew")
        preview.columnconfigure(0, weight=1)
        preview.rowconfigure(1, weight=1)

        ttk.Label(settings, text="Settings", font=("Segoe UI", 18, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 12))

        notebook = ttk.Notebook(settings)
        notebook.grid(row=1, column=0, sticky="nsew")

        basic_tab = ttk.Frame(notebook, padding=12)
        design_tab = ttk.Frame(notebook, padding=12)
        layout_tab = ttk.Frame(notebook, padding=12)
        notebook.add(basic_tab, text="Basic")
        notebook.add(design_tab, text="Design")
        notebook.add(layout_tab, text="Layout")

        self._build_basic_tab(basic_tab)
        self._build_design_tab(design_tab)
        self._build_layout_tab(layout_tab)

        action_frame = ttk.Frame(settings)
        action_frame.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        action_frame.columnconfigure(0, weight=1)
        action_frame.columnconfigure(1, weight=1)

        ttk.Button(action_frame, text="Save Settings", command=self.save_settings).grid(row=0, column=0, columnspan=2, sticky="ew", pady=3)
        ttk.Button(action_frame, text="Generate Preview", command=self.generate_preview).grid(row=1, column=0, columnspan=2, sticky="ew", pady=3)
        ttk.Button(action_frame, text="Create Wallpaper", command=self.create_wallpaper).grid(row=2, column=0, columnspan=2, sticky="ew", pady=3)
        ttk.Button(action_frame, text="Export Image", command=self.export_wallpaper).grid(row=3, column=0, columnspan=2, sticky="ew", pady=3)
        ttk.Button(action_frame, text="Enable Daily Update", command=self.enable_daily_update).grid(row=4, column=0, columnspan=2, sticky="ew", pady=(12, 3))
        ttk.Button(action_frame, text="Disable", command=self.disable_daily_update).grid(row=5, column=0, sticky="ew", padx=(0, 4), pady=3)
        ttk.Button(action_frame, text="Status", command=self.check_daily_update).grid(row=5, column=1, sticky="ew", padx=(4, 0), pady=3)

        ttk.Label(settings, textvariable=self.status_var, wraplength=300).grid(row=3, column=0, sticky="w", pady=(12, 0))

        ttk.Label(preview, text="Preview", font=("Segoe UI", 18, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 12))
        self.preview_canvas = tk.Canvas(preview, bg="#111111", highlightthickness=0, cursor="crosshair")
        self.preview_canvas.grid(row=1, column=0, sticky="nsew")
        self.preview_canvas.bind("<ButtonPress-1>", self.start_drag)
        self.preview_canvas.bind("<B1-Motion>", self.drag_element)
        self.preview_canvas.bind("<ButtonRelease-1>", self.end_drag)
        self.preview_canvas.bind("<Configure>", lambda _event: self._schedule_preview())
        ttk.Button(preview, text="Fullscreen Preview", command=self.open_fullscreen_preview).grid(row=2, column=0, sticky="e", pady=(10, 0))

    def _build_basic_tab(self, parent: ttk.Frame) -> None:
        self._add_entry(parent, "Title", self.title_var, 0)
        self._add_entry(parent, "Start date", self.start_date_var, 1)
        self._add_entry(parent, "Total days", self.total_days_var, 2)
        self._add_entry(parent, "Goal text", self.goal_text_var, 3)

        ttk.Label(parent, text="Theme").grid(row=4, column=0, sticky="w", pady=7)
        theme_box = ttk.Combobox(parent, textvariable=self.theme_var, values=sorted(THEMES), state="readonly", width=24)
        theme_box.grid(row=4, column=1, sticky="ew", pady=7)

        self._add_entry(parent, "Width", self.width_var, 5)
        self._add_entry(parent, "Height", self.height_var, 6)
        self._add_entry(parent, "Daily time", self.auto_update_time_var, 7)
        ttk.Checkbutton(parent, text="Set as desktop wallpaper", variable=self.set_wallpaper_var).grid(
            row=8, column=0, columnspan=2, sticky="w", pady=(10, 0)
        )
        ttk.Checkbutton(parent, text="Shuffle theme daily", variable=self.shuffle_theme_daily_var).grid(
            row=9, column=0, columnspan=2, sticky="w", pady=(8, 0)
        )

    def _build_design_tab(self, parent: ttk.Frame) -> None:
        ttk.Checkbutton(parent, text="Use background image", variable=self.use_background_image_var).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 8)
        )

        background_frame = ttk.Frame(parent)
        background_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=4)
        background_frame.columnconfigure(0, weight=1)
        ttk.Entry(background_frame, textvariable=self.background_image_var, width=20).grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ttk.Button(background_frame, text="Browse", command=self.choose_background_image).grid(row=0, column=1)

        ttk.Separator(parent).grid(row=2, column=0, columnspan=2, sticky="ew", pady=12)
        ttk.Checkbutton(parent, text="Show text box", variable=self.show_panel_var).grid(row=3, column=0, columnspan=2, sticky="w", pady=6)
        ttk.Checkbutton(parent, text="Show background lines", variable=self.show_lines_var).grid(row=4, column=0, columnspan=2, sticky="w", pady=6)
        ttk.Checkbutton(parent, text="Show alignment guides", variable=self.show_guides_var).grid(row=5, column=0, columnspan=2, sticky="w", pady=6)
        ttk.Checkbutton(parent, text="Subject overlay", variable=self.use_subject_overlay_var).grid(row=6, column=0, columnspan=2, sticky="w", pady=6)
        subject_frame = ttk.Frame(parent)
        subject_frame.grid(row=7, column=0, columnspan=2, sticky="ew", pady=4)
        subject_frame.columnconfigure(0, weight=1)
        ttk.Entry(subject_frame, textvariable=self.subject_image_var, width=20).grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ttk.Button(subject_frame, text="Browse", command=self.choose_subject_image).grid(row=0, column=1)

        row = 8
        for key, label in {"x": "Subject X %", "y": "Subject Y %", "width": "Subject Width %"}.items():
            self.subject_layout_vars[key] = tk.StringVar()
            self._add_entry(parent, label, self.subject_layout_vars[key], row)
            row += 1
        self._add_entry(parent, "Box opacity %", self.panel_opacity_var, row)

    def _build_layout_tab(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="Drag elements on the preview, or fine-tune here.").grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, 10)
        )
        ttk.Label(parent, text="Element").grid(row=1, column=0, sticky="w")
        ttk.Label(parent, text="Show").grid(row=1, column=1, sticky="w")
        ttk.Label(parent, text="X %").grid(row=1, column=2, sticky="w")
        ttk.Label(parent, text="Y %").grid(row=1, column=3, sticky="w")
        ttk.Label(parent, text="Size %").grid(row=1, column=4, sticky="w")

        row = 2
        for name in DEFAULT_ELEMENT_POSITIONS:
            self.position_vars[name] = {"x": tk.StringVar(), "y": tk.StringVar()}
            self.show_element_vars[name] = tk.BooleanVar()
            self.size_vars[name] = {"scale": tk.StringVar()}
            ttk.Label(parent, text=name.replace("_", " ").title()).grid(row=row, column=0, sticky="w", pady=4)
            ttk.Checkbutton(parent, variable=self.show_element_vars[name]).grid(row=row, column=1, sticky="w", pady=4)
            ttk.Entry(parent, textvariable=self.position_vars[name]["x"], width=8).grid(row=row, column=2, sticky="w", padx=(0, 8), pady=4)
            ttk.Entry(parent, textvariable=self.position_vars[name]["y"], width=8).grid(row=row, column=3, sticky="w", pady=4)
            if name == "progress_bar":
                self.size_vars[name] = {"width": tk.StringVar(), "height": tk.StringVar()}
                size_frame = ttk.Frame(parent)
                size_frame.grid(row=row, column=4, sticky="w", pady=4)
                ttk.Entry(size_frame, textvariable=self.size_vars[name]["width"], width=6).grid(row=0, column=0, padx=(0, 4))
                ttk.Entry(size_frame, textvariable=self.size_vars[name]["height"], width=6).grid(row=0, column=1)
            else:
                ttk.Entry(parent, textvariable=self.size_vars[name]["scale"], width=8).grid(row=row, column=4, sticky="w", pady=4)
            ttk.Button(parent, text="Reset", command=lambda item=name: self.reset_element(item)).grid(row=row, column=5, sticky="w", padx=(8, 0), pady=4)
            row += 1

        ttk.Separator(parent).grid(row=row, column=0, columnspan=6, sticky="ew", pady=12)
        row += 1
        ttk.Label(parent, text="Text box layout").grid(row=row, column=0, columnspan=6, sticky="w", pady=(0, 8))
        row += 1

        labels = {"x": "Box X %", "y": "Box Y %", "width": "Box Width %", "height": "Box Height %"}
        for key, label in labels.items():
            self.panel_layout_vars[key] = tk.StringVar()
            ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=4)
            ttk.Entry(parent, textvariable=self.panel_layout_vars[key], width=8).grid(row=row, column=1, sticky="w", pady=4)
            row += 1
        ttk.Button(parent, text="Reset Text Box", command=self.reset_panel).grid(row=row, column=0, columnspan=2, sticky="ew", pady=(8, 0))

    def _add_entry(self, parent: ttk.Frame, label: str, variable: tk.StringVar, row: int) -> None:
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=7)
        ttk.Entry(parent, textvariable=variable, width=28).grid(row=row, column=1, sticky="ew", pady=7)

    def _load_config_into_form(self) -> None:
        data = load_config_data()
        self.title_var.set(data.get("title", "COUNTDOWN"))
        self.start_date_var.set(data.get("start_date", "2026-01-01"))
        self.total_days_var.set(str(data.get("total_days", 100)))
        self.goal_text_var.set(data.get("goal_text", "Keep going."))
        self.theme_var.set(data.get("theme", "focus"))
        self.width_var.set(str(data.get("width", 1920)))
        self.height_var.set(str(data.get("height", 1080)))
        self.background_image_var.set(data.get("background_image", ""))
        self.use_background_image_var.set(bool(data.get("use_background_image", False)))
        self.shuffle_theme_daily_var.set(bool(data.get("shuffle_theme_daily", False)))
        self.auto_update_time_var.set(data.get("auto_update_time", "08:00"))
        self.set_wallpaper_var.set(bool(data.get("set_wallpaper", True)))
        self.show_panel_var.set(bool(data.get("show_panel", True)))
        self.show_lines_var.set(bool(data.get("show_lines", True)))
        self.use_subject_overlay_var.set(bool(data.get("use_subject_overlay", False)))
        self.subject_image_var.set(data.get("subject_image", ""))
        self.panel_opacity_var.set(str(data.get("panel_opacity", 92)))

        positions = data.get("element_positions", {})
        visibility = data.get("show_elements", {})
        sizes = data.get("element_sizes", {})
        for name, defaults in DEFAULT_ELEMENT_POSITIONS.items():
            item = positions.get(name, {})
            self.position_vars[name]["x"].set(str(item.get("x", defaults["x"])))
            self.position_vars[name]["y"].set(str(item.get("y", defaults["y"])))
            self.show_element_vars[name].set(bool(visibility.get(name, DEFAULT_ELEMENT_VISIBILITY[name])))
            size_item = sizes.get(name, {})
            for key, default_value in DEFAULT_ELEMENT_SIZES[name].items():
                self.size_vars[name][key].set(str(size_item.get(key, default_value)))

        panel_layout = data.get("panel_layout", {})
        for key, value in DEFAULT_PANEL_LAYOUT.items():
            self.panel_layout_vars[key].set(str(panel_layout.get(key, value)))

        subject_layout = data.get("subject_layout", {})
        for key, value in DEFAULT_SUBJECT_LAYOUT.items():
            self.subject_layout_vars[key].set(str(subject_layout.get(key, value)))

        self.reset_positions = self._position_data()
        self.reset_sizes = self._size_data()
        self.reset_panel_layout = self._panel_layout_data()

        self.generate_preview(silent=True)

    def _form_data(self) -> dict:
        return {
            "title": self.title_var.get().strip() or "COUNTDOWN",
            "start_date": self.start_date_var.get().strip(),
            "total_days": int(self.total_days_var.get().strip()),
            "goal_text": self.goal_text_var.get().strip() or "Keep going.",
            "theme": self.theme_var.get(),
            "width": int(self.width_var.get().strip()),
            "height": int(self.height_var.get().strip()),
            "font": "font.ttf",
            "output_name": "wallpaper",
            "set_wallpaper": self.set_wallpaper_var.get(),
            "auto_update_time": self.auto_update_time_var.get().strip() or "08:00",
            "background_image": self.background_image_var.get().strip(),
            "use_background_image": self.use_background_image_var.get(),
            "shuffle_theme_daily": self.shuffle_theme_daily_var.get(),
            "show_panel": self.show_panel_var.get(),
            "panel_opacity": int(self.panel_opacity_var.get().strip()),
            "show_lines": self.show_lines_var.get(),
            "use_subject_overlay": self.use_subject_overlay_var.get(),
            "subject_image": self.subject_image_var.get().strip(),
            "subject_layout": self._subject_layout_data(),
            "show_elements": self._visibility_data(),
            "element_positions": self._position_data(),
            "element_sizes": self._size_data(),
            "panel_layout": self._panel_layout_data(),
        }

    def _position_data(self) -> dict:
        return {
            name: {
                "x": float(values["x"].get().strip()),
                "y": float(values["y"].get().strip()),
            }
            for name, values in self.position_vars.items()
        }

    def _panel_layout_data(self) -> dict:
        return {key: float(value.get().strip()) for key, value in self.panel_layout_vars.items()}

    def _subject_layout_data(self) -> dict:
        return {key: float(value.get().strip()) for key, value in self.subject_layout_vars.items()}

    def _visibility_data(self) -> dict:
        return {name: value.get() for name, value in self.show_element_vars.items()}

    def _size_data(self) -> dict:
        return {
            name: {key: float(value.get().strip()) for key, value in values.items()}
            for name, values in self.size_vars.items()
        }

    def _validated_config(self):
        data = self._form_data()
        data["auto_update_time"] = validate_time(data["auto_update_time"])
        return data, config_from_dict(data)

    def save_settings(self) -> None:
        try:
            data, _ = self._validated_config()
            save_config_data(data)
        except Exception as error:
            messagebox.showerror("Could not save settings", str(error))
            return

        self.status_var.set(f"Saved settings to {CONFIG_PATH.name}")

    def generate_preview(self, silent: bool = False) -> None:
        try:
            _, config = self._validated_config()
            image, stats = render_wallpaper(config)
        except Exception as error:
            if silent:
                self.status_var.set(f"Preview waiting: {error}")
            else:
                messagebox.showerror("Could not generate preview", str(error))
            return

        self.display_preview_on_canvas(self.preview_canvas, image)
        if self.fullscreen_canvas is not None and self.fullscreen_canvas.winfo_exists():
            self.display_preview_on_canvas(self.fullscreen_canvas, image)
        self.status_var.set(f"Preview: {stats['remaining_days']} days left, {stats['percent']}% complete")

    def create_wallpaper(self) -> None:
        try:
            data, config = self._validated_config()
            save_config_data(data)
            image, stats = render_wallpaper(config)
            self.preview_path = save_wallpaper(image, config.output_name)
            if config.set_wallpaper:
                set_windows_wallpaper(self.preview_path)
        except Exception as error:
            messagebox.showerror("Could not create wallpaper", str(error))
            return

        action = "created and set" if config.set_wallpaper else "created"
        self.status_var.set(f"Wallpaper {action}: {stats['remaining_days']} days left")
        self.generate_preview(silent=True)

    def enable_daily_update(self) -> None:
        try:
            data, _ = self._validated_config()
            save_config_data(data)
            result = install_daily_task(data["auto_update_time"])
        except Exception as error:
            messagebox.showerror("Could not enable daily update", str(error))
            return

        if result.returncode != 0:
            messagebox.showerror("Could not enable daily update", (result.stderr or result.stdout).strip())
            return

        self.status_var.set(f"Daily update enabled at {data['auto_update_time']}")

    def disable_daily_update(self) -> None:
        result = remove_daily_task()
        if result.returncode not in (0, 1):
            messagebox.showerror("Could not disable daily update", (result.stderr or result.stdout).strip())
            return

        self.status_var.set("Daily update disabled")

    def check_daily_update(self) -> None:
        message = "Daily update is enabled" if is_task_installed() else "Daily update is not enabled"
        self.status_var.set(message)

    def choose_background_image(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Choose background image",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.webp"),
                ("All files", "*.*"),
            ],
        )
        if not file_path:
            return

        self.background_image_var.set(file_path)
        self.use_background_image_var.set(True)
        self.generate_preview(silent=True)

    def choose_subject_image(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Choose subject overlay image",
            filetypes=[
                ("Transparent PNG/WebP", "*.png *.webp"),
                ("Image files", "*.jpg *.jpeg *.png *.bmp *.webp"),
                ("All files", "*.*"),
            ],
        )
        if not file_path:
            return

        self.subject_image_var.set(file_path)
        self.use_subject_overlay_var.set(True)
        self.generate_preview(silent=True)

    def export_wallpaper(self) -> None:
        try:
            data, config = self._validated_config()
            save_config_data(data)
            image, stats = render_wallpaper(config)
        except Exception as error:
            messagebox.showerror("Could not export wallpaper", str(error))
            return

        export_path = filedialog.asksaveasfilename(
            title="Export wallpaper image",
            defaultextension=".jpg",
            filetypes=[
                ("JPEG image", "*.jpg"),
                ("PNG image", "*.png"),
            ],
            initialfile=f"{config.output_name}_export.jpg",
        )
        if not export_path:
            return

        try:
            save_export(image, Path(export_path))
        except Exception as error:
            messagebox.showerror("Could not export wallpaper", str(error))
            return

        self.status_var.set(f"Exported image: {stats['remaining_days']} days left")

    def display_preview_on_canvas(self, canvas: tk.Canvas, source_image) -> None:
        canvas_width = max(canvas.winfo_width(), 680)
        canvas_height = max(canvas.winfo_height(), 400)
        image = source_image.copy()
        image.thumbnail((canvas_width - 20, canvas_height - 20))
        photo = ImageTk.PhotoImage(image)
        origin = ((canvas_width - image.width) // 2, (canvas_height - image.height) // 2)

        canvas.delete("all")
        canvas.create_image(origin[0], origin[1], image=photo, anchor="nw", tags=("wallpaper",))
        canvas.image_ref = photo
        self.canvas_state[canvas] = {
            "origin": origin,
            "size": image.size,
        }
        self.draw_alignment_guides(canvas)
        self.draw_drag_handles(canvas)

    def _register_live_updates(self) -> None:
        watched = [
            self.title_var,
            self.start_date_var,
            self.total_days_var,
            self.goal_text_var,
            self.theme_var,
            self.width_var,
            self.height_var,
            self.background_image_var,
            self.use_background_image_var,
            self.shuffle_theme_daily_var,
            self.auto_update_time_var,
            self.set_wallpaper_var,
            self.show_panel_var,
            self.show_lines_var,
            self.show_guides_var,
            self.use_subject_overlay_var,
            self.subject_image_var,
            self.panel_opacity_var,
        ]
        watched.extend(value for pair in self.position_vars.values() for value in pair.values())
        watched.extend(self.show_element_vars.values())
        watched.extend(value for item in self.size_vars.values() for value in item.values())
        watched.extend(self.panel_layout_vars.values())
        watched.extend(self.subject_layout_vars.values())

        for variable in watched:
            variable.trace_add("write", lambda *_args: self._schedule_preview())

    def _schedule_preview(self) -> None:
        if self.loading:
            return
        if self.preview_update_job is not None:
            self.after_cancel(self.preview_update_job)
        self.preview_update_job = self.after(250, self._run_scheduled_preview)

    def _run_scheduled_preview(self) -> None:
        self.preview_update_job = None
        self.generate_preview(silent=True)

    def draw_drag_handles(self, canvas: tk.Canvas) -> None:
        state = self.canvas_state.get(canvas)
        if not state:
            return
        ox, oy = state["origin"]
        display_width, display_height = state["size"]
        if display_width == 0 or display_height == 0:
            return

        if self.show_panel_var.get():
            panel = self._panel_layout_data()
            x = ox + display_width * panel["x"] / 100
            y = oy + display_height * panel["y"] / 100
            self.draw_handle(canvas, x, y, "panel", "box")

        for name, values in self.position_vars.items():
            if not self.show_element_vars[name].get():
                continue
            x = ox + display_width * float(values["x"].get() or 0) / 100
            y = oy + display_height * float(values["y"].get() or 0) / 100
            self.draw_handle(canvas, x, y, name, name.replace("_", " "))
            if name == self.selected_element:
                self.draw_resize_box(canvas, name, x, y)

    def draw_alignment_guides(self, canvas: tk.Canvas) -> None:
        if not self.show_guides_var.get():
            return

        state = self.canvas_state.get(canvas)
        if not state:
            return
        ox, oy = state["origin"]
        display_width, display_height = state["size"]
        cx = ox + display_width / 2
        cy = oy + display_height / 2

        self.guide_line(canvas, cx, oy, cx, oy + display_height, "center x")
        self.guide_line(canvas, ox, cy, ox + display_width, cy, "center y")

        if self.selected_element and self.selected_element != "panel":
            pos = self.position_vars[self.selected_element]
            sx = ox + display_width * float(pos["x"].get() or 0) / 100
            sy = oy + display_height * float(pos["y"].get() or 0) / 100
            self.guide_line(canvas, sx, oy, sx, oy + display_height, "element x", active=True)
            self.guide_line(canvas, ox, sy, ox + display_width, sy, "element y", active=True)
        elif self.selected_element == "panel":
            panel = self._panel_layout_data()
            sx = ox + display_width * panel["x"] / 100
            sy = oy + display_height * panel["y"] / 100
            self.guide_line(canvas, sx, oy, sx, oy + display_height, "box x", active=True)
            self.guide_line(canvas, ox, sy, ox + display_width, sy, "box y", active=True)

    def guide_line(self, canvas: tk.Canvas, x1: float, y1: float, x2: float, y2: float, label: str, active: bool = False) -> None:
        color = "#22d3ee" if active else "#ffffff"
        stipple = "" if active else "gray50"
        canvas.create_line(x1, y1, x2, y2, fill=color, dash=(6, 5), width=2 if active else 1, tags=("guide",), stipple=stipple)
        canvas.create_text(x1 + 8, y1 + 16, text=label, fill=color, anchor="w", font=("Segoe UI", 9), tags=("guide",))

    def draw_handle(self, canvas: tk.Canvas, x: float, y: float, name: str, label: str) -> None:
        selected = name == self.selected_element
        fill = "#22d3ee" if selected else "#111827"
        outline = "#ffffff" if selected else "#ffd24a"
        text_fill = "#ffffff" if selected else "#ffe58a"
        radius = 10 if selected else 8
        tag = ("handle", name)
        canvas.create_oval(x - radius, y - radius, x + radius, y + radius, fill=fill, outline=outline, width=2, tags=tag)
        canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=outline, outline="", tags=tag)
        label_id = canvas.create_text(x + 14, y, text=label, fill=text_fill, anchor="w", font=("Segoe UI", 10, "bold"), tags=tag)
        box = canvas.bbox(label_id)
        if box:
            bg = canvas.create_rectangle(box[0] - 4, box[1] - 2, box[2] + 4, box[3] + 2, fill="#111827", outline=outline, tags=tag)
            canvas.tag_lower(bg, label_id)

    def draw_resize_box(self, canvas: tk.Canvas, name: str, x: float, y: float) -> None:
        width, height = self.element_display_size(canvas, name)
        left = x - width / 2
        top = y - height / 2
        right = x + width / 2
        bottom = y + height / 2
        canvas.create_rectangle(left, top, right, bottom, outline="#22d3ee", dash=(4, 3), width=2, tags=("handle", name))

        for corner, hx, hy in (
            ("nw", left, top),
            ("ne", right, top),
            ("sw", left, bottom),
            ("se", right, bottom),
        ):
            canvas.create_rectangle(
                hx - 6,
                hy - 6,
                hx + 6,
                hy + 6,
                fill="#ffffff",
                outline="#22d3ee",
                width=2,
                tags=("handle", f"resize:{name}:{corner}"),
            )

    def element_display_size(self, canvas: tk.Canvas, name: str) -> tuple[float, float]:
        state = self.canvas_state.get(canvas)
        if not state:
            return 80, 40

        display_width, display_height = state["size"]
        if name == "progress_bar":
            width = display_width * 0.45 * (float(self.size_vars[name]["width"].get() or 100) / 100)
            height = max(12, display_height * 0.02 * (float(self.size_vars[name]["height"].get() or 100) / 100))
            return width, height

        base = {
            "title": (0.22, 0.06),
            "number": (0.16, 0.18),
            "subtitle": (0.15, 0.05),
            "percent": (0.20, 0.05),
            "goal": (0.34, 0.07),
        }.get(name, (0.18, 0.06))
        scale = float(self.size_vars[name]["scale"].get() or 100) / 100
        return display_width * base[0] * scale, display_height * base[1] * scale

    def start_drag(self, event) -> None:
        resize_target = self.resize_handle_at(event.widget, event.x, event.y)
        if resize_target:
            name, corner = resize_target
            self.dragging_element = name
            self.dragging_mode = "resize"
            self.selected_element = name
            self.resize_start = self.resize_snapshot(event.widget, name, corner, event.x, event.y)
            self.redraw_handles_only(event.widget)
            return

        self.dragging_element = self.element_at(event.widget, event.x, event.y)
        self.dragging_mode = "move" if self.dragging_element else None
        self.selected_element = self.dragging_element
        self.redraw_handles_only(event.widget)

    def drag_element(self, event) -> None:
        if self.dragging_element is None:
            return

        if self.dragging_mode == "resize":
            self.resize_element(event)
            self.redraw_handles_only(event.widget)
            return

        state = self.canvas_state.get(event.widget)
        if not state:
            return
        ox, oy = state["origin"]
        display_width, display_height = state["size"]
        if display_width == 0 or display_height == 0:
            return

        x_percent = self.snap_percent(max(0, min(100, ((event.x - ox) / display_width) * 100)))
        y_percent = self.snap_percent(max(0, min(100, ((event.y - oy) / display_height) * 100)))

        if self.dragging_element == "panel":
            self.panel_layout_vars["x"].set(f"{x_percent:.1f}")
            self.panel_layout_vars["y"].set(f"{y_percent:.1f}")
        else:
            self.position_vars[self.dragging_element]["x"].set(f"{x_percent:.1f}")
            self.position_vars[self.dragging_element]["y"].set(f"{y_percent:.1f}")
        self.redraw_handles_only(event.widget)

    def end_drag(self, _event) -> None:
        self.dragging_element = None
        self.dragging_mode = None
        self.resize_start = None

    def element_at(self, canvas: tk.Canvas, x: int, y: int) -> str | None:
        candidates: list[tuple[float, str]] = []
        state = self.canvas_state.get(canvas)
        if not state:
            return None
        ox, oy = state["origin"]
        display_width, display_height = state["size"]
        if display_width == 0 or display_height == 0:
            return None

        if self.show_panel_var.get():
            panel = self._panel_layout_data()
            px = ox + display_width * panel["x"] / 100
            py = oy + display_height * panel["y"] / 100
            candidates.append(((x - px) ** 2 + (y - py) ** 2, "panel"))

        for name, values in self.position_vars.items():
            if not self.show_element_vars[name].get():
                continue
            px = ox + display_width * float(values["x"].get() or 0) / 100
            py = oy + display_height * float(values["y"].get() or 0) / 100
            candidates.append(((x - px) ** 2 + (y - py) ** 2, name))

        if not candidates:
            return None

        distance, name = min(candidates)
        return name if distance <= 70**2 else None

    def redraw_handles_only(self, canvas: tk.Canvas) -> None:
        canvas.delete("handle")
        canvas.delete("guide")
        self.draw_alignment_guides(canvas)
        self.draw_drag_handles(canvas)

    def resize_handle_at(self, canvas: tk.Canvas, x: int, y: int) -> tuple[str, str] | None:
        state = self.canvas_state.get(canvas)
        if not state:
            return None
        ox, oy = state["origin"]
        display_width, display_height = state["size"]

        for name, values in self.position_vars.items():
            if not self.show_element_vars[name].get():
                continue
            center_x = ox + display_width * float(values["x"].get() or 0) / 100
            center_y = oy + display_height * float(values["y"].get() or 0) / 100
            width, height = self.element_display_size(canvas, name)
            points = {
                "nw": (center_x - width / 2, center_y - height / 2),
                "ne": (center_x + width / 2, center_y - height / 2),
                "sw": (center_x - width / 2, center_y + height / 2),
                "se": (center_x + width / 2, center_y + height / 2),
            }
            for corner, (px, py) in points.items():
                if abs(x - px) <= 14 and abs(y - py) <= 14:
                    return name, corner
        return None

    def resize_snapshot(self, canvas: tk.Canvas, name: str, corner: str, x: int, y: int) -> dict:
        state = self.canvas_state[canvas]
        ox, oy = state["origin"]
        display_width, display_height = state["size"]
        center_x = ox + display_width * float(self.position_vars[name]["x"].get() or 0) / 100
        center_y = oy + display_height * float(self.position_vars[name]["y"].get() or 0) / 100
        return {
            "canvas": canvas,
            "name": name,
            "corner": corner,
            "center_x": center_x,
            "center_y": center_y,
            "start_distance": max(10, ((x - center_x) ** 2 + (y - center_y) ** 2) ** 0.5),
            "start_size": self._size_data()[name],
        }

    def resize_element(self, event) -> None:
        if not self.resize_start:
            return

        name = self.resize_start["name"]
        center_x = self.resize_start["center_x"]
        center_y = self.resize_start["center_y"]
        distance = max(10, ((event.x - center_x) ** 2 + (event.y - center_y) ** 2) ** 0.5)
        ratio = max(0.2, min(3.0, distance / self.resize_start["start_distance"]))
        start_size = self.resize_start["start_size"]

        if name == "progress_bar":
            self.size_vars[name]["width"].set(f"{max(10, min(300, start_size['width'] * ratio)):.1f}")
            self.size_vars[name]["height"].set(f"{max(10, min(300, start_size['height'] * ratio)):.1f}")
        else:
            self.size_vars[name]["scale"].set(f"{max(10, min(300, start_size['scale'] * ratio)):.1f}")

    def snap_percent(self, value: float) -> float:
        for target in (25, 33.3, 50, 66.7, 75):
            if abs(value - target) <= 1.0:
                return target
        return value

    def reset_element(self, name: str) -> None:
        position = self.reset_positions.get(name, DEFAULT_ELEMENT_POSITIONS[name])
        self.position_vars[name]["x"].set(str(position["x"]))
        self.position_vars[name]["y"].set(str(position["y"]))
        size = self.reset_sizes.get(name, DEFAULT_ELEMENT_SIZES[name])
        for key, value in size.items():
            self.size_vars[name][key].set(str(value))
        self.selected_element = name
        self._schedule_preview()

    def reset_panel(self) -> None:
        panel = self.reset_panel_layout or DEFAULT_PANEL_LAYOUT
        for key, value in panel.items():
            self.panel_layout_vars[key].set(str(value))
        self.selected_element = "panel"
        self._schedule_preview()

    def open_fullscreen_preview(self) -> None:
        if self.fullscreen_window is not None and self.fullscreen_window.winfo_exists():
            self.fullscreen_window.lift()
            return

        window = tk.Toplevel(self)
        window.title("Fullscreen Preview")
        window.attributes("-fullscreen", True)
        window.configure(bg="#111111")
        window.rowconfigure(0, weight=1)
        window.columnconfigure(0, weight=1)

        canvas = tk.Canvas(window, bg="#111111", highlightthickness=0, cursor="crosshair")
        canvas.grid(row=0, column=0, sticky="nsew")
        canvas.bind("<ButtonPress-1>", self.start_drag)
        canvas.bind("<B1-Motion>", self.drag_element)
        canvas.bind("<ButtonRelease-1>", self.end_drag)
        canvas.bind("<Configure>", lambda _event: self._schedule_preview())
        window.bind("<Escape>", lambda _event: self.close_fullscreen_preview())

        close_button = ttk.Button(window, text="Exit Fullscreen", command=self.close_fullscreen_preview)
        close_button.place(relx=1.0, rely=0.0, anchor="ne", x=-18, y=18)

        self.fullscreen_window = window
        self.fullscreen_canvas = canvas
        window.protocol("WM_DELETE_WINDOW", self.close_fullscreen_preview)
        self.generate_preview(silent=True)

    def close_fullscreen_preview(self) -> None:
        if self.fullscreen_window is not None and self.fullscreen_window.winfo_exists():
            self.fullscreen_window.destroy()
        self.fullscreen_window = None
        self.fullscreen_canvas = None


if __name__ == "__main__":
    app = CountdownApp()
    app.mainloop()
