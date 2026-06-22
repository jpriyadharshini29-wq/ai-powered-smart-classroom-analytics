"""
Live Monitoring Page — Real-time webcam feed with YOLO student detection.
Handles session start/stop/pause, per-frame counting, and alert thresholds.
"""

import streamlit as st
import datetime
import time
import numpy as np
from components import (
    section_header, kpi_card, alert_box, status_badge,
    glass_card, log_entry, now_str, ts_full, session_id_gen, format_duration
)

# ── Optional heavy imports (graceful fallback) ────────────────────
try:
    import cv2
    CV2_OK = True
except ImportError:
    CV2_OK = False

try:
    from ultralytics import YOLO
    YOLO_OK = True
except ImportError:
    YOLO_OK = False

try:
    import plotly.graph_objects as go
    PLOTLY_OK = True
except ImportError:
    PLOTLY_OK = False

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(17,34,64,0.5)",
    font_color="#8892B0",
    font_family="Inter, sans-serif",
    margin=dict(l=10, r=10, t=20, b=10),
    xaxis=dict(gridcolor="rgba(100,255,218,0.06)", zerolinecolor="rgba(100,255,218,0.1)"),
    yaxis=dict(gridcolor="rgba(100,255,218,0.06)", zerolinecolor="rgba(100,255,218,0.1)"),
)

# ─── YOLO loader (cached per model path) ─────────────────────────
@st.cache_resource(show_spinner=False)
def load_model(model_name: str):
    if not YOLO_OK:
        return None
    try:
        return YOLO(model_name)
    except Exception as e:
        st.error(f"Model load failed: {e}")
        return None


def _draw_boxes(frame, boxes, count: int):
    """Draw bounding boxes and a HUD counter on the frame."""
    if not CV2_OK:
        return frame
    for box in boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        conf = float(box.conf[0])
        cv2.rectangle(frame, (x1, y1), (x2, y2), (100, 255, 218), 2)
        label = f"Student {conf:.0%}"
        cv2.putText(frame, label, (x1, max(y1 - 8, 15)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (100, 255, 218), 1, cv2.LINE_AA)
    # HUD overlay
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (220, 50), (10, 25, 50), -1)
    cv2.addWeighted(overlay, 0.65, frame, 0.35, 0, frame)
    cv2.putText(frame, f"COUNT: {count}", (10, 32),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (100, 255, 218), 2, cv2.LINE_AA)
    return frame


def render():
    section_header("📡 Live Monitoring", "Real-time AI-powered student detection")

    ss = st.session_state
    alert_threshold = ss.get("alert_threshold", 30)

    # ── Dependency check ─────────────────────────────────────────
    if not CV2_OK or not YOLO_OK:
        missing = []
        if not CV2_OK:   missing.append("`opencv-python`")
        if not YOLO_OK:  missing.append("`ultralytics`")
        alert_box(
            f"Missing dependencies: {', '.join(missing)}. "
            "Install them and restart the app.",
            "warning"
        )
        st.code("\n".join([f"pip install {m.strip('`')}" for m in missing]))
        return

    # ── Session metadata form (shown when not running) ───────────
    if not ss.running:
        st.markdown("<br>", unsafe_allow_html=True)
        with st.expander("⚙️  Session Configuration", expanded=True):
            c1, c2, c3 = st.columns(3)
            with c1:
                ss.subject_name = st.text_input("Subject / Class", value=ss.get("subject_name", ""), placeholder="e.g. Mathematics 101")
            with c2:
                ss.room_name = st.text_input("Room / Hall", value=ss.get("room_name", ""), placeholder="e.g. Room A-204")
            with c3:
                ss.instructor = st.text_input("Instructor", value=ss.get("instructor", ""), placeholder="e.g. Dr. Smith")

        st.markdown("<br>", unsafe_allow_html=True)

    # ── Control buttons ───────────────────────────────────────────
    btn_cols = st.columns([1, 1, 1, 3])
    with btn_cols[0]:
        start_disabled = ss.running and not ss.paused
        if st.button("▶ Start", type="primary", use_container_width=True,
                     disabled=start_disabled):
            ss.running = True
            ss.paused = False
            ss.session_id = session_id_gen()
            ss.session_start = time.time()
            ss.total_frames = 0
            ss.detected_frames = 0
            ss.peak_count = 0
            ss.total_detections = 0
            ss.alert_count = 0
            ss.unique_count = 0
            ss.current_count = 0
            ss.current_fps = 0.0
            ss.avg_confidence = 0.0
            from collections import deque
            ss.history = deque(maxlen=300)
            ss.fps_history = deque(maxlen=300)
            ss.alert_triggered = False
            log_entry("INFO", f"Session {ss.session_id} started — {ss.subject_name or 'Untitled'}")
            st.rerun()

    with btn_cols[1]:
        pause_label = "▶ Resume" if ss.paused else "⏸ Pause"
        if st.button(pause_label, use_container_width=True, disabled=not ss.running):
            ss.paused = not ss.paused
            log_entry("INFO", "Session " + ("resumed" if not ss.paused else "paused"))
            st.rerun()

    with btn_cols[2]:
        if st.button("⏹ Stop", use_container_width=True, disabled=not ss.running):
            ss.running = False
            ss.paused = False
            log_entry("INFO", f"Session {ss.session_id} ended. Peak: {ss.peak_count}, Total: {ss.total_detections}")
            _save_session_log()
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Status strip ─────────────────────────────────────────────
    s_col, d_col, p_col = st.columns([1, 2, 1])
    with s_col:
        if ss.running and not ss.paused:
            status_badge("LIVE", "live")
        elif ss.paused:
            status_badge("PAUSED", "paused")
        else:
            status_badge("STANDBY", "idle")

    with d_col:
        if ss.running and ss.session_start:
            elapsed = int(time.time() - ss.session_start)
            st.markdown(
                f'<div style="text-align:center; color:#8892B0; font-size:0.8rem; font-family:\'JetBrains Mono\',monospace;">'
                f'Session {ss.session_id} · Elapsed: <span style="color:#64FFDA">{format_duration(elapsed)}</span></div>',
                unsafe_allow_html=True
            )

    # ── Main content: feed + metrics ─────────────────────────────
    if ss.running and not ss.paused:
        feed_col, metrics_col = st.columns([3, 2])

        with feed_col:
            st.markdown(
                '<div style="background:rgba(17,34,64,0.85); border:1px solid rgba(100,255,218,0.1); '
                'border-radius:16px; padding:1rem; margin-bottom:1rem;">'
                '<div style="font-size:0.75rem; font-weight:600; color:#64FFDA; '
                'letter-spacing:0.08em; text-transform:uppercase; margin-bottom:0.6rem;">📹 Live Feed</div>',
                unsafe_allow_html=True
            )
            frame_placeholder = st.empty()
            st.markdown("</div>", unsafe_allow_html=True)

        with metrics_col:
            m1, m2 = st.columns(2)
            cnt_ph   = m1.empty()
            uniq_ph  = m2.empty()
            m3, m4   = st.columns(2)
            fps_ph   = m3.empty()
            conf_ph  = m4.empty()
            peak_ph  = st.empty()
            chart_ph = st.empty()

        # Alert placeholder (full-width)
        alert_ph = st.empty()

        # ── Detection loop ────────────────────────────────────────
        model = load_model(ss.get("model_choice", "yolov8n.pt"))
        cap = cv2.VideoCapture(int(ss.get("camera_idx", 0)))

        if not cap.isOpened():
            alert_box("Camera not accessible. Check camera index in Settings.", "error")
            ss.running = False
            st.rerun()

        conf_thresh = ss.get("conf_thresh", 0.40)
        seen_ids: set = set()
        frame_t0 = time.time()

        try:
            while ss.running and not ss.paused:
                ret, frame = cap.read()
                if not ret:
                    break

                ss.total_frames += 1
                t_frame = time.time()

                # ── Run YOLO ──────────────────────────────────────
                count = 0
                avg_conf = 0.0
                if model:
                    results = model(frame, classes=[0], conf=conf_thresh, verbose=False)
                    boxes = results[0].boxes if results else []
                    count = len(boxes)
                    if count > 0:
                        confs = [float(b.conf[0]) for b in boxes]
                        avg_conf = float(np.mean(confs))
                        ss.detected_frames += 1
                        # Naive re-id: track unique count by peak heuristic
                        seen_ids.update(range(count))
                    frame = _draw_boxes(frame, boxes if model else [], count)

                # ── Update session state ──────────────────────────
                ss.current_count = count
                ss.unique_count  = max(ss.unique_count, count)   # simplified
                ss.total_detections += count
                ss.peak_count = max(ss.peak_count, count)
                ss.history.append(count)

                fps = 1.0 / max(time.time() - t_frame, 1e-6)
                ss.fps_history.append(fps)
                ss.current_fps   = float(np.mean(list(ss.fps_history)[-30:]))
                ss.avg_confidence = avg_conf

                # ── Render frame ──────────────────────────────────
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_placeholder.image(rgb, channels="RGB", use_column_width=True)

                # ── KPI cards ─────────────────────────────────────
                with cnt_ph.container():
                    kpi_card("Students Now", str(count), "in frame", "accent", "👥")
                with uniq_ph.container():
                    kpi_card("Peak Count", str(ss.peak_count), "session max", "success", "📈")
                with fps_ph.container():
                    kpi_card("FPS", f"{ss.current_fps:.1f}", "frames/sec", "blue", "⚡")
                with conf_ph.container():
                    kpi_card("Confidence", f"{avg_conf:.0%}", "avg detection", "warning", "🎯")

                peak_ph.progress(
                    min(count / max(alert_threshold, 1), 1.0),
                    text=f"Capacity: {count}/{alert_threshold}"
                )

                # ── Mini chart ────────────────────────────────────
                history_list = list(ss.history)
                if PLOTLY_OK and len(history_list) > 1:
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        y=history_list, mode="lines",
                        line=dict(color="#64FFDA", width=2),
                        fill="tozeroy", fillcolor="rgba(100,255,218,0.07)",
                    ))
                    fig.update_layout(**PLOTLY_LAYOUT, height=140, showlegend=False)
                    chart_ph.plotly_chart(fig, use_container_width=True,
                                          config={"displayModeBar": False})

                # ── Alert logic ───────────────────────────────────
                if count >= alert_threshold and not ss.alert_triggered:
                    ss.alert_triggered = True
                    ss.alert_count += 1
                    log_entry("ALERT", f"Capacity alert! {count} students detected", count)
                    alert_ph.error(f"🚨 ALERT: {count} students detected — capacity threshold ({alert_threshold}) reached!")
                elif count < alert_threshold and ss.alert_triggered:
                    ss.alert_triggered = False
                    alert_ph.empty()

                # Log every 60 frames
                if ss.total_frames % 60 == 0:
                    log_entry("INFO", f"Count: {count} students", count)

                time.sleep(0.03)   # ~30 fps cap

        finally:
            cap.release()

    elif ss.paused:
        alert_box("Session is paused. Click Resume to continue monitoring.", "warning")

    else:
        # Standby state: show last session summary
        st.markdown("<br>", unsafe_allow_html=True)
        if ss.get("peak_count", 0) > 0:
            section_header("Last Session Summary", "")
            s1, s2, s3, s4 = st.columns(4)
            with s1: kpi_card("Peak Students", str(ss.peak_count), "session max", "accent", "📈")
            with s2: kpi_card("Total Detections", str(ss.total_detections), "all frames", "purple", "🔢")
            with s3: kpi_card("Alert Events", str(ss.alert_count), "threshold breaches", "error", "🚨")
            with s4:
                dur = int(time.time() - ss.session_start) if ss.session_start else 0
                kpi_card("Duration", format_duration(dur), "session length", "orange", "⏱")
        else:
            glass_card("""
            <div style="text-align:center; padding:2.5rem 0;">
                <div style="font-size:3rem; margin-bottom:1rem;">📡</div>
                <div style="font-family:'Syne',sans-serif; font-size:1.3rem; font-weight:800;
                            color:#64FFDA; margin-bottom:0.5rem;">No Active Session</div>
                <p style="color:#8892B0; font-size:0.9rem; margin:0;">
                    Configure your session details above and press <strong style="color:#E6F1FF;">▶ Start</strong>
                    to begin real-time monitoring.
                </p>
            </div>
            """)


def _save_session_log():
    """Persist session summary into session_log list."""
    ss = st.session_state
    if not ss.session_id:
        return
    elapsed = int(time.time() - ss.session_start) if ss.session_start else 0
    ss.session_log.append({
        "session_id":    ss.session_id,
        "date":          datetime.datetime.now().strftime("%Y-%m-%d"),
        "time":          datetime.datetime.now().strftime("%H:%M:%S"),
        "subject":       ss.get("subject_name", "—"),
        "room":          ss.get("room_name", "—"),
        "instructor":    ss.get("instructor", "—"),
        "duration_s":    elapsed,
        "peak_count":    ss.peak_count,
        "total_det":     ss.total_detections,
        "alert_count":   ss.alert_count,
        "total_frames":  ss.total_frames,
    })