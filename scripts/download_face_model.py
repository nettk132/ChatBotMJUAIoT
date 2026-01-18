"""
CSMJU Robot - Download YOLOv8n-Face Model
ดาวน์โหลด model สำหรับตรวจจับใบหน้าโดยเฉพาะ (เร็วกว่า yolov8n.pt)
"""

import os
import sys
import urllib.request
from pathlib import Path


def download_yolov8n_face():
    """Download YOLOv8n-face model"""
    
    # Model URL (from Ultralytics)
    # Note: This uses a community-trained face detection model
    model_url = "https://github.com/akanametov/yolov8-face/releases/download/v0.0.0/yolov8n-face.pt"
    
    # Output path
    output_path = Path(__file__).parent.parent / "yolov8n-face.pt"
    
    if output_path.exists():
        print(f"Model already exists: {output_path}")
        print(f"File size: {output_path.stat().st_size / 1024 / 1024:.1f} MB")
        return str(output_path)
    
    print("=" * 50)
    print("Downloading YOLOv8n-Face Model")
    print("=" * 50)
    print(f"URL: {model_url}")
    print(f"Output: {output_path}")
    print()
    
    try:
        # Download with progress
        def progress_hook(count, block_size, total_size):
            percent = min(int(count * block_size * 100 / total_size), 100)
            bar_length = 40
            filled = int(bar_length * percent / 100)
            bar = '=' * filled + '-' * (bar_length - filled)
            sys.stdout.write(f'\rDownloading: [{bar}] {percent}%')
            sys.stdout.flush()
        
        urllib.request.urlretrieve(model_url, output_path, progress_hook)
        print()  # New line after progress bar
        
        print(f"\n✓ Download complete!")
        print(f"  File: {output_path}")
        print(f"  Size: {output_path.stat().st_size / 1024 / 1024:.1f} MB")
        
        return str(output_path)
        
    except Exception as e:
        print(f"\n✗ Download failed: {e}")
        print("\nAlternative: Download manually from:")
        print("  https://github.com/akanametov/yolov8-face/releases")
        print(f"  and save to: {output_path}")
        return None


if __name__ == "__main__":
    download_yolov8n_face()
