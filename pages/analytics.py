"""
Analytics Page — Deep-dive charts and statistical insights across all sessions.
"""

import streamlit as st
import pandas as pd
import numpy as np
import datetime
from components import section_header, kpi_card, alert_box, glass_card

try:
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    PLOTLY_OK = True
except ImportError:
    PLOTLY_OK = False

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(17,34,64,0.5)",
    font_color="#8892B0",
    font_family="Inter, sans-serif",
    margin=dict(l=10, r=10, t=40, b=10),
    xaxis=dict(gridcolor="rgba(100,255,218,0.06)", zerolinecolor="rgba(100,255,218,0.1)"),
    yaxis=dict(gridcolor="rgba(100,255,218,0.06)", zerolinecolor="rgba(100,255,218,0.1)"),
)


def _get_session_df() -> pd.DataFrame:
    logs = st.session_state.get("session_log", [])
    if not logs:
        return pd.DataFrame()
    df = pd.DataFrame(logs)
    return df


def _get_frame_df() -> pd.DataFrame:
    rows = st.session_state.get("csv_rows", [])
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    if "Timestamp" in df.columns:
        df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce")
        df["Hour"] = df["Timestamp"].dt.hour
        df["Minute"] = df["Timestamp"].dt.minute
    return df


def _no_data_card(msg: str = "No data yet. Run monitoring sessions to unlock analytics."):
    alert_box(msg, "info")


def render():
    section_header("📊 Analytics", "Statistical insights from your monitoring sessions")

    if not PLOTLY_OK:
        alert_box("Plotly is not installed. Run `pip install plotly` for full analytics.", "warning")

    df_sess   = _get_session_df()
    df_frames = _get_frame_df()
    has_sess  = not df_sess.empty
    has_frames= not df_frames.empty

    # ── Top KPI Strip ─────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    k1, k2, k3, k4, k5 = st.columns(5)

    total_sessions = len(df_sess) if has_sess else 0
    avg_peak  = round(df_sess["peak_count"].mean(), 1) if has_sess and "peak_count" in df_sess.columns else 0
    max_peak  = df_sess["peak_count"].max() if has_sess and "peak_count" in df_sess.columns else 0
    total_det = df_sess["total_det"].sum() if has_sess and "total_det" in df_sess.columns else 0
    total_alerts = df_sess["alert_count"].sum() if has_sess and "alert_count" in df_sess.columns else 0

    with k1: kpi_card("Sessions", str(total_sessions), "total recorded", "accent", "📅")
    with k2: kpi_card("Avg Peak", str(avg_peak), "students / session", "success", "📈")
    with k3: kpi_card("All-Time Peak", str(max_peak), "highest ever", "purple", "🏆")
    with k4: kpi_card("Total Detections", str(int(total_det)), "across all sessions", "orange", "🔢")
    with k5: kpi_card("Capacity Alerts", str(int(total_alerts)), "threshold breaches", "error", "🚨")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Tab layout ────────────────────────────────────────────────
    tab_trend, tab_dist, tab_heatmap, tab_compare = st.tabs([
        "📉  Trends", "📦  Distribution", "🌡  Heatmap", "🆚  Compare"
    ])

    # ─────────────────────────────────────────────────────────────
    # TAB 1 — Trends
    # ─────────────────────────────────────────────────────────────
    with tab_trend:
        st.markdown("<br>", unsafe_allow_html=True)

        # Live session history chart
        history = list(st.session_state.get("history", []))
        fps_hist = list(st.session_state.get("fps_history", []))

        if history and PLOTLY_OK:
            section_header("Live Session Timeline", "Current or last session detection trace")
            fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                                row_heights=[0.65, 0.35], vertical_spacing=0.06)
            fig.add_trace(go.Scatter(
                y=history, mode="lines",
                line=dict(color="#64FFDA", width=2.5),
                fill="tozeroy", fillcolor="rgba(100,255,218,0.08)",
                name="Students",
            ), row=1, col=1)
            if fps_hist:
                fig.add_trace(go.Scatter(
                    y=fps_hist, mode="lines",
                    line=dict(color="#C678DD", width=1.5),
                    name="FPS",
                ), row=2, col=1)
            fig.update_layout(
                **PLOTLY_LAYOUT,
                height=360,
                legend=dict(orientation="h", y=-0.08, font=dict(color="#8892B0")),
            )
            fig.update_yaxes(title_text="Students", row=1, col=1, title_font_color="#8892B0")
            fig.update_yaxes(title_text="FPS",      row=2, col=1, title_font_color="#8892B0")
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        elif not history:
            _no_data_card()

        # Session peak trend
        if has_sess and PLOTLY_OK and "peak_count" in df_sess.columns:
            st.markdown("<br>", unsafe_allow_html=True)
            section_header("Peak Attendance Trend", "Session-over-session peak students")
            x_labels = df_sess.get("session_id", pd.Series(range(len(df_sess)))).tolist()
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(
                x=x_labels, y=df_sess["peak_count"].tolist(),
                marker_color="rgba(100,255,218,0.7)",
                marker_line_color="rgba(100,255,218,0.3)",
                name="Peak",
            ))
            if "peak_count" in df_sess.columns:
                avg_line = df_sess["peak_count"].mean()
                fig2.add_hline(y=avg_line, line_dash="dot",
                               line_color="#FFD54F",
                               annotation_text=f"Avg {avg_line:.1f}",
                               annotation_font_color="#FFD54F")
            fig2.update_layout(**PLOTLY_LAYOUT, height=260, yaxis_title="Peak Students")
            st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

    # ─────────────────────────────────────────────────────────────
    # TAB 2 — Distribution
    # ─────────────────────────────────────────────────────────────
    with tab_dist:
        st.markdown("<br>", unsafe_allow_html=True)

        if not has_frames and not history:
            _no_data_card()
        else:
            counts_data = (
                df_frames["Student_Count"].dropna().tolist()
                if has_frames and "Student_Count" in df_frames.columns
                else list(st.session_state.get("history", []))
            )

            if counts_data and PLOTLY_OK:
                section_header("Student Count Distribution", "Frequency of each detection count")
                dc1, dc2 = st.columns(2)

                with dc1:
                    fig_hist = go.Figure(go.Histogram(
                        x=counts_data,
                        nbinsx=max(int(max(counts_data) - min(counts_data) + 1), 5),
                        marker_color="rgba(100,255,218,0.6)",
                        marker_line_color="rgba(100,255,218,0.3)",
                        marker_line_width=1,
                    ))
                    fig_hist.update_layout(**PLOTLY_LAYOUT, height=280,
                                           xaxis_title="Student Count",
                                           yaxis_title="Frequency",
                                           title=dict(text="Histogram", font=dict(color="#E6F1FF", size=13)))
                    st.plotly_chart(fig_hist, use_container_width=True,
                                    config={"displayModeBar": False})

                with dc2:
                    fig_box = go.Figure(go.Box(
                        y=counts_data,
                        marker_color="#64FFDA",
                        line_color="#64FFDA",
                        fillcolor="rgba(100,255,218,0.12)",
                        name="Counts",
                        boxpoints="outliers",
                        jitter=0.3,
                    ))
                    fig_box.update_layout(**PLOTLY_LAYOUT, height=280,
                                          yaxis_title="Count",
                                          title=dict(text="Box Plot", font=dict(color="#E6F1FF", size=13)))
                    st.plotly_chart(fig_box, use_container_width=True,
                                    config={"displayModeBar": False})

                # Descriptive stats
                st.markdown("<br>", unsafe_allow_html=True)
                arr = np.array(counts_data)
                stats_cols = st.columns(5)
                stat_items = [
                    ("Mean", f"{arr.mean():.2f}", "avg detection"),
                    ("Median", f"{np.median(arr):.1f}", "midpoint"),
                    ("Std Dev", f"{arr.std():.2f}", "spread"),
                    ("Min", str(int(arr.min())), "lowest frame"),
                    ("Max", str(int(arr.max())), "highest frame"),
                ]
                colors = ["accent", "success", "purple", "orange", "warning"]
                for col, (label, val, sub), color in zip(stats_cols, stat_items, colors):
                    with col:
                        kpi_card(label, val, sub, color)

    # ─────────────────────────────────────────────────────────────
    # TAB 3 — Heatmap
    # ─────────────────────────────────────────────────────────────
    with tab_heatmap:
        st.markdown("<br>", unsafe_allow_html=True)

        if not has_frames or "Hour" not in df_frames.columns:
            _no_data_card("Heatmap requires frame-level timestamp data. Run a longer session.")
        elif PLOTLY_OK:
            section_header("Hourly Activity Heatmap", "Average student count by hour and minute")

            df_hm = df_frames.dropna(subset=["Hour", "Minute", "Student_Count"]).copy()
            df_hm["MinuteBin"] = (df_hm["Minute"] // 5) * 5  # 5-min buckets

            pivot = (
                df_hm.groupby(["Hour", "MinuteBin"])["Student_Count"]
                .mean()
                .reset_index()
                .pivot(index="Hour", columns="MinuteBin", values="Student_Count")
                .fillna(0)
            )

            fig_hm = go.Figure(go.Heatmap(
                z=pivot.values,
                x=[f":{str(m).zfill(2)}" for m in pivot.columns],
                y=[f"{h:02d}:00" for h in pivot.index],
                colorscale=[[0, "#0A192F"], [0.5, "#64FFDA"], [1, "#00E676"]],
                hoverongaps=False,
                colorbar=dict(
                    title=dict(
                        text="Avg Students",
                        font=dict(color="#8892B0")
                    ),
                    tickfont=dict(color="#8892B0"),
                ),
            ))
            fig_hm.update_layout(**PLOTLY_LAYOUT, height=360,
                                  xaxis_title="Minute (within hour)",
                                  yaxis_title="Hour of Day")
            st.plotly_chart(fig_hm, use_container_width=True,
                            config={"displayModeBar": False})

            # Busiest hour callout
            if not pivot.empty:
                hour_avg = pivot.mean(axis=1)
                busiest = hour_avg.idxmax()
                st.markdown(
                    f'<div style="text-align:center; color:#8892B0; font-size:0.85rem; margin-top:0.5rem;">'
                    f'Busiest hour: <span style="color:#64FFDA; font-weight:700;">{busiest:02d}:00</span> '
                    f'with avg <span style="color:#64FFDA; font-weight:700;">{hour_avg[busiest]:.1f}</span> students'
                    f'</div>',
                    unsafe_allow_html=True
                )

    # ─────────────────────────────────────────────────────────────
    # TAB 4 — Session Comparison
    # ─────────────────────────────────────────────────────────────
    with tab_compare:
        st.markdown("<br>", unsafe_allow_html=True)

        if not has_sess or len(df_sess) < 2:
            _no_data_card("At least 2 sessions required for comparison. Run more sessions.")
        elif PLOTLY_OK:
            section_header("Session Comparison", "Side-by-side metrics across sessions")

            x_labels = df_sess.get("session_id", pd.Series(range(len(df_sess)))).tolist()

            fig_cmp = make_subplots(
                rows=1, cols=3,
                subplot_titles=["Peak Count", "Total Detections", "Alert Count"],
                horizontal_spacing=0.08,
            )

            metrics = [
                ("peak_count",  "#64FFDA"),
                ("total_det",   "#C678DD"),
                ("alert_count", "#FF5252"),
            ]

            for i, (col, color) in enumerate(metrics, start=1):
                if col in df_sess.columns:
                    fig_cmp.add_trace(go.Bar(
                        x=x_labels,
                        y=df_sess[col].tolist(),
                        marker_color=color,
                        showlegend=False,
                    ), row=1, col=i)

            fig_cmp.update_layout(
                **PLOTLY_LAYOUT,
                height=320,
                plot_bgcolor="rgba(17,34,64,0.5)",
            )
            for ax in ["xaxis", "xaxis2", "xaxis3"]:
                fig_cmp.update_layout(**{ax: dict(gridcolor="rgba(100,255,218,0.06)")})
            for ax in ["yaxis", "yaxis2", "yaxis3"]:
                fig_cmp.update_layout(**{ax: dict(gridcolor="rgba(100,255,218,0.06)")})

            st.plotly_chart(fig_cmp, use_container_width=True,
                            config={"displayModeBar": False})

            # Table view
            st.markdown("<br>", unsafe_allow_html=True)
            show_cols = ["session_id", "date", "subject", "peak_count", "total_det", "alert_count"]
            show_cols = [c for c in show_cols if c in df_sess.columns]
            rename_map = {
                "session_id":  "Session",
                "date":        "Date",
                "subject":     "Subject",
                "peak_count":  "Peak",
                "total_det":   "Detections",
                "alert_count": "Alerts",
            }
            display_df = df_sess[show_cols].rename(columns=rename_map)
            st.dataframe(display_df.reset_index(drop=True),
                         use_container_width=True, hide_index=True)