"""
Dubify AI Core Modules
======================
Production-ready components for AI-driven movie and video dubbing.
"""

try:
    from .video_processor import VideoProcessor
    from .speech_recognition import SpeechRecognizer
    from .translator import DialogueTranslator
    from .voice_generator import VoiceGenerator
    from .audio_synchronizer import AudioSynchronizer
    from .video_renderer import VideoRenderer
    from .project_manager import ProjectManager
except (ImportError, ValueError):
    from video_processor import VideoProcessor
    from speech_recognition import SpeechRecognizer
    from translator import DialogueTranslator
    from voice_generator import VoiceGenerator
    from audio_synchronizer import AudioSynchronizer
    from video_renderer import VideoRenderer
    from project_manager import ProjectManager

__all__ = [
    "VideoProcessor",
    "SpeechRecognizer",
    "DialogueTranslator",
    "VoiceGenerator",
    "AudioSynchronizer",
    "VideoRenderer",
    "ProjectManager",
]
