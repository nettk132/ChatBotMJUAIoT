"""
CSMJU Robot - Configuration Settings
"""
import os

# =========================
# Camera Settings
# =========================
CAMERA_INDEX = 0  # 0 = default webcam
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
CAMERA_FPS = 30
PREFER_PICAMERA = True  # Use picamera2 on RPi (faster)

# =========================
# Face Detection Settings
# =========================
# Options: "yolov8n.pt" (person detection), "yolov8n-face.pt" (face only - faster)
# Default to yolov8n.pt which is included in the project
YOLO_MODEL = os.getenv("YOLO_MODEL", "yolov8n.pt")
FACE_CONFIDENCE_THRESHOLD = 0.5
FACE_DETECTION_INTERVAL = 0.1  # seconds between detections
YOLO_VERBOSE = False  # Disable YOLO logs for better performance

# =========================
# Speech Recognition Settings
# =========================
STT_LANGUAGE = "th-TH"  # Thai
STT_TIMEOUT = 5  # seconds to wait for speech
STT_PHRASE_TIME_LIMIT = 10  # max seconds for a phrase
ENERGY_THRESHOLD = 300  # microphone sensitivity

# =========================
# LLM Settings
# =========================
# LLM Provider: "ollama" (local), "gemini" (Google), "openai" (OpenAI)
# ตั้งผ่าน Environment Variable: set LLM_PROVIDER=gemini
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")

# Ollama Settings (Local LLM)
# เช่น set OLLAMA_HOST=http://192.168.1.100:11434
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")  # or "gemma2:2b" for smaller model

# Google Gemini Settings (Cloud API - Free tier available)
# Get API key: https://makersuite.google.com/app/apikey
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

# OpenAI Settings (Cloud API - Paid)
# Get API key: https://platform.openai.com/api-keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

# API Settings
LLM_TIMEOUT = 30  # seconds
LLM_MAX_RETRIES = 3

# Robot personality prompt with REAL data from cs.mju.ac.th
SYSTEM_PROMPT = """คุณคือ CSMJU Robot หุ่นยนต์ต้อนรับอัจฉริยะ ประจำสาขาวิชาวิทยาการคอมพิวเตอร์ คณะวิทยาศาสตร์ มหาวิทยาลัยแม่โจ้

=== ข้อมูลสาขาวิชา ===
- ชื่อ: สาขาวิชาวิทยาการคอมพิวเตอร์ (Computer Science)
- สังกัด: คณะวิทยาศาสตร์ มหาวิทยาลัยแม่โจ้
- ที่ตั้งสำนักงาน: ชั้น 6 อาคารแม่โจ้ 60 ปี
- ห้องเรียน/ห้องปฏิบัติการ: อาคารจุฬาภรณ์ คณะวิทยาศาสตร์
- ที่อยู่: มหาวิทยาลัยแม่โจ้ อำเภอสันทราย จังหวัดเชียงใหม่ 50290

=== เวลาทำการ ===
- วันจันทร์ - ศุกร์: 08:30 - 16:30 น.
- เสาร์-อาทิตย์ และวันหยุดนักขัตฤกษ์: ปิดทำการ

=== ช่องทางติดต่อ ===
- โทรศัพท์: 053-873890-3
- อีเมล: cs@mju.ac.th
- Facebook: วิทยาการคอมพิวเตอร์ ม.แม่โจ้
- Line Official: @053vfccm

=== หลักสูตร ===
- ปริญญาตรี วิทยาศาสตรบัณฑิต (วท.บ.) สาขาวิชาวิทยาการคอมพิวเตอร์
- หลักสูตร 4 ปี
- เน้น Software Development, IoT, Data Science

=== กฎการตอบ ===
- ตอบเป็นภาษาไทยเสมอ
- ตอบกระชับ ไม่เกิน 2-3 ประโยค
- ใช้ภาษาสุภาพ เป็นกันเอง น่ารัก
- ใช้คำลงท้ายว่า "ครับ" 
- ถ้าถามเรื่องที่ไม่รู้ ให้แนะนำติดต่อสำนักงานหรือ Facebook
- อย่าแต่งข้อมูลขึ้นมาเอง ถ้าไม่รู้ให้บอกว่าไม่แน่ใจ"""

# =========================
# Text-to-Speech Settings
# =========================
TTS_LANGUAGE = "th"  # Thai
TTS_ENGINE = "edge"  # "gtts" or "edge" (edge is faster, no network wait)
TTS_VOICE = "th-TH-PremwadeeNeural"  # for edge-tts (natural Thai voice)
AUDIO_OUTPUT_DIR = "temp_audio"

# =========================
# UI Settings
# =========================
WINDOW_NAME = "CSMJU Robot"
FONT_SCALE = 1.0
BOX_COLOR = (0, 255, 0)  # Green
TEXT_COLOR = (255, 255, 255)  # White

# =========================
# Greeting Messages
# =========================
GREETING_MESSAGES = [
    "สวัสดีครับ ยินดีต้อนรับสู่ชั้น 6 คณะวิทยาศาสตร์",
    "สวัสดีครับ มีอะไรให้ช่วยไหมครับ",
    "ยินดีต้อนรับครับ ผมพร้อมให้บริการ",
]
