"""
Settings Page — Configure detection parameters, session metadata,
camera options, and system preferences for NeuralAttend Pro.
"""

import streamlit as st
from components import section_header, kpi_card, alert_box, glass_card, status_badge


# ═══════════════════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════════════════

def _save_badge():
    st.markdown("""
    <div style="display:inline-block; padding:4px 14px; border-radius:20px;
                border:1px solid #00E676; background:rgba(0,230,118,0.1);
                color:#00E676; font-size:0.72rem; font-weight:600;
                letter-spacing:0.1em; font-family:'JetBrains Mono',monospace;">
        ✓ SAVED
    </div>
    """, unsafe_allow_html=True)


def _section_card(title: str, icon: str, content_fn):
    """Wrap a settings group in a glass card with a header."""
    st.markdown(f"""
    <div style="
        background: rgba(17,34,64,0.85);
        border: 1px solid rgba(100,255,218,0.1);
        border-radius: 16px;
        padding: 1.4rem 1.6rem 0.5rem;
        backdrop-filter: blur(16px);
        box-shadow: 0 4px 24px rgba(0,0,0,0.3);
        margin-bottom: 1.2rem;
    ">
        <div style="font-size:0.78rem; font-weight:700; color:#64FFDA;
                    letter-spacing:0.12em; text-transform:uppercase; margin-bottom:1rem;">
            {icon}&nbsp; {title}
        </div>
    """, unsafe_allow_html=True)
    content_fn()
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# RENDER
# ═══════════════════════════════════════════════════════════════════

def render():
    section_header("⚙️ Settings", "Tune detection, session defaults, and system preferences")

    ss = st.session_state

    # Warn if a session is active
    if ss.get("running"):
        alert_box(
            "A monitoring session is currently active. "
            "Some settings will take effect on the next session.",
            "warning",
        )
        st.markdown("<br>", unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────────
    tab_detect, tab_session, tab_camera, tab_system = st.tabs([
        "🔍  Detection",
        "📋  Session Defaults",
        "📷  Camera",
        "🖥  System",
    ])

    # ─────────────────────────────────────────────────────────────
    # TAB 1 — Detection
    # ─────────────────────────────────────────────────────────────
    with tab_detect:
        st.markdown("<br>", unsafe_allow_html=True)

        # ── Confidence threshold ──────────────────────────────────
        st.markdown("""
        <div style="color:#8892B0; font-size:0.78rem; font-weight:600;
                    letter-spacing:0.08em; text-transform:uppercase; margin-bottom:4px;">
            Detection Confidence Threshold
        </div>
        <div style="color:#CCD6F6; font-size:0.85rem; margin-bottom:0.6rem;">
            Minimum confidence score a detection must reach to be counted.
            Lower values catch more students but increase false positives.
        </div>
        """, unsafe_allow_html=True)

        conf_val = st.slider(
            label="conf_thresh_slider",
            min_value=0.10,
            max_value=0.95,
            value=float(ss.get("conf_thresh", 0.40)),
            step=0.05,
            format="%.2f",
            label_visibility="collapsed",
            key="conf_thresh_slider",
        )
        ss["conf_thresh"] = conf_val

        c1, c2, c3 = st.columns(3)
        with c1:
            kpi_card("Current Threshold", f"{conf_val:.0%}", "applied next session", "accent", "🎯")
        with c2:
            level = "Low (noisy)" if conf_val < 0.35 else ("High (strict)" if conf_val > 0.65 else "Balanced")
            kpi_card("Sensitivity", level, "detection behaviour", "success" if conf_val >= 0.35 else "warning", "📊")
        with c3:
            kpi_card("Re-ID Threshold", f"{ss.get('reid_thresh', 0.60):.0%}", "person re-identification", "purple", "🔍")

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Re-ID threshold ────────────────────────────────────────
        st.markdown("""
        <div style="color:#8892B0; font-size:0.78rem; font-weight:600;
                    letter-spacing:0.08em; text-transform:uppercase; margin-bottom:4px;">
            Re-Identification (Re-ID) Threshold
        </div>
        <div style="color:#CCD6F6; font-size:0.85rem; margin-bottom:0.6rem;">
            Similarity score required to match a reappearing person to a
            previously seen track. Affects unique-student counting.
        </div>
        """, unsafe_allow_html=True)

        reid_val = st.slider(
            label="reid_thresh_slider",
            min_value=0.10,
            max_value=0.95,
            value=float(ss.get("reid_thresh", 0.60)),
            step=0.05,
            format="%.2f",
            label_visibility="collapsed",
            key="reid_thresh_slider",
        )
        ss["reid_thresh"] = reid_val

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Alert threshold ────────────────────────────────────────
        st.markdown("""
        <div style="color:#8892B0; font-size:0.78rem; font-weight:600;
                    letter-spacing:0.08em; text-transform:uppercase; margin-bottom:4px;">
            Capacity Alert Threshold
        </div>
        <div style="color:#CCD6F6; font-size:0.85rem; margin-bottom:0.6rem;">
            Trigger an alert when the live student count exceeds this value.
            Set to 0 to disable alerts.
        </div>
        """, unsafe_allow_html=True)

        alert_thresh = st.number_input(
            label="alert_threshold_input",
            min_value=0,
            max_value=300,
            value=int(ss.get("alert_threshold", 30)),
            step=1,
            label_visibility="collapsed",
            key="alert_threshold_input",
        )
        ss["alert_threshold"] = alert_thresh

        if alert_thresh == 0:
            alert_box("Capacity alerts are disabled (threshold = 0).", "info")
        else:
            alert_box(
                f"Alert will fire when more than {alert_thresh} students are detected in a single frame.",
                "warning",
            )

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Model selection ────────────────────────────────────────
        st.markdown("""
        <div style="color:#8892B0; font-size:0.78rem; font-weight:600;
                    letter-spacing:0.08em; text-transform:uppercase; margin-bottom:4px;">
            YOLOv8 Model
        </div>
        <div style="color:#CCD6F6; font-size:0.85rem; margin-bottom:0.6rem;">
            Larger models are more accurate but slower.
            <code style="color:#64FFDA;">yolov8n.pt</code> is recommended for real-time use.
        </div>
        """, unsafe_allow_html=True)

        model_options = ["yolov8n.pt", "yolov8s.pt", "yolov8m.pt", "yolov8l.pt", "yolov8x.pt"]
        model_choice = st.selectbox(
            label="model_choice_select",
            options=model_options,
            index=model_options.index(ss.get("model_choice", "yolov8n.pt"))
                  if ss.get("model_choice", "yolov8n.pt") in model_options else 0,
            label_visibility="collapsed",
            key="model_choice_select",
        )
        ss["model_choice"] = model_choice

        speed_map = {
            "yolov8n.pt": ("Nano — Fastest (~60 FPS)", "success"),
            "yolov8s.pt": ("Small — Fast (~45 FPS)",   "success"),
            "yolov8m.pt": ("Medium — Balanced (~30 FPS)", "accent"),
            "yolov8l.pt": ("Large — Accurate (~20 FPS)", "warning"),
            "yolov8x.pt": ("XLarge — Most Accurate (~10 FPS)", "error"),
        }
        label, color = speed_map.get(model_choice, ("Custom model", "accent"))
        st.markdown("<br>", unsafe_allow_html=True)
        kpi_card("Selected Model", model_choice, label, color, "🤖")

        # ── GPU toggle ─────────────────────────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        use_gpu = st.toggle(
            "Enable GPU Acceleration (CUDA)",
            value=bool(ss.get("use_gpu", False)),
            key="gpu_toggle",
        )
        ss["use_gpu"] = use_gpu
        if use_gpu:
            alert_box("GPU mode enabled. Ensure CUDA and the correct PyTorch build are installed.", "info")

    # ─────────────────────────────────────────────────────────────
    # TAB 2 — Session Defaults
    # ─────────────────────────────────────────────────────────────
    with tab_session:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div style="color:#CCD6F6; font-size:0.85rem; margin-bottom:1rem;">
            These values pre-fill the session configuration form on the
            <strong style="color:#64FFDA;">Live Monitoring</strong> page.
            You can still override them per session.
        </div>
        """, unsafe_allow_html=True)

        s1, s2 = st.columns(2)

        with s1:
            st.markdown('<p style="color:#8892B0; font-size:0.78rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; margin-bottom:2px;">Default Subject</p>', unsafe_allow_html=True)
            subj = st.text_input(
                label="subject_input",
                value=ss.get("subject_name", ""),
                placeholder="e.g. Machine Learning 101",
                label_visibility="collapsed",
                key="subject_input",
            )
            ss["subject_name"] = subj

        with s2:
            st.markdown('<p style="color:#8892B0; font-size:0.78rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; margin-bottom:2px;">Default Room</p>', unsafe_allow_html=True)
            room = st.text_input(
                label="room_input",
                value=ss.get("room_name", ""),
                placeholder="e.g. Hall B-204",
                label_visibility="collapsed",
                key="room_input",
            )
            ss["room_name"] = room

        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown('<p style="color:#8892B0; font-size:0.78rem; font-weight:600; letter-spacing:0.08em; text-transform:uppercase; margin-bottom:2px;">Default Instructor Name</p>', unsafe_allow_html=True)
        instructor = st.text_input(
            label="instructor_input",
            value=ss.get("instructor", ""),
            placeholder="e.g. Dr. Ananya Sharma",
            label_visibility="collapsed",
            key="instructor_input",
        )
        ss["instructor"] = instructor

        st.markdown("<br>", unsafe_allow_html=True)

        # Preview card
        if subj or room or instructor:
            glass_card(f"""
            <div style="font-size:0.75rem; font-weight:700; color:#64FFDA;
                        letter-spacing:0.1em; text-transform:uppercase; margin-bottom:0.8rem;">
                📋 Session Preview
            </div>
            <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:1rem;">
                <div>
                    <div style="color:#8892B0; font-size:0.68rem; margin-bottom:2px;">SUBJECT</div>
                    <div style="color:#E6F1FF; font-weight:600;">{subj or "—"}</div>
                </div>
                <div>
                    <div style="color:#8892B0; font-size:0.68rem; margin-bottom:2px;">ROOM</div>
                    <div style="color:#E6F1FF; font-weight:600;">{room or "—"}</div>
                </div>
                <div>
                    <div style="color:#8892B0; font-size:0.68rem; margin-bottom:2px;">INSTRUCTOR</div>
                    <div style="color:#E6F1FF; font-weight:600;">{instructor or "—"}</div>
                </div>
            </div>
            """)

    # ─────────────────────────────────────────────────────────────
    # TAB 3 — Camera
    # ─────────────────────────────────────────────────────────────
    with tab_camera:
        st.markdown("<br>", unsafe_allow_html=True)

        st.markdown("""
        <div style="color:#8892B0; font-size:0.78rem; font-weight:600;
                    letter-spacing:0.08em; text-transform:uppercase; margin-bottom:4px;">
            Camera Index
        </div>
        <div style="color:#CCD6F6; font-size:0.85rem; margin-bottom:0.6rem;">
            Index of the OpenCV-compatible camera device.
            0 is the built-in/default webcam; USB cameras are usually 1, 2 …
        </div>
        """, unsafe_allow_html=True)

        cam_idx = st.number_input(
            label="camera_idx_input",
            min_value=0,
            max_value=10,
            value=int(ss.get("camera_idx", 0)),
            step=1,
            label_visibility="collapsed",
            key="camera_idx_input",
        )
        ss["camera_idx"] = cam_idx

        st.markdown("<br>", unsafe_allow_html=True)
        kpi_card("Active Camera", f"Device {cam_idx}", "OpenCV index", "accent", "📷")

        st.markdown("<br>", unsafe_allow_html=True)
        alert_box(
            "Camera changes take effect when you start the next monitoring session. "
            "Make sure the selected device is connected and not used by another application.",
            "info",
        )

        # Quick-test hint
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div style="background:rgba(100,255,218,0.04); border:1px solid rgba(100,255,218,0.1);
                    border-radius:12px; padding:1rem 1.2rem;">
            <div style="color:#64FFDA; font-size:0.75rem; font-weight:700;
                        letter-spacing:0.1em; text-transform:uppercase; margin-bottom:6px;">
                💡 Quick Test
            </div>
            <div style="color:#8892B0; font-size:0.82rem;">
                Run the snippet below in a terminal to verify the camera index before starting a session:
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.code(
            f"import cv2\ncap = cv2.VideoCapture({cam_idx})\nprint('Opened:', cap.isOpened())\ncap.release()",
            language="python",
        )

    # ─────────────────────────────────────────────────────────────
    # TAB 4 — System
    # ─────────────────────────────────────────────────────────────
    with tab_system:
        st.markdown("<br>", unsafe_allow_html=True)

        # Theme selector
        st.markdown("""
        <div style="color:#8892B0; font-size:0.78rem; font-weight:600;
                    letter-spacing:0.08em; text-transform:uppercase; margin-bottom:4px;">
            UI Theme
        </div>
        <div style="color:#CCD6F6; font-size:0.85rem; margin-bottom:0.6rem;">
            Visual theme for the dashboard.
            <em>Currently only the dark theme is fully supported.</em>
        </div>
        """, unsafe_allow_html=True)

        theme_opts = ["dark", "light", "auto"]
        theme = st.selectbox(
            label="theme_select",
            options=theme_opts,
            index=theme_opts.index(ss.get("theme", "dark"))
                  if ss.get("theme", "dark") in theme_opts else 0,
            label_visibility="collapsed",
            key="theme_select",
        )
        ss["theme"] = theme
        if theme != "dark":
            alert_box("Light/Auto themes are experimental. Some cards may render incorrectly.", "warning")

        st.markdown("<br>", unsafe_allow_html=True)

        # Session data management
        st.markdown("""
        <div style="color:#8892B0; font-size:0.78rem; font-weight:600;
                    letter-spacing:0.08em; text-transform:uppercase; margin-bottom:4px;">
            Session Data
        </div>
        <div style="color:#CCD6F6; font-size:0.85rem; margin-bottom:0.6rem;">
            Manage in-memory data collected during this browser session.
            Clearing cannot be undone — export your data first if needed.
        </div>
        """, unsafe_allow_html=True)

        logs_len    = len(ss.get("cumulative_log", []))
        csv_len     = len(ss.get("csv_rows", []))
        sess_len    = len(ss.get("session_log", []))
        history_len = len(ss.get("history", []))

        dc1, dc2, dc3, dc4 = st.columns(4)
        with dc1: kpi_card("Event Logs",     str(logs_len),    "entries",  "accent",  "📝")
        with dc2: kpi_card("Frame Records",  str(csv_len),     "rows",     "success", "🖼")
        with dc3: kpi_card("Sessions Saved", str(sess_len),    "sessions", "purple",  "📅")
        with dc4: kpi_card("History Points", str(history_len), "frames",   "orange",  "📈")

        st.markdown("<br>", unsafe_allow_html=True)

        col_clr, _ = st.columns([1, 3])
        with col_clr:
            if st.button("🗑 Clear All Session Data", use_container_width=True):
                from collections import deque
                for key in ("cumulative_log", "csv_rows", "session_log"):
                    ss[key] = []
                ss["history"]     = deque(maxlen=300)
                ss["fps_history"] = deque(maxlen=300)
                ss["total_frames"]     = 0
                ss["detected_frames"]  = 0
                ss["peak_count"]       = 0
                ss["total_detections"] = 0
                ss["alert_count"]      = 0
                ss["unique_count"]     = 0
                ss["current_count"]    = 0
                alert_box("All session data has been cleared.", "success")

        st.markdown("<br>", unsafe_allow_html=True)

        # Dependency status
        st.markdown("""
        <div style="color:#8892B0; font-size:0.78rem; font-weight:600;
                    letter-spacing:0.08em; text-transform:uppercase; margin-bottom:0.8rem;">
            Dependency Status
        </div>
        """, unsafe_allow_html=True)

        deps = []
        try:
            import cv2
            deps.append(("opencv-python", cv2.__version__, "success"))
        except ImportError:
            deps.append(("opencv-python", "Not installed", "error"))

        try:
            import ultralytics
            deps.append(("ultralytics (YOLO)", ultralytics.__version__, "success"))
        except ImportError:
            deps.append(("ultralytics (YOLO)", "Not installed", "error"))

        try:
            import plotly
            deps.append(("plotly", plotly.__version__, "success"))
        except ImportError:
            deps.append(("plotly", "Not installed", "warning"))

        try:
            import pandas as pd
            deps.append(("pandas", pd.__version__, "success"))
        except ImportError:
            deps.append(("pandas", "Not installed", "error"))

        try:
            import numpy as np
            deps.append(("numpy", np.__version__, "success"))
        except ImportError:
            deps.append(("numpy", "Not installed", "error"))

        rows_html = ""
        status_icons = {"success": ("✅", "#00E676"), "warning": ("⚠️", "#FFD54F"), "error": ("❌", "#FF5252")}
        for name, version, status in deps:
            icon, color = status_icons[status]
            rows_html += f"""
            <div style="display:flex; justify-content:space-between; align-items:center;
                        padding:8px 0; border-bottom:1px solid rgba(100,255,218,0.06);">
                <span style="color:#CCD6F6; font-size:0.85rem;">{icon}&nbsp; {name}</span>
                <span style="font-family:'JetBrains Mono',monospace; font-size:0.75rem;
                             color:{color};">{version}</span>
            </div>"""

        glass_card(f"""
        <div style="font-size:0.75rem; font-weight:700; color:#64FFDA;
                    letter-spacing:0.1em; text-transform:uppercase; margin-bottom:0.8rem;">
            📦 Installed Packages
        </div>
        {rows_html}
        """)