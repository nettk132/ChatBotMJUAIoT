"""
CSMJU Robot - Text-to-Speech Module
ใช้ gTTS หรือ edge-tts สำหรับแปลงข้อความเป็นเสียงภาษาไทย
"""

import os
import asyncio
from pathlib import Path
import pygame
import config
from utils.logger import get_tts_logger

logger = get_tts_logger()

# Try to import TTS libraries
try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False


class TextToSpeech:
    """Text-to-Speech for Thai language"""
    
    def __init__(self, engine: str = None):
        """
        Initialize TTS engine
        
        Args:
            engine: "gtts" or "edge" (default from config)
        """
        self.engine = engine or config.TTS_ENGINE
        
        # Create output directory
        self.output_dir = Path(config.AUDIO_OUTPUT_DIR)
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize pygame mixer for audio playback
        pygame.mixer.init()
        
        # Check engine availability
        if self.engine == "gtts" and not GTTS_AVAILABLE:
            logger.warning("gTTS not available, trying edge-tts...")
            self.engine = "edge"
        
        if self.engine == "edge" and not EDGE_TTS_AVAILABLE:
            logger.warning("edge-tts not available, trying gTTS...")
            self.engine = "gtts"
        
        if self.engine == "gtts" and not GTTS_AVAILABLE:
            raise RuntimeError("No TTS engine available! Install gTTS or edge-tts")
        
        logger.info(f"Using engine: {self.engine}")
    
    def speak(self, text: str, blocking: bool = True) -> str:
        """
        Convert text to speech and play
        
        Args:
            text: Text to speak
            blocking: Wait for audio to finish
            
        Returns:
            Path to generated audio file
        """
        if not text:
            return ""
        
        logger.info(f"Speaking: {text[:50]}...")
        
        # Generate unique filename using timestamp to avoid permission issues
        import time
        timestamp = int(time.time() * 1000)
        audio_path = self.output_dir / f"output_{timestamp}.mp3"
        
        try:
            # Stop any currently playing audio first
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
            
            # Clean up old files before generating new one
            self._cleanup_old_files()
            
            if self.engine == "gtts":
                self._generate_gtts(text, audio_path)
            else:
                self._generate_edge_tts(text, audio_path)
            
            # Play audio
            self._play_audio(audio_path, blocking)
            
            return str(audio_path)
            
        except Exception as e:
            logger.error(f"Error: {e}")
            return ""
    
    def _cleanup_old_files(self):
        """Clean up old audio files (keep only last 3)"""
        import time
        try:
            files = sorted(self.output_dir.glob("output_*.mp3"))
            # Keep only the last 3 files
            for f in files[:-3]:
                try:
                    f.unlink()
                except:
                    pass
        except:
            pass
    
    def _generate_gtts(self, text: str, output_path: Path):
        """Generate audio using gTTS"""
        tts = gTTS(text=text, lang=config.TTS_LANGUAGE, slow=False)
        tts.save(str(output_path))
    
    def _generate_edge_tts(self, text: str, output_path: Path):
        """Generate audio using edge-tts"""
        async def generate():
            communicate = edge_tts.Communicate(
                text, 
                voice=config.TTS_VOICE
            )
            await communicate.save(str(output_path))
        
        asyncio.run(generate())
    
    def _play_audio(self, audio_path: Path, blocking: bool = True):
        """Play audio file using pygame"""
        try:
            pygame.mixer.music.load(str(audio_path))
            pygame.mixer.music.play()
            
            if blocking:
                while pygame.mixer.music.get_busy():
                    pygame.time.Clock().tick(10)
                    
        except Exception as e:
            logger.error(f"Playback error: {e}")
    
    def stop(self):
        """Stop current audio playback"""
        pygame.mixer.music.stop()
    
    def is_playing(self) -> bool:
        """Check if audio is currently playing"""
        return pygame.mixer.music.get_busy()
    
    def cleanup(self):
        """Clean up temporary audio files"""
        for file in self.output_dir.glob("*.mp3"):
            try:
                file.unlink()
            except:
                pass


# =========================
# Test Mode
# =========================
if __name__ == "__main__":
    print("=" * 50)
    print("Testing Text-to-Speech Module")
    print("=" * 50)
    
    tts = TextToSpeech()
    
    test_messages = [
        "สวัสดีครับ ยินดีต้อนรับสู่คณะวิทยาศาสตร์",
        "ผมคือหุ่นยนต์ CSMJU พร้อมให้บริการครับ",
        "มีอะไรให้ช่วยไหมครับ"
    ]
    
    print("\nกำลังทดสอบ TTS...")
    
    for msg in test_messages:
        print(f"\n>>> พูด: {msg}")
        tts.speak(msg)
    
    # Cleanup
    tts.cleanup()
    logger.info("Test completed")
