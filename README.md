🖐️ Gesture-Controlled Accessibility Tool

A Streamlit + MediaPipe + OpenCV project that enables hands-free web navigation using simple hand gestures.
Designed to promote accessibility for people with mobility challenges, while also offering a futuristic, touchless browsing experience.

✨ Features

Real-time hand tracking powered by MediaPipe

Gesture-based control:

✋ Open palm → Scroll down

✊ Fist → Scroll up

🤏 Pinch → Click

Adjustable scroll speed & action cooldown

Safe mode with OS control off by default

Debug overlay with landmarks & values for developers

🚀 Tech Stack

Streamlit
 → Web UI

OpenCV
 → Video feed processing

MediaPipe
 → Hand landmarks & gesture detection

PyAutoGUI
 → Keyboard & mouse automation

NumPy
 → Math utilities

🎯 Why This Project?

Accessibility is often overlooked in tech. This project aims to:

Support users with limited mobility by providing gesture-based browsing

Enable touchless control in shared or hygienic environments

Showcase the power of computer vision + automation in a simple, impactful way

🛠️ Installation

Clone the repository

git clone https://github.com/your-username/gesture-accessibility-tool.git
cd gesture-accessibility-tool


Create virtual environment (Python 3.10 or 3.11 recommended)

python -m venv .venv
.venv\Scripts\activate   # Windows
source .venv/bin/activate   # macOS/Linux


Install dependencies

pip install -r requirements.txt

▶️ Usage

Run the Streamlit app:

streamlit run app.py


Start with OS Control OFF to preview gestures safely.

Enable OS Control in the sidebar when you’re ready to scroll/click in your browser.

Keep your hand visible and well-lit in front of the webcam.

📌 Roadmap

➡️ Add Back/Forward navigation gestures

🔊 Integrate voice feedback (“Scroll down”, “Clicked”)

✌️ Add custom gestures (peace sign = open new tab, etc.)

🖥️ Create a browser extension for tighter integration

📜 License

This project is open-source under the MIT License.
