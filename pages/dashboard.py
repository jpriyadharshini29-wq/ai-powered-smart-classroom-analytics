"""
Dashboard Page — Landing overview with hero metrics and quick stats.
"""

import streamlit as st
import pandas as pd
import numpy as np
import datetime
import time
from components import (
    section_header, kpi_card, glass_card, alert_box, status_badge, log_entry
)

# ─── Plotly import (graceful fallback) ────────────────────────────
try:
    import plotly.graph_objects as go
    import plotly.express as px
    PLOTLY_OK = True
except ImportError:
    PLOTLY_OK = False

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(17,34,64,0.5)",
    font_color="#8892B0",
    font_family="Inter, sans-serif",
    margin=dict(l=10, r=10, t=30, b=10),
    xaxis=dict(gridcolor="rgba(100,255,218,0.06)", zerolinecolor="rgba(100,255,218,0.1)"),
    yaxis=dict(gridcolor="rgba(100,255,218,0.06)", zerolinecolor="rgba(100,255,218,0.1)"),
)

def render():
    import streamlit as st
    st.title("Dashboard")
    
def render():
    # ── Hero Header ───────────────────────────────────────────────
    st.markdown("""
    <div style="text-align:center; padding:2.5rem 0 2rem;">
        <div style="
            font-family:'Syne',sans-serif;
            font-size:clamp(1.6rem,4vw,2.8rem);
            font-weight:800;
            background:linear-gradient(135deg,#64FFDA 0%,#00E676 50%,#64FFDA 100%);
            -webkit-background-clip:text;
            -webkit-text-fill-color:transparent;
            letter-spacing:-0.03em;
            line-height:1.1;
            margin-bottom:0.8rem;
        ">AI-Powered Smart Classroom<br>Analytics System</div>
        <p style="color:#8892B0; font-size:1rem; max-width:560px; margin:0 auto 1.2rem;">
            Real-time student detection, tracking, and attendance intelligence
            powered by YOLOv8 computer vision.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── Live Status Row ───────────────────────────────────────────
    col_status, col_session, col_time = st.columns([1, 2, 1])
    with col_status:
        if st.session_state.running and not st.session_state.paused:
            status_badge("MONITORING ACTIVE", "live")
        elif st.session_state.paused:
            status_badge("SESSION PAUSED", "paused")
        else:
            status_badge("SYSTEM STANDBY", "idle")

    with col_session:
        sess_name = st.session_state.get("subject_name", "") or "No active session"
        st.markdown(f"""
        <div style="text-align:center; padding:4px 0;">
            <span style="color:#8892B0; font-size:0.8rem;">Current Session: </span>
            <span style="color:#64FFDA; font-size:0.85rem; font-weight:600;">{sess_name}</span>
        </div>
        """, unsafe_allow_html=True)

    with col_time:
        st.markdown(f"""
        <div style="text-align:right; padding:4px 0;">
            <span style="color:#8892B0; font-size:0.8rem; font-family:'JetBrains Mono',monospace;">
                {datetime.datetime.now().strftime("%a %b %d, %Y · %H:%M")}
            </span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── KPI Cards Row 1 ───────────────────────────────────────────
    section_header("Live Metrics", "Real-time detection data from the active session")

    c1, c2, c3, c4, c5, c6 = st.columns(6)

    curr = st.session_state.get("current_count", 0)
    unique = st.session_state.get("unique_count", 0)
    total_det = st.session_state.get("total_detections", 0)
    fps = st.session_state.get("current_fps", 0.0)
    peak = st.session_state.get("peak_count", 0)
    conf = st.session_state.get("avg_confidence", 0.0)

    if st.session_state.get("session_start"):
        elapsed = int(time.time() - st.session_state.session_start)
        avg_dur = f"{elapsed // 60}m {elapsed % 60}s"
    else:
        avg_dur = "—"

    with c1:
        kpi_card("Current Students", str(curr), "persons in frame", "accent", "👥")
    with c2:
        kpi_card("Unique Students", str(unique), "tracked this session", "success", "🔍")
    with c3:
        kpi_card("Total Entries", str(total_det), "cumulative detections", "purple", "📊")
    with c4:
        kpi_card("Session Duration", avg_dur, "active monitoring time", "orange", "⏱")
    with c5:
        kpi_card("Live FPS", f"{fps:.1f}", "frames per second", "blue", "⚡")
    with c6:
        kpi_card("Avg Confidence", f"{conf:.0%}", "detection confidence", "warning", "🎯")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts Row ────────────────────────────────────────────────
    section_header("Session Overview", "Detection trends and distribution")

    col_chart, col_dist = st.columns([2, 1])

    history = list(st.session_state.get("history", []))

    with col_chart:
        st.markdown("""
        <div style="background:rgba(17,34,64,0.85); border:1px solid rgba(100,255,218,0.1);
                    border-radius:16px; padding:1.2rem; backdrop-filter:blur(16px);">
            <div style="font-size:0.8rem; font-weight:600; color:#64FFDA; margin-bottom:0.5rem;
                        letter-spacing:0.06em; text-transform:uppercase;">
                📈 Live Detection Timeline
            </div>
        """, unsafe_allow_html=True)

        if history and PLOTLY_OK:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                y=history,
                mode="lines",
                line=dict(color="#64FFDA", width=2.5),
                fill="tozeroy",
                fillcolor="rgba(100,255,218,0.07)",
                name="Students",
                hovertemplate="Frame %{x}<br>Count: %{y}<extra></extra>",
            ))
            fig.update_layout(
                **PLOTLY_LAYOUT,
                height=220,
                showlegend=False,
                yaxis_title="Students",
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        elif history:
            df_h = pd.DataFrame({"Count": history})
            st.line_chart(df_h, color="#64FFDA", height=200)
        else:
            st.markdown("""
            <div style="height:200px; display:flex; align-items:center; justify-content:center;
                        color:#8892B0; font-size:0.85rem;">
                Start monitoring to see live data
            </div>
            """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    with col_dist:
        st.markdown("""
        <div style="background:rgba(17,34,64,0.85); border:1px solid rgba(100,255,218,0.1);
                    border-radius:16px; padding:1.2rem; backdrop-filter:blur(16px); height:100%;">
            <div style="font-size:0.8rem; font-weight:600; color:#64FFDA; margin-bottom:0.5rem;
                        letter-spacing:0.06em; text-transform:uppercase;">
                🍩 Active vs Idle
            </div>
        """, unsafe_allow_html=True)

        if history and PLOTLY_OK:
            occ = st.session_state.get("detected_frames", 0)
            total_f = st.session_state.get("total_frames", 1)
            idle_f = max(total_f - occ, 0)
            fig2 = go.Figure(go.Pie(
                labels=["Active", "Idle"],
                values=[occ, idle_f],
                hole=0.6,
                marker_colors=["#64FFDA", "#112240"],
                textinfo="percent",
                textfont=dict(color="#E6F1FF", size=11),
            ))
            fig2.update_layout(
                **PLOTLY_LAYOUT,
                height=220,
                showlegend=True,
                legend=dict(orientation="h", y=-0.1, font=dict(color="#8892B0", size=10)),
            )
            st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
        else:
            st.markdown("""
            <div style="height:200px; display:flex; align-items:center; justify-content:center;
                        color:#8892B0; font-size:0.85rem; text-align:center;">
                No session data<br>yet
            </div>
            """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Recent Events ─────────────────────────────────────────────
    section_header("Recent Events", "Last activity from the monitoring log")

    logs = st.session_state.get("cumulative_log", [])
    recent = logs[-8:][::-1] if logs else []

    if recent:
        type_colors = {"INFO": "#64FFDA", "WARN": "#FFD54F", "ALERT": "#FF5252"}
        rows_html = ""
        for r in recent:
            tc = type_colors.get(r["type"], "#8892B0")
            rows_html += f"""
            <div style="display:flex; gap:12px; padding:8px 0; border-bottom:1px solid rgba(100,255,218,0.06); align-items:center;">
                <span style="font-family:'JetBrains Mono',monospace; font-size:0.68rem; color:#8892B0; white-space:nowrap;">{r['timestamp']}</span>
                <span style="font-size:0.68rem; font-weight:700; color:{tc}; min-width:40px;">{r['type']}</span>
                <span style="font-size:0.8rem; color:#CCD6F6;">{r['message']}</span>
            </div>"""

        glass_card(f"""
        <div style="font-size:0.8rem; font-weight:600; color:#64FFDA; margin-bottom:0.8rem;
                    letter-spacing:0.06em; text-transform:uppercase;">🗒 Event Feed</div>
        {rows_html}
        """)
    else:
        alert_box("No events logged yet. Start a monitoring session.", "info")

    # ── Quick Start CTA ───────────────────────────────────────────
    if not st.session_state.running:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <div style="
            background:linear-gradient(135deg,rgba(100,255,218,0.08),rgba(0,230,118,0.05));
            border:1px solid rgba(100,255,218,0.2);
            border-radius:20px;
            padding:2rem;
            text-align:center;
        ">
            <div style="font-size:2.5rem; margin-bottom:0.5rem;">📡</div>
            <div style="font-family:'Syne',sans-serif; font-size:1.3rem; font-weight:800;
                        color:#64FFDA; margin-bottom:0.5rem;">Ready to Monitor</div>
            <p style="color:#8892B0; font-size:0.9rem; margin-bottom:0;">
                Navigate to <strong style="color:#E6F1FF;">Live Monitoring</strong> in the sidebar
                to start a detection session.
            </p>
        </div>
        """, unsafe_allow_html=True)