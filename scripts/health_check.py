"""
CSMJU Robot - Health Check Script
ตรวจสอบความพร้อมของระบบก่อนเริ่มใช้งาน
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pathlib import Path


class HealthChecker:
    """System health checker"""
    
    def __init__(self):
        self.results = {}
        self.all_passed = True
        
    def print_status(self, name: str, passed: bool, message: str = ""):
        """Print status with color"""
        if passed:
            status = "\033[32m[PASS]\033[0m"
        else:
            status = "\033[31m[FAIL]\033[0m"
            self.all_passed = False
        
        self.results[name] = passed
        info = f" - {message}" if message else ""
        print(f"  {status} {name}{info}")
    
    def check_python_version(self):
        """Check Python version"""
        print("\n\033[1m[1] Python Version\033[0m")
        version = sys.version_info
        if version.major >= 3 and version.minor >= 10:
            self.print_status("Python 3.10+", True, f"{version.major}.{version.minor}.{version.micro}")
        else:
            self.print_status("Python 3.10+", False, f"Got {version.major}.{version.minor}")
    
    def check_dependencies(self):
        """Check required packages"""
        print("\n\033[1m[2] Dependencies\033[0m")
        
        packages = [
            ("cv2", "opencv-python"),
            ("ultralytics", "ultralytics (YOLOv8)"),
            ("speech_recognition", "SpeechRecognition"),
            ("gtts", "gTTS"),
            ("pygame", "pygame"),
            ("numpy", "numpy"),
        ]
        
        for package, name in packages:
            try:
                __import__(package)
                self.print_status(name, True)
            except ImportError:
                self.print_status(name, False, "Not installed")
    
    def check_llm_connection(self):
        """Check LLM connection (Ollama or API)"""
        print("\n\033[1m[3] LLM Connection\033[0m")
        
        import config
        
        provider = getattr(config, 'LLM_PROVIDER', 'ollama')
        
        if provider == "ollama":
            try:
                import ollama
                ollama.list()
                self.print_status("Ollama", True, f"Connected to {config.OLLAMA_HOST}")
            except Exception as e:
                self.print_status("Ollama", False, str(e)[:50])
        
        elif provider == "gemini":
            api_key = getattr(config, 'GEMINI_API_KEY', '')
            if api_key:
                try:
                    import google.generativeai as genai
                    genai.configure(api_key=api_key)
                    self.print_status("Google Gemini", True, "API key configured")
                except Exception as e:
                    self.print_status("Google Gemini", False, str(e)[:50])
            else:
                self.print_status("Google Gemini", False, "No API key set")
        
        elif provider == "openai":
            api_key = getattr(config, 'OPENAI_API_KEY', '')
            if api_key:
                self.print_status("OpenAI", True, "API key configured")
            else:
                self.print_status("OpenAI", False, "No API key set")
    
    def check_camera(self):
        """Check camera availability"""
        print("\n\033[1m[4] Camera\033[0m")
        
        try:
            import cv2
            import config
            
            cap = cv2.VideoCapture(config.CAMERA_INDEX)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    h, w = frame.shape[:2]
                    self.print_status("Camera", True, f"Index {config.CAMERA_INDEX}, {w}x{h}")
                else:
                    self.print_status("Camera", False, "Cannot read frame")
                cap.release()
            else:
                self.print_status("Camera", False, f"Cannot open camera {config.CAMERA_INDEX}")
        except Exception as e:
            self.print_status("Camera", False, str(e)[:50])
    
    def check_microphone(self):
        """Check microphone availability"""
        print("\n\033[1m[5] Microphone\033[0m")
        
        try:
            import speech_recognition as sr
            
            mic = sr.Microphone()
            with mic as source:
                # Just test if we can access the microphone
                self.print_status("Microphone", True, f"Device: {mic.device_index or 'default'}")
        except OSError as e:
            self.print_status("Microphone", False, "No microphone found")
        except Exception as e:
            self.print_status("Microphone", False, str(e)[:50])
    
    def check_audio_output(self):
        """Check audio output"""
        print("\n\033[1m[6] Audio Output\033[0m")
        
        try:
            import pygame
            pygame.mixer.init()
            self.print_status("Audio Playback", True, "pygame mixer initialized")
            pygame.mixer.quit()
        except Exception as e:
            self.print_status("Audio Playback", False, str(e)[:50])
    
    def check_files(self):
        """Check required files"""
        print("\n\033[1m[7] Required Files\033[0m")
        
        base_dir = Path(__file__).parent.parent
        
        files = [
            ("config.py", base_dir / "config.py"),
            ("main.py", base_dir / "main.py"),
            ("yolov8n.pt", base_dir / "yolov8n.pt"),
            ("greeting_messages.json", base_dir / "assets" / "greeting_messages.json"),
        ]
        
        for name, path in files:
            if path.exists():
                size = path.stat().st_size / 1024
                self.print_status(name, True, f"{size:.1f} KB")
            else:
                self.print_status(name, False, "Not found")
    
    def run_all(self):
        """Run all health checks"""
        print("=" * 50)
        print("\033[1m  CSMJU Robot - Health Check\033[0m")
        print("=" * 50)
        
        self.check_python_version()
        self.check_dependencies()
        self.check_llm_connection()
        self.check_camera()
        self.check_microphone()
        self.check_audio_output()
        self.check_files()
        
        print("\n" + "=" * 50)
        if self.all_passed:
            print("\033[32m\033[1m  [OK] All checks passed! System ready.\033[0m")
        else:
            print("\033[31m\033[1m  [!] Some checks failed. Please fix issues above.\033[0m")
        print("=" * 50)
        
        return self.all_passed


if __name__ == "__main__":
    checker = HealthChecker()
    success = checker.run_all()
    sys.exit(0 if success else 1)
