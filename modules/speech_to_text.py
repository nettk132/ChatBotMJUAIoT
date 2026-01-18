"""
CSMJU Robot - Speech-to-Text Module
ใช้ Google Speech Recognition สำหรับแปลงเสียงเป็นข้อความ (ภาษาไทย)
"""

import speech_recognition as sr
import config
from utils.logger import get_stt_logger

logger = get_stt_logger()


class SpeechToText:
    """Speech-to-Text using Google Speech Recognition"""
    
    def __init__(self):
        """Initialize speech recognizer"""
        logger.info("Initializing...")
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Configure recognizer
        self.recognizer.energy_threshold = config.ENERGY_THRESHOLD
        self.recognizer.dynamic_energy_threshold = True
        
        # Adjust for ambient noise
        logger.info("Adjusting for ambient noise...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
        
        logger.info("Ready!")
    
    def listen(self, timeout: int = None, phrase_time_limit: int = None) -> str:
        """
        Listen for speech and convert to text
        
        Args:
            timeout: Seconds to wait for speech to start
            phrase_time_limit: Max seconds for a phrase
            
        Returns:
            Recognized text or empty string if failed
        """
        timeout = timeout or config.STT_TIMEOUT
        phrase_time_limit = phrase_time_limit or config.STT_PHRASE_TIME_LIMIT
        
        try:
            with self.microphone as source:
                logger.debug("Listening...")
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
            
            logger.debug("Processing speech...")
            
            # Use Google Speech Recognition (free)
            text = self.recognizer.recognize_google(
                audio,
                language=config.STT_LANGUAGE
            )
            
            logger.info(f"Recognized: {text}")
            return text
            
        except sr.WaitTimeoutError:
            logger.debug("Timeout - no speech detected")
            return ""
            
        except sr.UnknownValueError:
            logger.debug("Could not understand audio")
            return ""
            
        except sr.RequestError as e:
            logger.error(f"API Error: {e}")
            return ""
    
    def listen_continuous(self, callback, stop_event=None):
        """
        Continuously listen and call callback with recognized text
        
        Args:
            callback: Function to call with recognized text
            stop_event: Threading event to stop listening
        """
        logger.info("Starting continuous listening...")
        
        while True:
            if stop_event and stop_event.is_set():
                break
                
            text = self.listen()
            if text:
                callback(text)


# =========================
# Test Mode
# =========================
if __name__ == "__main__":
    print("=" * 50)
    print("Testing Speech-to-Text Module")
    print("=" * 50)
    
    stt = SpeechToText()
    
    print("\nพูดอะไรก็ได้เป็นภาษาไทย...")
    print("(กด Ctrl+C เพื่อหยุด)\n")
    
    try:
        while True:
            text = stt.listen()
            if text:
                print(f"\n>>> คุณพูดว่า: {text}\n")
            else:
                print("(ไม่ได้ยินเสียงหรือไม่เข้าใจ ลองพูดใหม่)")
    except KeyboardInterrupt:
        logger.info("Test completed")
