"""
About Page — Project overview, architecture, tech stack, team info,
and quick-start guide for NeuralAttend Pro.
"""

import streamlit as st
from components import section_header, glass_card, alert_box, kpi_card


# ═══════════════════════════════════════════════════════════════════
# CONTENT DATA
# ═══════════════════════════════════════════════════════════════════

TECH_STACK = [
    ("🧠", "YOLOv8",      "Real-time object detection (Ultralytics)",      "accent"),
    ("🎥", "OpenCV",      "Camera capture and frame processing",            "success"),
    ("🌊", "Streamlit",   "Interactive multi-page web dashboard",           "purple"),
    ("📊", "Plotly",      "Interactive charts and data visualisations",     "orange"),
    ("🐼", "Pandas",      "Session data management and export",             "blue"),
    ("⚡", "NumPy",       "Numerical operations and statistics",            "warning"),
]

PAGES = [
    ("🏠", "Dashboard",          "Hero metrics, live detection timeline, and event feed."),
    ("📡", "Live Monitoring",    "Start/stop webcam sessions with real-time YOLO inference."),
    ("📋", "Attendance Records", "Browse session history, per-frame logs, and export to CSV."),
    ("📊", "Analytics",          "Deep-dive charts: trends, distributions, heatmaps, and comparisons."),
    ("⚙️", "Settings",           "Tune confidence/Re-ID thresholds, model choice, and camera index."),
    ("ℹ️", "About",              "This page — project overview, architecture, and quick-start guide."),
]

PIPELINE_STEPS = [
    ("1", "Camera Capture",    "OpenCV reads frames from the selected device in real time."),
    ("2", "YOLO Inference",    "YOLOv8 detects persons in each frame with configurable confidence."),
    ("3", "Bounding Boxes",    "Detected persons are highlighted with teal overlays and a HUD counter."),
    ("4", "Re-ID Tracking",    "Cross-frame similarity matching estimates unique student count."),
    ("5", "State & Logging",   "Counts, FPS, and events are streamed into Streamlit session state."),
    ("6", "Dashboard Render",  "All pages read from shared state — no database required."),
]

QUICK_START = [
    ("Install dependencies",
     "pip install streamlit ultralytics opencv-python plotly pandas numpy"),
    ("Run the app",
     "streamlit run app.py"),
    ("Configure settings",
     "Open ⚙️ Settings and set your confidence threshold, model, and camera index."),
    ("Start monitoring",
     "Navigate to 📡 Live Monitoring, fill in the session form, and press Start Session."),
    ("Review results",
     "Check 📋 Attendance Records for session history and 📊 Analytics for aggregated insights."),
]


# ═══════════════════════════════════════════════════════════════════
# RENDER
# ═══════════════════════════════════════════════════════════════════

def render():

    # ── Hero ──────────────────────────────────────────────────────
    st.markdown("""
    <div style="text-align:center; padding:3rem 0 2rem;">
        <div style="font-size:3.5rem; margin-bottom:0.6rem;">🎯</div>
        <div style="
            font-family:'Syne',sans-serif;
            font-size:clamp(1.8rem,5vw,3rem);
            font-weight:800;
            background:linear-gradient(135deg,#64FFDA 0%,#00E676 60%,#64FFDA 100%);
            -webkit-background-clip:text;
            -webkit-text-fill-color:transparent;
            letter-spacing:-0.03em;
            line-height:1.1;
            margin-bottom:0.8rem;
        ">NeuralAttend Pro</div>
        <div style="
            font-family:'JetBrains Mono',monospace;
            font-size:0.75rem;
            letter-spacing:0.2em;
            color:#8892B0;
            text-transform:uppercase;
            margin-bottom:1rem;
        ">v3.0 · AI-Powered Classroom Analytics</div>
        <p style="color:#8892B0; font-size:1rem; max-width:620px; margin:0 auto;">
            An end-to-end computer vision system for real-time student detection,
            attendance tracking, and classroom engagement analytics — powered by
            <strong style="color:#64FFDA;">YOLOv8</strong> and
            <strong style="color:#64FFDA;">Streamlit</strong>.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── Top stat strip ────────────────────────────────────────────
    s1, s2, s3, s4 = st.columns(4)
    with s1: kpi_card("Model",       "YOLOv8",     "object detection",      "accent",  "🧠")
    with s2: kpi_card("Version",     "v3.0",       "current release",       "success", "🚀")
    with s3: kpi_card("Pages",       "6",          "in this dashboard",     "purple",  "📄")
    with s4: kpi_card("License",     "MIT",        "open source",           "orange",  "📜")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────────
    tab_overview, tab_pipeline, tab_tech, tab_quickstart, tab_faq = st.tabs([
        "📖  Overview",
        "🔄  Pipeline",
        "🛠  Tech Stack",
        "🚀  Quick Start",
        "❓  FAQ",
    ])

    # ─────────────────────────────────────────────────────────────
    # TAB 1 — Overview
    # ─────────────────────────────────────────────────────────────
    with tab_overview:
        st.markdown("<br>", unsafe_allow_html=True)
        section_header("What is NeuralAttend Pro?")

        glass_card("""
        <p style="color:#CCD6F6; font-size:0.95rem; line-height:1.7; margin:0;">
            NeuralAttend Pro is a smart classroom analytics system that uses
            <strong style="color:#64FFDA;">YOLOv8 computer vision</strong> to
            automatically detect and count students from a live camera feed —
            no manual roll-call required.  Every session's data is logged
            in-memory and visualised across five dashboard pages, giving
            instructors instant insight into attendance trends, peak occupancy,
            and capacity alerts.
        </p>
        """, padding="1.4rem")

        section_header("Pages at a Glance")

        for icon, name, desc in PAGES:
            st.markdown(f"""
            <div style="display:flex; gap:14px; align-items:flex-start;
                        padding:0.75rem 0; border-bottom:1px solid rgba(100,255,218,0.06);">
                <span style="font-size:1.3rem; line-height:1.4;">{icon}</span>
                <div>
                    <span style="color:#64FFDA; font-weight:700; font-size:0.9rem;">{name}</span>
                    <span style="color:#8892B0; font-size:0.85rem; margin-left:8px;">{desc}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        section_header("Key Features")

        features = [
            ("🎯", "Real-time detection",  "Per-frame YOLOv8 inference with configurable confidence thresholds."),
            ("🔍", "Unique student count", "Cross-frame Re-ID matching to avoid double-counting re-appearances."),
            ("🚨", "Capacity alerts",      "Instant warnings when occupancy exceeds your defined threshold."),
            ("📊", "Rich analytics",       "Trend lines, histograms, box plots, hourly heatmaps, and session comparison."),
            ("💾", "CSV export",           "One-click download of per-frame logs and session summaries."),
            ("⚙️", "Zero-config start",    "No database needed — all state lives in Streamlit session state."),
        ]
        f1, f2 = st.columns(2)
        for i, (icon, title, desc) in enumerate(features):
            col = f1 if i % 2 == 0 else f2
            with col:
                glass_card(f"""
                <div style="display:flex; gap:12px; align-items:flex-start;">
                    <span style="font-size:1.4rem;">{icon}</span>
                    <div>
                        <div style="color:#E6F1FF; font-weight:600; font-size:0.9rem; margin-bottom:3px;">{title}</div>
                        <div style="color:#8892B0; font-size:0.82rem;">{desc}</div>
                    </div>
                </div>
                """, padding="1rem 1.2rem")

    # ─────────────────────────────────────────────────────────────
    # TAB 2 — Pipeline
    # ─────────────────────────────────────────────────────────────
    with tab_pipeline:
        st.markdown("<br>", unsafe_allow_html=True)
        section_header("Inference Pipeline", "How a raw camera frame becomes an attendance entry")

        for step, title, desc in PIPELINE_STEPS:
            st.markdown(f"""
            <div style="display:flex; gap:16px; align-items:flex-start;
                        padding:1rem 0; border-bottom:1px solid rgba(100,255,218,0.06);">
                <div style="
                    min-width:32px; height:32px;
                    border-radius:50%;
                    background:rgba(100,255,218,0.12);
                    border:1px solid rgba(100,255,218,0.3);
                    display:flex; align-items:center; justify-content:center;
                    font-family:'JetBrains Mono',monospace;
                    font-size:0.75rem; font-weight:700; color:#64FFDA;
                ">{step}</div>
                <div>
                    <div style="color:#E6F1FF; font-weight:700; font-size:0.9rem; margin-bottom:2px;">{title}</div>
                    <div style="color:#8892B0; font-size:0.84rem;">{desc}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        section_header("Session State Architecture")
        glass_card("""
        <div style="color:#CCD6F6; font-size:0.88rem; line-height:1.7;">
            All data flows through <code style="color:#64FFDA;">st.session_state</code> —
            a shared in-memory store that every page reads from and writes to.
            <code style="color:#64FFDA;">init_session_state()</code> in
            <code style="color:#64FFDA;">components.py</code> bootstraps the keys on
            first load.  The <strong style="color:#E6F1FF;">Live Monitoring</strong> page
            is the only writer of real-time counters; all other pages are read-only
            consumers.  Because there is no persistent database, data is lost when the
            browser tab is closed — use the CSV export before ending a session.
        </div>
        """, padding="1.2rem 1.4rem")

    # ─────────────────────────────────────────────────────────────
    # TAB 3 — Tech Stack
    # ─────────────────────────────────────────────────────────────
    with tab_tech:
        st.markdown("<br>", unsafe_allow_html=True)
        section_header("Technology Stack", "Libraries and frameworks powering the system")

        color_map = {
            "accent":  ("#64FFDA", "rgba(100,255,218,0.12)"),
            "success": ("#00E676", "rgba(0,230,118,0.12)"),
            "warning": ("#FFD54F", "rgba(255,213,79,0.12)"),
            "error":   ("#FF5252", "rgba(255,82,82,0.12)"),
            "purple":  ("#C678DD", "rgba(198,120,221,0.12)"),
            "orange":  ("#E5C07B", "rgba(229,192,123,0.12)"),
            "blue":    ("#61AFEF", "rgba(97,175,239,0.12)"),
        }

        # 2-column grid
        rows = [TECH_STACK[i:i+2] for i in range(0, len(TECH_STACK), 2)]
        for row in rows:
            cols = st.columns(len(row))
            for col, (icon, name, desc, color) in zip(cols, row):
                fg, bg = color_map.get(color, color_map["accent"])
                with col:
                    st.markdown(f"""
                    <div style="
                        background: rgba(17,34,64,0.85);
                        border: 1px solid rgba(100,255,218,0.1);
                        border-top: 2px solid {fg};
                        border-radius: 16px;
                        padding: 1.2rem 1.3rem;
                        backdrop-filter: blur(16px);
                        margin-bottom: 1rem;
                        min-height: 100px;
                    ">
                        <div style="font-size:1.6rem; margin-bottom:6px;">{icon}</div>
                        <div style="color:{fg}; font-weight:700; font-size:0.95rem;
                                    margin-bottom:4px;">{name}</div>
                        <div style="color:#8892B0; font-size:0.78rem;">{desc}</div>
                    </div>
                    """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        section_header("Project Structure")
        st.code("""student_counter/
├── app.py                   # Entry point — routing & sidebar
├── components.py            # Shared UI components & session helpers
├── styles.css               # Global CSS (loaded via inject_css)
├── yolov8n.pt               # Pre-downloaded YOLO weights
├── .streamlit/
│   └── config.toml          # Streamlit theme configuration
└── pages/
    ├── dashboard.py         # Hero metrics & timeline
    ├── live_monitoring.py   # Real-time webcam detection
    ├── attendance_records.py# Session history & CSV export
    ├── analytics.py         # Charts & statistical insights
    ├── settings.py          # Thresholds, model & camera config
    └── about.py             # This page
""", language="text")

    # ─────────────────────────────────────────────────────────────
    # TAB 4 — Quick Start
    # ─────────────────────────────────────────────────────────────
    with tab_quickstart:
        st.markdown("<br>", unsafe_allow_html=True)
        section_header("Quick Start Guide", "Get up and running in under 2 minutes")

        for i, (title, detail) in enumerate(QUICK_START, 1):
            is_code = detail.startswith("pip ") or detail.startswith("streamlit ")
            st.markdown(f"""
            <div style="display:flex; gap:16px; align-items:flex-start;
                        padding:1rem 0; border-bottom:1px solid rgba(100,255,218,0.06);">
                <div style="
                    min-width:28px; height:28px; border-radius:50%;
                    background:rgba(100,255,218,0.12);
                    border:1px solid rgba(100,255,218,0.4);
                    display:flex; align-items:center; justify-content:center;
                    font-weight:800; color:#64FFDA; font-size:0.75rem;
                    font-family:'JetBrains Mono',monospace;
                ">{i}</div>
                <div style="flex:1;">
                    <div style="color:#E6F1FF; font-weight:700; font-size:0.9rem;
                                margin-bottom:4px;">{title}</div>
            """, unsafe_allow_html=True)

            if is_code:
                st.code(detail, language="bash")
            else:
                st.markdown(f'<div style="color:#8892B0; font-size:0.84rem;">{detail}</div>', unsafe_allow_html=True)

            st.markdown("</div></div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        alert_box(
            "The app requires a connected webcam. On first run, YOLOv8 downloads model weights "
            "automatically (~6 MB for yolov8n.pt). An internet connection is needed for the initial download.",
            "info",
        )

        st.markdown("<br>", unsafe_allow_html=True)
        section_header("Minimum Requirements")
        r1, r2, r3 = st.columns(3)
        with r1: kpi_card("Python",  "≥ 3.9",  "interpreter version", "accent",  "🐍")
        with r2: kpi_card("RAM",     "≥ 4 GB", "for real-time inference", "success", "💾")
        with r3: kpi_card("Camera",  "720p+",  "OpenCV-compatible device", "purple", "📷")

    # ─────────────────────────────────────────────────────────────
    # TAB 5 — FAQ
    # ─────────────────────────────────────────────────────────────
    with tab_faq:
        st.markdown("<br>", unsafe_allow_html=True)
        section_header("Frequently Asked Questions")

        faqs = [
            (
                "Why is the student count inaccurate?",
                "Try lowering the confidence threshold in ⚙️ Settings. Poor lighting, occlusions, "
                "or a wide-angle lens can reduce detection accuracy. Switching to a larger model "
                "(yolov8s or yolov8m) also improves recall at the cost of FPS.",
            ),
            (
                "Will data persist after I close the browser tab?",
                "No — all data lives in Streamlit session state, which is cleared on tab close "
                "or server restart. Use the 💾 Export CSV button in Attendance Records before "
                "ending a session.",
            ),
            (
                "Can I use an IP camera or RTSP stream?",
                "Yes. In the Live Monitoring page, change the camera index field to a full RTSP "
                "URL string (e.g. rtsp://user:pass@192.168.1.10:554/stream). OpenCV accepts "
                "any VideoCapture-compatible source.",
            ),
            (
                "How do I enable GPU acceleration?",
                "Enable the CUDA toggle in ⚙️ Settings → Detection. You also need a CUDA-capable "
                "GPU, the matching CUDA Toolkit, and a GPU build of PyTorch. "
                "Run `python -c \"import torch; print(torch.cuda.is_available())\"` to verify.",
            ),
            (
                "The app shows a 'Missing dependencies' warning.",
                "Install the required packages with: "
                "pip install streamlit ultralytics opencv-python plotly pandas numpy\n"
                "Restart the Streamlit server after installation.",
            ),
            (
                "Can I run this without a physical webcam?",
                "For testing, you can point OpenCV at a pre-recorded video file by passing "
                "the file path as the camera source in Live Monitoring, or mock `cv2.VideoCapture` "
                "in your development environment.",
            ),
        ]

        for q, a in faqs:
            with st.expander(q):
                if "\n" in a:
                    parts = a.split("\n")
                    st.markdown(f'<p style="color:#CCD6F6; font-size:0.88rem;">{parts[0]}</p>', unsafe_allow_html=True)
                    st.code(parts[1].strip(), language="bash")
                else:
                    st.markdown(f'<p style="color:#CCD6F6; font-size:0.88rem; line-height:1.65;">{a}</p>', unsafe_allow_html=True)

    # ── Footer ────────────────────────────────────────────────────
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align:center; padding:1.5rem;
                border-top:1px solid rgba(100,255,218,0.08);">
        <div style="color:#8892B0; font-size:0.75rem; margin-bottom:4px;">
            Built with ❤ using Streamlit + YOLOv8
        </div>
        <div style="font-family:'JetBrains Mono',monospace; font-size:0.65rem;
                    color:rgba(100,255,218,0.4);">
            NeuralAttend Pro v3.0 · MIT License
        </div>
    </div>
    """, unsafe_allow_html=True)