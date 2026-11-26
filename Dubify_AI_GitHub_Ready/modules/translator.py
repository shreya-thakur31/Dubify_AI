"""
Language Translation Module - Dubify AI
=======================================
Translates English dialogue segments into Hindi (and other Indian languages)
with multi-tier provider failover (GoogleTranslator, MyMemoryTranslator)
and batch translation support.
"""

import time
from typing import List, Dict, Any, Optional, Callable
from deep_translator import GoogleTranslator, MyMemoryTranslator


class DialogueTranslator:
    """Translates dialogue segments while preserving timestamps and speaker context."""

    SUPPORTED_TARGET_LANGUAGES = {
        "hi": {"name": "Hindi", "native": "हिन्दी", "mymemory_code": "hi-IN"},
        "bn": {"name": "Bengali", "native": "বাংলা", "mymemory_code": "bn-IN"},
        "ta": {"name": "Tamil", "native": "தமிழ்", "mymemory_code": "ta-IN"},
        "te": {"name": "Telugu", "native": "తెలుగు", "mymemory_code": "te-IN"},
        "mr": {"name": "Marathi", "native": "मराठी", "mymemory_code": "mr-IN"},
        "gu": {"name": "Gujarati", "native": "ગુજરાતી", "mymemory_code": "gu-IN"},
        "kn": {"name": "Kannada", "native": "ಕನ್ನಡ", "mymemory_code": "kn-IN"},
        "ml": {"name": "Malayalam", "native": "മലയാളം", "mymemory_code": "ml-IN"},
        "pa": {"name": "Punjabi", "native": "ਪੰਜਾਬੀ", "mymemory_code": "pa-IN"},
        "ur": {"name": "Urdu", "native": "اردو", "mymemory_code": "ur-IN"},
    }

    def __init__(self, source_lang: str = "en", target_lang: str = "hi"):
        self.source_lang = source_lang
        self.target_lang = target_lang

    def translate_single_text(self, text: str) -> str:
        """
        Translate a single text string using multi-tier translation.
        Tier 1: GoogleTranslator
        Tier 2: MyMemoryTranslator
        """
        clean_text = text.strip()
        if not clean_text:
            return ""

        # Attempt Tier 1: MyMemoryTranslator (reliable without rate limits for moderate texts)
        target_info = self.SUPPORTED_TARGET_LANGUAGES.get(self.target_lang, {})
        mymemory_target = target_info.get("mymemory_code", f"{self.target_lang}-IN")

        try:
            translator = MyMemoryTranslator(source=f"{self.source_lang}-GB", target=mymemory_target)
            translated = translator.translate(clean_text)
            if translated and not translated.lower().startswith("mymemory warning"):
                return translated
        except Exception:
            pass

        # Attempt Tier 2: GoogleTranslator
        try:
            translator = GoogleTranslator(source=self.source_lang, target=self.target_lang)
            translated = translator.translate(clean_text)
            if translated:
                return translated
        except Exception:
            pass

        # If both fail, return original text as safe fallback
        return clean_text

    def translate_segments(
        self,
        segments: List[Dict[str, Any]],
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> List[Dict[str, Any]]:
        """
        Translate dialogue segments sequentially, preserving ordering,
        start/end timestamps, and adding `translated_text`.
        """
        total = len(segments)
        translated_segments = []

        for idx, seg in enumerate(segments):
            orig_text = seg.get("original_text", "").strip()

            if orig_text:
                translated_text = self.translate_single_text(orig_text)
            else:
                translated_text = ""

            # Clone segment dict and add translation
            updated_seg = dict(seg)
            updated_seg["translated_text"] = translated_text
            updated_seg["target_language"] = self.target_lang
            translated_segments.append(updated_seg)

            if progress_callback:
                pct = (idx + 1) / max(total, 1)
                progress_callback(pct, f"Translated {idx + 1}/{total} segments into {self.target_lang.upper()}...")

            # Small polite pause to respect upstream API rate limits
            if idx < total - 1:
                time.sleep(0.15)

        return translated_segments
