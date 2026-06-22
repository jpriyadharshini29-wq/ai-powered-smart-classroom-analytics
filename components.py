"""
╔══════════════════════════════════════════════════════════════════╗
║         NEURALATTEND PRO — Shared Components & Utilities         ║
╚══════════════════════════════════════════════════════════════════╝

Reusable UI components, CSS injection, and helper functions used
across all dashboard pages.
"""

import streamlit as st
import datetime
import os

# ═══════════════════════════════════════════════════════════════════
# THEME INJECTION
# ═══════════════════════════════════════════════════════════════════

GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Syne:wght@700;800&display=swap');

:root {
    --bg-primary:     #0A192F;
    --bg-secondary:   #112240;
    --bg-card:        rgba(17, 34, 64, 0.85);
    --accent:         #64FFDA;
    --accent-dim:     rgba(100, 255, 218, 0.12);
    --accent-glow:    0 0 28px rgba(100, 255, 218, 0.3);
    --text-primary:   #E6F1FF;
    --text-secondary: #8892B0;
    --success:        #00E676;
    --warning:        #FFD54F;
    --error:          #FF5252;
    --purple:         #C678DD;
    --orange:         #E5C07B;
    --border:         rgba(100, 255, 218, 0.10);
    --border-hover:   rgba(100, 255, 218, 0.30);
    --shadow:         0 8px 32px rgba(0, 0, 0, 0.45);
    --radius-sm:      10px;
    --radius-md:      16px;
    --radius-lg:      24px;
}

html, body, [class*="css"], .stApp {
    background-color: var(--bg-primary) !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', sans-serif !important;
}

.stApp {
    background-image: radial-gradient(rgba(100,255,218,0.035) 1px, transparent 1px) !important;
    background-size: 28px 28px !important;
}

.block-container { padding: 1.5rem 2rem !important; max-width: 1440px !important; }

/* Scrollbar */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: var(--bg-primary); }
::-webkit-scrollbar-thumb { background: rgba(100,255,218,0.25); border-radius: 4px; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--bg-secondary) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p { color: var(--text-primary) !important; }

/* Buttons */
.stButton button {
    border-radius: var(--radius-sm) !important;
    font-weight: 600 !important;
    letter-spacing: 0.03em !important;
    transition: all 0.25s ease !important;
}
.stButton button:hover {
    transform: translateY(-2px) !important;
    box-shadow: var(--accent-glow) !important;
}

/* Native Metric Cards */
[data-testid="stMetric"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-md) !important;
    padding: 1.1rem 1.3rem !important;
    backdrop-filter: blur(16px) !important;
    transition: all 0.3s !important;
}
[data-testid="stMetric"]:hover { border-color: var(--border-hover) !important; }
[data-testid="stMetricLabel"] p {
    color: var(--text-secondary) !important;
    font-size: 0.7rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
}
[data-testid="stMetricValue"] {
    color: var(--accent) !important;
    font-family: 'JetBrains Mono', monospace !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: var(--bg-card) !important;
    border-radius: var(--radius-sm) !important;
    padding: 4px !important;
    gap: 3px !important;
    border: 1px solid var(--border) !important;
    backdrop-filter: blur(12px) !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: var(--text-secondary) !important;
    font-weight: 600 !important;
    border-radius: 8px !important;
    transition: all 0.2s !important;
}
.stTabs [aria-selected="true"] {
    background: var(--accent-dim) !important;
    color: var(--accent) !important;
}

/* DataFrame */
.stDataFrame { border-radius: var(--radius-sm) !important; overflow: hidden !important; }

/* Progress */
.stProgress > div > div {
    background: linear-gradient(90deg, var(--accent), var(--success)) !important;
    border-radius: 10px !important;
}

/* Inputs */
.stSelectbox [data-baseweb="select"] > div,
.stTextInput input, .stNumberInput input {
    background: rgba(17,34,64,0.9) !important;
    border-color: var(--border) !important;
    color: var(--text-primary) !important;
}

/* Slider */
.stSlider [data-baseweb="slider"] [data-testid="stTickBarMin"],
.stSlider [data-baseweb="slider"] [data-testid="stTickBarMax"] {
    color: var(--text-secondary) !important;
}

/* Hide branding */
#MainMenu, footer, header { visibility: hidden; }
</style>
"""

# ═══════════════════════════════════════════════════════════════════
# PAGE SETUP HELPER
# ═══════════════════════════════════════════════════════════════════

def setup_page(title="NeuralAttend Pro", icon="🎯"):
    """Inject global styles and configure the page."""
    try:
        st.set_page_config(
            page_title=title,
            page_icon=icon,
            layout="wide",
            initial_sidebar_state="expanded",
        )
    except st.errors.StreamlitAPIException:
        pass  # Already set on main app
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def inject_css():
    """Just inject CSS without set_page_config (for sub-pages)."""
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# REUSABLE CARD COMPONENTS
# ═══════════════════════════════════════════════════════════════════

def kpi_card(label: str, value: str, sub: str = "", color: str = "accent",
             icon: str = "", delta: str = ""):
    """Render a single glassmorphism KPI card."""
    color_map = {
        "accent":  ("#64FFDA", "rgba(100,255,218,0.12)"),
        "success": ("#00E676", "rgba(0,230,118,0.12)"),
        "warning": ("#FFD54F", "rgba(255,213,79,0.12)"),
        "error":   ("#FF5252", "rgba(255,82,82,0.12)"),
        "purple":  ("#C678DD", "rgba(198,120,221,0.12)"),
        "orange":  ("#E5C07B", "rgba(229,192,123,0.12)"),
        "blue":    ("#61AFEF", "rgba(97,175,239,0.12)"),
    }
    fg, bg = color_map.get(color, color_map["accent"])
    delta_html = ""
    if delta:
        delta_color = "#00E676" if delta.startswith("+") else "#FF5252"
        delta_html = f'<div style="font-size:0.72rem; color:{delta_color}; margin-top:2px;">{delta}</div>'

    st.markdown(f"""
    <div style="
        background: rgba(17,34,64,0.85);
        border: 1px solid rgba(100,255,218,0.1);
        border-top: 2px solid {fg};
        border-radius: 16px;
        padding: 1.2rem 1.4rem;
        backdrop-filter: blur(16px);
        transition: all 0.3s ease;
        box-shadow: 0 4px 24px rgba(0,0,0,0.3);
        height: 100%;
    " onmouseover="this.style.borderColor='{fg}40'" onmouseout="this.style.borderTopColor='{fg}'; this.style.borderColor='rgba(100,255,218,0.1)'">
        <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
            <span style="font-size:1.1rem;">{icon}</span>
            <span style="font-size:0.68rem; letter-spacing:0.12em; text-transform:uppercase; color:#8892B0; font-weight:600;">{label}</span>
        </div>
        <div style="font-family:'JetBrains Mono',monospace; font-size:2rem; font-weight:700; color:{fg}; line-height:1.1;">{value}</div>
        {delta_html}
        <div style="font-size:0.7rem; color:#8892B0; margin-top:4px;">{sub}</div>
    </div>
    """, unsafe_allow_html=True)


def section_header(title: str, subtitle: str = ""):
    """Render a styled section header."""
    sub_html = f'<p style="color:#8892B0; font-size:0.9rem; margin:0; margin-top:4px;">{subtitle}</p>' if subtitle else ""
    st.markdown(f"""
    <div style="margin: 1.5rem 0 1rem;">
        <h2 style="
            font-family:'Syne',sans-serif;
            font-size:1.6rem;
            font-weight:800;
            color:#E6F1FF;
            margin:0;
            letter-spacing:-0.02em;
        ">{title}</h2>
        {sub_html}
        <div style="height:2px; background:linear-gradient(90deg,#64FFDA,transparent); margin-top:10px; border-radius:2px;"></div>
    </div>
    """, unsafe_allow_html=True)


def status_badge(text: str, status: str = "live"):
    """Render a status pill badge."""
    colors = {
        "live":    ("#00E676", "rgba(0,230,118,0.12)"),
        "idle":    ("#FF5252", "rgba(255,82,82,0.12)"),
        "paused":  ("#FFD54F", "rgba(255,213,79,0.12)"),
        "info":    ("#64FFDA", "rgba(100,255,218,0.12)"),
    }
    fg, bg = colors.get(status, colors["info"])
    dot = "●" if status == "live" else "○"
    st.markdown(f"""
    <span style="
        display:inline-block;
        padding:4px 14px;
        border-radius:20px;
        border:1px solid {fg};
        background:{bg};
        color:{fg};
        font-size:0.72rem;
        font-weight:600;
        letter-spacing:0.1em;
        font-family:'JetBrains Mono',monospace;
    ">{dot} {text}</span>
    """, unsafe_allow_html=True)


def alert_box(message: str, level: str = "info"):
    """Render a styled alert box."""
    styles = {
        "success": ("#00E676", "rgba(0,230,118,0.08)", "✅"),
        "warning": ("#FFD54F", "rgba(255,213,79,0.08)", "⚠️"),
        "error":   ("#FF5252", "rgba(255,82,82,0.08)", "🚨"),
        "info":    ("#64FFDA", "rgba(100,255,218,0.08)", "ℹ️"),
    }
    fg, bg, icon = styles.get(level, styles["info"])
    st.markdown(f"""
    <div style="
        border:1px solid {fg};
        background:{bg};
        border-radius:10px;
        padding:0.75rem 1.1rem;
        color:{fg};
        font-weight:600;
        font-size:0.9rem;
        margin:0.5rem 0;
    ">{icon} {message}</div>
    """, unsafe_allow_html=True)


def glass_card(content_html: str, padding: str = "1.5rem"):
    """Wrap content in a glassmorphism card."""
    st.markdown(f"""
    <div style="
        background: rgba(17,34,64,0.85);
        border: 1px solid rgba(100,255,218,0.1);
        border-radius: 16px;
        padding: {padding};
        backdrop-filter: blur(16px);
        box-shadow: 0 4px 24px rgba(0,0,0,0.3);
        margin-bottom: 1rem;
    ">{content_html}</div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# SIDEBAR BRAND HEADER
# ═══════════════════════════════════════════════════════════════════

def sidebar_brand():
    """Render the brand header in the sidebar."""
    st.sidebar.markdown("""
    <div style="text-align:center; padding:1.2rem 0 0.5rem; border-bottom:1px solid rgba(100,255,218,0.1); margin-bottom:1rem;">
        <div style="font-size:1.8rem; margin-bottom:6px;">🎯</div>
        <div style="
            font-family:'Syne',sans-serif;
            font-size:1.1rem;
            font-weight:800;
            background:linear-gradient(135deg,#64FFDA,#00E676);
            -webkit-background-clip:text;
            -webkit-text-fill-color:transparent;
            letter-spacing:-0.01em;
        ">NeuralAttend Pro</div>
        <div style="
            font-family:'JetBrains Mono',monospace;
            font-size:0.58rem;
            letter-spacing:0.2em;
            color:#8892B0;
            margin-top:4px;
            text-transform:uppercase;
        ">v3.0 · AI-Powered Analytics</div>
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# SESSION STATE INITIALISATION
# ═══════════════════════════════════════════════════════════════════

def init_session_state():
    """Initialize all shared session state keys."""
    from collections import deque
    defaults = {
        # Monitoring state
        "running":          False,
        "paused":           False,
        "session_id":       None,
        "session_start":    None,
        # Counters
        "total_frames":     0,
        "detected_frames":  0,
        "peak_count":       0,
        "total_detections": 0,
        "alert_count":      0,
        "unique_count":     0,
        "current_count":    0,
        "current_fps":      0.0,
        "avg_confidence":   0.0,
        # Data stores
        "history":          deque(maxlen=300),
        "fps_history":      deque(maxlen=300),
        "cumulative_log":   [],
        "csv_rows":         [],
        "session_log":      [],
        "alert_triggered":  False,
        # Settings
        "conf_thresh":      0.40,
        "reid_thresh":      0.60,
        "camera_idx":       0,
        "model_choice":     "yolov8n.pt",
        "use_gpu":          False,
        "theme":            "dark",
        "subject_name":     "",
        "room_name":        "",
        "instructor":       "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ═══════════════════════════════════════════════════════════════════
# UTILITY HELPERS
# ═══════════════════════════════════════════════════════════════════

def now_str() -> str:
    return datetime.datetime.now().strftime("%H:%M:%S")

def ts_full() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def session_id_gen() -> str:
    return datetime.datetime.now().strftime("SES-%Y%m%d-%H%M%S")

def format_duration(seconds: int) -> str:
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    if h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"

def log_entry(entry_type: str, message: str, count=None):
    """Append an entry to the cumulative event log."""
    ts = ts_full()
    row = {"timestamp": ts, "type": entry_type, "message": message, "count": count or 0}
    st.session_state.cumulative_log.append(row)
    if count is not None:
        st.session_state.csv_rows.append({
            "Timestamp": ts,
            "Student_Count": count,
            "Event": message,
            "Session": st.session_state.get("session_id", "—"),
            "Subject": st.session_state.get("subject_name", "—"),
            "Room": st.session_state.get("room_name", "—"),
        })