"""
CSMJU Robot - Camera Module
รองรับทั้ง OpenCV (Windows/USB) และ Picamera2 (RPi)
Auto-detect platform และเลือกใช้ที่เหมาะสม
"""

import sys
import numpy as np
from utils.logger import get_logger

logger = get_logger("Camera")

# Try to import picamera2 (RPi only)
try:
    from picamera2 import Picamera2
    PICAMERA2_AVAILABLE = True
except ImportError:
    PICAMERA2_AVAILABLE = False

# OpenCV is always available as fallback
import cv2


class Camera:
    """
    Unified Camera interface
    Auto-selects picamera2 on RPi, OpenCV elsewhere
    """
    
    def __init__(self, width: int = 1280, height: int = 720, fps: int = 30, 
                 camera_index: int = 0, prefer_picamera: bool = True):
        """
        Initialize camera
        
        Args:
            width: Frame width
            height: Frame height
            fps: Frames per second
            camera_index: Camera index (OpenCV only)
            prefer_picamera: Use picamera2 if available (default: True)
        """
        self.width = width
        self.height = height
        self.fps = fps
        self.camera_index = camera_index
        self.camera = None
        self.use_picamera = False
        
        # Auto-detect and initialize
        if prefer_picamera and PICAMERA2_AVAILABLE and self._is_raspberry_pi():
            self._init_picamera()
        else:
            self._init_opencv()
    
    def _is_raspberry_pi(self) -> bool:
        """Check if running on Raspberry Pi"""
        try:
            with open('/proc/device-tree/model', 'r') as f:
                model = f.read()
                return 'Raspberry Pi' in model
        except:
            return False
    
    def _init_picamera(self):
        """Initialize Picamera2"""
        try:
            logger.info("Initializing Picamera2...")
            self.camera = Picamera2()
            
            # Configure for optimal performance
            config = self.camera.create_preview_configuration(
                main={"size": (self.width, self.height), "format": "RGB888"},
                buffer_count=2  # Double buffer for smooth capture
            )
            self.camera.configure(config)
            self.camera.start()
            
            self.use_picamera = True
            logger.info(f"Picamera2 ready: {self.width}x{self.height}")
            
        except Exception as e:
            logger.warning(f"Picamera2 failed: {e}, falling back to OpenCV")
            self._init_opencv()
    
    def _init_opencv(self):
        """Initialize OpenCV VideoCapture"""
        logger.info(f"Initializing OpenCV camera (index {self.camera_index})...")
        
        # Use DirectShow on Windows for better performance
        if sys.platform == 'win32':
            self.camera = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        else:
            self.camera = cv2.VideoCapture(self.camera_index)
        
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.camera.set(cv2.CAP_PROP_FPS, self.fps)
        self.camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce latency
        
        self.use_picamera = False
        
        if self.camera.isOpened():
            logger.info(f"OpenCV camera ready: {self.width}x{self.height}")
        else:
            logger.error("Failed to open camera!")
    
    def read(self) -> tuple:
        """
        Read a frame from camera
        
        Returns:
            (success: bool, frame: np.ndarray in BGR format)
        """
        if self.use_picamera:
            try:
                # Picamera2 returns RGB, convert to BGR for OpenCV compatibility
                frame = self.camera.capture_array()
                frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                return True, frame_bgr
            except Exception as e:
                logger.error(f"Picamera2 capture error: {e}")
                return False, None
        else:
            return self.camera.read()
    
    def isOpened(self) -> bool:
        """Check if camera is opened"""
        if self.use_picamera:
            return self.camera is not None
        else:
            return self.camera.isOpened()
    
    def release(self):
        """Release camera resources"""
        if self.use_picamera:
            if self.camera:
                self.camera.stop()
                self.camera.close()
                logger.info("Picamera2 released")
        else:
            if self.camera:
                self.camera.release()
                logger.info("OpenCV camera released")
    
    def get_backend(self) -> str:
        """Get current camera backend name"""
        return "picamera2" if self.use_picamera else "opencv"


# =========================
# Test Mode
# =========================
if __name__ == "__main__":
    import config
    
    print("=" * 50)
    print("Testing Camera Module")
    print("=" * 50)
    
    cam = Camera(
        width=config.CAMERA_WIDTH,
        height=config.CAMERA_HEIGHT,
        fps=config.CAMERA_FPS,
        camera_index=config.CAMERA_INDEX
    )
    
    print(f"\nUsing backend: {cam.get_backend()}")
    print("Press 'q' to quit\n")
    
    frame_count = 0
    import time
    start_time = time.time()
    
    while True:
        ret, frame = cam.read()
        if not ret:
            print("Failed to read frame")
            break
        
        frame_count += 1
        elapsed = time.time() - start_time
        fps = frame_count / elapsed if elapsed > 0 else 0
        
        # Display FPS
        cv2.putText(frame, f"FPS: {fps:.1f} ({cam.get_backend()})", 
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        cv2.imshow("Camera Test", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cam.release()
    cv2.destroyAllWindows()
    print(f"\nAverage FPS: {fps:.1f}")
