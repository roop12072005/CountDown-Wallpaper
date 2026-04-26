from __future__ import annotations

import argparse
import ctypes
import json
import random
import time
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"

DEFAULT_ELEMENT_POSITIONS = {
    "title": {"x": 50, "y": 27},
    "number": {"x": 50, "y": 36},
    "subtitle": {"x": 50, "y": 51},
    "progress_bar": {"x": 50, "y": 61},
    "percent": {"x": 50, "y": 66},
    "goal": {"x": 50, "y": 73},
}

DEFAULT_ELEMENT_VISIBILITY = {
    "title": True,
    "number": True,
    "subtitle": True,
    "progress_bar": True,
    "percent": True,
    "goal": True,
}

DEFAULT_ELEMENT_SIZES = {
    "title": {"scale": 100},
    "number": {"scale": 100},
    "subtitle": {"scale": 100},
    "progress_bar": {"width": 100, "height": 100},
    "percent": {"scale": 100},
    "goal": {"scale": 100},
}

DEFAULT_PANEL_LAYOUT = {"x": 50, "y": 52, "width": 62, "height": 59}
DEFAULT_SUBJECT_LAYOUT = {"x": 50, "y": 50, "width": 35}


THEMES = {
    "focus": {
        "top": (13, 18, 34),
        "bottom": (82, 103, 160),
        "early": (0, 200, 120),
        "middle": (255, 170, 0),
        "late": (255, 78, 72),
        "text": (220, 220, 220),
        "muted": (175, 180, 190),
        "bar_bg": (55, 58, 68),
        "shadow": (0, 0, 0),
        "panel": (10, 14, 27),
        "line": (120, 140, 200),
    },
    "midnight": {
        "top": (5, 8, 18),
        "bottom": (30, 43, 78),
        "early": (89, 220, 180),
        "middle": (255, 209, 102),
        "late": (255, 89, 94),
        "text": (232, 235, 242),
        "muted": (170, 178, 196),
        "bar_bg": (45, 50, 64),
        "shadow": (0, 0, 0),
        "panel": (8, 11, 24),
        "line": (96, 126, 186),
    },
    "clean": {
        "top": (235, 238, 245),
        "bottom": (190, 204, 225),
        "early": (25, 135, 84),
        "middle": (214, 127, 0),
        "late": (210, 50, 58),
        "text": (40, 45, 55),
        "muted": (70, 78, 92),
        "bar_bg": (160, 166, 178),
        "shadow": (255, 255, 255),
        "panel": (244, 246, 250),
        "line": (112, 126, 148),
    },
    "sunrise": {
        "top": (32, 38, 70),
        "bottom": (247, 170, 118),
        "early": (69, 214, 150),
        "middle": (255, 196, 87),
        "late": (226, 77, 87),
        "text": (255, 244, 226),
        "muted": (245, 207, 170),
        "bar_bg": (103, 78, 88),
        "shadow": (38, 25, 38),
        "panel": (50, 43, 68),
        "line": (255, 214, 150),
    },
    "forest": {
        "top": (9, 30, 28),
        "bottom": (52, 104, 86),
        "early": (114, 220, 155),
        "middle": (234, 190, 92),
        "late": (232, 93, 82),
        "text": (231, 240, 226),
        "muted": (170, 198, 178),
        "bar_bg": (42, 70, 61),
        "shadow": (0, 18, 14),
        "panel": (14, 43, 38),
        "line": (130, 192, 148),
    },
    "ember": {
        "top": (22, 18, 19),
        "bottom": (94, 48, 39),
        "early": (85, 205, 140),
        "middle": (255, 178, 74),
        "late": (255, 82, 70),
        "text": (250, 235, 214),
        "muted": (210, 168, 136),
        "bar_bg": (82, 62, 57),
        "shadow": (0, 0, 0),
        "panel": (40, 30, 30),
        "line": (255, 155, 86),
    },
    "paper": {
        "top": (245, 243, 236),
        "bottom": (222, 232, 229),
        "early": (45, 145, 111),
        "middle": (194, 135, 39),
        "late": (196, 74, 74),
        "text": (42, 47, 55),
        "muted": (89, 98, 107),
        "bar_bg": (185, 188, 184),
        "shadow": (255, 255, 255),
        "panel": (255, 252, 242),
        "line": (96, 124, 116),
    },
    "neon": {
        "top": (10, 10, 22),
        "bottom": (34, 24, 58),
        "early": (27, 221, 196),
        "middle": (255, 204, 77),
        "late": (255, 64, 129),
        "text": (237, 241, 255),
        "muted": (174, 179, 220),
        "bar_bg": (54, 52, 78),
        "shadow": (0, 0, 0),
        "panel": (17, 16, 34),
        "line": (122, 91, 255),
    },
}


@dataclass(frozen=True)
class CountdownConfig:
    title: str
    start_date: datetime
    total_days: int
    goal_text: str
    theme: str
    width: int
    height: int
    font_path: Path
    output_name: str
    set_wallpaper: bool
    background_image: Path | None
    use_background_image: bool
    shuffle_theme_daily: bool
    show_panel: bool
    panel_opacity: int
    show_lines: bool
    show_elements: dict
    element_positions: dict
    element_sizes: dict
    panel_layout: dict
    use_subject_overlay: bool
    subject_image: Path | None
    subject_layout: dict


def load_config() -> CountdownConfig:
    return config_from_dict(load_config_data())


def load_config_data() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_config_data(data: dict) -> None:
    with CONFIG_PATH.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
        file.write("\n")


def config_from_dict(raw: dict) -> CountdownConfig:

    total_days = int(raw["total_days"])
    if total_days <= 0:
        raise ValueError("config.json: total_days must be greater than 0.")

    font_path = BASE_DIR / raw.get("font", "font.ttf")
    if not font_path.exists():
        raise FileNotFoundError(f"config.json: font file was not found: {font_path}")

    theme = raw.get("theme", "focus")
    if theme not in THEMES:
        available = ", ".join(sorted(THEMES))
        raise ValueError(f"config.json: unknown theme '{theme}'. Available themes: {available}.")

    width = int(raw.get("width", 1920))
    height = int(raw.get("height", 1080))
    if width < 800 or height < 600:
        raise ValueError("config.json: width and height must be at least 800 x 600.")

    return CountdownConfig(
        title=raw.get("title", "COUNTDOWN"),
        start_date=datetime.strptime(raw["start_date"], "%Y-%m-%d"),
        total_days=total_days,
        goal_text=raw.get("goal_text", "Keep going."),
        theme=theme,
        width=width,
        height=height,
        font_path=font_path,
        output_name=raw.get("output_name", "wallpaper"),
        set_wallpaper=bool(raw.get("set_wallpaper", True)),
        background_image=resolve_optional_path(raw.get("background_image", "")),
        use_background_image=bool(raw.get("use_background_image", False)),
        shuffle_theme_daily=bool(raw.get("shuffle_theme_daily", False)),
        show_panel=bool(raw.get("show_panel", True)),
        panel_opacity=clamp_int(raw.get("panel_opacity", 92), 0, 100),
        show_lines=bool(raw.get("show_lines", True)),
        show_elements=validated_visibility(raw.get("show_elements", {})),
        element_positions=validated_positions(raw.get("element_positions", {}), DEFAULT_ELEMENT_POSITIONS),
        element_sizes=validated_positions(raw.get("element_sizes", {}), DEFAULT_ELEMENT_SIZES),
        panel_layout=validated_positions({"panel": raw.get("panel_layout", {})}, {"panel": DEFAULT_PANEL_LAYOUT})["panel"],
        use_subject_overlay=bool(raw.get("use_subject_overlay", False)),
        subject_image=resolve_optional_path(raw.get("subject_image", "")),
        subject_layout=validated_positions({"subject": raw.get("subject_layout", {})}, {"subject": DEFAULT_SUBJECT_LAYOUT})["subject"],
    )


def clamp_int(value: int | str, low: int, high: int) -> int:
    return max(low, min(high, int(value)))


def clamp_float(value: int | float | str, low: float, high: float) -> float:
    return max(low, min(high, float(value)))


def validated_positions(raw: dict, defaults: dict) -> dict:
    positions = {}
    for name, default in defaults.items():
        item = raw.get(name, {}) if isinstance(raw, dict) else {}
        positions[name] = {}
        for key, default_value in default.items():
            upper = 300 if key in ("scale", "width", "height") else 100
            positions[name][key] = clamp_float(item.get(key, default_value), 0, upper)
    return positions


def validated_visibility(raw: dict) -> dict:
    visibility = {}
    for name, default in DEFAULT_ELEMENT_VISIBILITY.items():
        visibility[name] = bool(raw.get(name, default)) if isinstance(raw, dict) else default
    return visibility


def resolve_optional_path(path_text: str) -> Path | None:
    if not path_text:
        return None

    path = Path(path_text)
    if not path.is_absolute():
        path = BASE_DIR / path
    return path


def save_export(image: Image.Image, export_path: Path) -> None:
    export_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(export_path, quality=95)


def shuffle_theme(data: dict) -> dict:
    today = date.today().isoformat()
    if data.get("last_theme_shuffle") == today:
        return data

    available = sorted(THEMES)
    current = data.get("theme", "focus")
    choices = [theme for theme in available if theme != current] or available
    shuffled = dict(data)
    shuffled["theme"] = random.choice(choices)
    shuffled["last_theme_shuffle"] = today
    save_config_data(shuffled)
    return shuffled


def get_progress(config: CountdownConfig) -> tuple[int, int, float]:
    today = datetime.now()
    days_passed = max((today - config.start_date).days, 0)
    remaining_days = max(config.total_days - days_passed, 0)
    progress = min(days_passed / config.total_days, 1)
    return days_passed, remaining_days, progress


def blend_color(start: tuple[int, int, int], end: tuple[int, int, int], amount: float) -> tuple[int, int, int]:
    return tuple(int(start[i] + (end[i] - start[i]) * amount) for i in range(3))


def draw_gradient(draw: ImageDraw.ImageDraw, width: int, height: int, top: tuple[int, int, int], bottom: tuple[int, int, int]) -> None:
    for y in range(height):
        amount = y / max(height - 1, 1)
        draw.line([(0, y), (width, y)], fill=blend_color(top, bottom, amount))


def cover_image(image: Image.Image, width: int, height: int) -> Image.Image:
    image = image.convert("RGB")
    src_width, src_height = image.size
    scale = max(width / src_width, height / src_height)
    new_size = (int(src_width * scale), int(src_height * scale))
    resized = image.resize(new_size, Image.Resampling.LANCZOS)
    left = (resized.width - width) // 2
    top = (resized.height - height) // 2
    return resized.crop((left, top, left + width, top + height))


def create_background(config: CountdownConfig, theme: dict) -> Image.Image:
    image = Image.new("RGB", (config.width, config.height))
    draw = ImageDraw.Draw(image)
    draw_gradient(draw, config.width, config.height, theme["top"], theme["bottom"])

    if not config.use_background_image or config.background_image is None:
        return image
    if not config.background_image.exists():
        raise FileNotFoundError(f"Background image was not found: {config.background_image}")

    background = cover_image(Image.open(config.background_image), config.width, config.height)
    overlay = image.copy()
    return Image.blend(background, overlay, 0.42)


def softened(color: tuple[int, int, int], amount: float) -> tuple[int, int, int]:
    return tuple(max(0, min(255, int(channel * amount))) for channel in color)


def pct(value: float, total: int) -> int:
    return int(total * (value / 100))


def draw_background_details(image: Image.Image, config: CountdownConfig, theme: dict) -> None:
    draw = ImageDraw.Draw(image)
    line_color = theme["line"]
    panel_color = theme["panel"]

    if config.show_lines:
        for index in range(7):
            y = int(config.height * (0.12 + index * 0.11))
            color = blend_color(line_color, theme["bottom"], 0.65)
            draw.line(
                [(int(config.width * 0.08), y), (int(config.width * 0.92), y + int(config.height * 0.02))],
                fill=color,
                width=1,
            )

    if not config.show_panel:
        return

    panel_width = pct(config.panel_layout["width"], config.width)
    panel_height = pct(config.panel_layout["height"], config.height)
    center_x = pct(config.panel_layout["x"], config.width)
    center_y = pct(config.panel_layout["y"], config.height)
    left = center_x - panel_width // 2
    top = center_y - panel_height // 2
    right = left + panel_width
    bottom = top + panel_height
    alpha = int(255 * (config.panel_opacity / 100))

    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    overlay_draw = ImageDraw.Draw(overlay)
    shadow = (*softened(theme["shadow"], 1.0), max(30, min(160, alpha)))
    panel = (*panel_color, alpha)
    outline = (*blend_color(line_color, panel_color, 0.45), min(230, alpha + 35))
    overlay_draw.rounded_rectangle([left + 8, top + 10, right + 8, bottom + 10], radius=28, fill=shadow)
    overlay_draw.rounded_rectangle([left, top, right, bottom], radius=28, fill=panel, outline=outline, width=2)
    image.alpha_composite(overlay)


def progress_color(theme: dict[str, tuple[int, int, int]], remaining_days: int, total_days: int) -> tuple[int, int, int]:
    if remaining_days > total_days * 0.7:
        return theme["early"]
    if remaining_days > total_days * 0.3:
        return theme["middle"]
    return theme["late"]


def centered_text_x(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, width: int) -> int:
    box = draw.textbbox((0, 0), text, font=font)
    return (width - (box[2] - box[0])) // 2


def centered_text_position(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    width: int,
    height: int,
    x_percent: float,
    y_percent: float,
) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=font)
    text_width = box[2] - box[0]
    return pct(x_percent, width) - text_width // 2, pct(y_percent, height)


def scaled_font(font_path: Path, base_size: int, canvas_scale: float, element_scale: float, minimum: int) -> ImageFont.FreeTypeFont:
    size = max(minimum, int(base_size * canvas_scale * (element_scale / 100)))
    return ImageFont.truetype(str(font_path), size)


def draw_text_with_shadow(
    draw: ImageDraw.ImageDraw,
    position: tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    shadow: tuple[int, int, int],
    offset: int = 4,
) -> None:
    x, y = position
    draw.text((x + offset, y + offset), text, font=font, fill=shadow)
    draw.text((x, y), text, font=font, fill=fill)


def draw_subject_overlay(image: Image.Image, config: CountdownConfig) -> None:
    if not config.use_subject_overlay or config.subject_image is None:
        return
    if not config.subject_image.exists():
        raise FileNotFoundError(f"Subject overlay image was not found: {config.subject_image}")

    subject = Image.open(config.subject_image).convert("RGBA")
    target_width = max(1, pct(config.subject_layout["width"], config.width))
    target_height = int(subject.height * (target_width / subject.width))
    subject = subject.resize((target_width, target_height), Image.Resampling.LANCZOS)
    x = pct(config.subject_layout["x"], config.width) - target_width // 2
    y = pct(config.subject_layout["y"], config.height) - target_height // 2
    image.alpha_composite(subject, (x, y))


def render_wallpaper(config: CountdownConfig) -> tuple[Image.Image, dict[str, int | float]]:
    theme = THEMES.get(config.theme, THEMES["focus"])
    days_passed, remaining_days, progress = get_progress(config)
    accent = progress_color(theme, remaining_days, config.total_days)

    image = create_background(config, theme).convert("RGBA")
    draw = ImageDraw.Draw(image)
    draw_background_details(image, config, theme)
    draw = ImageDraw.Draw(image)

    scale = config.width / 1920
    title_font = scaled_font(config.font_path, 46, scale, config.element_sizes["title"]["scale"], 20)
    number_font = scaled_font(config.font_path, 164, scale, config.element_sizes["number"]["scale"], 48)
    subtitle_font = scaled_font(config.font_path, 42, scale, config.element_sizes["subtitle"]["scale"], 18)
    percent_font = scaled_font(config.font_path, 42, scale, config.element_sizes["percent"]["scale"], 18)
    goal_font = scaled_font(config.font_path, 54, scale, config.element_sizes["goal"]["scale"], 22)

    number = str(remaining_days)
    number_x, number_y = centered_text_position(
        draw,
        number,
        number_font,
        config.width,
        config.height,
        config.element_positions["number"]["x"],
        config.element_positions["number"]["y"],
    )

    title_x, title_y = centered_text_position(
        draw,
        config.title,
        title_font,
        config.width,
        config.height,
        config.element_positions["title"]["x"],
        config.element_positions["title"]["y"],
    )
    if config.show_elements["title"]:
        draw.text((title_x, title_y), config.title, font=title_font, fill=theme["muted"])

    if config.show_elements["number"]:
        draw_text_with_shadow(
            draw,
            (number_x, number_y),
            number,
            number_font,
            accent,
            theme["shadow"],
            offset=5,
        )

    subtitle = "DAYS LEFT"
    subtitle_x, subtitle_y = centered_text_position(
        draw,
        subtitle,
        subtitle_font,
        config.width,
        config.height,
        config.element_positions["subtitle"]["x"],
        config.element_positions["subtitle"]["y"],
    )
    if config.show_elements["subtitle"]:
        draw_text_with_shadow(
            draw,
            (subtitle_x, subtitle_y),
            subtitle,
            subtitle_font,
            theme["text"],
            theme["shadow"],
            offset=3,
        )

    bar_width_scale = config.element_sizes["progress_bar"]["width"] / 100
    bar_height_scale = config.element_sizes["progress_bar"]["height"] / 100
    bar_width = int(min(int(860 * scale), int(config.width * 0.56)) * bar_width_scale)
    bar_height = max(6, int(max(14, int(16 * scale)) * bar_height_scale))
    bar_x = pct(config.element_positions["progress_bar"]["x"], config.width) - bar_width // 2
    bar_y = pct(config.element_positions["progress_bar"]["y"], config.height)
    if config.show_elements["progress_bar"]:
        draw.rounded_rectangle(
            [bar_x, bar_y, bar_x + bar_width, bar_y + bar_height],
            radius=bar_height // 2,
            fill=theme["bar_bg"],
        )
        draw.rounded_rectangle(
            [bar_x, bar_y, bar_x + int(bar_width * progress), bar_y + bar_height],
            radius=bar_height // 2,
            fill=accent,
        )

    percent = int(progress * 100)
    percent_text = f"{percent}% COMPLETE"
    percent_x, percent_y = centered_text_position(
        draw,
        percent_text,
        percent_font,
        config.width,
        config.height,
        config.element_positions["percent"]["x"],
        config.element_positions["percent"]["y"],
    )
    if config.show_elements["percent"]:
        draw.text((percent_x, percent_y), percent_text, font=percent_font, fill=theme["text"])

    goal_x, goal_y = centered_text_position(
        draw,
        config.goal_text,
        goal_font,
        config.width,
        config.height,
        config.element_positions["goal"]["x"],
        config.element_positions["goal"]["y"],
    )
    if config.show_elements["goal"]:
        draw.text((goal_x, goal_y), config.goal_text, font=goal_font, fill=theme["text"])

    draw_subject_overlay(image, config)

    return image.convert("RGB"), {
        "days_passed": days_passed,
        "remaining_days": remaining_days,
        "progress": progress,
        "percent": percent,
    }


def save_wallpaper(image: Image.Image, output_name: str) -> Path:
    timestamp = int(time.time())
    file_path = BASE_DIR / f"{output_name}_{timestamp}.jpg"

    for old_file in BASE_DIR.glob(f"{output_name}_*.jpg"):
        old_file.unlink()

    image.save(file_path, quality=95)
    return file_path


def set_windows_wallpaper(file_path: Path) -> None:
    ctypes.windll.user32.SystemParametersInfoW(20, 0, str(file_path), 3)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a goal countdown wallpaper.")
    parser.add_argument("--preview", action="store_true", help="Create wallpaper image without setting it as desktop wallpaper.")
    parser.add_argument("--scheduled", action="store_true", help="Run from a scheduled daily update.")
    args = parser.parse_args()

    data = load_config_data()
    if args.scheduled and data.get("shuffle_theme_daily", False):
        data = shuffle_theme(data)

    config = config_from_dict(data)
    image, stats = render_wallpaper(config)
    file_path = save_wallpaper(image, config.output_name)

    if config.set_wallpaper and not args.preview:
        set_windows_wallpaper(file_path)

    print(f"Saved at: {file_path}")
    print(f"Days passed: {stats['days_passed']}")
    print(f"Days remaining: {stats['remaining_days']}")
    print(f"Progress: {stats['percent']}%")
    if stats["remaining_days"] == 0:
        print("The countdown has ended.")


if __name__ == "__main__":
    main()
