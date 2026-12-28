"""Cinematic dark theme styling, KPI cards, formatting helpers, and Plotly layout."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

# Consistent cinematic palette across dashboard pages
PALETTE = {
    "bg": "#0B0F19",
    "surface": "#131926",
    "surface_alt": "#1A2234",
    "border": "#26324A",
    "gold": "#F5B942",
    "gold_soft": "#FDE68A",
    "teal": "#2EC4B6",
    "coral": "#E5534B",
    "blue": "#58A6FF",
    "purple": "#A78BFA",
    "text": "#F1F5F9",
    "muted": "#94A3B8",
}

COLOR_SEQUENCE = [
    PALETTE["gold"],
    PALETTE["teal"],
    PALETTE["blue"],
    PALETTE["purple"],
    PALETTE["coral"],
    "#38BDF8",
    "#34D399",
    "#FB923C",
]


def apply_cinematic_theme() -> None:
    """Inject refined cinematic dark CSS for cards, headers, sidebar, and typography."""
    st.markdown(
        f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

            .stApp {{
                background: radial-gradient(circle at top right, #161F33 0%, {PALETTE["bg"]} 45%, #070A12 100%);
                color: {PALETTE["text"]};
                font-family: 'Inter', sans-serif;
            }}

            section[data-testid="stSidebar"] {{
                background: linear-gradient(180deg, #0E1422 0%, #0A0E18 100%);
                border-right: 1px solid {PALETTE["border"]};
            }}

            .reel-hero {{
                background: linear-gradient(135deg, rgba(245, 185, 66, 0.14) 0%, rgba(19, 25, 38, 0.96) 52%, rgba(46, 196, 182, 0.10) 100%);
                border: 1px solid {PALETTE["border"]};
                border-left: 4px solid {PALETTE["gold"]};
                border-radius: 14px;
                padding: 1.4rem 1.8rem;
                margin-bottom: 1.25rem;
            }}
            .reel-hero h1 {{
                font-family: 'Playfair Display', Georgia, serif;
                color: {PALETTE["text"]};
                margin: 0 0 0.3rem 0;
                font-size: 2.05rem;
                letter-spacing: 0.3px;
            }}
            .reel-hero p {{
                color: {PALETTE["muted"]};
                margin: 0;
                font-size: 0.98rem;
                line-height: 1.5;
            }}
            .reel-badge {{
                display: inline-block;
                background: rgba(245, 185, 66, 0.16);
                color: {PALETTE["gold"]};
                border: 1px solid rgba(245, 185, 66, 0.35);
                border-radius: 999px;
                padding: 0.18rem 0.7rem;
                font-size: 0.74rem;
                font-weight: 600;
                letter-spacing: 0.6px;
                text-transform: uppercase;
                margin-bottom: 0.5rem;
            }}

            .kpi-card {{
                background: linear-gradient(160deg, {PALETTE["surface_alt"]} 0%, {PALETTE["surface"]} 100%);
                border: 1px solid {PALETTE["border"]};
                border-top: 3px solid {PALETTE["gold"]};
                border-radius: 12px;
                padding: 1rem 1.15rem;
                height: 100%;
                box-shadow: 0 6px 20px rgba(0, 0, 0, 0.25);
            }}
            .kpi-label {{
                color: {PALETTE["muted"]};
                font-size: 0.78rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.6px;
                margin-bottom: 0.35rem;
            }}
            .kpi-value {{
                color: {PALETTE["text"]};
                font-size: 1.65rem;
                font-weight: 700;
                line-height: 1.15;
                margin-bottom: 0.2rem;
            }}
            .kpi-sub {{
                color: {PALETTE["teal"]};
                font-size: 0.78rem;
                font-weight: 500;
            }}

            .section-note {{
                background: rgba(19, 25, 38, 0.85);
                border: 1px solid {PALETTE["border"]};
                border-left: 3px solid {PALETTE["teal"]};
                border-radius: 10px;
                padding: 0.75rem 1rem;
                font-size: 0.88rem;
                color: {PALETTE["muted"]};
                margin: 0.5rem 0 1rem 0;
            }}
            .movie-spotlight {{
                background: linear-gradient(160deg, #162033 0%, #101624 100%);
                border: 1px solid {PALETTE["border"]};
                border-radius: 12px;
                padding: 1.2rem 1.4rem;
                margin-top: 0.5rem;
            }}
            .kw-pill {{
                display: inline-block;
                background: rgba(88, 166, 255, 0.14);
                color: {PALETTE["blue"]};
                border: 1px solid rgba(88, 166, 255, 0.30);
                border-radius: 999px;
                padding: 0.15rem 0.6rem;
                margin: 0.15rem 0.2rem 0.15rem 0;
                font-size: 0.78rem;
            }}
            .stTabs [data-baseweb="tab-list"] {{
                gap: 0.4rem;
            }}
            .stTabs [data-baseweb="tab"] {{
                background-color: {PALETTE["surface"]};
                border-radius: 8px 8px 0 0;
                border: 1px solid {PALETTE["border"]};
                padding: 0.45rem 0.9rem;
                color: {PALETTE["muted"]};
            }}
            .stTabs [aria-selected="true"] {{
                background-color: {PALETTE["surface_alt"]};
                border-top: 2px solid {PALETTE["gold"]};
                color: {PALETTE["gold"]};
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero(badge: str, title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="reel-hero">
            <div class="reel-badge">{badge}</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str, value: str, subtext: str = "", accent: str | None = None
) -> None:
    border_style = f"border-top-color: {accent};" if accent else ""
    st.markdown(
        f"""
        <div class="kpi-card" style="{border_style}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{subtext}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly_fig(fig: go.Figure, title: str | None = None, height: int = 420) -> go.Figure:
    """Apply consistent dark cinematic styling to any Plotly figure."""
    layout_kwargs = dict(
        template="plotly_dark",
        paper_bgcolor="rgba(19, 25, 38, 0.85)",
        plot_bgcolor="rgba(11, 15, 25, 0.65)",
        font=dict(family="Inter, sans-serif", color=PALETTE["text"], size=12),
        height=height,
        margin=dict(l=40, r=25, t=55 if title else 35, b=40),
        xaxis=dict(gridcolor="rgba(38, 50, 74, 0.55)", zerolinecolor="rgba(38, 50, 74, 0.8)"),
        yaxis=dict(gridcolor="rgba(38, 50, 74, 0.55)", zerolinecolor="rgba(38, 50, 74, 0.8)"),
        legend=dict(
            bgcolor="rgba(19, 25, 38, 0.7)",
            bordercolor=PALETTE["border"],
            borderwidth=1,
        ),
        hoverlabel=dict(
            bgcolor="#1A2234",
            bordercolor=PALETTE["gold"],
            font=dict(color=PALETTE["text"]),
        ),
    )
    if title:
        layout_kwargs["title"] = dict(
            text=title,
            x=0.02,
            font=dict(size=16, color=PALETTE["text"]),
        )
    fig.update_layout(**layout_kwargs)
    return fig


def format_currency(amount: float | int | None) -> str:
    """Format a USD dollar figure into a compact human-readable string."""
    if amount is None or amount != amount:  # handles NaN
        return "N/A"
    sign = "-" if amount < 0 else ""
    abs_val = abs(float(amount))
    if abs_val >= 1e9:
        return f"{sign}${abs_val / 1e9:.2f}B"
    if abs_val >= 1e6:
        return f"{sign}${abs_val / 1e6:.1f}M"
    if abs_val >= 1e3:
        return f"{sign}${abs_val / 1e3:.0f}K"
    return f"{sign}${abs_val:,.0f}"
