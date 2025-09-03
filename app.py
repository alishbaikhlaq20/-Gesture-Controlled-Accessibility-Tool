import time
import math
import numpy as np
import streamlit as st

# Try OpenCV and MediaPipe imports
try:
    import cv2
except Exception as e:
    st.error("Failed to import OpenCV (cv2). Please ensure opencv-python is installed.")
    st.stop()

try:
    import mediapipe as mp
except Exception as e:
    st.error("Failed to import MediaPipe. Please ensure mediapipe is installed.")
    st.stop()

# Try PyAutoGUI import (optional for OS control)
pyautogui = None
try:
    import pyautogui as _pyautogui
    pyautogui = _pyautogui
except Exception as e:
    # We'll run in 'preview only' mode if pyautogui is unavailable
    pass

st.set_page_config(page_title="Gesture-Controlled Accessibility Tool", layout="wide")
st.title("🖐️ Gesture-Controlled Accessibility Tool (Streamlit)")
st.caption("Control basic browsing actions using simple hand gestures. Built with MediaPipe + OpenCV + Streamlit.")

with st.expander("How to use (read first)"):
    st.markdown(
        """
        **Gestures implemented in this starter:**
        - ✋ **Open palm** → Scroll **down**
        - ✊ **Fist** → Scroll **up**
        - 🤏 **Pinch** (thumb + index touching) → **Left-click**
        
        **Tips**
        - Make sure your face isn't blocking the hand.
        - Use decent lighting; keep the hand within the camera frame.
        - Start in **Preview** (OS control off). When you trust the detections, toggle **Enable OS control**.
        - If scroll is too fast/slow, adjust **Scroll amount** and **Action cooldown**.
        
        **Safety**
        - By default, OS control is **disabled** to avoid accidental clicks/scrolls.
        - If you enable OS control, focus the window you want to control (e.g., your browser).
        """
    )

# Sidebar controls
st.sidebar.header("Controls")
mirror = st.sidebar.checkbox("Mirror camera", value=True, help="Flip the camera horizontally for a mirrored view.")
enable_os = st.sidebar.checkbox("Enable OS control (PyAutoGUI)", value=False, help="When ON, gestures will trigger real scrolls/clicks.")
scroll_amount = st.sidebar.slider("Scroll amount (pixels per action)", 50, 800, 200, 10)
cooldown_ms = st.sidebar.slider("Action cooldown (ms)", 100, 1500, 350, 50)
show_landmarks = st.sidebar.checkbox("Show landmarks overlay", value=True)
show_debug = st.sidebar.checkbox("Show debug values", value=False)

col1, col2 = st.columns([2, 1])
video_container = col1.empty()
status_container = col2.container()

# Check PyAutoGUI availability
if enable_os and pyautogui is None:
    st.warning("PyAutoGUI not available. Disable 'Enable OS control' or install pyautogui.")
    enable_os = False

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles

# Utility functions
def distance(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)

def finger_is_up(landmarks, tip_idx, pip_idx):
    # Finger considered up if tip is above PIP (smaller y) in image coordinates
    return landmarks[tip_idx].y < landmarks[pip_idx].y

def get_gesture(hand_landmarks):
    """Return one of: 'open', 'fist', 'pinch', or None"""
    lm = hand_landmarks.landmark

    # Index, middle, ring, pinky states
    fingers_up = [
        finger_is_up(lm, 8, 6),   # Index
        finger_is_up(lm, 12, 10), # Middle
        finger_is_up(lm, 16, 14), # Ring
        finger_is_up(lm, 20, 18), # Pinky
    ]

    # Pinch detection (thumb tip 4 with index tip 8)
    pinch_dist = distance(lm[4], lm[8])
    # Normalize by hand size (wrist to middle_mcp)
    hand_scale = distance(lm[0], lm[9]) + 1e-6
    pinch_ratio = pinch_dist / hand_scale

    # Heuristics
    if all(fingers_up):
        return "open"
    if not any(fingers_up):
        # if thumb and index are very close, treat as pinch instead of fist
        if pinch_ratio < 0.30:
            return "pinch"
        return "fist"
    # Dedicated pinch even if some fingers slightly misread
    if pinch_ratio < 0.25:
        return "pinch"
    return None

# State
if "last_action_ts" not in st.session_state:
    st.session_state.last_action_ts = 0.0
if "pinch_latched" not in st.session_state:
    st.session_state.pinch_latched = False

def action_ready():
    return (time.time() * 1000.0) - st.session_state.last_action_ts > cooldown_ms

def mark_action():
    st.session_state.last_action_ts = time.time() * 1000.0

# Start camera
run = st.checkbox("Start camera", value=False)

if run:
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        st.error("Could not access camera. Make sure a webcam is connected and available.")
        st.stop()

    # Improve camera FPS for some webcams
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    with mp_hands.Hands(
        model_complexity=0,
        max_num_hands=1,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    ) as hands:

        try:
            while run:
                ok, frame = cap.read()
                if not ok:
                    st.warning("Failed to read frame from camera.")
                    break

                if mirror:
                    frame = cv2.flip(frame, 1)

                # Convert to RGB for MediaPipe
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = hands.process(rgb)

                gesture = None
                if result.multi_hand_landmarks:
                    for hand_landmarks in result.multi_hand_landmarks:
                        if show_landmarks:
                            mp_drawing.draw_landmarks(
                                frame,
                                hand_landmarks,
                                mp_hands.HAND_CONNECTIONS,
                                mp_drawing_styles.get_default_hand_landmarks_style(),
                                mp_drawing_styles.get_default_hand_connections_style(),
                            )
                        gesture = get_gesture(hand_landmarks)
                        break  # we only use first hand

                # Draw gesture text
                label = f"Gesture: {gesture or '—'}"
                cv2.putText(frame, label, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2)

                # Streamlit display
                video_container.image(frame, channels="BGR", use_column_width=True)

                # Actions
                with status_container:
                    st.markdown(f"### Status")
                    st.write(f"- **OS Control**: {'ON' if enable_os else 'OFF'}")
                    st.write(f"- **Detected Gesture**: `{gesture or 'None'}`")
                    if show_debug and result.multi_hand_landmarks:
                        st.json({
                            "cooldown_ms": cooldown_ms,
                            "scroll_amount": scroll_amount,
                        })

                if gesture and action_ready():
                    if enable_os and pyautogui is not None:
                        if gesture == "open":
                            pyautogui.scroll(-scroll_amount)  # scroll down
                            mark_action()
                        elif gesture == "fist":
                            pyautogui.scroll(scroll_amount)   # scroll up
                            mark_action()
                        elif gesture == "pinch":
                            # Latch click so we don't fire repeatedly while pinched
                            if not st.session_state.pinch_latched:
                                pyautogui.click()
                                st.session_state.pinch_latched = True
                                mark_action()
                    # Reset latch when pinch ends
                if gesture != "pinch":
                    st.session_state.pinch_latched = False

                # Keep Streamlit responsive
                time.sleep(0.01)

                # Update the 'run' state (user can uncheck to stop loop)
                run = st.session_state.get("run_checkbox_state", True)
        finally:
            cap.release()
else:
    st.info("Toggle **Start camera** to begin. Use the sidebar to adjust settings.")

st.markdown("---")
st.caption("Starter build: open palm = scroll down, fist = scroll up, pinch = click. Next steps: add back/forward gestures, dwell-based click, and calibration.")