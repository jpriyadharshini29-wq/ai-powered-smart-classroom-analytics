"""
╔══════════════════════════════════════════════════════════════════╗
║         AI-POWERED SMART CLASSROOM ANALYTICS SYSTEM              ║
║              NeuralAttend  — Main Entry Point                    ║
╚══════════════════════════════════════════════════════════════════╝

Entry point for the multi-page Streamlit dashboard.
Handles routing, sidebar navigation, and shared state.
"""

import streamlit as st
from components import setup_page, sidebar_brand, inject_css, init_session_state

# ─── Page config MUST be first Streamlit call ─────────────────────
st.set_page_config(
    page_title="NeuralAttend Pro",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Inject global CSS ────────────────────────────────────────────
inject_css()

# ─── Init shared session state ────────────────────────────────────
init_session_state()

# ─── Sidebar Navigation ───────────────────────────────────────────
sidebar_brand()

st.sidebar.markdown("""
<div style="font-size:0.65rem; letter-spacing:0.15em; color:#7A6050;
            text-transform:uppercase; font-weight:700; margin-bottom:8px;
            font-family:'DM Sans',sans-serif;">
  Navigation
</div>
""", unsafe_allow_html=True)

NAV_ITEMS = {
    "🏠  Dashboard":          "dashboard",
    "📡  Live Monitoring":    "live_monitoring",
    "📋  Attendance Records": "attendance_records",
    "📊  Analytics":          "analytics",
    "⚙️  Settings":           "settings",
    "ℹ️  About Project":      "about",
}

# Use radio for clean navigation
page_key = st.sidebar.radio(
    label="nav",
    options=list(NAV_ITEMS.keys()),
    label_visibility="collapsed",
)
selected_page = NAV_ITEMS[page_key]

# ─── Optional session status in sidebar ───────────────────────────
st.sidebar.markdown("<br>", unsafe_allow_html=True)
if st.session_state.running and not st.session_state.paused:
    st.sidebar.markdown("""
    <div style="background:rgba(39,174,96,0.08); border:1.5px solid #27AE60;
                border-radius:10px; padding:8px 12px; text-align:center;">
        <span style="color:#27AE60; font-size:0.72rem; font-weight:700;
                     letter-spacing:0.10em; font-family:'DM Mono',monospace;">
            ● MONITORING ACTIVE
        </span>
    </div>
    """, unsafe_allow_html=True)
elif st.session_state.paused:
    st.sidebar.markdown("""
    <div style="background:rgba(230,126,34,0.08); border:1.5px solid #E67E22;
                border-radius:10px; padding:8px 12px; text-align:center;">
        <span style="color:#E67E22; font-size:0.72rem; font-weight:700;
                     letter-spacing:0.10em; font-family:'DM Mono',monospace;">
            ⏸ SESSION PAUSED
        </span>
    </div>
    """, unsafe_allow_html=True)
else:
    st.sidebar.markdown("""
    <div style="background:rgba(192,57,43,0.06); border:1.5px solid rgba(192,57,43,0.25);
                border-radius:10px; padding:8px 12px; text-align:center;">
        <span style="color:#C0392B; font-size:0.72rem; font-weight:700;
                     letter-spacing:0.10em; font-family:'DM Mono',monospace;">
            ○ STANDBY
        </span>
    </div>
    """, unsafe_allow_html=True)

st.sidebar.markdown("<br>", unsafe_allow_html=True)
st.sidebar.markdown("""
<div style="font-size:0.6rem; color:#A89080; text-align:center; padding-top:1rem;
            border-top:1px solid rgba(201,168,124,0.25); font-family:'DM Sans',sans-serif;">
    Built with ❤ using Streamlit + YOLO<br>
    <span style="color:#C0392B; font-weight:600;">NeuralAttend Pro v3.0</span>
</div>
""", unsafe_allow_html=True)

# ─── Page Router ──────────────────────────────────────────────────
if selected_page == "dashboard":
    from pages.dashboard import render
    render()
elif selected_page == "live_monitoring":
    from pages.live_monitoring import render
    render()
elif selected_page == "attendance_records":
    from pages.attendance_records import render
    render()
elif selected_page == "analytics":
    from pages.analytics import render
    render()
elif selected_page == "settings":
    from pages.settings import render
    render()
elif selected_page == "about":
    from pages.about import render
    render()