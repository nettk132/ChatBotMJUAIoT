# CSMJU Robot - Voice AI Chatbot 🤖

หุ่นยนต์ต้อนรับอัจฉริยะ ประจำชั้น 6 คณะวิทยาศาสตร์ มหาวิทยาลัยแม่โจ้

## ✨ Features

- 👁️ **Face Detection** - ตรวจจับใบหน้าแบบ Real-time ด้วย YOLOv8
- 🎤 **Speech-to-Text** - รับเสียงพูดภาษาไทย (Google Speech Recognition)
- 🧠 **LLM** - ประมวลผลด้วย Ollama (Local) หรือ **Gemini/OpenAI** (Remote API)
- 🔊 **Text-to-Speech** - พูดตอบกลับเป็นภาษาไทย
- 📝 **Logging** - บันทึก log ลงไฟล์สำหรับ production
- 🩺 **Health Check** - ตรวจสอบระบบก่อนเริ่มใช้งาน

## 📋 Prerequisites

### 1. Python 3.10+
```bash
python --version
```

### 2. LLM Provider (เลือกอย่างใดอย่างหนึ่ง)

#### Option A: Ollama (Local - รันบนเครื่อง)
```bash
# ดาวน์โหลดจาก https://ollama.ai
ollama pull llama3.2
```

#### Option B: Google Gemini (Remote API - แนะนำ)
```bash
# ขอ API key ฟรีได้ที่: https://makersuite.google.com/app/apikey
set GEMINI_API_KEY=your_api_key_here
set LLM_PROVIDER=gemini
```

#### Option C: OpenAI GPT (Remote API - มีค่าใช้จ่าย)
```bash
# ขอ API key ที่: https://platform.openai.com/api-keys
set OPENAI_API_KEY=your_api_key_here
set LLM_PROVIDER=openai
```

### 3. Microsoft C++ Build Tools (สำหรับ PyAudio)
ดาวน์โหลดจาก: https://visualstudio.microsoft.com/visual-cpp-build-tools/

## 🚀 Installation

### 1. สร้าง Virtual Environment
```bash
cd d:\งาน\อาจารย์ก่อ\ChatBotMJUAIoT
python -m venv venv
venv\Scripts\activate
```

### 2. ติดตั้ง Dependencies
```bash
pip install -r requirements.txt
```

### 3. ติดตั้ง PyAudio (ถ้ามีปัญหา)
```bash
pip install pipwin
pipwin install pyaudio
```

## 🎮 Usage

### Quick Start (ใช้ Startup Script)
```bash
# Windows
scripts\startup.bat

# Linux/RPi
chmod +x scripts/startup.sh
./scripts/startup.sh
```

### รัน Robot โดยตรง
```bash
python main.py
```

### ตรวจสอบระบบก่อนรัน (Health Check)
```bash
python scripts/health_check.py
```

### ทดสอบแต่ละ Module

```bash
# ทดสอบ Face Detection
python -m modules.face_detector

# ทดสอบ Speech-to-Text
python -m modules.speech_to_text

# ทดสอบ LLM
python -m modules.llm_client

# ทดสอบ Text-to-Speech
python -m modules.text_to_speech
```

## ⌨️ Keyboard Controls

| Key | Action |
|-----|--------|
| `q` | ออกจากโปรแกรม |
| `r` | Reset ประวัติการสนทนา |
| `t` | Manual trigger (เริ่มฟังเสียง) |
| `c` | จบการสนทนา |

## 📁 Project Structure

```
ChatBotMJUAIoT/
├── main.py                 # Main application
├── config.py               # Configuration
├── requirements.txt        # Dependencies
├── modules/
│   ├── face_detector.py    # YOLO face detection
│   ├── speech_to_text.py   # Google STT
│   ├── llm_client.py       # Unified LLM (Ollama/Gemini/OpenAI)
│   ├── llm_api_client.py   # Remote API client
│   └── text_to_speech.py   # Thai TTS
├── utils/
│   ├── logger.py           # Centralized logging
│   └── audio_utils.py      # Audio helpers
├── scripts/
│   ├── health_check.py     # System health check
│   ├── startup.bat         # Windows startup
│   └── startup.sh          # Linux startup
├── logs/                   # Log files (auto-created)
└── assets/
    └── greeting_messages.json  # Messages + Fallbacks
```

## ⚙️ Configuration

แก้ไขไฟล์ `config.py` หรือใช้ Environment Variables:

| Setting | Description | Default |
|---------|-------------|---------|
| `LLM_PROVIDER` | "ollama", "gemini", หรือ "openai" | ollama |
| `GEMINI_API_KEY` | API key สำหรับ Gemini | - |
| `OPENAI_API_KEY` | API key สำหรับ OpenAI | - |
| `CAMERA_INDEX` | เลือกกล้อง (0 = default) | 0 |
| `TTS_ENGINE` | "gtts" หรือ "edge" | gtts |

### ตัวอย่างการตั้งค่าใช้ Gemini API

```bash
# Windows
set LLM_PROVIDER=gemini
set GEMINI_API_KEY=AIza...your_key
python main.py

# Linux
export LLM_PROVIDER=gemini
export GEMINI_API_KEY=AIza...your_key
python main.py
```

## 📊 Logging

Log files จะถูกบันทึกที่ `logs/robot.log`:
- Auto-rotate ทุก 10MB
- เก็บไว้ 7 ไฟล์
- ดู log: `type logs\robot.log` (Windows) หรือ `cat logs/robot.log` (Linux)

## 🔧 Troubleshooting

### ❌ Cannot connect to Ollama
```bash
# ตรวจสอบว่า Ollama กำลังทำงาน
ollama serve
```

### ❌ API Error (Gemini/OpenAI)
- ตรวจสอบว่าตั้ง API key ถูกต้อง
- ตรวจสอบ internet connection
- ดู log ที่ `logs/robot.log`

### ❌ PyAudio installation failed
```bash
pip install pipwin
pipwin install pyaudio
```

### ❌ No speech detected
- ตรวจสอบว่า Microphone ทำงานปกติ
- ลองเพิ่ม `ENERGY_THRESHOLD` ใน config.py

## 📝 License

MIT License - MJU Faculty of Science

---
Made with ❤️ by CSMJU Team
