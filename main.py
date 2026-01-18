"""
CSMJU Robot - Main Application (Optimized)
หุ่นยนต์ต้อนรับอัจฉริยะ ชั้น 6 คณะวิทยาศาสตร์ มหาวิทยาลัยแม่โจ้

Features:
- ตรวจจับใบหน้าแบบ Real-time (YOLO)
- รับเสียงพูดภาษาไทย (Google Speech Recognition)
- ตอบกลับด้วย LLM (Ollama/Gemini/OpenAI)
- พูดตอบเป็นภาษาไทย (gTTS/edge-tts)

Optimizations:
- Face detection runs every N frames (not every frame)
- Better state management to prevent repeated greetings
- Conversation mode with timeout
"""

import cv2
import time
import json
import random
import threading
from pathlib import Path
from enum import Enum, auto

import config
from modules.camera import Camera
from modules.face_detector import FaceDetector
from modules.speech_to_text import SpeechToText
from modules.llm_client import LLMClient
from modules.text_to_speech import TextToSpeech
from utils.logger import get_main_logger

logger = get_main_logger()


class RobotState(Enum):
    """Robot states"""
    IDLE = auto()           # รอตรวจจับใบหน้า
    FACE_DETECTED = auto()  # เจอใบหน้าแล้ว รอเริ่มสนทนา
    GREETING = auto()       # กำลังทักทาย
    LISTENING = auto()      # กำลังฟังเสียง
    THINKING = auto()       # กำลังประมวลผล
    SPEAKING = auto()       # กำลังพูด
    IN_CONVERSATION = auto() # อยู่ในโหมดสนทนา (รอคำถามต่อไป)


class CSMJURobot:
    """Main Robot Application - Optimized"""
    
    def __init__(self):
        """Initialize robot"""
        logger.info("=" * 50)
        logger.info("  CSMJU Robot - Initializing...")
        logger.info("=" * 50)
        
        # Initialize modules
        logger.info("[1/4] Loading Face Detector...")
        self.face_detector = FaceDetector()
        
        logger.info("[2/4] Loading Speech-to-Text...")
        self.stt = SpeechToText()
        
        logger.info("[3/4] Loading LLM Client...")
        self.llm = LLMClient()
        
        logger.info("[4/4] Loading Text-to-Speech...")
        self.tts = TextToSpeech()
        
        # Load greeting messages
        self.messages = self._load_messages()
        
        # State management
        self.state = RobotState.IDLE
        self.state_lock = threading.Lock()
        
        # ===== OPTIMIZATION SETTINGS =====
        # Face detection optimization
        self.detect_every_n_frames = 5  # ตรวจจับทุก 5 frames
        self.frame_count = 0
        self.last_detections = []  # cache ผลการตรวจจับ
        
        # Greeting cooldown
        self.last_greeting_time = 0
        self.greeting_cooldown = 30  # ต้องรอ 30 วินาที หลังจากจบการสนทนา
        
        # Conversation mode
        self.conversation_active = False
        self.conversation_timeout = 60  # timeout หลังไม่มีการพูด 60 วินาที
        self.last_interaction_time = 0
        
        # Track if person left
        self.no_face_count = 0
        self.no_face_threshold = 30  # ถ้าไม่เจอใบหน้า 30 frames = คนไปแล้ว
        
        # Camera
        self.camera = None
        self.running = False
        
        logger.info("=" * 50)
        logger.info("  CSMJU Robot - Ready!")
        logger.info("=" * 50)
    
    def _load_messages(self) -> dict:
        """Load greeting messages from JSON"""
        messages_path = Path("assets/greeting_messages.json")
        if messages_path.exists():
            with open(messages_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {
            "greetings": config.GREETING_MESSAGES,
            "error_messages": ["ขออภัยครับ เกิดข้อผิดพลาด"]
        }
    
    def _get_random_message(self, category: str) -> str:
        """Get random message from category"""
        messages = self.messages.get(category, [""])
        return random.choice(messages) if messages else ""
    
    def _set_state(self, new_state: RobotState):
        """Thread-safe state change"""
        with self.state_lock:
            self.state = new_state
            logger.debug(f"State -> {new_state.name}")
    
    def _get_state(self) -> RobotState:
        """Thread-safe state get"""
        with self.state_lock:
            return self.state
    
    def _can_greet(self) -> bool:
        """Check if robot can greet (cooldown passed and not in conversation)"""
        if self.conversation_active:
            return False
        current_time = time.time()
        return (current_time - self.last_greeting_time) > self.greeting_cooldown
    
    def _end_conversation(self):
        """End conversation mode"""
        self.conversation_active = False
        self.last_greeting_time = time.time()
        self.llm.clear_history()
        self._set_state(RobotState.IDLE)
        logger.info("Conversation ended")
    
    def _update_display(self, frame, detections: list):
        """Update display with detections and status"""
        # Draw face detections
        frame = self.face_detector.draw_detections(frame, detections)
        
        current_state = self._get_state()
        
        # Status colors and texts
        status_info = {
            RobotState.IDLE: ((100, 100, 100), "Waiting for someone..."),
            RobotState.FACE_DETECTED: ((0, 200, 200), "Person detected!"),
            RobotState.GREETING: ((0, 255, 255), "Greeting..."),
            RobotState.LISTENING: ((0, 255, 0), "Listening... (speak now)"),
            RobotState.THINKING: ((255, 165, 0), "Thinking..."),
            RobotState.SPEAKING: ((255, 0, 255), "Speaking..."),
            RobotState.IN_CONVERSATION: ((0, 255, 100), "In conversation (speak or wait)"),
        }
        
        color, text = status_info.get(current_state, ((255, 255, 255), ""))
        
        # Draw status background
        cv2.rectangle(frame, (0, 0), (frame.shape[1], 60), (30, 30, 30), -1)
        
        # Draw status text
        cv2.putText(
            frame, f"CSMJU Robot",
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (255, 255, 255), 2
        )
        cv2.putText(
            frame, text,
            (10, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6, color, 2
        )
        
        # Draw conversation indicator
        if self.conversation_active:
            cv2.circle(frame, (frame.shape[1] - 30, 30), 15, (0, 255, 0), -1)
            cv2.putText(frame, "LIVE", (frame.shape[1] - 80, 35), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        
        # Draw instruction
        cv2.putText(
            frame, "q=quit | r=reset | t=talk | c=end chat",
            (10, frame.shape[0] - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5, (200, 200, 200), 1
        )
        
        return frame
    
    def _listen_and_respond(self):
        """Listen for speech and respond"""
        self._set_state(RobotState.LISTENING)
        user_text = self.stt.listen()
        
        if not user_text:
            # No speech detected - check if should end conversation
            if self.conversation_active:
                # Stay in conversation, just notify
                logger.debug("No speech detected, still listening...")
                self._set_state(RobotState.IN_CONVERSATION)
            else:
                self._set_state(RobotState.IDLE)
            return
        
        # Update interaction time
        self.last_interaction_time = time.time()
        self.conversation_active = True
        
        logger.info(f"[User]: {user_text}")
        
        # Check for goodbye keywords
        goodbye_keywords = ["ลาก่อน", "บาย", "ไปก่อน", "ไปละ", "ขอบคุณ", "bye"]
        if any(keyword in user_text.lower() for keyword in goodbye_keywords):
            # Say goodbye
            self._set_state(RobotState.SPEAKING)
            farewell = self._get_random_message("farewells")
            logger.info(f"[Robot]: {farewell}")
            self.tts.speak(farewell)
            self._end_conversation()
            return
        
        # Get LLM response
        self._set_state(RobotState.THINKING)
        response = self.llm.chat(user_text)
        
        logger.info(f"[Robot]: {response}")
        
        # Speak response
        self._set_state(RobotState.SPEAKING)
        self.tts.speak(response)
        
        # Stay in conversation mode
        self._set_state(RobotState.IN_CONVERSATION)
    
    def _conversation_loop(self):
        """Continuous conversation loop"""
        self.conversation_active = True
        self.last_interaction_time = time.time()
        
        # Greet first
        self._set_state(RobotState.GREETING)
        greeting = self._get_random_message("greetings")
        logger.info(f"[Robot]: {greeting}")
        self.tts.speak(greeting)
        
        # Enter conversation loop
        while self.conversation_active and self.running:
            # Check timeout
            if time.time() - self.last_interaction_time > self.conversation_timeout:
                logger.info("Conversation timeout")
                farewell = "ขอบคุณที่มาเยี่ยมชมครับ พบกันใหม่นะครับ"
                self._set_state(RobotState.SPEAKING)
                self.tts.speak(farewell)
                break
            
            # Listen and respond
            self._listen_and_respond()
            
            # Small delay
            time.sleep(0.5)
        
        self._end_conversation()
    
    def run(self):
        """Main loop"""
        logger.info("Starting main loop...")
        logger.info("Press 'q' to quit")
        
        # Open camera (auto-selects picamera2 on RPi, OpenCV otherwise)
        self.camera = Camera(
            width=config.CAMERA_WIDTH,
            height=config.CAMERA_HEIGHT,
            fps=config.CAMERA_FPS,
            camera_index=config.CAMERA_INDEX,
            prefer_picamera=getattr(config, 'PREFER_PICAMERA', True)
        )
        
        if not self.camera.isOpened():
            logger.error("Cannot open camera!")
            return
        
        self.running = True
        conversation_thread = None
        
        try:
            while self.running:
                # Read frame
                ret, frame = self.camera.read()
                if not ret:
                    logger.error("Cannot read frame")
                    break
                
                # Mirror frame
                frame = cv2.flip(frame, 1)
                
                # ===== OPTIMIZED FACE DETECTION =====
                self.frame_count += 1
                current_state = self._get_state()
                
                # Only detect every N frames AND only when idle or in conversation
                should_detect = (
                    self.frame_count % self.detect_every_n_frames == 0 and
                    current_state in [RobotState.IDLE, RobotState.IN_CONVERSATION]
                )
                
                if should_detect:
                    self.last_detections = self.face_detector.detect(frame)
                    
                    if self.face_detector.has_face(self.last_detections):
                        self.no_face_count = 0
                        
                        # Check if can start new conversation
                        if current_state == RobotState.IDLE and self._can_greet():
                            logger.info("Face detected! Starting conversation...")
                            
                            # Start conversation in background thread
                            if conversation_thread is None or not conversation_thread.is_alive():
                                conversation_thread = threading.Thread(
                                    target=self._conversation_loop
                                )
                                conversation_thread.start()
                    else:
                        self.no_face_count += 1
                        
                        # If person left during conversation
                        if self.no_face_count > self.no_face_threshold and self.conversation_active:
                            logger.info("Person left, ending conversation...")
                            self.conversation_active = False
                
                # Update display with cached detections
                display_frame = self._update_display(frame, self.last_detections)
                
                # Show frame
                cv2.imshow(config.WINDOW_NAME, display_frame)
                
                # Handle keyboard
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    logger.info("Quitting...")
                    self.conversation_active = False
                    break
                elif key == ord('r'):
                    logger.info("Resetting...")
                    self._end_conversation()
                elif key == ord('t'):
                    # Manual trigger for testing
                    if not self.conversation_active:
                        logger.info("Manual trigger - starting conversation...")
                        if conversation_thread is None or not conversation_thread.is_alive():
                            conversation_thread = threading.Thread(
                                target=self._conversation_loop
                            )
                            conversation_thread.start()
                elif key == ord('c'):
                    # End conversation manually
                    if self.conversation_active:
                        logger.info("Ending conversation manually...")
                        self.conversation_active = False
        
        except KeyboardInterrupt:
            logger.info("Interrupted by user")
        
        finally:
            self.running = False
            self.conversation_active = False
            
            # Wait for conversation thread
            if conversation_thread and conversation_thread.is_alive():
                conversation_thread.join(timeout=2)
            
            self.camera.release()
            cv2.destroyAllWindows()
            self.tts.cleanup()
            logger.info("Robot stopped")
    
    def stop(self):
        """Stop the robot"""
        self.running = False
        self.conversation_active = False


def main():
    """Entry point"""
    robot = CSMJURobot()
    robot.run()


if __name__ == "__main__":
    main()
