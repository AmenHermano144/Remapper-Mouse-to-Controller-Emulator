# Remapper - Python Controller Emulator

> **Heads up:** this project is roughly 3 years old and was one of my first real programs. The code shows it — comments are mixed Spanish/English, the architecture is flat, and there are some early-career decisions I would not make today. I am keeping it here mostly for historical reference and as a base to rebuild on top of.

## What it does

Remapper is a keyboard + mouse to Xbox 360 controller emulator written in Python. It captures raw input from the user, translates it into virtual gamepad state, and feeds that state into a virtual Xbox 360 controller that the OS (and games) sees as a real device.

The point is to let mouse + keyboard players appear to the game as controller players, with full analog stick emulation from mouse movement, configurable key bindings, deadzones, sensitivity curves and macros.

## Architecture

The project is split into a small set of single-purpose Python modules plus two external user-mode drivers.

### Runtime data flow

![Runtime data flow](https://i.imgur.com/KzELMlW.png)

### Module layout

| File | Responsibility |
|---|---|
| `joyconMaster.py` | Main loop. Owns the Interception context, the ViGEm gamepad instance, and the input → gamepad translation. Also handles pause/resume and the mouse-inactivity watchdog that recenters the right stick. |
| `menu2.py` | CustomTkinter GUI. Lets the user rebind keys, tweak joystick parameters, manage macros, and launch the runtime. |
| `config.py` | `Config` class. Loads/saves `config.ini`, defines defaults for key mappings, joystick sensitivity, scaling, deadzones, etc. |
| `scancodes.py` | Lookup tables that map human-readable key names to hardware scancodes (Interception works at the scancode level, not virtual keys). |
| `curve.py` | Response-curve math for the right stick (mouse → analog conversion). |
| `macros.py` | `Macros` class. Records and plays back button sequences. |
| `utils.py` | Small helpers (random window titles, etc.). |
| `security.py` | Light startup checks. |
| `script.py` | Standalone helper script. |
| `joyconMaster.spec` / `menu.spec` | PyInstaller specs for shipping a frozen build. |
| `dist/` | Pre-built distribution: frozen binaries, drivers, assets, and the user-facing tutorials. |

### Drivers

Two user-mode drivers are required at runtime, both shipped under `dist/DRIVERS/`:

- **Interception** (`dist/DRIVERS/interception-installer/`) — captures keyboard and mouse input below the Windows message pump. This is what `joyconMaster.py` reads from via `interception64.dll`.
- **ViGEmBus** (`dist/DRIVERS/vigembus/`) — exposes a virtual Xbox 360 controller that `vgamepad` writes into.

## Known limitation: Interception will not work in most online games

The current driver is **Interception**, which is a generic input capture driver. It is good enough for offline use and for testing, but it has a fundamental problem for the use case this project actually targets:

- It is publicly known and trivially fingerprinted by every modern anti-cheat (EAC, BattlEye, Vanguard, FACEIT AC, ESEA, etc.).
- Its device name, driver signature, symbolic links and IOCTLs are all static and well documented.
- Loading it on a machine running a competitive online game will, in most cases, either get the process killed, get the input ignored, or get the account flagged.

**The driver needs to be replaced.** What this project actually needs is a custom **filter driver** sitting on the keyboard/mouse device stack, which:

1. Attaches itself to the HID/keyboard/mouse stack as a transparent upper filter.
2. **Intercepts** the raw input IRPs as they travel up the stack.
3. **Blocks** them from ever reaching the Windows input subsystem (so the game never sees the mouse/keyboard at all).
4. **Forwards** the captured input directly to our user-mode application over a private channel (shared section, IOCTL, named pipe, etc.).

That way the OS — and therefore the game and the anti-cheat — sees zero keyboard/mouse activity, and our app is the only consumer of the real input. The virtual XInput controller produced by ViGEm becomes the only visible input device, which is exactly what we want.

This is the next major piece of work on this project. Until that filter driver is written and signed, do not expect Remapper to work against any modern online title.

## Configuration

All runtime tuning lives in `config.ini`, generated on first launch from the defaults in `config.py`. The GUI in `menu2.py` is the intended way to edit it; hand-editing the INI also works.

## Requirements

- Windows 10 / 11 x64
- Python 3.10+ (only needed if you are running from source or building yourself)
- The two drivers from `dist/DRIVERS/` installed:
  - **Interception** — run `dist/DRIVERS/interception-installer/install.bat` as admin, then reboot.
  - **ViGEmBus** — run `dist/DRIVERS/vigembus/ViGEmBus_1.22.0_x64_x86_arm64.exe`.
- Python packages (if running from source): `vgamepad`, `interception-python`, `psutil`, `customtkinter`, `Pillow`.

```bash
pip install vgamepad interception-python psutil customtkinter Pillow
```

## Building from source (Nuitka)

The project originally shipped as a PyInstaller build (the old `.spec` files are still in the repo for reference), but the recommended way to build it now is with **Nuitka** — it produces a real compiled binary instead of a packed bytecode bundle, which is both faster at startup and a lot less obvious to userland scanners.

Install Nuitka:

```bash
pip install nuitka
```

Build the runtime (`joyconMaster.py`) as a standalone onefile binary:

```bash
python -m nuitka ^
    --onefile ^
    --standalone ^
    --windows-console-mode=disable ^
    --windows-icon-from-ico=512x512.ico ^
    --enable-plugin=tk-inter ^
    --include-data-files=interception64.dll=interception64.dll ^
    --include-data-files=ViGEmClient.dll=ViGEmClient.dll ^
    --include-data-files=config.ini=config.ini ^
    --output-filename=Remapper.exe ^
    joyconMaster.py
```

Build the GUI (`menu2.py`) the same way:

```bash
python -m nuitka ^
    --onefile ^
    --standalone ^
    --windows-console-mode=disable ^
    --windows-icon-from-ico=512x512.ico ^
    --enable-plugin=tk-inter ^
    --include-data-dir=utility=utility ^
    --include-data-files=Controls Outline White 4k.png=Controls Outline White 4k.png ^
    --output-filename=Menu.exe ^
    menu2.py
```

Notes:

- `--enable-plugin=tk-inter` is required because the GUI uses CustomTkinter, which is built on top of Tk.
- The `--include-data-files` / `--include-data-dir` flags bundle the native DLLs and image assets next to the produced binary so the onefile launcher can extract and load them at runtime.
- Drop the resulting `Remapper.exe` and `Menu.exe` into the existing `dist/` layout (next to `DRIVERS/`, `Bin/`, `utility/`, etc.) and the rest of the distribution will work unchanged.
- If you want a folder build instead of a onefile build (faster startup, easier to debug), drop `--onefile` and Nuitka will emit a `joyconMaster.dist/` directory.
"# Remapper---Python-Controller-Emulator" 
"# Remapper---Python-Controller-Emulator" 
"# Remapper---Python-Mouse-to-Controller-Emulator" 
"# Remapper-Mouse-to-Controller-Emulator" 
