# Gesture-Controlled Accessibility Tool (Streamlit)

Control basic web browsing actions using hand gestures — built with **MediaPipe + OpenCV + Streamlit**.

## Features
- ✋ Open palm → Scroll **down**
- ✊ Fist → Scroll **up**
- 🤏 Pinch (thumb + index) → **Left-click**
- Toggle **OS control** for safe testing
- Adjustable scroll amount and action cooldown
- Landmarks overlay and debug panel

## Setup
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Run
```bash
streamlit run app.py
```

> Tip: Start with OS control OFF to preview detection. When confident, enable OS control and focus your browser window.

## Roadmap
- Add gestures for Back/Forward (Alt+Left/Alt+Right)
- Dwell cursor + gesture click
- Voice feedback (text-to-speech)
- Multi-language on-screen help
