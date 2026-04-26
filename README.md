# Countdown Wallpaper

A small Windows wallpaper maker that turns a personal goal into a daily visual countdown.

## What it does

- Reads your countdown settings from `config.json`
- Creates a `1920 x 1080` wallpaper image
- Shows days left, progress percentage, and a goal message
- Can use a local image as the wallpaper background
- Can set the generated image as the Windows desktop wallpaper
- Can export a wallpaper image without changing your desktop
- Can shuffle themes automatically during daily scheduled updates
- Can hide/show the text box and background lines
- Can adjust the text box opacity
- Can reposition each foreground element with percentage-based layout controls
- Can drag foreground elements directly on the app preview
- Can hide/show each foreground element individually
- Can reset individual elements to the positions/sizes loaded when the app opened
- Can resize text elements and progress bar from the Layout tab
- Can open a fullscreen preview editor for easier placement
- Can show editor alignment guides while dragging
- Can resize selected elements with four corner handles
- Can place a subject cutout above the countdown for lock-screen style overlap

## How to run

Open the settings app:

```powershell
.venv\Scripts\python.exe app.py
```

Preview only:

```powershell
.venv\Scripts\python.exe main.py --preview
```

Create and set wallpaper:

```powershell
.venv\Scripts\python.exe main.py
```

Enable daily auto-update at 08:00:

```powershell
.venv\Scripts\python.exe scheduler.py install 08:00
```

Check auto-update status:

```powershell
.venv\Scripts\python.exe scheduler.py status
```

Disable daily auto-update:

```powershell
.venv\Scripts\python.exe scheduler.py remove
```

## Settings

Edit `config.json`:

```json
{
  "title": "100 DAY FOCUS",
  "start_date": "2026-03-26",
  "total_days": 100,
  "goal_text": "Build the life you promised yourself.",
  "theme": "focus",
  "width": 1920,
  "height": 1080,
  "font": "font.ttf",
  "output_name": "wallpaper",
  "set_wallpaper": true,
  "auto_update_time": "08:00",
  "background_image": "",
  "use_background_image": false,
  "shuffle_theme_daily": false,
  "show_panel": true,
  "panel_opacity": 92,
  "show_lines": true,
  "use_subject_overlay": false,
  "subject_image": "",
  "subject_layout": {
    "x": 50,
    "y": 50,
    "width": 35
  },
  "show_elements": {
    "title": true,
    "number": true,
    "subtitle": true,
    "progress_bar": true,
    "percent": true,
    "goal": true
  },
  "element_sizes": {
    "title": {
      "scale": 100
    },
    "number": {
      "scale": 100
    },
    "subtitle": {
      "scale": 100
    },
    "progress_bar": {
      "width": 100,
      "height": 100
    },
    "percent": {
      "scale": 100
    },
    "goal": {
      "scale": 100
    }
  },
  "element_positions": {
    "title": {
      "x": 50,
      "y": 27
    },
    "number": {
      "x": 50,
      "y": 36
    },
    "subtitle": {
      "x": 50,
      "y": 51
    },
    "progress_bar": {
      "x": 50,
      "y": 61
    },
    "percent": {
      "x": 50,
      "y": 66
    },
    "goal": {
      "x": 50,
      "y": 73
    }
  },
  "panel_layout": {
    "x": 50,
    "y": 52,
    "width": 62,
    "height": 59
  }
}
```

Layout values are percentages. For text elements, `x` means the horizontal center and `y` means the top position. In the app, the same values can be changed by dragging the small handles on the preview.

Available themes:

- `focus`
- `midnight`
- `clean`
- `sunrise`
- `forest`
- `ember`
- `paper`
- `neon`

Theme samples are generated in the `samples` folder during development.

## Product direction

Good next features:

- One-click `.exe` build for non-technical users
- Better app layout with tabs
