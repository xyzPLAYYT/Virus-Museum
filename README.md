# VIRUS MUSEUM — A Collection of Digital Nightmares

A polished Windows desktop application built with **Python**, **PySide6**, **QPainter**, **QTimer**, **NumPy**, and **Pillow**. Explore **12 fictional, harmless visual computer virus simulations** inside a dark cybersecurity research laboratory interface.

## Safety Guarantee

This project is strictly fictional entertainment and visual art:
- Never modifies Windows files, system settings, or registry entries.
- Never reads, encrypts, corrupts, or deletes real files.
- Never runs shell commands inside simulations or disables security tools.
- Never controls the real mouse or keyboard or displays overlays outside the app window.
- Includes a global **Emergency Stop** button and shortcut (`Ctrl+Shift+Esc`).

## Included Exhibits (12 Simulations)

1. **Pixel Plague** — NumPy-driven spreading neon pixelation grid.
2. **Window Invasion** — Bouncing fake error windows with humorous messages.
3. **Blue Screen Nightmare** — Fictional crash screen with stop codes and recovery animation.
4. **Glitch Phantom** — RGB color separation, scanlines, and flicker tearing.
5. **Data Eater** — Imaginary folders and files visually chomped with zero disk access.
6. **Matrix Infection** — Falling emerald character rain and scrolling terminal messages.
7. **Ghost Cursor** — Independent simulated pointers clicking virtual target buttons.
8. **Screen Meltdown** — Thermal gradient melt, warning banners, and animated heat gauge.
9. **Infinite Loop** — Nested multiplying fake windows with a live counter and safety cap.
10. **Digital Zombie** — Cartoon desktop shortcuts waking up with wobble walks and quips.
11. **Reality Breaker** — Shaking shards plus reversible UI text scramble and window tremor.
12. **The Final Virus** — Multi-phase cinematic convergence of all previous exhibits.

## Installation (Windows / Python 3.14)

```powershell
# 1. Open a terminal inside the virus_museum folder
cd virus_museum

# 2. Create and activate a virtual environment
py -3.14 -m venv .venv
.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Run the application
python main.py
```

## Build a Standalone Windows Executable (.exe) with PyInstaller

```powershell
pip install pyinstaller

pyinstaller --noconfirm --clean --onefile --windowed `
  --name "VirusMuseum" `
  --icon "assets/icons/museum_logo.png" `
  --add-data "assets;assets" `
  main.py
```

The standalone executable will be generated at `dist\VirusMuseum.exe`. All bundled PNG icons and WAV sound effects are loaded via `core/settings.py:get_asset_path()`, which supports both development mode and PyInstaller `sys._MEIPASS` frozen builds.

## Project Structure

```
virus_museum/
├── main.py
├── requirements.txt
├── README.md
├── assets/
│   ├── icons/          # 12 custom virus icons + museum logo (PNG)
│   └── sounds/         # 6 synthesized sound effects (WAV)
├── core/
│   ├── settings.py     # Persistent JSON settings + PyInstaller path helper
│   ├── logger.py       # Timestamped, color-coded ResearchLogger
│   ├── sound_engine.py # Optional QSoundEffect audio player (muted on launch? no auto-play)
│   └── simulation_manager.py
├── simulations/
│   ├── base.py         # BaseSimulation + SimulationCanvas engine
│   └── ...             # 12 independent simulation modules
└── ui/
    ├── theme.py
    ├── sidebar.py
    ├── dashboard.py
    ├── virus_cards.py
    ├── simulation_view.py
    ├── active_view.py
    ├── terminal.py
    ├── settings_view.py
    ├── about_view.py
    └── main_window.py
```
"# Virus-Museum" 
