import asyncio
import hmac
import json
import tempfile
import uuid
import html
import os
from pathlib import Path
import time
from typing import Any

from dotenv import load_dotenv
import inngest
import requests
import streamlit as st
import streamlit.components.v1 as components

load_dotenv()

# -----------------------------------------------------------------------------
# 1. Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="RAG Workspace",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------------
# 2. Design System CSS (Discourse AI Chatbot UI Kit - Warm Graphite & Sand Tokens)
# -----------------------------------------------------------------------------
DARK_THEME_TOKENS = """
  /* Discourse True Dark Mode Tokens (Warm Slate/Graphite Palette - image_036746) */
  --bg-app: #363432;
  --bg-sidebar: #2E2C2A;
  --bg-panel: #444240;
  --bg-panel-hover: #4D4A47;
  --bg-message-user: #3E3B38;
  --bg-message-assistant: #444240;
  --bg-composer: #444240;
  --bg-empty: radial-gradient(circle at 50% 0%, rgba(168, 152, 134, 0.14), rgba(68, 66, 64, 0.94) 70%);
  --bg-upload: linear-gradient(145deg, rgba(244, 241, 236, 0.05), rgba(46, 44, 42, 0.92));

  /* Borders */
  --border: #565350;
  --border-strong: #686460;
  --border-sidebar: #4A4744;
  --border-accent: #8A847E;
  --border-dashed: #76726D;

  /* Text Hierarchy */
  --text-primary: #F4F1EC;
  --text-secondary: #C4BEB6;
  --text-muted: #9E978E;
  --text-accent: #E7E2DA;

  /* Accent & CTA Buttons */
  --accent: #E7E2DA;
  --accent-strong: #262422;
  --accent-soft: rgba(244, 241, 236, 0.10);
  --btn-primary-bg: #F4F1EC;
  --btn-primary-text: #231F1B;

  /* Brand Mark Badge */
  --brand-mark-bg: #262422;
  --brand-mark-color: #F4F1EC;
  --brand-mark-border: #4A4744;

  /* Status Tokens */
  --success: #4ADE80;
  --warning: #FBBF24;
  --error: #F87171;

  /* Alert Tokens - Dark Mode */
  --alert-error-bg: #3B2323;
  --alert-error-border: #F87171;
  --alert-error-text: #FEE2E2;

  --alert-warning-bg: #3A2E1B;
  --alert-warning-border: #FBBF24;
  --alert-warning-text: #FEF3C7;

  --alert-success-bg: #1D3328;
  --alert-success-border: #4ADE80;
  --alert-success-text: #DCFCE7;

  --alert-info-bg: #444240;
  --alert-info-border: #8A847E;
  --alert-info-text: #F4F1EC;

  /* Radii */
  --radius-sm: 10px;
  --radius-md: 14px;
  --radius-lg: 20px;
  --radius-pill: 999px;

  /* Shadows */
  --shadow-sm: 0 6px 18px rgba(15, 14, 13, 0.24);
  --shadow-md: 0 16px 36px rgba(15, 14, 13, 0.34);
"""

BEIGE_THEME_TOKENS = """
  /* Discourse Warm Beige / Parchment Tokens (Rich Warm Sand Palette) */
  --bg-app: #E9DFCE;
  --bg-sidebar: #DFD3BE;
  --bg-panel: #F3ECE0;
  --bg-panel-hover: #EAE0CE;
  --bg-message-user: #E3D7C2;
  --bg-message-assistant: #F3ECE0;
  --bg-composer: #F3ECE0;
  --bg-empty: radial-gradient(circle at 50% 0%, rgba(255, 250, 242, 0.65), rgba(243, 236, 224, 0.95) 72%);
  --bg-upload: linear-gradient(145deg, rgba(243, 236, 224, 0.8), rgba(223, 211, 190, 0.9));

  /* Borders */
  --border: #CFC2AC;
  --border-strong: #BCAE96;
  --border-sidebar: #CFC2AC;
  --border-accent: #8C7D68;
  --border-dashed: #A89982;

  /* Text Hierarchy */
  --text-primary: #231F1B;
  --text-secondary: #4A423A;
  --text-muted: #6E6459;
  --text-accent: #231F1B;

  /* Accent & CTA Buttons */
  --accent: #231F1B;
  --accent-strong: #231F1B;
  --accent-soft: rgba(35, 31, 27, 0.08);
  --btn-primary-bg: #231F1B;
  --btn-primary-text: #F6F0E4;

  /* Brand Mark Badge */
  --brand-mark-bg: #F3ECE0;
  --brand-mark-color: #231F1B;
  --brand-mark-border: #CFC2AC;

  /* Status Tokens */
  --success: #2F6F5E;
  --warning: #B45309;
  --error: #B91C1C;

  /* Alert Tokens - Light (Beige) Mode */
  --alert-error-bg: #FDECEC;
  --alert-error-border: #DC2626;
  --alert-error-text: #7F1D1D;

  --alert-warning-bg: #FEF3C7;
  --alert-warning-border: #D97706;
  --alert-warning-text: #78350F;

  --alert-success-bg: #ECFDF5;
  --alert-success-border: #059669;
  --alert-success-text: #064E3B;

  --alert-info-bg: #F3ECE0;
  --alert-info-border: #8C7D68;
  --alert-info-text: #231F1B;

  /* Radii */
  --radius-sm: 10px;
  --radius-md: 14px;
  --radius-lg: 20px;
  --radius-pill: 999px;

  /* Shadows */
  --shadow-sm: 0 4px 14px rgba(35, 31, 27, 0.06);
  --shadow-md: 0 12px 28px rgba(35, 31, 27, 0.09);
"""

COMMON_STYLES = """
/* Global Font Defaults & Base Text Cascading */
html, body, [class*="css"], .stApp {
  font-family: 'Geist', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  color: var(--text-primary);
}

/* App Background & Base Layout */
.stApp {
  background-color: var(--bg-app);
  color: var(--text-primary);
}

/* Global Markdown text color inheritance */
.stMarkdown,
[data-testid="stMarkdownContainer"] {
  color: inherit;
}
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span {
  color: inherit;
}

/* Header & Controls - sidebar collapse button accessible, toolbar minimal */
#MainMenu,
footer {
  visibility: hidden !important;
  height: 0 !important;
}
[data-testid="stDecoration"] {
  display: none !important;
}
[data-testid="stToast"] {
  display: none !important;
}

/* Deploy Button Elimination */
[data-testid="stAppDeployButton"],
button[data-testid="stAppDeployButton"],
.stAppDeployButton,
div[data-testid="stToolbar"] [data-testid="stAppDeployButton"],
[data-testid="stHeader"] [data-testid="stAppDeployButton"],
header [data-testid="stAppDeployButton"],
button:has([data-testid="stAppDeployButton"]) {
  display: none !important;
  visibility: hidden !important;
  width: 0 !important;
  height: 0 !important;
  padding: 0 !important;
  margin: 0 !important;
  opacity: 0 !important;
  pointer-events: none !important;
  overflow: hidden !important;
}

[data-testid="stHeader"] {
  background: transparent !important;
  border: none !important;
  height: 3rem !important;
  z-index: 99 !important;
  display: flex !important;
  align-items: center !important;
}

/* Sidebar collapse/expand controls wrapper reset - No double-box artifact */
[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
}

/* Sidebar collapse/expand buttons clean card styling */
button[aria-label="Expand sidebar"],
button[aria-label="Collapse sidebar"],
button[data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarCollapsedControl"] button,
[data-testid="collapsedControl"] button {
  visibility: visible !important;
  display: flex !important;
  opacity: 1 !important;
  align-items: center !important;
  justify-content: center !important;
  color: var(--text-primary) !important;
  background: var(--bg-panel) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
  box-shadow: var(--shadow-sm) !important;
  cursor: pointer !important;
  width: 2.1rem !important;
  height: 2.1rem !important;
  padding: 0 !important;
}
[data-testid="collapsedControl"] button:hover,
[data-testid="stSidebarCollapseButton"] button:hover,
[data-testid="stSidebarCollapsedControl"] button:hover,
button[aria-label="Expand sidebar"]:hover,
button[aria-label="Collapse sidebar"]:hover,
button[data-testid="stExpandSidebarButton"]:hover {
  background: var(--bg-panel-hover) !important;
  border-color: var(--border-strong) !important;
}
[data-testid="stSidebarCollapseButton"] button svg,
[data-testid="stSidebarCollapseButton"] button [data-testid="stIconMaterial"],
button[data-testid="stExpandSidebarButton"] svg,
button[data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"] {
  color: var(--text-primary) !important;
  fill: var(--text-primary) !important;
}

/* Sidebar Styling (~300px fixed feel when expanded) */
[data-testid="stSidebar"] {
  background-color: var(--bg-sidebar);
  border-right: 1px solid var(--border-sidebar);
}
[data-testid="stSidebar"][aria-expanded="true"] {
  min-width: 300px !important;
  max-width: 320px !important;
}
[data-testid="stSidebar"] > div:first-child {
  padding: 1.25rem 1rem 1.5rem;
}

.block-container {
  max-width: 900px;
  padding: 2.5rem 2rem 1.5rem;
}

/* Brand Block */
.brand {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1.25rem;
}
.brand-mark {
  display: grid;
  place-items: center;
  width: 2.1rem;
  height: 2.1rem;
  border-radius: var(--radius-sm);
  background: var(--brand-mark-bg);
  color: var(--brand-mark-color) !important;
  border: 1px solid var(--brand-mark-border);
  font-size: 1.05rem;
  font-weight: 800;
  box-shadow: var(--shadow-sm);
}
.brand-name {
  color: var(--text-primary);
  font-family: 'Geist', sans-serif;
  font-size: 1rem;
  font-weight: 600;
  letter-spacing: -0.01em;
  line-height: 1.2;
}
.brand-subtitle {
  color: var(--text-muted);
  font-family: 'Geist', sans-serif;
  font-size: 0.72rem;
  margin-top: 0.1rem;
}

/* Section Headings (IBM Plex Mono) */
.side-heading {
  color: var(--text-muted);
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.68rem;
  font-weight: 500;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  margin: 1.15rem 0 0.45rem;
}

/* Document Row */
.doc-row {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  background: var(--bg-panel);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 0.5rem 0.65rem;
  margin-bottom: 0.35rem;
  box-shadow: var(--shadow-sm);
  transition: all 0.15s ease;
}
.doc-row:hover {
  background: var(--bg-panel-hover);
  border-color: var(--border-strong);
}
.doc-name {
  color: var(--text-primary);
  font-family: 'Geist', sans-serif;
  font-size: 0.78rem;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 205px;
}
.doc-meta {
  color: var(--text-muted);
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.68rem;
  margin-top: 0.1rem;
}

/* Status Dot Indicators */
.status-dot {
  width: 0.5rem;
  height: 0.5rem;
  border-radius: var(--radius-pill);
  background: var(--success);
  flex-shrink: 0;
}
.status-dot.pending {
  background: var(--warning);
}
.status-dot.failed {
  background: var(--error);
}
.status-copy {
  color: var(--text-secondary);
  font-family: 'Geist', sans-serif;
  font-size: 0.78rem;
  line-height: 1.35;
}

/* Source Pills (IBM Plex Mono) */
.source-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
  margin-top: 0.65rem;
}
.source-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  background: var(--bg-panel);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-pill);
  color: var(--text-primary) !important;
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.72rem;
  font-weight: 500;
  padding: 0.25rem 0.65rem;
  box-shadow: var(--shadow-sm);
}

/* Chat Messages */
[data-testid="stChatMessage"] {
  background-color: var(--bg-panel) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-md) !important;
  margin-bottom: 0.85rem;
  padding: 1rem 1.25rem;
  box-shadow: var(--shadow-sm);
  color: var(--text-primary) !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]),
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]),
[data-testid="stChatMessage"]:has([data-testid*="AvatarUser"]),
[data-testid="stChatMessage"]:has([aria-label*="user"]) {
  background-color: var(--bg-message-user) !important;
  border: 1px solid var(--border) !important;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]),
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]),
[data-testid="stChatMessage"]:has([data-testid*="AvatarAssistant"]),
[data-testid="stChatMessage"]:has([aria-label*="assistant"]) {
  background-color: var(--bg-message-assistant) !important;
  border: 1px solid var(--border) !important;
  box-shadow: var(--shadow-sm);
}

/* Explicit High-Contrast Scoping for Chat Message Text & Nested Elements */
[data-testid="stChatMessage"] [data-testid="stChatMessageContent"],
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"],
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] ul,
[data-testid="stChatMessage"] ol,
[data-testid="stChatMessage"] strong,
[data-testid="stChatMessage"] em,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] h1,
[data-testid="stChatMessage"] h2,
[data-testid="stChatMessage"] h3,
[data-testid="stChatMessage"] h4,
[data-testid="stChatMessage"] h5,
[data-testid="stChatMessage"] h6,
[data-testid="stChatMessage"] blockquote {
  color: var(--text-primary) !important;
}

[data-testid="stChatMessage"] code {
  background-color: var(--bg-sidebar) !important;
  color: var(--text-primary) !important;
  border: 1px solid var(--border) !important;
  border-radius: 4px !important;
  padding: 0.15rem 0.35rem !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 0.85em !important;
}
[data-testid="stChatMessage"] pre {
  background-color: var(--bg-sidebar) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
  padding: 0.75rem !important;
}
[data-testid="stChatMessage"] pre code {
  border: none !important;
  background: transparent !important;
}

.message-meta {
  color: var(--text-secondary) !important;
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.72rem;
  margin-top: 0.55rem;
}

/* Header & Theme Switcher Segmented Control */
.main-header {
  display: flex;
  align-items: center;
  gap: 0.65rem;
}
.main-header-title {
  font-family: 'Geist', sans-serif;
  font-size: 0.92rem;
  font-weight: 600;
  color: var(--text-primary);
}
.main-header-badge {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.7rem;
  font-weight: 500;
  letter-spacing: 0.04em;
  padding: 0.2rem 0.55rem;
  border-radius: var(--radius-pill);
  background: var(--bg-sidebar);
  color: var(--text-secondary);
  border: 1px solid var(--border-strong);
}

/* Theme Switcher Radio (High-Contrast Segmented Pill) */
div[data-testid="stRadio"] {
  display: flex !important;
  justify-content: flex-end !important;
  align-items: center !important;
}
div[data-testid="stRadio"] > label {
  display: none !important;
}
div[data-testid="stRadio"] [data-testid="stRadioGroup"],
div[data-testid="stRadio"] > div[role="radiogroup"] {
  display: inline-flex !important;
  flex-direction: row !important;
  gap: 0.25rem !important;
  background: var(--bg-sidebar) !important;
  padding: 0.2rem 0.3rem !important;
  border-radius: var(--radius-pill) !important;
  border: 1px solid var(--border-strong) !important;
  align-items: center !important;
}
/* Hide native radio circles completely */
div[data-testid="stRadio"] label[data-testid="stRadioOption"] > div > div:first-child,
div[data-testid="stRadio"] div[class*="ex50key4"],
div[data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child,
div[data-testid="stRadio"] input[type="radio"] {
  display: none !important;
}
div[data-testid="stRadio"] label[data-testid="stRadioOption"],
div[data-testid="stRadio"] label[data-baseweb="radio"] {
  border-radius: var(--radius-pill) !important;
  padding: 0.25rem 0.75rem !important;
  font-family: 'Geist', sans-serif !important;
  font-size: 0.74rem !important;
  font-weight: 500 !important;
  color: var(--text-secondary) !important;
  cursor: pointer !important;
  margin: 0 !important;
  transition: all 0.15s ease !important;
  background: transparent !important;
  border: 1px solid transparent !important;
  white-space: nowrap !important;
}
div[data-testid="stRadio"] label[data-testid="stRadioOption"]:hover,
div[data-testid="stRadio"] label[data-baseweb="radio"]:hover {
  color: var(--text-primary) !important;
}
div[data-testid="stRadio"] label[data-testid="stRadioOption"][data-selected="true"],
div[data-testid="stRadio"] label[data-testid="stRadioOption"]:has([data-selected="true"]),
div[data-testid="stRadio"] div[data-selected="true"] label[data-testid="stRadioOption"],
div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {
  background: var(--bg-panel) !important;
  color: var(--text-primary) !important;
  box-shadow: var(--shadow-sm) !important;
  font-weight: 600 !important;
  border: 1px solid var(--border) !important;
}
div[data-testid="stRadio"] label[data-testid="stRadioOption"] [data-testid="stMarkdownContainer"] p,
div[data-testid="stRadio"] label[data-baseweb="radio"] div[data-testid="stMarkdownContainer"] p {
  font-size: 0.74rem !important;
  margin: 0 !important;
  line-height: 1.2 !important;
  color: var(--text-secondary) !important;
  font-weight: 500 !important;
}
div[data-testid="stRadio"] label[data-testid="stRadioOption"]:hover [data-testid="stMarkdownContainer"] p,
div[data-testid="stRadio"] label[data-baseweb="radio"]:hover div[data-testid="stMarkdownContainer"] p {
  color: var(--text-primary) !important;
}
div[data-testid="stRadio"] label[data-testid="stRadioOption"][data-selected="true"] [data-testid="stMarkdownContainer"] p,
div[data-testid="stRadio"] div[data-selected="true"] label[data-testid="stRadioOption"] [data-testid="stMarkdownContainer"] p,
div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) div[data-testid="stMarkdownContainer"] p {
  color: var(--text-primary) !important;
  font-weight: 600 !important;
}

/* Empty State Hero Card (Playfair Display serif title with ambient glow) */
.empty-state-card {
  background: var(--bg-empty);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 2.2rem 2rem 1.8rem;
  text-align: center;
  margin: 0.25rem 0 0.85rem;
  box-shadow: var(--shadow-md);
}
.empty-eyebrow {
  color: var(--text-muted);
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.72rem;
  font-weight: 500;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  margin-bottom: 0.5rem;
}
.empty-title {
  color: var(--text-primary);
  font-family: 'Playfair Display', Georgia, serif;
  font-size: 2.05rem;
  font-weight: 600;
  letter-spacing: -0.02em;
  margin-bottom: 0.65rem;
  line-height: 1.25;
}
.empty-desc {
  color: var(--text-secondary);
  font-family: 'Geist', sans-serif;
  font-size: 0.92rem;
  line-height: 1.6;
  max-width: 520px;
  margin: 0 auto;
}
.suggested-section-label {
  color: var(--text-muted);
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.7rem;
  font-weight: 500;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  margin: 0.85rem 0 0.5rem;
}

/* Sleek Rounded 20px Discourse Prompt Card */
.main form[data-testid="stForm"] {
  background: var(--bg-composer);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg); /* 20px */
  padding: 1.25rem 1.4rem 1rem;
  margin-top: 0.85rem;
  box-shadow: var(--shadow-md);
}

[data-testid="stSidebar"] form[data-testid="stForm"] {
  background: transparent;
  border: 0;
  padding: 0;
  margin: 0;
  box-shadow: none;
}

div[data-testid="stTextArea"] textarea {
  background-color: var(--bg-sidebar) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-md) !important;
  color: var(--text-primary) !important;
  font-family: 'Geist', sans-serif !important;
  font-size: 0.92rem !important;
  line-height: 1.5 !important;
  height: 75px !important;
}
div[data-testid="stTextArea"] textarea::placeholder {
  color: var(--text-muted) !important;
  opacity: 1 !important;
  font-family: 'Geist', sans-serif !important;
  font-size: 0.92rem !important;
}
div[data-testid="stTextArea"] textarea:focus {
  background-color: var(--bg-panel) !important;
  border-color: var(--border-accent) !important;
  box-shadow: 0 0 0 1px var(--border-accent) !important;
}

/* Sidebar File Uploader (300px sidebar fit with gradient) */
[data-testid="stSidebar"] [data-testid="stFileUploader"] {
  width: 100% !important;
}
[data-testid="stSidebar"] section[data-testid="stFileUploaderDropzone"],
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"],
[data-testid="stSidebar"] div[data-testid="stFileUploaderDropzone"] {
  background: var(--bg-upload) !important;
  border: 1px dashed var(--border-dashed) !important;
  border-radius: var(--radius-md) !important;
  padding: 0.85rem 0.65rem !important;
  min-height: unset !important;
  color: var(--text-primary) !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: center !important;
  text-align: center !important;
  gap: 0.45rem !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] > div {
  background: transparent !important;
  padding: 0 !important;
  gap: 0.45rem !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button {
  background: var(--bg-sidebar) !important;
  border: 1px solid var(--border-strong) !important;
  color: var(--text-primary) !important;
  font-family: 'Geist', sans-serif !important;
  font-size: 0.74rem !important;
  font-weight: 500 !important;
  padding: 0.35rem 0.85rem !important;
  border-radius: var(--radius-pill) !important;
  white-space: nowrap !important;
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
  gap: 0.35rem !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button * {
  color: var(--text-primary) !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button [data-testid="stIconMaterial"],
[data-testid="stIconMaterial"] {
  font-family: 'Material Symbols Rounded', 'Material Symbols Outlined' !important;
  font-size: 1.1rem !important;
  line-height: 1 !important;
  display: inline-block !important;
  vertical-align: middle !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button:hover {
  background: var(--bg-panel-hover) !important;
  border-color: var(--border-accent) !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzoneInstructions"] {
  margin-top: 0.25rem !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzoneInstructions"] span {
  color: var(--text-muted) !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 0.68rem !important;
  line-height: 1.3 !important;
  display: block !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] small {
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 0.65rem !important;
  color: var(--text-muted) !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderFileData"] {
  background: var(--bg-panel) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
  color: var(--text-primary) !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderFileName"] {
  color: var(--text-primary) !important;
  font-family: 'Geist', sans-serif !important;
  font-size: 0.76rem !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderFileSize"] {
  color: var(--text-muted) !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 0.68rem !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderDeleteBtn"] button {
  color: var(--text-muted) !important;
}
[data-testid="stSidebar"] [data-testid="stFileUploaderDeleteBtn"] button:hover {
  color: var(--error) !important;
}

/* Sliders (React-Aria & BaseWeb) */
div[data-testid="stSlider"] {
  padding-top: 0.25rem;
}
div[data-testid="stSlider"] label,
div[data-testid="stSlider"] label p,
div[data-testid="stSlider"] [data-testid="stWidgetLabel"] p {
  color: var(--text-secondary) !important;
  font-family: 'Geist', sans-serif !important;
  font-size: 0.8rem !important;
  font-weight: 500 !important;
}
div[data-testid="stSliderThumbValue"],
div[data-testid="stSliderThumbValue"] p {
  color: var(--text-primary) !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 0.84rem !important;
  font-weight: 600 !important;
}
/* Slider Track (React-Aria e13xtgje5 & BaseWeb) */
div[data-testid="stSlider"] div[class*="e13xtgje5"],
div[data-testid="stSlider"] div[data-baseweb="slider"] > div > div {
  background-color: var(--border-strong) !important;
  height: 6px !important;
  border-radius: var(--radius-pill) !important;
}
div[data-testid="stSlider"] div[class*="e13xtgje5"] > div,
div[data-testid="stSlider"] div[data-baseweb="slider"] > div > div > div {
  background-color: var(--accent) !important;
  border-radius: var(--radius-pill) !important;
}
/* Slider Thumb (React-Aria e13xtgje3 & BaseWeb) */
div[data-testid="stSlider"] div[class*="e13xtgje3"],
div[data-testid="stSlider"] div[role="slider"] {
  background-color: var(--btn-primary-bg) !important;
  border: 2px solid var(--border-strong) !important;
  box-shadow: var(--shadow-sm) !important;
  width: 18px !important;
  height: 18px !important;
  border-radius: var(--radius-pill) !important;
}
div[data-testid="stSlider"] div[class*="e13xtgje3"]:hover,
div[data-testid="stSlider"] div[role="slider"]:hover {
  transform: scale(1.1) !important;
}
div[data-testid="stSlider"] svg {
  color: var(--text-muted) !important;
  fill: var(--text-muted) !important;
}

/* Buttons (CTA Primary & Secondary) */
div[data-testid="stButton"] button {
  border-radius: var(--radius-pill) !important;
  font-family: 'Geist', sans-serif !important;
  font-weight: 500 !important;
  font-size: 0.84rem !important;
  transition: all 0.2s ease !important;
  border: 1px solid var(--border) !important;
  background-color: var(--bg-panel) !important;
  color: var(--text-primary) !important;
}
div[data-testid="stButton"] button:hover {
  border-color: var(--border-strong) !important;
  color: var(--text-primary) !important;
  background-color: var(--bg-panel-hover) !important;
  transform: translateY(-1px) !important;
}
div[data-testid="stButton"] button * {
  color: var(--text-primary) !important;
}

/* Primary Form Submit Buttons */
div[data-testid="stFormSubmitButton"] button,
button[data-testid="stBaseButton-primaryFormSubmit"],
button[data-testid="stBaseButton-primary"] {
  background-color: var(--btn-primary-bg) !important;
  border: 1px solid var(--border-strong) !important;
  color: var(--btn-primary-text) !important;
  box-shadow: var(--shadow-sm) !important;
  border-radius: var(--radius-pill) !important;
  font-family: 'Geist', sans-serif !important;
  font-weight: 600 !important;
  font-size: 0.86rem !important;
  padding: 0.45rem 1.25rem !important;
  transition: all 0.2s ease !important;
}
div[data-testid="stFormSubmitButton"] button *,
button[data-testid="stBaseButton-primaryFormSubmit"] *,
button[data-testid="stBaseButton-primary"] * {
  color: var(--btn-primary-text) !important;
  font-weight: 600 !important;
}
div[data-testid="stFormSubmitButton"] button:hover,
button[data-testid="stBaseButton-primaryFormSubmit"]:hover,
button[data-testid="stBaseButton-primary"]:hover {
  background-color: var(--accent) !important;
  color: var(--btn-primary-text) !important;
  border-color: var(--border-accent) !important;
  transform: translateY(-1px) !important;
  box-shadow: var(--shadow-md) !important;
}
div[data-testid="stFormSubmitButton"] button:hover *,
button[data-testid="stBaseButton-primaryFormSubmit"]:hover *,
button[data-testid="stBaseButton-primary"]:hover * {
  color: var(--btn-primary-text) !important;
}

/* Suggested Question Buttons (Clean multi-line wrap without truncation) */
[data-testid="stColumn"] div[data-testid="stButton"] button {
  height: auto !important;
  min-height: 48px !important;
  white-space: normal !important;
  padding: 0.5rem 0.75rem !important;
  background: var(--bg-panel) !important;
  border: 1px solid var(--border) !important;
  color: var(--text-primary) !important;
  border-radius: var(--radius-md) !important;
  box-shadow: var(--shadow-sm) !important;
  width: 100% !important;
}
[data-testid="stColumn"] div[data-testid="stButton"] button:hover {
  border-color: var(--border-strong) !important;
  color: var(--text-primary) !important;
  background: var(--bg-panel-hover) !important;
  transform: translateY(-1px) !important;
  box-shadow: var(--shadow-md) !important;
}
[data-testid="stColumn"] div[data-testid="stButton"] button * {
  color: var(--text-primary) !important;
  white-space: normal !important;
  word-break: normal !important;
  word-wrap: break-word !important;
  text-overflow: clip !important;
  overflow: visible !important;
  line-height: 1.35 !important;
  text-align: center !important;
  font-family: 'Geist', sans-serif !important;
  font-size: 0.82rem !important;
}

/* Expanders */
[data-testid="stExpander"] {
  background: var(--bg-panel) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
  margin-top: 0.65rem !important;
  color: var(--text-primary) !important;
  box-shadow: var(--shadow-sm);
}
[data-testid="stExpander"] summary {
  color: var(--text-primary) !important;
  font-family: 'Geist', sans-serif !important;
  font-weight: 500 !important;
  font-size: 0.82rem !important;
}
[data-testid="stExpander"] summary:hover {
  color: var(--text-primary) !important;
  background: var(--bg-panel-hover) !important;
}
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary span {
  color: var(--text-primary) !important;
  font-weight: 500 !important;
}
[data-testid="stExpander"] summary svg {
  color: var(--text-muted) !important;
  fill: var(--text-muted) !important;
}
[data-testid="stExpanderDetails"] {
  color: var(--text-secondary) !important;
  background: var(--bg-panel) !important;
  border-top: 1px solid var(--border) !important;
  padding: 0.65rem 0.85rem !important;
}
[data-testid="stExpanderDetails"] p,
[data-testid="stExpanderDetails"] li,
[data-testid="stExpanderDetails"] span {
  color: var(--text-secondary) !important;
  font-size: 0.78rem !important;
  line-height: 1.4 !important;
}
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
  color: var(--text-secondary) !important;
  font-size: 0.76rem !important;
  line-height: 1.4 !important;
}

/* Code block styling (e.g. Latest event ID) */
[data-testid="stCodeBlock"],
[data-testid="stCode"] {
  background-color: var(--bg-sidebar) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-sm) !important;
}
[data-testid="stCodeBlock"] code,
[data-testid="stCode"] code {
  color: var(--text-primary) !important;
  font-family: 'IBM Plex Mono', monospace !important;
}

/* Alerts, Notifications & Status */
[data-testid="stAlert"] {
  border-radius: var(--radius-md) !important;
  background-color: var(--alert-info-bg) !important;
  background: var(--alert-info-bg) !important;
  border: 1px solid var(--alert-info-border) !important;
  box-shadow: var(--shadow-sm) !important;
  overflow: hidden !important;
}
[data-testid="stAlertContainer"],
[data-baseweb="notification"] {
  border-radius: var(--radius-md) !important;
  padding: 0.85rem 1.15rem !important;
}
[data-testid="stAlert"] [data-testid="stAlertContainer"],
[data-testid="stAlert"] [data-baseweb="notification"] {
  background-color: transparent !important;
  background: transparent !important;
  border: none !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span,
[data-testid="stAlert"] code {
  color: var(--alert-info-text) !important;
}

/* 1. Error / Failed Alerts (High Specificity) */
[data-testid="stAlert"]:has([data-testid*="Error"]),
[data-testid="stAlert"]:has([data-testid*="error"]),
[data-testid="stAlertContainer"]:has([data-testid*="Error"]),
[data-testid="stAlertContainer"]:has([data-testid*="error"]),
[data-testid="stAlertContentError"],
[data-baseweb="notification"][kind="negative"],
[data-testid="stAlert"]:has(svg[data-testid="stNotificationError"]),
div:has(> [data-testid="stAlertContentError"]) {
  background-color: var(--alert-error-bg) !important;
  background: var(--alert-error-bg) !important;
  border: 1px solid var(--alert-error-border) !important;
  color: var(--alert-error-text) !important;
}
[data-testid="stAlert"]:has([data-testid*="Error"]) [data-testid="stAlertContainer"],
[data-testid="stAlert"]:has([data-testid*="Error"]) [data-baseweb="notification"] {
  background-color: var(--alert-error-bg) !important;
  background: var(--alert-error-bg) !important;
  border: 1px solid var(--alert-error-border) !important;
  color: var(--alert-error-text) !important;
}
[data-testid="stAlert"]:has([data-testid*="Error"]) p,
[data-testid="stAlert"]:has([data-testid*="Error"]) div,
[data-testid="stAlert"]:has([data-testid*="Error"]) span,
[data-testid="stAlert"]:has([data-testid*="Error"]) code,
[data-testid="stAlert"]:has([data-testid*="Error"]) svg,
[data-testid="stAlertContentError"] p,
[data-testid="stAlertContentError"] div,
[data-testid="stAlertContentError"] span,
[data-testid="stAlertContentError"] code,
[data-testid="stAlertContentError"] svg,
[data-baseweb="notification"][kind="negative"] p,
[data-baseweb="notification"][kind="negative"] div,
[data-baseweb="notification"][kind="negative"] span,
[data-baseweb="notification"][kind="negative"] code,
[data-baseweb="notification"][kind="negative"] svg {
  color: var(--alert-error-text) !important;
  fill: var(--alert-error-text) !important;
}
[data-testid="stAlert"]:has([data-testid*="Error"]) code,
[data-testid="stAlertContentError"] code,
[data-baseweb="notification"][kind="negative"] code {
  background: rgba(0, 0, 0, 0.06) !important;
  color: var(--alert-error-text) !important;
  font-family: 'IBM Plex Mono', monospace !important;
}

/* 2. Warning / Pending Alerts (High Specificity) */
[data-testid="stAlert"]:has([data-testid*="Warning"]),
[data-testid="stAlert"]:has([data-testid*="warning"]),
[data-testid="stAlertContainer"]:has([data-testid*="Warning"]),
[data-testid="stAlertContainer"]:has([data-testid*="warning"]),
[data-testid="stAlertContentWarning"],
[data-baseweb="notification"][kind="warning"],
[data-testid="stAlert"]:has(svg[data-testid="stNotificationWarning"]),
div:has(> [data-testid="stAlertContentWarning"]) {
  background-color: var(--alert-warning-bg) !important;
  background: var(--alert-warning-bg) !important;
  border: 1px solid var(--alert-warning-border) !important;
  color: var(--alert-warning-text) !important;
}
[data-testid="stAlert"]:has([data-testid*="Warning"]) [data-testid="stAlertContainer"],
[data-testid="stAlert"]:has([data-testid*="Warning"]) [data-baseweb="notification"] {
  background-color: var(--alert-warning-bg) !important;
  background: var(--alert-warning-bg) !important;
  border: 1px solid var(--alert-warning-border) !important;
  color: var(--alert-warning-text) !important;
}
[data-testid="stAlert"]:has([data-testid*="Warning"]) p,
[data-testid="stAlert"]:has([data-testid*="Warning"]) div,
[data-testid="stAlert"]:has([data-testid*="Warning"]) span,
[data-testid="stAlert"]:has([data-testid*="Warning"]) code,
[data-testid="stAlert"]:has([data-testid*="Warning"]) svg,
[data-testid="stAlertContentWarning"] p,
[data-testid="stAlertContentWarning"] div,
[data-testid="stAlertContentWarning"] span,
[data-testid="stAlertContentWarning"] code,
[data-testid="stAlertContentWarning"] svg,
[data-baseweb="notification"][kind="warning"] p,
[data-baseweb="notification"][kind="warning"] div,
[data-baseweb="notification"][kind="warning"] span,
[data-baseweb="notification"][kind="warning"] code,
[data-baseweb="notification"][kind="warning"] svg {
  color: var(--alert-warning-text) !important;
  fill: var(--alert-warning-text) !important;
}
[data-testid="stAlert"]:has([data-testid*="Warning"]) code,
[data-testid="stAlertContentWarning"] code,
[data-baseweb="notification"][kind="warning"] code {
  background: rgba(0, 0, 0, 0.06) !important;
  color: var(--alert-warning-text) !important;
  font-family: 'IBM Plex Mono', monospace !important;
}

/* 3. Success Alerts (High Specificity) */
[data-testid="stAlert"]:has([data-testid*="Success"]),
[data-testid="stAlert"]:has([data-testid*="success"]),
[data-testid="stAlertContainer"]:has([data-testid*="Success"]),
[data-testid="stAlertContainer"]:has([data-testid*="success"]),
[data-testid="stAlertContentSuccess"],
[data-baseweb="notification"][kind="positive"],
[data-testid="stAlert"]:has(svg[data-testid="stNotificationSuccess"]),
div:has(> [data-testid="stAlertContentSuccess"]) {
  background-color: var(--alert-success-bg) !important;
  background: var(--alert-success-bg) !important;
  border: 1px solid var(--alert-success-border) !important;
  color: var(--alert-success-text) !important;
}
[data-testid="stAlert"]:has([data-testid*="Success"]) [data-testid="stAlertContainer"],
[data-testid="stAlert"]:has([data-testid*="Success"]) [data-baseweb="notification"] {
  background-color: var(--alert-success-bg) !important;
  background: var(--alert-success-bg) !important;
  border: 1px solid var(--alert-success-border) !important;
  color: var(--alert-success-text) !important;
}
[data-testid="stAlert"]:has([data-testid*="Success"]) p,
[data-testid="stAlert"]:has([data-testid*="Success"]) div,
[data-testid="stAlert"]:has([data-testid*="Success"]) span,
[data-testid="stAlert"]:has([data-testid*="Success"]) code,
[data-testid="stAlert"]:has([data-testid*="Success"]) svg,
[data-testid="stAlertContentSuccess"] p,
[data-testid="stAlertContentSuccess"] div,
[data-testid="stAlertContentSuccess"] span,
[data-testid="stAlertContentSuccess"] code,
[data-testid="stAlertContentSuccess"] svg,
[data-baseweb="notification"][kind="positive"] p,
[data-baseweb="notification"][kind="positive"] div,
[data-baseweb="notification"][kind="positive"] span,
[data-baseweb="notification"][kind="positive"] code,
[data-baseweb="notification"][kind="positive"] svg {
  color: var(--alert-success-text) !important;
  fill: var(--alert-success-text) !important;
}
[data-testid="stAlert"]:has([data-testid*="Success"]) code,
[data-testid="stAlertContentSuccess"] code,
[data-baseweb="notification"][kind="positive"] code {
  background: rgba(0, 0, 0, 0.06) !important;
  color: var(--alert-success-text) !important;
  font-family: 'IBM Plex Mono', monospace !important;
}

/* 4. Info Alerts (High Specificity) */
[data-testid="stAlert"]:has([data-testid*="Info"]),
[data-testid="stAlert"]:has([data-testid*="info"]),
[data-testid="stAlertContainer"]:has([data-testid*="Info"]),
[data-testid="stAlertContainer"]:has([data-testid*="info"]),
[data-testid="stAlertContentInfo"],
[data-baseweb="notification"][kind="info"],
[data-testid="stAlert"]:has(svg[data-testid="stNotificationInfo"]),
div:has(> [data-testid="stAlertContentInfo"]) {
  background-color: var(--alert-info-bg) !important;
  background: var(--alert-info-bg) !important;
  border: 1px solid var(--alert-info-border) !important;
  color: var(--alert-info-text) !important;
}
[data-testid="stAlert"]:has([data-testid*="Info"]) [data-testid="stAlertContainer"],
[data-testid="stAlert"]:has([data-testid*="Info"]) [data-baseweb="notification"] {
  background-color: var(--alert-info-bg) !important;
  background: var(--alert-info-bg) !important;
  border: 1px solid var(--alert-info-border) !important;
  color: var(--alert-info-text) !important;
}
[data-testid="stAlert"]:has([data-testid*="Info"]) p,
[data-testid="stAlert"]:has([data-testid*="Info"]) div,
[data-testid="stAlert"]:has([data-testid*="Info"]) span,
[data-testid="stAlert"]:has([data-testid*="Info"]) code,
[data-testid="stAlert"]:has([data-testid*="Info"]) svg,
[data-testid="stAlertContentInfo"] p,
[data-testid="stAlertContentInfo"] div,
[data-testid="stAlertContentInfo"] span,
[data-testid="stAlertContentInfo"] code,
[data-testid="stAlertContentInfo"] svg,
[data-baseweb="notification"][kind="info"] p,
[data-baseweb="notification"][kind="info"] div,
[data-baseweb="notification"][kind="info"] span,
[data-baseweb="notification"][kind="info"] code,
[data-baseweb="notification"][kind="info"] svg {
  color: var(--alert-info-text) !important;
  fill: var(--alert-info-text) !important;
}
[data-testid="stAlert"]:has([data-testid*="Info"]) code,
[data-testid="stAlertContentInfo"] code,
[data-baseweb="notification"][kind="info"] code {
  background: rgba(0, 0, 0, 0.06) !important;
  color: var(--alert-info-text) !important;
  font-family: 'IBM Plex Mono', monospace !important;
}
[data-testid="stStatusWidget"] {
  background-color: var(--bg-panel) !important;
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-md) !important;
  box-shadow: var(--shadow-sm);
}
[data-testid="stStatusWidget"] * {
  color: var(--text-primary) !important;
}
"""


def get_theme_css(theme_mode: str = "dark") -> str:
    is_dark = str(theme_mode).lower() in ("dark", "true", "1")
    tokens = DARK_THEME_TOKENS if is_dark else BEIGE_THEME_TOKENS
    return f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500;1,600;1,700&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');

:root {{
{tokens}
}}

{COMMON_STYLES}
</style>"""


# Module-level default theme CSS for imports and static analysis
THEME_CSS = get_theme_css("dark")


# -----------------------------------------------------------------------------
# 3. Helper Functions (Section 8 Required Helpers - Kept 100% Intact)
# -----------------------------------------------------------------------------
IS_PRODUCTION = os.getenv("INNGEST_PRODUCTION", "false").lower() == "true"
MAX_PDF_BYTES = 10 * 1024 * 1024
MAX_EVENT_BYTES = 200 * 1024
MAX_CHUNKS = 40


def require_access() -> None:
    if not IS_PRODUCTION:
        return
    password = os.getenv("RAG_DEMO_PASSWORD", "")
    if not password:
        st.error("Demo access is not configured.")
        st.stop()
    if st.session_state.get("access_granted"):
        return
    with st.form("demo_access"):
        entered = st.text_input("Demo password", type="password")
        submitted = st.form_submit_button("Open workspace")
    if submitted and hmac.compare_digest(entered.encode(), password.encode()):
        st.session_state.access_granted = True
        st.rerun()
    if submitted:
        st.error("Incorrect password.")
    st.stop()


@st.cache_resource
def get_inngest_client() -> inngest.Inngest:
    return inngest.Inngest(app_id="rag_app", is_production=IS_PRODUCTION)


def prepare_pdf(uploaded_file: Any) -> dict:
    from llama_index.readers.file import PDFReader
    from llama_index.core.node_parser import SentenceSplitter

    if uploaded_file.size > MAX_PDF_BYTES:
        raise ValueError("Please choose a PDF smaller than 10 MB.")
    name = Path(uploaded_file.name).name
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "document.pdf"
        path.write_bytes(uploaded_file.getbuffer())
        docs = PDFReader().load_data(file=path)
    splitter = SentenceSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = []
    for doc in docs:
        if getattr(doc, "text", None):
            chunks.extend(splitter.split_text(doc.text))
            if len(chunks) > MAX_CHUNKS:
                raise ValueError("PDF exceeds the 40-passage demo limit. Try a shorter PDF.")
    if not chunks:
        raise ValueError("No readable text found. Scanned PDFs are not supported.")
    data = {"source_id": name, "session_id": st.session_state.workspace_id, "chunks": chunks}
    if len(json.dumps({"name": "rag/ingest_pdf", "data": data}, ensure_ascii=True).encode()) > MAX_EVENT_BYTES:
        raise ValueError("Extracted text exceeds the demo event size limit. Try a shorter PDF.")
    return data


async def send_rag_ingest_event(data: dict) -> str:
    result = await get_inngest_client().send(inngest.Event(name="rag/ingest_pdf", data=data))
    return result[0]


async def send_rag_query_event(question: str, top_k: int) -> str:
    result = await get_inngest_client().send(
        inngest.Event(name="rag/query_pdf_ai", data={
            "question": question, "top_k": top_k,
            "session_id": st.session_state.workspace_id,
        })
    )
    return result[0]


def inngest_api_base() -> str:
    default = "https://api.inngest.com/v1" if IS_PRODUCTION else "http://127.0.0.1:8288/v1"
    return os.getenv("INNGEST_API_BASE", default).rstrip("/")



def fetch_runs(event_id: str) -> list[dict[str, Any]]:
    headers = {}

    if IS_PRODUCTION:
        headers["Authorization"] = (
            "Bearer " + os.environ["INNGEST_SIGNING_KEY"]
        )

    response = requests.get(
        f"{inngest_api_base()}/events/{event_id}/runs",
        headers=headers,
        timeout=15,
    )

    response.raise_for_status()

    return response.json().get("data", [])

def poll_for_result(
    event_id: str,
    max_wait_s: float = 90.0,
    poll_interval_s: float = 1.5,
) -> tuple[str, Any]:
    started_at = time.time()
    latest_status = "Queued / starting"

    while time.time() - started_at < max_wait_s:
        runs = fetch_runs(event_id)
        if runs:
            run = runs[0]
            latest_status = run.get("status") or "Unknown"
            if str(latest_status).lower() == "completed" and run.get("output") is not None:
                return "completed", run["output"]
            if str(latest_status).lower() in ("failed", "cancelled", "canceled"):
                return "failed", f"Inngest run {latest_status}. Check the workflow dashboard."
        time.sleep(poll_interval_s)

    return "pending", latest_status


def refresh_documents() -> None:
    for doc in st.session_state.active_docs:
        if doc["status"] != "pending":
            continue
        try:
            runs = fetch_runs(doc["event_id"])
            if not runs:
                continue
            status = str(runs[0].get("status", "")).lower()
            if status == "completed" and runs[0].get("output") is not None:
                doc["status"] = "indexed"
                doc["meta"] = f'{doc["size_kb"]} KB · Indexed'
            elif status in ("failed", "cancelled", "canceled"):
                doc["status"] = "failed"
                doc["meta"] = "Indexing failed"
                except requests.RequestException as exc:
                st.caption("Unable to refresh document status.")
                if exc.response is not None:
                    st.caption(f"Inngest API: HTTP {exc.response.status_code}")
                continue


# -----------------------------------------------------------------------------
# 4. Session State Initialization (Exact Schema)
# -----------------------------------------------------------------------------
def init_session_state() -> None:
    defaults: dict[str, Any] = {
        "active_docs": [],
        "workspace_id": uuid.uuid4().hex,
        "query_count": 0,
        "chat_history": [],
        "last_question": "",
        "last_top_k": 5,
        "active_event_id": None,
        "pending_status": None,
        "run_error": None,
        "last_ingested_sig": None,
        "last_ingest_msg": None,
        "theme_mode": "dark",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# -----------------------------------------------------------------------------
# 5. Sidebar Component (Discourse Aesthetic - Collapsible & Expandable)
# -----------------------------------------------------------------------------
def render_sidebar() -> None:
    with st.sidebar:
        # 5.1 Brand Block
        st.markdown(
            """
            <div class="brand">
              <div class="brand-mark">✦</div>
              <div>
                <div class="brand-name">RAG Workspace</div>
                <div class="brand-subtitle">Grounded PDF answers</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 5.2 Knowledge Base Section
        st.markdown('<div class="side-heading">KNOWLEDGE BASE</div>', unsafe_allow_html=True)
        refresh_documents()
        documents = st.session_state.active_docs
        if documents:
            for doc in documents:
                safe_name = html.escape(str(doc.get("name", "")))
                safe_meta = html.escape(str(doc.get("meta", "")))
                status_val = doc.get("status", "indexed")
                if status_val == "pending":
                    dot_class = "pending"
                elif status_val == "failed":
                    dot_class = "failed"
                else:
                    dot_class = ""

                st.markdown(
                    f"""
                    <div class="doc-row">
                      <span class="status-dot {dot_class}"></span>
                      <div>
                        <div class="doc-name" title="{safe_name}">{safe_name}</div>
                        <div class="doc-meta">{safe_meta}</div>
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div class="status-copy">No documents indexed yet.</div>',
                unsafe_allow_html=True,
            )

        # 5.3 Upload Section
        st.markdown('<div class="side-heading">UPLOAD DOCUMENTS</div>', unsafe_allow_html=True)
        with st.form("sidebar_upload_form", clear_on_submit=True):
            uploaded_files = st.file_uploader(
                "Choose PDF files",
                type=["pdf"],
                accept_multiple_files=True,
                label_visibility="collapsed",
            )
            upload_submitted = st.form_submit_button(
                "Index documents",
                type="primary",
                use_container_width=True,
            )

        if upload_submitted:
            if not uploaded_files:

                st.markdown(
                    """
                    <div style="
                        background: var(--bg-panel);
                        border: 1px solid var(--border);
                        border-radius: var(--radius-sm);
                        padding: 12px 14px;
                        color: var(--text-secondary);
                        font-size: 0.78rem;
                        box-shadow: var(--shadow-sm);
                    ">
                        <div style="
                            color: var(--text-primary);
                            font-weight: 600;
                            margin-bottom: 4px;
                        ">No document selected</div>
                        Choose a PDF to begin indexing.
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            elif len(uploaded_files) + len(st.session_state.active_docs) > 4:
                st.warning("Demo limit: four submitted PDFs per session.")
            else:
                for uploaded_file in uploaded_files:
                    if any(d["name"] == Path(uploaded_file.name).name for d in st.session_state.active_docs):
                        st.warning("A document with this name was already submitted in this workspace.")
                        continue
                    try:
                        with st.spinner("Preparing document..."):
                            data = prepare_pdf(uploaded_file)
                            event_id = asyncio.run(send_rag_ingest_event(data))
                        st.session_state.active_docs.append({
                            "name": data["source_id"], "event_id": event_id,
                            "size_kb": max(1, round(uploaded_file.size / 1024)),
                            "meta": "Indexing pending", "status": "pending",
                        })
                    except ValueError as exc:
                        st.warning(str(exc))
                    except Exception:
                        st.error("Document submission failed. Check the workflow configuration.")
                if st.session_state.active_docs:
                    st.rerun()

        if any(d["status"] == "pending" for d in st.session_state.active_docs):
            st.caption("Documents are indexing in the background.")
            if st.button("Refresh document status"):
                st.rerun()

        # 5.4 Status Section
        st.markdown('<div class="side-heading">STATUS</div>', unsafe_allow_html=True)
        if st.session_state.run_error:
            status_class = "failed"
            status_text = "Error occurred"
        elif st.session_state.pending_status:
            status_class = "pending"
            status_text = f"Query in progress · {st.session_state.pending_status}"
        elif st.session_state.chat_history:
            status_class = ""
            status_text = "Last query completed"
        else:
            status_class = ""
            status_text = "Ready for a question"

        st.markdown(
            f"""
            <div class="doc-row">
              <span class="status-dot {status_class}"></span>
              <div class="status-copy">{html.escape(status_text)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 5.5 About Section
        with st.expander("About this workspace"):
            st.caption(
                "Upload PDFs, retrieve relevant chunks from Qdrant, and generate "
                "context-grounded answers strictly using retrieved context."
            )
            st.caption("Embedding: gemini-embedding-001 · 3072 dimensions")
            st.caption("Generator: " + os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"))

        if st.session_state.active_event_id:
            with st.expander("Latest event ID"):
                st.code(st.session_state.active_event_id, language="text")


# -----------------------------------------------------------------------------
# 6. Main Area Components (Discourse AI Editorial Aesthetic & Theme Switcher)
# -----------------------------------------------------------------------------
def on_theme_change() -> None:
    selected = st.session_state.get("theme_mode_radio")
    st.session_state.theme_mode = "dark" if selected == "Dark" else "beige"


def render_header() -> None:
    col_left, col_right = st.columns([3.5, 1.5], vertical_alignment="center")
    with col_left:
        st.markdown(
            """
            <div class="main-header">
              <div class="main-header-title">Research Desk</div>
              <div class="main-header-badge">✦ Grounded RAG</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_right:
        st.radio(
            "Theme Mode",
            options=["Light (Beige)", "Dark"],
            index=1 if st.session_state.get("theme_mode", "dark") == "dark" else 0,
            horizontal=True,
            label_visibility="collapsed",
            key="theme_mode_radio",
            on_change=on_theme_change,
        )


def render_empty_state() -> None:
    st.markdown(
        """
        <div class="empty-state-card">
          <div class="empty-eyebrow">Ask your PDFs</div>
          <div class="empty-title">What can I help you explore today?</div>
          <div class="empty-desc">
            Answers are generated strictly from passages retrieved in your indexed PDFs.
            Pick an inquiry below or compose your question.
          </div>
          <div class="suggested-section-label">Suggested Questions</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3, gap="small")
    with col1:
        if st.button("What are the key findings?", key="btn_sq_1", use_container_width=True):
            st.session_state.last_question = "What are the key findings?"
            st.session_state.clear_question_on_next_run = False
            st.rerun()
    with col2:
        if st.button("Summarize the main recommendations", key="btn_sq_2", use_container_width=True):
            st.session_state.last_question = "Summarize the main recommendations"
            st.session_state.clear_question_on_next_run = False
            st.rerun()
    with col3:
        if st.button("What risks or limitations are mentioned?", key="btn_sq_3", use_container_width=True):
            st.session_state.last_question = "What risks or limitations are mentioned?"
            st.session_state.clear_question_on_next_run = False
            st.rerun()


def render_chat_history() -> None:
    for message in st.session_state.chat_history:
        role = message.get("role", "user")
        if role == "user":
            with st.chat_message("user"):
                st.write(message.get("content", ""))
        else:
            with st.chat_message("assistant"):
                st.markdown(message.get("content", ""))
                sources = message.get("sources") or []
                if sources:
                    unique_sources = list(dict.fromkeys(sources))
                    pills_html = "".join(
                        f'<span class="source-pill">{html.escape(str(src))}</span>'
                        for src in unique_sources
                    )
                    st.markdown(f'<div class="source-list">{pills_html}</div>', unsafe_allow_html=True)

                num_contexts = message.get("num_contexts")
                top_k = message.get("top_k", st.session_state.last_top_k)
                if num_contexts is not None:
                    passage_word = "passage" if num_contexts == 1 else "passages"
                    st.markdown(
                        f'<div class="message-meta">Based on {num_contexts} retrieved {passage_word} · Top-K {top_k}</div>',
                        unsafe_allow_html=True,
                    )


def render_composer() -> None:
    # Reset question box if flagged from a previously completed query
    if st.session_state.get("clear_question_on_next_run"):
        st.session_state.last_question = ""
        st.session_state.clear_question_on_next_run = False

    with st.form("composer_form", clear_on_submit=False):
        question_text = st.text_area(
            "Question",
            placeholder="Ask anything about your indexed documents...",
            height=75,
            key="last_question",
            label_visibility="collapsed",
        )
        col_slider, col_btn = st.columns([1.8, 1.2], gap="medium")
        with col_slider:
            top_k = st.slider(
                "Retrieved passages",
                min_value=1,
                max_value=20,
                value=int(st.session_state.last_top_k),
                help="Number of relevant chunks sent to the answer generator.",
            )
        with col_btn:
            st.markdown("<div style='height: 1.65rem'></div>", unsafe_allow_html=True)
            submitted = st.form_submit_button(
                "Generate answer",
                type="primary",
                use_container_width=True,
            )

    if submitted:
        cleaned_question = question_text.strip()
        if not cleaned_question:
            st.warning("Please enter a question before generating an answer.")
            return

        if st.session_state.pending_status:
            st.warning("Check the pending answer before submitting another question.")
            return
        if not any(d["status"] == "indexed" for d in st.session_state.active_docs):
            st.warning("Index a PDF and refresh its status before asking a question.")
            return
        if len(cleaned_question) > 2000 or st.session_state.query_count >= 15:
            st.warning("Demo limit: 2,000 characters per question and 15 submissions per session.")
            return
        st.session_state.query_count += 1
        st.session_state.last_top_k = int(top_k)
        st.session_state.pending_status = None
        st.session_state.active_event_id = None
        st.session_state.run_error = None

        # Flow 2: Append user message to chat_history
        st.session_state.chat_history.append({
            "role": "user",
            "content": cleaned_question,
        })

        # Flow 2: Fire query event & Poll
        with st.status("Building a grounded answer...", expanded=True) as status_box:
            try:
                st.write("Searching vector DB...")
                event_id = asyncio.run(send_rag_query_event(cleaned_question, int(top_k)))
                st.session_state.active_event_id = event_id
                st.write("Retrieving relevant passages...")
                outcome, payload = poll_for_result(event_id)
                st.write("Generating final response with Gemini...")
            except requests.RequestException as exc:
                st.session_state.run_error = "Could not reach Inngest API. Check configuration and connection."
                outcome, payload = "error", None
                status_box.update(label="Query failed", state="error", expanded=True)
            except Exception as exc:
                st.session_state.run_error = "Query submission or status check failed."
                outcome, payload = "error", None
                status_box.update(label="Query failed", state="error", expanded=True)
            else:
                status_box.update(
                    label="Answer ready" if outcome == "completed" else "Workflow still running",
                    state="complete" if outcome == "completed" else "running",
                    expanded=False,
                )

        if outcome == "completed" and isinstance(payload, dict):
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": payload.get("answer") or "No answer returned.",
                "sources": payload.get("sources") or [],
                "num_contexts": payload.get("num_contexts", 0),
                "top_k": int(top_k),
            })
            st.session_state.pending_status = None
            st.session_state.run_error = None
            st.session_state.clear_question_on_next_run = True
            st.rerun()
        elif outcome == "pending":
            st.session_state.pending_status = payload or "Running"
            st.rerun()
        elif outcome == "failed":
            st.session_state.run_error = str(payload)
            st.session_state.clear_question_on_next_run = True
            st.rerun()
        elif outcome == "error" or st.session_state.run_error:
            if st.session_state.active_event_id:
                st.session_state.pending_status = "Status unavailable"
            st.session_state.clear_question_on_next_run = True
            st.rerun()


def handle_pending_status_ui() -> None:
    if st.session_state.run_error:
        st.error(st.session_state.run_error)

    if st.session_state.pending_status and st.session_state.active_event_id:
        st.warning(
            f"Query in progress · Status: {st.session_state.pending_status}. "
            "You can check for the completed answer below without resubmitting."
        )
        if st.button("Check for completed answer", type="secondary", key="btn_check_pending"):
            with st.status("Checking workflow status...", expanded=True) as status_box:
                try:
                    st.write("Checking the retrieval workflow in Inngest...")
                    outcome, payload = poll_for_result(
                        st.session_state.active_event_id,
                        max_wait_s=30.0,
                        poll_interval_s=1.0,
                    )
                except requests.RequestException as exc:
                    st.session_state.run_error = "Unable to query Inngest. Try checking again."
                    outcome, payload = "error", None
                    status_box.update(label="Status check failed", state="error", expanded=True)
                else:
                    status_box.update(
                        label="Answer ready" if outcome == "completed" else "Still processing",
                        state="complete" if outcome == "completed" else "running",
                        expanded=False,
                    )

            if outcome == "completed" and isinstance(payload, dict):
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": payload.get("answer") or "No answer returned.",
                    "sources": payload.get("sources") or [],
                    "num_contexts": payload.get("num_contexts", 0),
                    "top_k": int(st.session_state.last_top_k),
                })
                st.session_state.pending_status = None
                st.session_state.run_error = None
                st.rerun()
            elif outcome == "pending":
                st.session_state.pending_status = payload
                st.rerun()
            elif outcome == "failed":
                st.session_state.pending_status = None
                st.session_state.run_error = str(payload)
                st.session_state.clear_question_on_next_run = True
                st.rerun()
            elif outcome == "error" or st.session_state.run_error:
                st.session_state.clear_question_on_next_run = True
                st.rerun()


# -----------------------------------------------------------------------------
# 7. Main Execution Order (Section 11 Spec)
# -----------------------------------------------------------------------------
def main() -> None:
    init_session_state()
    require_access()
    st.markdown(get_theme_css(st.session_state.theme_mode), unsafe_allow_html=True)
    render_sidebar()
    render_header()

    if not st.session_state.chat_history:
        render_empty_state()
    else:
        render_chat_history()

    render_composer()
    handle_pending_status_ui()


if __name__ == "__main__":
    main()
