"""
Dubify AI – Working College Demo MVP
====================================
End-to-end AI Movie Dubbing application built with Streamlit, Faster-Whisper,
Deep-Translator, gTTS, Pydub, and FFmpeg.
"""

import os
import sys
import time
import json
from pathlib import Path

# Robust sys.path configuration for local, Docker, and Streamlit Community Cloud
CURRENT_FILE = Path(__file__).resolve()
CURRENT_DIR = CURRENT_FILE.parent
PARENT_DIR = CURRENT_DIR.parent
CWD_DIR = Path.cwd()

# Add all candidate module paths to sys.path
SEARCH_PATHS = [
    CURRENT_DIR,
    CURRENT_DIR / "modules",
    CURRENT_DIR / "dubify_ai",
    PARENT_DIR,
    PARENT_DIR / "dubify_ai",
    PARENT_DIR / "modules",
    CWD_DIR,
    CWD_DIR / "dubify_ai",
    CWD_DIR / "modules",
]

for p in SEARCH_PATHS:
    if p.exists():
        p_str = str(p.resolve())
        if p_str not in sys.path:
            sys.path.insert(0, p_str)

# Ensure local tools (ffmpeg/ffprobe) on PATH if present
for tools_dir in [
    CURRENT_DIR / ".tools" / "bin",
    PARENT_DIR / ".tools" / "bin",
    CWD_DIR / ".tools" / "bin",
]:
    if tools_dir.exists() and str(tools_dir) not in os.environ.get("PATH", ""):
        os.environ["PATH"] = f"{tools_dir}:{os.environ.get('PATH', '')}"


def resolve_asset_path(filename: str) -> Path:
    """Safely find asset in candidate locations."""
    candidates = [
        CURRENT_DIR / "assets" / filename,
        CURRENT_DIR / "dubify_ai" / "assets" / filename,
        PARENT_DIR / "assets" / filename,
        PARENT_DIR / "dubify_ai" / "assets" / filename,
        CWD_DIR / "assets" / filename,
        CWD_DIR / "dubify_ai" / "assets" / filename,
    ]
    for c in candidates:
        if c.exists():
            return c
    return CURRENT_DIR / "assets" / filename


def resolve_storage_dir(dirname: str) -> Path:
    """Resolve or create working directory (temp, outputs, data)."""
    candidates = [
        CURRENT_DIR / dirname,
        CURRENT_DIR / "dubify_ai" / dirname,
        CWD_DIR / dirname,
        CWD_DIR / "dubify_ai" / dirname,
    ]
    for c in candidates:
        if c.exists():
            return c
    target = CURRENT_DIR / dirname
    target.mkdir(parents=True, exist_ok=True)
    return target


import streamlit as st

# Import core modules with multi-tier fallback for absolute/relative/package import
try:
    from modules.video_processor import VideoProcessor
    from modules.speech_recognition import SpeechRecognizer
    from modules.translator import DialogueTranslator
    from modules.voice_generator import VoiceGenerator
    from modules.audio_synchronizer import AudioSynchronizer
    from modules.video_renderer import VideoRenderer
    from modules.project_manager import ProjectManager
except (ImportError, ModuleNotFoundError):
    try:
        from dubify_ai.modules.video_processor import VideoProcessor
        from dubify_ai.modules.speech_recognition import SpeechRecognizer
        from dubify_ai.modules.translator import DialogueTranslator
        from dubify_ai.modules.voice_generator import VoiceGenerator
        from dubify_ai.modules.audio_synchronizer import AudioSynchronizer
        from dubify_ai.modules.video_renderer import VideoRenderer
        from dubify_ai.modules.project_manager import ProjectManager
    except (ImportError, ModuleNotFoundError):
        from video_processor import VideoProcessor
        from speech_recognition import SpeechRecognizer
        from translator import DialogueTranslator
        from voice_generator import VoiceGenerator
        from audio_synchronizer import AudioSynchronizer
        from video_renderer import VideoRenderer
        from project_manager import ProjectManager

# Set Page Config
st.set_page_config(
    page_title="Dubify AI – AI Movie Dubbing Platform",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom SaaS High-Contrast Theme CSS
CUSTOM_CSS = """
<style>
    /* Global Fonts & High-Contrast Typography */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"], .stApp {
        font-family: 'Inter', system-ui, -apple-system, sans-serif !important;
        background-color: #F8FAFC !important;
        color: #0F172A !important;
    }
    
    /* Force high-contrast dark text on all general elements */
    p, span, div, label, li, a, small, strong {
        color: #0F172A;
    }

    /* Headings */
    h1, h2, h3, h4, h5, h6 {
        color: #0F172A !important;
        font-weight: 800 !important;
        letter-spacing: -0.02em !important;
    }

    /* Streamlit Markdown Container */
    .stMarkdown, .stMarkdown p, .stMarkdown div, .stMarkdown span {
        color: #0F172A !important;
    }
    
    /* White Cards */
    .dubify-card {
        background: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 12px !important;
        padding: 22px !important;
        box-shadow: 0 2px 4px 0 rgba(15, 23, 42, 0.06), 0 1px 2px 0 rgba(15, 23, 42, 0.04) !important;
        margin-bottom: 22px !important;
    }
    
    .dubify-card-header {
        font-size: 1.15rem !important;
        font-weight: 700 !important;
        color: #0F172A !important;
        margin-bottom: 14px !important;
        display: flex !important;
        align-items: center !important;
        gap: 8px !important;
    }
    
    /* Stat Metric Boxes */
    .dubify-stat-box {
        background: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 12px !important;
        padding: 18px 22px !important;
        text-align: left !important;
        box-shadow: 0 2px 4px 0 rgba(15, 23, 42, 0.05) !important;
    }
    
    .dubify-stat-label {
        font-size: 0.8rem !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.06em !important;
        color: #334155 !important;
        margin-bottom: 6px !important;
    }
    
    .dubify-stat-value {
        font-size: 2rem !important;
        font-weight: 800 !important;
        color: #4F46E5 !important;
        line-height: 1.1 !important;
    }
    
    /* Buttons */
    .stButton>button {
        background-color: #4F46E5 !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        border-radius: 8px !important;
        border: none !important;
        padding: 10px 20px !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 2px 4px 0 rgba(79, 70, 229, 0.25) !important;
    }
    
    .stButton>button:hover {
        background-color: #4338CA !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 8px -1px rgba(79, 70, 229, 0.35) !important;
        transform: translateY(-1px) !important;
    }

    .stButton>button p, .stButton>button span, .stButton>button div {
        color: #FFFFFF !important;
    }

    /* Download Buttons */
    .stDownloadButton>button {
        background-color: #4F46E5 !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        border-radius: 8px !important;
        padding: 10px 18px !important;
    }

    .stDownloadButton>button p, .stDownloadButton>button span {
        color: #FFFFFF !important;
    }
    
    /* Badges */
    .badge-primary {
        background-color: #EEF2FF !important;
        color: #3730A3 !important;
        font-size: 0.8rem !important;
        font-weight: 700 !important;
        padding: 4px 12px !important;
        border-radius: 9999px !important;
        border: 1px solid #A5B4FC !important;
        display: inline-block !important;
    }
    
    .badge-success {
        background-color: #ECFDF5 !important;
        color: #065F46 !important;
        font-size: 0.8rem !important;
        font-weight: 700 !important;
        padding: 4px 12px !important;
        border-radius: 9999px !important;
        border: 1px solid #6EE7B7 !important;
        display: inline-block !important;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #CBD5E1 !important;
    }

    section[data-testid="stSidebar"] p, 
    section[data-testid="stSidebar"] span, 
    section[data-testid="stSidebar"] div, 
    section[data-testid="stSidebar"] label {
        color: #0F172A !important;
    }

    /* Navigation Radio Items */
    div[data-testid="stRadio"] label {
        font-size: 0.95rem !important;
        font-weight: 600 !important;
        color: #0F172A !important;
        padding: 6px 10px !important;
        border-radius: 8px !important;
        transition: background 0.15s ease !important;
    }

    div[data-testid="stRadio"] label:hover {
        background-color: #F1F5F9 !important;
    }

    div[data-testid="stRadio"] p {
        color: #0F172A !important;
        font-weight: 600 !important;
    }

    /* Form Inputs & Selectboxes */
    .stSelectbox label, .stTextInput label, .stFileUploader label {
        color: #0F172A !important;
        font-weight: 700 !important;
        font-size: 0.92rem !important;
        margin-bottom: 6px !important;
    }

    .stSelectbox div[data-baseweb="select"] {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 8px !important;
    }

    .stSelectbox div[data-baseweb="select"] span, 
    .stSelectbox div[data-baseweb="select"] div {
        color: #0F172A !important;
        font-weight: 600 !important;
    }

    .stTextInput input {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        font-weight: 600 !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 8px !important;
        padding: 10px 14px !important;
    }

    .stTextInput input::placeholder {
        color: #64748B !important;
    }

    /* Streamlit Metrics */
    div[data-testid="stMetricLabel"] p {
        color: #334155 !important;
        font-weight: 700 !important;
        font-size: 0.85rem !important;
        text-transform: uppercase !important;
    }

    div[data-testid="stMetricValue"] div {
        color: #0F172A !important;
        font-weight: 800 !important;
        font-size: 1.7rem !important;
    }

    /* Expanders */
    div[data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 10px !important;
        margin-bottom: 12px !important;
    }

    div[data-testid="stExpander"] details summary span {
        color: #0F172A !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
    }

    div[data-testid="stExpander"] p, 
    div[data-testid="stExpander"] span, 
    div[data-testid="stExpander"] div {
        color: #0F172A !important;
    }

    /* Alerts (info, success, warning, error) */
    div[data-testid="stAlert"] {
        border-radius: 8px !important;
        font-weight: 600 !important;
    }

    div[data-testid="stAlert"] p {
        color: #0F172A !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
    }

    /* File Uploader */
    div[data-testid="stFileUploader"] section {
        background-color: #FFFFFF !important;
        border: 2px dashed #94A3B8 !important;
        border-radius: 10px !important;
        padding: 20px !important;
    }

    div[data-testid="stFileUploader"] span, 
    div[data-testid="stFileUploader"] p, 
    div[data-testid="stFileUploader"] small {
        color: #1E293B !important;
        font-weight: 600 !important;
    }

    div[data-testid="stFileUploader"] button {
        background-color: #F1F5F9 !important;
        color: #0F172A !important;
        font-weight: 700 !important;
        border: 1px solid #CBD5E1 !important;
    }

    /* Remove default streamlit padding top */
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Initialize Session State
if "current_project_id" not in st.session_state:
    st.session_state.current_project_id = None
if "nav_page" not in st.session_state:
    st.session_state.nav_page = "Dashboard"

# Initialize Project Manager
pm = ProjectManager()

# ==============================================================================
# SIDEBAR
# ==============================================================================
with st.sidebar:
    # Logo & Brand
    st.markdown("""
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 20px;">
            <div style="background: #4F46E5; width: 40px; height: 40px; border-radius: 10px; display: flex; align-items: center; justify-content: center; color: white; font-size: 20px; font-weight: bold; box-shadow: 0 4px 6px -1px rgba(79, 70, 229, 0.3);">
                🎙️
            </div>
            <div>
                <div style="font-size: 1.25rem; font-weight: 800; color: #0F172A; line-height: 1.1;">
                    Dubify<span style="color: #4F46E5;">AI</span>
                </div>
                <div style="font-size: 0.75rem; font-weight: 700; color: #334155; letter-spacing: 0.05em; text-transform: uppercase;">
                    Movie Dubbing Studio
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr style='margin: 10px 0 20px 0; border: none; border-top: 1px solid #CBD5E1;'/>", unsafe_allow_html=True)

    # Navigation Menu
    nav_options = ["Dashboard", "New Dubbing", "Project Results", "Project History", "Settings"]
    selected_page = st.radio(
        "Navigation",
        nav_options,
        index=nav_options.index(st.session_state.nav_page) if st.session_state.nav_page in nav_options else 0,
        label_visibility="collapsed"
    )
    st.session_state.nav_page = selected_page

    st.markdown("<div style='margin-top: 40px;'></div>", unsafe_allow_html=True)
    
    # System Diagnostic Widget
    st.markdown("""
        <div style="background: #F1F5F9; border: 1px solid #CBD5E1; border-radius: 10px; padding: 12px; font-size: 0.78rem; color: #1E293B;">
            <div style="font-weight: 800; color: #0F172A; margin-bottom: 6px; display: flex; align-items: center; gap: 6px;">
                <span style="color: #10B981;">●</span> System Status
            </div>
            <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                <span style="color: #334155; font-weight: 600;">Whisper Engine:</span> <span style="font-weight: 700; color: #0F172A;">Faster-Whisper (Base)</span>
            </div>
            <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                <span style="color: #334155; font-weight: 600;">Translator:</span> <span style="font-weight: 700; color: #0F172A;">Deep-Translator</span>
            </div>
            <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                <span style="color: #334155; font-weight: 600;">Speech Synth:</span> <span style="font-weight: 700; color: #0F172A;">gTTS (Hindi Neural)</span>
            </div>
            <div style="display: flex; justify-content: space-between;">
                <span style="color: #334155; font-weight: 600;">Media Core:</span> <span style="font-weight: 700; color: #0F172A;">FFmpeg 6.0</span>
            </div>
        </div>
    """, unsafe_allow_html=True)


# ==============================================================================
# PAGE 1: DASHBOARD
# ==============================================================================
if st.session_state.nav_page == "Dashboard":
    # Banner
    st.markdown("""
        <div class="dubify-card" style="background: linear-gradient(135deg, #FFFFFF 0%, #F1F5F9 100%); border-left: 5px solid #4F46E5;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h1 style="margin: 0; font-size: 1.85rem; color: #0F172A;">Welcome to Dubify AI</h1>
                    <p style="color: #1E293B; margin: 8px 0 0 0; font-size: 0.95rem; line-height: 1.5; font-weight: 500; max-width: 650px;">
                        End-to-end AI-powered movie dubbing studio. Automatically transcribes English movie speech, translates dialogue to Hindi, synthesizes native AI voices, and synchronizes with original video timing.
                    </p>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Stats Row
    stats = pm.get_stats()
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
            <div class="dubify-stat-box">
                <div class="dubify-stat-label">Total Projects</div>
                <div class="dubify-stat-value">{stats['total_projects']}</div>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
            <div class="dubify-stat-box">
                <div class="dubify-stat-label">Completed Dubs</div>
                <div class="dubify-stat-value" style="color: #10B981;">{stats['completed_projects']}</div>
            </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
            <div class="dubify-stat-box">
                <div class="dubify-stat-label">In Progress</div>
                <div class="dubify-stat-value" style="color: #F59E0B;">{stats['processing_projects']}</div>
            </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
            <div class="dubify-stat-box">
                <div class="dubify-stat-label">Dubbed Time (Sec)</div>
                <div class="dubify-stat-value">{stats['total_dubbed_seconds']}s</div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='margin-top: 24px;'></div>", unsafe_allow_html=True)

    # Primary Action Button & Languages
    c_btn, c_lang = st.columns([1, 2])
    with c_btn:
        if st.button("➕ Create New Dubbing Project", use_container_width=True):
            st.session_state.nav_page = "New Dubbing"
            st.rerun()

    with c_lang:
        st.markdown("""
            <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                <span style="font-size: 0.85rem; font-weight: 700; color: #0F172A;">Supported Languages:</span>
                <span class="badge-primary">Hindi (हिन्दी)</span>
                <span class="badge-primary">English (Original)</span>
                <span class="badge-primary">Bengali</span>
                <span class="badge-primary">Tamil</span>
                <span class="badge-primary">Telugu</span>
                <span class="badge-primary">Marathi</span>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='margin-top: 30px;'></div>", unsafe_allow_html=True)

    # Recent Projects Table
    st.markdown("<div class='dubify-card-header'>📁 Recent Dubbing Projects</div>", unsafe_allow_html=True)
    projects = pm.list_projects()
    if not projects:
        st.info("No dubbing projects created yet. Click 'Create New Dubbing Project' above to start your first video dub!")
    else:
        for p in projects[:5]:
            status_color = "#10B981" if p.get("status") == "Completed" else "#F59E0B"
            col_info, col_dur, col_act = st.columns([3, 1, 1])
            with col_info:
                st.markdown(f"""
                    <div style="font-weight: 700; color: #0F172A; font-size: 1rem;">{p['name']}</div>
                    <div style="font-size: 0.82rem; color: #334155; font-weight: 500; margin-top: 2px;">File: {p['original_filename']} • Lang: {p['source_lang'].upper()} ➔ {p['target_lang'].upper()} • Created: {p['created_at']}</div>
                """, unsafe_allow_html=True)
            with col_dur:
                st.markdown(f"""
                    <div style="margin-top: 6px;">
                        <span style="background: {status_color}15; color: {status_color}; font-size: 0.75rem; font-weight: 700; padding: 3px 8px; border-radius: 6px;">
                            {p.get('status', 'Created')}
                        </span>
                    </div>
                """, unsafe_allow_html=True)
            with col_act:
                if st.button("Open Review", key=f"open_{p['id']}", use_container_width=True):
                    st.session_state.current_project_id = p["id"]
                    st.session_state.nav_page = "Project Results"
                    st.rerun()


# ==============================================================================
# PAGE 2: NEW DUBBING WIZARD
# ==============================================================================
elif st.session_state.nav_page == "New Dubbing":
    st.markdown("<h2>🎙️ Create New Dubbing Project</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #1E293B; font-size: 0.95rem; font-weight: 500;'>Upload an English video, configure target language, and start the automated AI dubbing pipeline.</p>", unsafe_allow_html=True)

    # Step 1: Upload Video
    st.markdown("""
        <div class="dubify-card">
            <div class="dubify-card-header">Step 1: Upload English Video</div>
    """, unsafe_allow_html=True)

    c_up, c_samp = st.columns([3, 1])
    with c_up:
        uploaded_file = st.file_uploader(
            "Choose a video file (MP4, MOV, MKV)",
            type=["mp4", "mov", "mkv"],
            help="Upload short English movie clips (30s to 2 mins recommended for live demo processing)."
        )
    with c_samp:
        st.markdown("<div style='margin-top: 28px;'></div>", unsafe_allow_html=True)
        if st.button("🎬 Load Demo Video", help="Instantly load pre-packaged English movie clip for quick demonstration"):
            st.session_state.use_sample_video = True
            st.rerun()

    # Handle demo sample video toggle
    sample_asset = resolve_asset_path("sample_english_movie.mp4")
    is_using_sample = False
    active_video_bytes = None
    active_video_name = None

    if uploaded_file is not None:
        st.session_state.use_sample_video = False
        active_video_bytes = uploaded_file.getbuffer()
        active_video_name = uploaded_file.name
    elif st.session_state.get("use_sample_video", False) and sample_asset.exists():
        is_using_sample = True
        with open(sample_asset, "rb") as f:
            active_video_bytes = f.read()
        active_video_name = "sample_english_movie.mp4"
        st.info("💡 Loaded pre-packaged sample English movie clip (`sample_english_movie.mp4`).")

    if active_video_bytes is not None:
        file_size_mb = len(active_video_bytes) / (1024 * 1024)
        st.success(f"Video ready: **{active_video_name}** ({file_size_mb:.2f} MB)")

        # Save temporary video file to inspect metadata
        temp_dir = resolve_storage_dir("temp")
        temp_video_path = temp_dir / active_video_name
        with open(temp_video_path, "wb") as f:
            f.write(active_video_bytes)

        # Extract metadata
        try:
            vp = VideoProcessor()
            meta = vp.get_metadata(str(temp_video_path))

            m_col1, m_col2, m_col3, m_col4 = st.columns(4)
            m_col1.metric("Duration", f"{meta['duration']}s")
            m_col2.metric("Resolution", meta['resolution'])
            m_col3.metric("Frame Rate", f"{meta['fps']} fps")
            m_col4.metric("Audio Track", "Found (PCM/AAC)" if meta['has_audio'] else "Missing!")

            if not meta['has_audio']:
                st.error("Error: This video does not contain an audio track. Please upload a video with spoken English speech.")

            # Video preview
            st.video(str(temp_video_path))
        except Exception as e:
            st.error(f"Error inspecting video: {e}")

    st.markdown("</div>", unsafe_allow_html=True)

    # Step 2: Language & Voice Configuration
    st.markdown("""
        <div class="dubify-card">
            <div class="dubify-card-header">Step 2: Language & Voice Settings</div>
    """, unsafe_allow_html=True)

    c_s, c_t, c_v = st.columns(3)
    with c_s:
        source_lang = st.selectbox("Original Video Language", ["English (en)"], disabled=True)
    with c_t:
        target_lang_choice = st.selectbox(
            "Target Dubbing Language",
            ["Hindi (hi) – Primary Target", "Bengali (bn)", "Tamil (ta)", "Telugu (te)", "Marathi (mr)"]
        )
        target_code = "hi" if "Hindi" in target_lang_choice else target_lang_choice.split("(")[-1].replace(")", "").strip()
    with c_v:
        voice_profile = st.selectbox(
            "AI Voice Generator",
            ["Google Neural TTS (Standard Hindi)", "Deep Natural TTS (Slow)"]
        )
        slow_voice = "Slow" in voice_profile

    st.markdown("</div>", unsafe_allow_html=True)

    # Step 3: Project Information & Execution
    st.markdown("""
        <div class="dubify-card">
            <div class="dubify-card-header">Step 3: Launch AI Dubbing Pipeline</div>
    """, unsafe_allow_html=True)

    proj_name = st.text_input("Project Name", value=f"Dub_{active_video_name.split('.')[0]}" if active_video_name else "Dubify_Demo_Project")

    if st.button("🚀 Start Dubbing Pipeline", use_container_width=True, disabled=(active_video_bytes is None)):
        # Pipeline Execution
        try:
            status_container = st.empty()
            progress_bar = st.progress(0.0)

            # 1. Initialize Project Record
            status_container.info("📌 Initializing project record in database...")
            progress_bar.progress(0.05)
            
            project = pm.create_project(
                name=proj_name,
                original_filename=active_video_name,
                source_lang="en",
                target_lang=target_code
            )
            proj_id = project["id"]
            st.session_state.current_project_id = proj_id

            outputs_dir = resolve_storage_dir("outputs") / proj_id
            outputs_dir.mkdir(parents=True, exist_ok=True)

            permanent_video_path = outputs_dir / f"original_{active_video_name}"
            with open(permanent_video_path, "wb") as f:
                f.write(active_video_bytes)

            vp = VideoProcessor()
            meta = vp.get_metadata(str(permanent_video_path))
            pm.update_project(proj_id, {
                "duration": meta["duration"],
                "resolution": meta["resolution"],
                "file_size_mb": meta["file_size_mb"],
                "files": {"original_video": str(permanent_video_path.resolve())}
            })

            # 2. Extract Audio
            status_container.info("🎧 Step 1/5: Extracting 16 kHz mono PCM WAV audio using FFmpeg...")
            progress_bar.progress(0.20)
            extracted_wav = outputs_dir / "extracted_audio.wav"
            vp.extract_audio(str(permanent_video_path), str(extracted_wav))

            # 3. Speech Recognition (Faster-Whisper)
            status_container.info("🗣️ Step 2/5: Transcribing English dialogue with Faster-Whisper base model...")
            progress_bar.progress(0.35)
            recognizer = SpeechRecognizer()
            rec_result = recognizer.transcribe(str(extracted_wav), language="en")
            segments = rec_result["segments"]

            if not segments:
                st.warning("No speech segments detected in this clip. Creating a default dialogue segment for audio.")
                segments = [{
                    "id": "seg_0001",
                    "index": 1,
                    "start": 0.0,
                    "end": meta["duration"],
                    "duration": meta["duration"],
                    "original_text": "Welcome to Dubify AI movie dubbing.",
                }]

            # 4. Multilingual Translation
            status_container.info(f"🌐 Step 3/5: Translating dialogue segments to {target_code.upper()}...")
            progress_bar.progress(0.55)
            translator = DialogueTranslator(source_lang="en", target_lang=target_code)
            translated_segments = translator.translate_segments(segments)

            # 5. Voice Generation (gTTS)
            status_container.info("🎙️ Step 4/5: Generating synthetic Hindi speech with natural inflections...")
            progress_bar.progress(0.75)
            voice_gen = VoiceGenerator(target_lang=target_code, slow=slow_voice)
            voiced_segments = voice_gen.generate_all_dialogues(translated_segments, output_dir=str(outputs_dir / "voices"))

            # 6. Audio Synchronization
            status_container.info("⏱️ Step 5/5: Synchronizing dialogues and merging with video using FFmpeg...")
            progress_bar.progress(0.85)
            synchronizer = AudioSynchronizer()
            synced_audio_path = outputs_dir / "dubbed_audio_track.wav"
            synchronizer.synchronize(voiced_segments, meta["duration"], str(synced_audio_path))

            # 7. Final Video Rendering
            final_mp4_path = outputs_dir / f"dubbed_{proj_id}.mp4"
            renderer = VideoRenderer()
            renderer.render_dubbed_video(str(permanent_video_path), str(synced_audio_path), str(final_mp4_path))

            # 8. Save Subtitles & Full Transcript
            srt_path = outputs_dir / "dubbed_subtitles.srt"
            srt_content = SpeechRecognizer.generate_srt(voiced_segments, text_key="translated_text")
            with open(srt_path, "w", encoding="utf-8") as f:
                f.write(srt_content)

            transcript_json_path = outputs_dir / "transcript.json"
            with open(transcript_json_path, "w", encoding="utf-8") as f:
                json.dump(voiced_segments, f, indent=2, ensure_ascii=False)

            # Update Project Record
            pm.update_project(proj_id, {
                "status": "Completed",
                "progress": 100,
                "segments_count": len(voiced_segments),
                "segments": voiced_segments,
                "files": {
                    "original_video": str(permanent_video_path.resolve()),
                    "extracted_audio": str(extracted_wav.resolve()),
                    "dubbed_audio": str(synced_audio_path.resolve()),
                    "final_video": str(final_mp4_path.resolve()),
                    "transcript_json": str(transcript_json_path.resolve()),
                    "srt_file": str(srt_path.resolve()),
                }
            })

            progress_bar.progress(1.0)
            status_container.success("🎉 AI Dubbing pipeline completed successfully! Redirecting to Project Results...")
            time.sleep(1.5)
            st.session_state.nav_page = "Project Results"
            st.rerun()

        except Exception as e:
            st.error(f"Dubbing pipeline error: {e}")
            if st.session_state.current_project_id:
                pm.update_project(st.session_state.current_project_id, {"status": "Failed"})

    st.markdown("</div>", unsafe_allow_html=True)


# ==============================================================================
# PAGE 3: PROJECT RESULTS & DETAILS
# ==============================================================================
elif st.session_state.nav_page == "Project Results":
    st.markdown("<h2>🎬 Dubbing Results & Review Studio</h2>", unsafe_allow_html=True)

    project_id = st.session_state.current_project_id
    if not project_id:
        projects = pm.list_projects()
        if projects:
            project_id = projects[0]["id"]
            st.session_state.current_project_id = project_id
        else:
            st.info("No projects available. Please create a new dubbing project first.")
            st.stop()

    proj = pm.get_project(project_id)
    if not proj:
        st.error(f"Project '{project_id}' not found.")
        st.stop()

    # Project Header Info
    st.markdown(f"""
        <div class="dubify-card" style="padding: 18px 22px;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h3 style="margin: 0; font-size: 1.35rem; color: #0F172A;">{proj['name']}</h3>
                    <div style="color: #1E293B; font-size: 0.88rem; font-weight: 500; margin-top: 5px;">
                        ID: <code style="color: #4F46E5; background: #EEF2FF; padding: 2px 6px; border-radius: 4px; font-weight: 700;">{proj['id']}</code> • Target Language: <b style="color: #0F172A;">{proj['target_lang'].upper()}</b> • Duration: <b style="color: #0F172A;">{proj.get('duration', 0)}s</b> • Segments: <b style="color: #0F172A;">{proj.get('segments_count', 0)}</b>
                    </div>
                </div>
                <div>
                    <span class="badge-success">Status: {proj.get('status', 'Completed')}</span>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # Side-by-Side Video Players
    st.markdown("<div class='dubify-card-header'>📺 Side-by-Side Video Comparison</div>", unsafe_allow_html=True)
    c_orig_v, c_dub_v = st.columns(2)

    files = proj.get("files", {})
    orig_vid = files.get("original_video")
    final_vid = files.get("final_video")

    with c_orig_v:
        st.markdown("<div style='font-size: 0.95rem; font-weight: 700; color: #0F172A; margin-bottom: 8px;'>Original Video (English Audio)</div>", unsafe_allow_html=True)
        if orig_vid and os.path.exists(orig_vid):
            st.video(orig_vid)
        else:
            st.warning("Original video not found on disk.")

    with c_dub_v:
        st.markdown("<div style='font-size: 0.95rem; font-weight: 700; color: #0F172A; margin-bottom: 8px;'>Dubbed Video (Hindi AI Audio)</div>", unsafe_allow_html=True)
        if final_vid and os.path.exists(final_vid):
            st.video(final_vid)
        else:
            st.warning("Dubbed video not found on disk.")

    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)

    # Generated Hindi Audio Track Preview
    dubbed_audio = files.get("dubbed_audio")
    if dubbed_audio and os.path.exists(dubbed_audio):
        st.markdown("<div class='dubify-card-header'>🎵 Generated Master Dubbed Audio Track</div>", unsafe_allow_html=True)
        st.audio(dubbed_audio, format="audio/wav")

    st.markdown("<div style='margin-top: 24px;'></div>", unsafe_allow_html=True)

    # Download Buttons Row
    st.markdown("<div class='dubify-card-header'>⬇️ Download Dubbed Assets</div>", unsafe_allow_html=True)
    d_col1, d_col2, d_col3, d_col4 = st.columns(4)

    if final_vid and os.path.exists(final_vid):
        with open(final_vid, "rb") as f:
            d_col1.download_button(
                "🎬 Download Dubbed Video (MP4)",
                data=f.read(),
                file_name=f"dubbed_{proj['name']}.mp4",
                mime="video/mp4",
                use_container_width=True
            )

    if dubbed_audio and os.path.exists(dubbed_audio):
        with open(dubbed_audio, "rb") as f:
            d_col2.download_button(
                "🎵 Download Hindi Audio (WAV)",
                data=f.read(),
                file_name=f"dubbed_{proj['name']}_audio.wav",
                mime="audio/wav",
                use_container_width=True
            )

    srt_file = files.get("srt_file")
    if srt_file and os.path.exists(srt_file):
        with open(srt_file, "r", encoding="utf-8") as f:
            d_col3.download_button(
                "📝 Download Subtitles (SRT)",
                data=f.read(),
                file_name=f"{proj['name']}_hindi.srt",
                mime="text/plain",
                use_container_width=True
            )

    transcript_file = files.get("transcript_json")
    if transcript_file and os.path.exists(transcript_file):
        with open(transcript_file, "r", encoding="utf-8") as f:
            d_col4.download_button(
                "📋 Download Transcript (JSON)",
                data=f.read(),
                file_name=f"{proj['name']}_transcript.json",
                mime="application/json",
                use_container_width=True
            )

    st.markdown("<div style='margin-top: 30px;'></div>", unsafe_allow_html=True)

    # Interactive Dialogue Segments & Side-by-Side Review
    st.markdown("<div class='dubify-card-header'>💬 Dialogue Segments & Side-by-Side Transcript Review</div>", unsafe_allow_html=True)
    st.markdown("<p style='font-size: 0.95rem; font-weight: 500; color: #1E293B;'>Review original English dialogue and translated Hindi text with accurate segment timing.</p>", unsafe_allow_html=True)

    segments = proj.get("segments", [])
    if not segments:
        st.info("No segments available.")
    else:
        for seg in segments:
            with st.expander(f"Dialogue #{seg.get('index', 1)} [{seg.get('start', 0):.1f}s ➔ {seg.get('end', 0):.1f}s] ({seg.get('duration', 0):.1f}s)", expanded=True):
                col_en, col_hi = st.columns(2)
                with col_en:
                    st.markdown("<div style='font-size: 0.9rem; font-weight: 700; color: #0F172A; margin-bottom: 6px;'>Original English Speech:</div>", unsafe_allow_html=True)
                    st.markdown(f"""
                        <div style="background: #F1F5F9; border: 1px solid #CBD5E1; border-left: 4px solid #4F46E5; border-radius: 8px; padding: 12px 16px; color: #0F172A; font-size: 0.95rem; line-height: 1.5; font-weight: 600;">
                            {seg.get('original_text', '')}
                        </div>
                    """, unsafe_allow_html=True)
                with col_hi:
                    st.markdown("<div style='font-size: 0.9rem; font-weight: 700; color: #064E3B; margin-bottom: 6px;'>Translated Hindi Dialogue:</div>", unsafe_allow_html=True)
                    st.markdown(f"""
                        <div style="background: #ECFDF5; border: 1px solid #6EE7B7; border-left: 4px solid #059669; border-radius: 8px; padding: 12px 16px; color: #064E3B; font-size: 1.05rem; line-height: 1.6; font-weight: 700;">
                            {seg.get('translated_text', '')}
                        </div>
                    """, unsafe_allow_html=True)

                # Segment audio preview if available
                seg_audio = seg.get("audio_path")
                if seg_audio and os.path.exists(seg_audio):
                    st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)
                    st.audio(seg_audio, format="audio/wav")


# ==============================================================================
# PAGE 4: PROJECT HISTORY
# ==============================================================================
elif st.session_state.nav_page == "Project History":
    st.markdown("<h2>🕒 Project History</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #1E293B; font-size: 0.95rem; font-weight: 500;'>Browse previous dubbing projects, review transcripts, re-download final outputs, or manage storage.</p>", unsafe_allow_html=True)

    projects = pm.list_projects()
    if not projects:
        st.info("No projects in history yet.")
    else:
        # Search Box
        search = st.text_input("🔍 Search projects by name or filename", placeholder="Type to filter...")
        filtered = [
            p for p in projects
            if search.lower() in p["name"].lower() or search.lower() in p.get("original_filename", "").lower()
        ] if search else projects

        for p in filtered:
            with st.container():
                st.markdown(f"""
                    <div class="dubify-card" style="margin-bottom: 14px; padding: 18px 22px;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div>
                                <span style="font-size: 1.15rem; font-weight: 800; color: #0F172A;">{p['name']}</span>
                                <span class="badge-primary" style="margin-left: 10px;">{p['source_lang'].upper()} ➔ {p['target_lang'].upper()}</span>
                                <div style="font-size: 0.85rem; color: #334155; font-weight: 500; margin-top: 6px;">
                                    File: <b style="color: #0F172A;">{p.get('original_filename')}</b> • Created: {p.get('created_at')} • Duration: <b style="color: #0F172A;">{p.get('duration', 0)}s</b>
                                </div>
                            </div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)

                c_act1, c_act2, _ = st.columns([1, 1, 3])
                with c_act1:
                    if st.button("Open Project", key=f"hist_open_{p['id']}", use_container_width=True):
                        st.session_state.current_project_id = p["id"]
                        st.session_state.nav_page = "Project Results"
                        st.rerun()
                with c_act2:
                    if st.button("🗑️ Delete", key=f"hist_del_{p['id']}", use_container_width=True):
                        pm.delete_project(p["id"])
                        st.success(f"Deleted project {p['name']}")
                        time.sleep(0.5)
                        st.rerun()


# ==============================================================================
# PAGE 5: SETTINGS
# ==============================================================================
elif st.session_state.nav_page == "Settings":
    st.markdown("<h2>⚙️ Application Settings</h2>", unsafe_allow_html=True)
    st.markdown("<p style='color: #1E293B; font-size: 0.95rem; font-weight: 500;'>Configure AI models, speech synthesis parameters, media processing, and disk cache.</p>", unsafe_allow_html=True)

    st.markdown("""
        <div class="dubify-card">
            <div class="dubify-card-header">AI Model & Hardware Preferences</div>
    """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.selectbox("Faster-Whisper Model", ["base (Fast, Low Memory)", "tiny (Ultra-fast)", "small (High Accuracy)"])
        st.selectbox("Compute Hardware", ["CPU (Default / Maximum Compatibility)", "Apple Silicon MPS (Metal)", "CUDA (NVIDIA)"])
    with c2:
        st.selectbox("Default Target Language", ["Hindi (hi)", "Bengali (bn)", "Tamil (ta)", "Telugu (te)"])
        st.selectbox("Audio Extraction Sample Rate", ["16,000 Hz (16 kHz Mono - Whisper Standard)", "22,050 Hz", "44,100 Hz"])

    st.markdown("</div>", unsafe_allow_html=True)

    # Storage & Temporary Files Management
    st.markdown("""
        <div class="dubify-card">
            <div class="dubify-card-header">Storage & Cache Maintenance</div>
    """, unsafe_allow_html=True)

    temp_path = resolve_storage_dir("temp")
    temp_size = sum(f.stat().st_size for f in temp_path.glob("**/*") if f.is_file()) / (1024 * 1024) if temp_path.exists() else 0.0

    st.markdown(f"<div style='font-size: 0.95rem; font-weight: 700; color: #0F172A; margin-bottom: 12px;'>Current Temporary Cache Size: <span style='color: #4F46E5;'>{temp_size:.2f} MB</span></div>", unsafe_allow_html=True)
    if st.button("🧹 Clean Temporary Files"):
        if temp_path.exists():
            for f in temp_path.glob("*"):
                try:
                    if f.is_file():
                        f.unlink()
                except Exception:
                    pass
        st.success("Temporary files cleaned successfully!")
        time.sleep(0.5)
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)
