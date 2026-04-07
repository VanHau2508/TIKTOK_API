# download_yolo_model.py
print("📥 Downloading YOLOv8 model...")

from ultralytics import YOLO
import sys

try:
    # Force download with progress
    model = YOLO('yolov8n.pt')
    print("✅ Download complete!")
    print(f"   Model type: {type(model)}")
    print(f"   Model path: {model.ckpt_path}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)