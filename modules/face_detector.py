"""
CSMJU Robot - Face Detection Module (Optimized for RPi)
รองรับ YOLOv8n (person) หรือ YOLOv8n-face (face only - เร็วกว่า)
"""

import cv2
import numpy as np
from ultralytics import YOLO
import config
from utils.logger import get_face_logger

logger = get_face_logger()


class FaceDetector:
    """Face detector using YOLOv8 - Optimized for RPi"""
    
    def __init__(self, model_path: str = None):
        """
        Initialize face detector
        
        Args:
            model_path: Path to YOLO model
                - yolov8n.pt: person detection (class 0 = person)
                - yolov8n-face.pt: face detection (class 0 = face)
        """
        model_path = model_path or config.YOLO_MODEL
        logger.info(f"Loading YOLO model: {model_path}")
        
        # Check if using face-only model
        self.is_face_model = "face" in model_path.lower()
        
        self.model = YOLO(model_path, verbose=getattr(config, 'YOLO_VERBOSE', False))
        self.confidence_threshold = config.FACE_CONFIDENCE_THRESHOLD
        
        # Optimization settings
        self.input_size = 320  # ลดขนาดภาพสำหรับ detection (เร็วขึ้น)
        self.scale_factor = 1.0  # จะคำนวณตอน detect
        
        model_type = "face-only" if self.is_face_model else "person"
        logger.info(f"Face detector ready ({model_type} model)")
        
    def detect(self, frame: np.ndarray) -> list:
        """
        Detect faces in a frame (optimized)
        
        Args:
            frame: BGR image from OpenCV
            
        Returns:
            List of detection dicts with keys: bbox, confidence, class
        """
        original_h, original_w = frame.shape[:2]
        
        # ===== OPTIMIZATION: Resize for faster inference =====
        scale = self.input_size / max(original_w, original_h)
        if scale < 1:
            new_w = int(original_w * scale)
            new_h = int(original_h * scale)
            small_frame = cv2.resize(frame, (new_w, new_h))
            self.scale_factor = 1 / scale
        else:
            small_frame = frame
            self.scale_factor = 1.0
        
        # Run YOLO detection with optimized settings
        results = self.model(
            small_frame, 
            verbose=False,
            imgsz=self.input_size,
            half=False,  # FP32 (FP16 needs GPU)
            max_det=5,   # Limit detections
        )
        
        detections = []
        for result in results:
            boxes = result.boxes
            for box in boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                
                # For face model: class 0 = face
                # For person model: class 0 = person
                if conf >= self.confidence_threshold and cls_id == 0:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    
                    # Scale coordinates back to original frame size
                    x1 = int(x1 * self.scale_factor)
                    y1 = int(y1 * self.scale_factor)
                    x2 = int(x2 * self.scale_factor)
                    y2 = int(y2 * self.scale_factor)
                    
                    detections.append({
                        "bbox": (x1, y1, x2, y2),
                        "confidence": conf,
                        "class": cls_id
                    })
        
        return detections
    
    def draw_detections(self, frame: np.ndarray, detections: list) -> np.ndarray:
        """
        Draw bounding boxes on frame
        
        Args:
            frame: BGR image
            detections: List of detection dicts
            
        Returns:
            Frame with drawn boxes
        """
        frame_copy = frame.copy()
        
        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            conf = det["confidence"]
            
            # Draw rectangle
            cv2.rectangle(
                frame_copy, 
                (x1, y1), (x2, y2), 
                config.BOX_COLOR, 
                2
            )
            
            # Draw label
            label = f"Person: {conf:.2f}"
            cv2.putText(
                frame_copy, 
                label, 
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                config.FONT_SCALE,
                config.TEXT_COLOR,
                2
            )
        
        return frame_copy
    
    def has_face(self, detections: list) -> bool:
        """Check if any face/person is detected"""
        return len(detections) > 0


# =========================
# Test Mode
# =========================
if __name__ == "__main__":
    print("=" * 50)
    print("Testing Face Detection Module")
    print("=" * 50)
    
    # Initialize detector
    detector = FaceDetector()
    
    # Open camera
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
    
    logger.info("Press 'q' to quit")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            logger.error("Cannot read from camera")
            break
        
        # Detect faces
        detections = detector.detect(frame)
        
        # Draw detections
        frame = detector.draw_detections(frame, detections)
        
        # Show status
        status = f"Detected: {len(detections)} person(s)"
        cv2.putText(
            frame, status, (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2
        )
        
        # Display
        cv2.imshow("Face Detection Test", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    logger.info("Test completed")
