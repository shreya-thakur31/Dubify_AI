# 🎙️ Dubify AI – AI Movie Dubbing Platform

Dubify AI is an end-to-end, automated AI video and movie dubbing platform. It ingests videos, extracts their audio tracks, transcribes dialogues with sub-second timestamps using **Faster-Whisper**, translates the dialogue segments into Hindi (and other Indian languages), synthesizes speech using natural AI voices, synchronizes audio clips across the video timeline, and renders a final dubbed MP4 ready for streaming and download.

---

## 🌟 Key Features

- **Multi-Format Video Ingestion**: Supports `.mp4`, `.mov`, `.mkv`, `.avi`, and `.webm` up to 1 GB.
- **Accurate Audio Extraction**: Converts original audio to clean 16 kHz mono PCM WAV using FFmpeg for optimal speech model performance.
- **Timestamped Speech Recognition**: Powered by **Faster-Whisper** with word- and segment-level timestamps, language detection, and confidence scoring.
- **Multi-Language Dialogue Translation**: Translates dialogues segment-by-segment into Hindi, Bengali, Tamil, Telugu, Marathi, Gujarati, Kannada, Malayalam, Punjabi, and Urdu with editable translations.
- **Natural AI Speech Synthesis**: Generates dialogue voice clips via **gTTS** with proper Hindi Unicode script handling.
- **Timeline Audio Synchronization**: Intelligent segment sequencing with silence padding and collision prevention using **Pydub**.
- **Web-Optimized Rendering**: Fast lossless H.264 video stream pass-through with `-movflags +faststart` for instant web video playback.
- **Project History & Persistence**: Saves dubbing jobs, transcripts, and downloadable media locally in JSON format.
- **Modern SaaS UI**: Clean, responsive light theme (#F8FAFC) with high-contrast typography, stats cards, and step-by-step studio workflow.

---

## 📂 Project Structure

```text
Dubify_AI_GitHub_Ready/
│
├── app.py                      # Main Streamlit web application entry point
├── requirements.txt            # Python dependencies (Streamlit, Faster-Whisper, etc.)
├── packages.txt                # System packages for cloud deployment (ffmpeg, libsndfile1)
├── README.md                   # Complete documentation and quick-start guide
├── .gitignore                  # Production Git ignore rules
│
├── modules/                    # Core AI & processing pipeline modules
│   ├── __init__.py             # Package initializer exporting all pipeline modules
│   ├── audio_synchronizer.py   # Timeline alignment & silence padding with Pydub
│   ├── project_manager.py      # Project lifecycle & JSON metadata persistence
│   ├── speech_recognition.py   # Automated transcription via Faster-Whisper
│   ├── translator.py           # Dialogue translation via Deep-Translator
│   ├── video_processor.py      # Video validation, FFprobe metadata & audio extraction
│   ├── video_renderer.py       # Final dubbed MP4 rendering using FFmpeg
│   └── voice_generator.py      # Voice synthesis using gTTS
│
├── assets/                     # Application branding & sample media
│   ├── logo.png                # Dubify AI branding logo
│   └── sample_english_movie.mp4# Pre-bundled demo movie clip for instant testing
│
├── data/                       # Local database storage
│   └── projects.json           # Initialized dubbing project database
│
└── tests/                      # Automated test suite
    └── test_e2e_dubbing.py     # End-to-end pipeline verification test
```

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend / App Framework** | Streamlit, HTML5, CSS3, Pillow |
| **Speech Recognition** | Faster-Whisper (OpenAI Whisper via CTranslate2) |
| **Translation** | Deep-Translator (Google Translate & MyMemory API failover) |
| **Speech Synthesis (TTS)** | gTTS (Google Text-to-Speech) |
| **Audio Processing** | Pydub, Libsndfile, SoundFile, NumPy, SciPy |
| **Media Processing** | FFmpeg, FFprobe |
| **Data Storage** | Local JSON Persistence |

---

## 🚀 Quick Start (Local Setup)

### 1. Prerequisites
- Python 3.11 or higher
- **FFmpeg** installed and accessible in your system `PATH`
  - **macOS**: `brew install ffmpeg`
  - **Ubuntu/Debian**: `sudo apt update && sudo apt install -y ffmpeg libsndfile1`
  - **Windows**: Download from [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) and add the `bin` directory to your Environment `PATH`.

### 2. Install Dependencies
```bash
# Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install Python packages
pip install -r requirements.txt
```

### 3. Run the Application
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

### 4. Run the Pipeline Test
```bash
python tests/test_e2e_dubbing.py
```

---

## ☁️ Deploying to Streamlit Community Cloud (Free)

This folder is pre-configured for direct one-click deployment on **Streamlit Community Cloud**:

1. **Upload to GitHub**:
   - Create a new repository on [GitHub](https://github.com/new) (e.g., `dubify-ai`).
   - Upload the contents of this `Dubify_AI_GitHub_Ready` folder into the root of your repository.
2. **Deploy on Streamlit**:
   - Go to [share.streamlit.io](https://share.streamlit.io/) and log in with your GitHub account.
   - Click **Create app**.
   - Select your repository: `YOUR_GITHUB_USERNAME/dubify-ai`.
   - Branch: `main`.
   - Main file path: `app.py`.
   - Click **Deploy!**
3. **How It Works**:
   - Streamlit Cloud reads `packages.txt` and automatically installs system packages (`ffmpeg` and `libsndfile1`).
   - It reads `requirements.txt` and installs all Python dependencies.
   - It launches `app.py` from the root directory with full SSL/HTTPS support and a public shareable URL.

---

## 📄 License
This project is developed for educational and demonstration purposes.
