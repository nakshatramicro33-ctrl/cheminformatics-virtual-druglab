"""
Color palette and UI theme helpers for the Drug-Likeness Virtual Lab.

Palette direction: Clinical navy-slate surfaces with bioluminescent teal
and scientific cyan accents for medicinal chemistry and cheminformatics UIs.
"""

from dataclasses import dataclass
import html
import streamlit as st


@dataclass(frozen=True)
class DrugLabPalette:
    bg_primary: str = "#07111f"
    bg_secondary: str = "#0d1b30"
    surface_card: str = "rgba(15, 31, 54, 0.82)"
    surface_subtle: str = "rgba(255, 255, 255, 0.04)"
    border_subtle: str = "rgba(148, 163, 184, 0.18)"
    border_accent: str = "rgba(20, 184, 166, 0.42)"

    text_primary: str = "#f1f5f9"
    text_secondary: str = "#cbd5e1"
    text_muted: str = "#94a3b8"

    accent_teal: str = "#14b8a6"
    accent_cyan: str = "#38bdf8"
    accent_indigo: str = "#818cf8"

    status_pass: str = "#22c55e"
    status_warn: str = "#f59e0b"
    status_fail: str = "#f43f5e"

    viewer_bg: str = "#081324"
    radar_colours: tuple[str, ...] = ("#14b8a6", "#38bdf8", "#f59e0b")


PALETTE = DrugLabPalette()


def apply_drug_lab_theme(palette: DrugLabPalette = PALETTE) -> None:
    """Inject medicinal-chemistry color tokens and component styles."""
    st.markdown(
        f"""
        <style>
        :root {{
            --lab-bg-primary: {palette.bg_primary};
            --lab-bg-secondary: {palette.bg_secondary};
            --lab-surface: {palette.surface_card};
            --lab-border: {palette.border_subtle};
            --lab-accent: {palette.accent_teal};
            --lab-accent-alt: {palette.accent_cyan};
            --lab-text: {palette.text_primary};
            --lab-text-muted: {palette.text_muted};
        }}

        .stApp {{
            background:
                radial-gradient(circle at 12% 4%, rgba(20, 184, 166, 0.16), transparent 36%),
                radial-gradient(circle at 88% 8%, rgba(56, 189, 248, 0.14), transparent 38%),
                linear-gradient(180deg, {palette.bg_secondary} 0%, {palette.bg_primary} 100%);
            color: {palette.text_primary};
        }}

        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #091526 0%, #060e1a 100%);
            border-right: 1px solid {palette.border_subtle};
        }}

        h1, h2, h3, h4 {{
            color: {palette.text_primary} !important;
            letter-spacing: -0.02em;
        }}

        .lab-hero {{
            padding: 1.5rem 1.75rem;
            border-radius: 20px;
            background: linear-gradient(
                125deg,
                rgba(20, 184, 166, 0.16),
                rgba(56, 189, 248, 0.10) 55%,
                rgba(13, 27, 48, 0.85) 100%
            );
            border: 1px solid {palette.border_accent};
            box-shadow: 0 12px 32px rgba(2, 8, 20, 0.35);
        }}

        .lab-hero p {{
            color: {palette.text_secondary};
            font-size: 1rem;
            line-height: 1.65;
            margin-bottom: 0;
        }}

        .lab-pill {{
            display: inline-block;
            padding: 0.22rem 0.65rem;
            margin-bottom: 0.65rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            color: {palette.accent_teal};
            background: rgba(20, 184, 166, 0.12);
            border: 1px solid rgba(20, 184, 166, 0.35);
        }}

        .student-header {{
            text-align: center;
            padding: 1.2rem 1.4rem;
            margin: 0.75rem 0 1.25rem;
            border-radius: 18px;
            background: {palette.surface_card};
            border: 1px solid {palette.border_subtle};
        }}

        .project-heading {{
            color: {palette.text_primary};
            font-size: 1.35rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
        }}

        .created-label {{
            color: {palette.accent_cyan};
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.14em;
            text-transform: uppercase;
        }}

        .student-name {{
            color: {palette.text_primary};
            font-size: 1.2rem;
            font-weight: 600;
            margin-top: 0.2rem;
        }}

        .student-roll {{
            color: {palette.text_muted};
            font-size: 0.95rem;
            margin-top: 0.2rem;
            overflow-wrap: anywhere;
        }}

        .project-tagline {{
            color: {palette.accent_teal};
            font-size: 0.85rem;
            font-weight: 500;
            margin-top: 0.7rem;
        }}

        [data-testid="stMetric"] {{
            background: {palette.surface_card};
            border: 1px solid {palette.border_subtle};
            border-radius: 14px;
            padding: 0.85rem 1rem;
        }}

        [data-testid="stMetricValue"] {{
            color: {palette.accent_cyan} !important;
        }}

        .stButton > button {{
            border-radius: 10px;
            border: 1px solid {palette.border_accent};
            background: rgba(20, 184, 166, 0.14);
            color: {palette.text_primary};
            font-weight: 500;
            transition: all 0.15s ease;
        }}

        .stButton > button:hover {{
            border-color: {palette.accent_cyan};
            background: rgba(56, 189, 248, 0.20);
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_lab_hero(title: str, subtitle: str, badge_text: str = "Medicinal Chemistry · ADME Screening") -> None:
    st.markdown(
        f"""
        <div class="lab-hero">
            <div class="lab-pill">{html.escape(badge_text)}</div>
            <h1>{html.escape(title)}</h1>
            <p>{html.escape(subtitle)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
