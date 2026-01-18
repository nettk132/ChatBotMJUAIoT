"""
CSMJU Robot - Audio Utilities
Helper functions สำหรับจัดการ Audio
"""

import pygame
import time


def init_audio():
    """Initialize audio system"""
    pygame.mixer.init()


def play_beep(frequency: int = 440, duration: float = 0.2):
    """
    Play a beep sound (requires pygame)
    
    Args:
        frequency: Beep frequency in Hz
        duration: Duration in seconds
    """
    try:
        import numpy as np
        
        sample_rate = 44100
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        wave = np.sin(frequency * t * 2 * np.pi)
        
        # Normalize to 16-bit range
        audio = (wave * 32767).astype(np.int16)
        audio = np.column_stack((audio, audio))  # Stereo
        
        # Create and play sound
        sound = pygame.sndarray.make_sound(audio)
        sound.play()
        time.sleep(duration)
        
    except Exception as e:
        print(f"[Audio] Cannot play beep: {e}")


def play_listening_sound():
    """Play sound to indicate listening started"""
    play_beep(880, 0.1)  # High beep


def play_done_sound():
    """Play sound to indicate processing done"""
    play_beep(660, 0.15)  # Medium beep
    time.sleep(0.05)
    play_beep(880, 0.15)  # High beep


def play_error_sound():
    """Play sound to indicate error"""
    play_beep(330, 0.3)  # Low beep


# Test
if __name__ == "__main__":
    print("Testing audio utilities...")
    init_audio()
    
    print("Listening sound...")
    play_listening_sound()
    time.sleep(0.5)
    
    print("Done sound...")
    play_done_sound()
    time.sleep(0.5)
    
    print("Error sound...")
    play_error_sound()
    
    print("Test completed!")
