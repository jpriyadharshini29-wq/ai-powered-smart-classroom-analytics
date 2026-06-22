"""
Attendance Records Page — Browse, search, filter, and export session logs
and per-frame detection records.
"""

import streamlit as st
import pandas as pd
import datetime
import io
from components import section_header, kpi_card, alert_box, glass_card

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


def _session_df() -> pd.DataFrame:
    """Build a DataFrame from session_log entries."""
    logs = st.session_state.get("session_log", [])
    if not logs:
        return pd.DataFrame()
    df = pd.DataFrame(logs)
    if "duration_s" in df.columns:
        df["Duration"] = df["duration_s"].apply(
            lambda s: f"{int(s)//60}m {int(s)%60}s" if pd.notna(s) else "—"
        )
    col_map = {
        "session_id":  "Session ID",
        "date":        "Date",
        "time":        "Time",
        "subject":     "Subject",
        "room":        "Room",
        "instructor":  "Instructor",
        "Duration":    "Duration",
        "peak_count":  "Peak Students",
        "total_det":   "Total Detections",
        "alert_count": "Alerts",
        "total_frames":"Total Frames",
    }
    df = df.rename(columns=col_map)
    keep = [v for v in col_map.values() if v in df.columns]
    return df[keep]


def _csv_df() -> pd.DataFrame:
    """Build a DataFrame from per-frame csv_rows entries."""
    rows = st.session_state.get("csv_rows", [])
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows)


def render():
    section_header("📋 Attendance Records", "Session history and per-frame detection data")

    tab_sessions, tab_frames, tab_export = st.tabs([
        "📅  Session History", "🖼  Frame Log", "💾  Export Data"
    ])

    # ═══════════════════════════════════════════════════════════════
    # TAB 1 — Session History
    # ═══════════════════════════════════════════════════════════════
    with tab_sessions:
        df_sess = _session_df()

        if df_sess.empty:
            st.markdown("<br>", unsafe_allow_html=True)
            alert_box("No sessions recorded yet. Run a monitoring session to populate this table.", "info")
        else:
            # ── Summary KPIs ──────────────────────────────────────
            st.markdown("<br>", unsafe_allow_html=True)
            k1, k2, k3, k4 = st.columns(4)
            with k1:
                kpi_card("Total Sessions", str(len(df_sess)), "recorded", "accent", "📅")
            with k2:
                peak_col = "Peak Students"
                best = df_sess[peak_col].max() if peak_col in df_sess.columns else 0
                kpi_card("Highest Attendance", str(best), "peak across all sessions", "success", "🏆")
            with k3:
                alert_col = "Alerts"
                total_alerts = df_sess[alert_col].sum() if alert_col in df_sess.columns else 0
                kpi_card("Total Alerts", str(total_alerts), "capacity breaches", "error", "🚨")
            with k4:
                avg_peak = round(df_sess[peak_col].mean(), 1) if peak_col in df_sess.columns else 0
                kpi_card("Avg Peak / Session", str(avg_peak), "students", "purple", "📊")

            st.markdown("<br>", unsafe_allow_html=True)

            # ── Filters ───────────────────────────────────────────
            with st.expander("🔍  Filter Records", expanded=False):
                fc1, fc2, fc3 = st.columns(3)
                with fc1:
                    subjects = ["All"] + sorted(df_sess["Subject"].dropna().unique().tolist()) \
                        if "Subject" in df_sess.columns else ["All"]
                    sel_subj = st.selectbox("Subject", subjects)
                with fc2:
                    rooms = ["All"] + sorted(df_sess["Room"].dropna().unique().tolist()) \
                        if "Room" in df_sess.columns else ["All"]
                    sel_room = st.selectbox("Room", rooms)
                with fc3:
                    search_id = st.text_input("Search Session ID", placeholder="SES-…")

            filtered = df_sess.copy()
            if sel_subj != "All" and "Subject" in filtered.columns:
                filtered = filtered[filtered["Subject"] == sel_subj]
            if sel_room != "All" and "Room" in filtered.columns:
                filtered = filtered[filtered["Room"] == sel_room]
            if search_id and "Session ID" in filtered.columns:
                filtered = filtered[filtered["Session ID"].str.contains(search_id, case=False, na=False)]

            st.markdown(
                f'<div style="color:#8892B0; font-size:0.8rem; margin-bottom:0.5rem;">'
                f'Showing {len(filtered)} of {len(df_sess)} sessions</div>',
                unsafe_allow_html=True
            )
            st.dataframe(
                filtered.reset_index(drop=True),
                use_container_width=True,
                hide_index=True,
            )

            # ── Peak attendance bar chart ─────────────────────────
            if PLOTLY_OK and peak_col in df_sess.columns and len(df_sess) > 1:
                st.markdown("<br>", unsafe_allow_html=True)
                section_header("Peak Attendance Per Session", "")
                fig = go.Figure(go.Bar(
                    x=df_sess.get("Session ID", list(range(len(df_sess)))),
                    y=df_sess[peak_col],
                    marker_color="#64FFDA",
                    marker_line_color="rgba(100,255,218,0.3)",
                    marker_line_width=1,
                ))
                fig.update_layout(**PLOTLY_LAYOUT, height=260,
                                  yaxis_title="Peak Students",
                                  xaxis_title="Session")
                st.plotly_chart(fig, use_container_width=True,
                                config={"displayModeBar": False})

    # ═══════════════════════════════════════════════════════════════
    # TAB 2 — Frame Log
    # ═══════════════════════════════════════════════════════════════
    with tab_frames:
        df_frames = _csv_df()

        if df_frames.empty:
            st.markdown("<br>", unsafe_allow_html=True)
            alert_box("No frame-level data yet. Start a monitoring session to capture per-frame counts.", "info")
        else:
            st.markdown("<br>", unsafe_allow_html=True)

            # Mini stats
            k1, k2, k3 = st.columns(3)
            with k1:
                kpi_card("Total Frames Logged", str(len(df_frames)), "with detections", "accent", "🖼")
            with k2:
                col = "Student_Count"
                avg_c = round(df_frames[col].mean(), 1) if col in df_frames.columns else 0
                kpi_card("Avg Students / Frame", str(avg_c), "mean detected", "success", "📊")
            with k3:
                max_c = df_frames[col].max() if col in df_frames.columns else 0
                kpi_card("Max in Single Frame", str(max_c), "peak frame", "warning", "📈")

            st.markdown("<br>", unsafe_allow_html=True)

            # Filter by session
            if "Session" in df_frames.columns:
                sessions_avail = ["All"] + df_frames["Session"].dropna().unique().tolist()
                sel_session = st.selectbox("Filter by Session", sessions_avail, key="frame_session_sel")
                if sel_session != "All":
                    df_frames = df_frames[df_frames["Session"] == sel_session]

            # Line chart of count over log entries
            if PLOTLY_OK and "Student_Count" in df_frames.columns and len(df_frames) > 1:
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    y=df_frames["Student_Count"].tolist(),
                    mode="lines",
                    line=dict(color="#64FFDA", width=2),
                    fill="tozeroy",
                    fillcolor="rgba(100,255,218,0.07)",
                    name="Students",
                ))
                fig.update_layout(**PLOTLY_LAYOUT, height=220,
                                  showlegend=False, yaxis_title="Count")
                st.plotly_chart(fig, use_container_width=True,
                                config={"displayModeBar": False})

            st.dataframe(
                df_frames.reset_index(drop=True),
                use_container_width=True,
                hide_index=True,
                height=320,
            )

    # ═══════════════════════════════════════════════════════════════
    # TAB 3 — Export
    # ═══════════════════════════════════════════════════════════════
    with tab_export:
        st.markdown("<br>", unsafe_allow_html=True)
        section_header("Export Data", "Download your session and frame data")

        df_sess = _session_df()
        df_frames = _csv_df()

        ex1, ex2 = st.columns(2)

        with ex1:
            glass_card("""
            <div style="text-align:center; padding:1rem 0 0.5rem;">
                <div style="font-size:2rem; margin-bottom:0.5rem;">📅</div>
                <div style="font-size:1rem; font-weight:700; color:#64FFDA;">Session History CSV</div>
                <div style="color:#8892B0; font-size:0.8rem; margin-top:0.4rem;">
                    One row per monitoring session with summary stats
                </div>
            </div>
            """)
            if df_sess.empty:
                alert_box("No session data to export.", "info")
            else:
                csv_bytes = df_sess.to_csv(index=False).encode()
                st.download_button(
                    label="⬇ Download Session CSV",
                    data=csv_bytes,
                    file_name=f"sessions_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

        with ex2:
            glass_card("""
            <div style="text-align:center; padding:1rem 0 0.5rem;">
                <div style="font-size:2rem; margin-bottom:0.5rem;">🖼</div>
                <div style="font-size:1rem; font-weight:700; color:#64FFDA;">Frame Log CSV</div>
                <div style="color:#8892B0; font-size:0.8rem; margin-top:0.4rem;">
                    Per-frame timestamped detection counts
                </div>
            </div>
            """)
            if df_frames.empty:
                alert_box("No frame data to export.", "info")
            else:
                csv_bytes2 = df_frames.to_csv(index=False).encode()
                st.download_button(
                    label="⬇ Download Frame CSV",
                    data=csv_bytes2,
                    file_name=f"frames_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

        # Combined Excel export
        if not df_sess.empty or not df_frames.empty:
            st.markdown("<br>", unsafe_allow_html=True)
            section_header("Excel Export", "All data in a single workbook")
            try:
                buf = io.BytesIO()
                with pd.ExcelWriter(buf, engine="openpyxl") as writer:
                    if not df_sess.empty:
                        df_sess.to_excel(writer, sheet_name="Sessions", index=False)
                    if not df_frames.empty:
                        df_frames.to_excel(writer, sheet_name="Frame Log", index=False)
                buf.seek(0)
                st.download_button(
                    label="⬇ Download Excel Workbook (.xlsx)",
                    data=buf,
                    file_name=f"neuralattend_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=False,
                )
            except Exception as e:
                alert_box(f"Excel export unavailable: {e}. Use CSV instead.", "warning")