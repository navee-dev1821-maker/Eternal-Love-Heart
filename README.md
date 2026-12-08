# Eternal Animated Love Heart

A **Dark Romantic Luxury** animated experience available as both a **responsive web application (GitHub Pages)** and a **Python Tkinter desktop application**.

It draws a symmetrical glowing golden heart from the top cleft to the bottom tip, reveals romantic messages in **10 languages** inside the heart, and animates floating embers, twinkling stars, and 4-point diamond sparkles.

## Live Website

- **GitHub Pages**: `https://navee-dev1821-maker.github.io/Eternal-Love-Heart/`

## Features

- **Symmetrical Golden Heart Animation**: Smooth parametric heart drawing with glowing comet tips, multi-layered golden bloom, and a subtle heartbeat pulse.
- **10-Language Romantic Messages**: Progressively fades in romantic phrases inside the heart in **English, Tamil, French, Spanish, German, Italian, Japanese, Chinese, Korean, and Russian**, alternating in Neon Red (`#FF1E4D`) and Golden White (`#FFF4D2`).
- **Focal & Footer Typography**:
  - Center: `"I LOVE YOU"` in glowing golden serif, with optional `SENDER ♥ RECEIVER` dedication.
  - Footer: `"Forever Yours"` in glowing golden italic at the bottom center.
- **Particle Effects**: Background twinkling stars, rising floating particles, and 4-point diamond sparkles.
- **Live Customization**: Customize sender/receiver names, center/footer messages, extra custom messages, and theme colors directly in the UI.
- **Responsive Design**: Adapts smoothly across desktop, tablet, and mobile viewports (including fullscreen mode).

## Project Structure

```text
Eternal_Love_Heart/
├── index.html           # Production web entry point (GitHub Pages)
├── styles.css           # Dark Romantic Luxury responsive styles
├── script.js            # HTML5 Canvas heart, particle, and message engine
├── main.py              # Python Tkinter desktop window & Customization dialog
├── heart_animation.py   # Python Canvas heart, glow, and particle engine
├── config.py            # Python AppConfig dataclass & theme palette
├── messages.py          # 10-language romantic messages & custom slot layout
├── requirements.txt     # Python standard-library dependencies
├── .gitignore           # Git ignore rules
└── README.md            # Project documentation
```

## Running the Desktop App (Python + Tkinter)

- **Python**: 3.10+ (tested on Python 3.12.10 with Tkinter 8.6)
- No external third-party packages are required.

```powershell
python main.py
```

### Optional: Build a Windows `.exe`

```powershell
pip install pyinstaller
pyinstaller --onefile --windowed --name "EternalLoveHeart" main.py
```

## Running Locally in a Browser

Open `index.html` directly in any modern browser or serve the folder with:

```powershell
python -m http.server 8080
```
