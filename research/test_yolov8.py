"""
YOLOv8 Fashion Detection - Chỉ phân tích folders có ảnh
Tự động bỏ qua folders rỗng hoặc không tồn tại
"""
from ultralytics import YOLO
from pathlib import Path
from collections import defaultdict, Counter
import os

class FashionDetector:
    """YOLOv8 Fashion Detector - Vietnamese Market"""
    
    def __init__(self, model_name="yolov8n.pt"):
        print("🎯 Loading YOLOv8 model...", flush=True)
        self.model = YOLO(model_name)
        print("✅ Model ready!\n", flush=True)
        
        self.results_by_category = defaultdict(list)
        
        # Category names (chỉ giữ lại những gì bạn đang dùng)
        self.category_names = {
            'nam': '👔 Thời trang Nam',
            'nu': '👗 Thời trang Nữ',
            'phu_kien': '👜 Phụ kiện',
            'other': '📦 Khác'
        }
        
        # Subcategory names (đầy đủ)
        self.subcategory_names = {
            # Nam
            'ao_somi': 'Áo sơ mi',
            'quan_tay': 'Quần tây',
            'quan_jean': 'Quần jean',
            'vest': 'Vest',
            'ao_thun': 'Áo thun',
            'ao_polo': 'Áo polo',
            'ao_khoac': 'Áo khoác',
            'streetwear': 'Streetwear',
            'ao_len': 'Áo len',
            
            # Nữ
            'vay': 'Váy',
            'dam': 'Đầm',
            'ao_croptop': 'Áo croptop',
            'ao_kieu': 'Áo kiểu',
            'quan_tay_nu': 'Quần tây nữ',
            'quan_jean_nu': 'Quần jean nữ',
            'jumpsuit': 'Jumpsuit',
            'ao_blazer': 'Áo blazer',
            'chan_vay': 'Chân váy',
            
            # Phụ kiện
            'tui_xach': 'Túi xách',
            'giay_dep': 'Giày dép',
            'mu_non': 'Mũ nón',
            'kinh_mat': 'Kính mắt',
            'dong_ho': 'Đồng hồ',
            'that_lung': 'Thắt lưng',
            'vi': 'Ví',
            'trang_suc': 'Trang sức',
            
            # Generic
            'general': 'Tổng hợp'
        }
    
    def scan_fashion_folder(self, base_path="test_images/fashion"):
        """
        Scan all fashion images - TỰ ĐỘNG BỎ QUA FOLDERS RỖNG
        """
        base = Path(base_path)
        
        if not base.exists():
            print(f"❌ Folder not found: {base}")
            print("💡 Please create: test_images/fashion/")
            return []
        
        # Supported formats
        image_exts = {'.jpg', '.jpeg', '.png', '.webp', '.bmp'}
        
        images = []
        
        print("📂 Scanning fashion folders...", flush=True)
        
        # Scan all images recursively
        for img_path in base.rglob('*'):
            if img_path.suffix.lower() in image_exts:
                # Get category from folder structure
                try:
                    relative = img_path.relative_to(base)
                    parts = relative.parts
                    
                    category = parts[0] if parts else 'other'
                    subcategory = parts[1] if len(parts) > 1 else 'general'
                    
                    images.append({
                        'path': img_path,
                        'category': category,
                        'subcategory': subcategory,
                        'filename': img_path.name
                    })
                except Exception as e:
                    print(f"   ⚠️  Skipped {img_path.name}: {e}")
                    continue
        
        return images
    
    def detect_image(self, image_path):
        """Run YOLOv8 detection on single image"""
        try:
            results = self.model(str(image_path), verbose=False)
            
            detections = []
            for r in results:
                for box in r.boxes:
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    
                    detections.append({
                        'class': self.model.names[int(box.cls[0])],
                        'confidence': float(box.conf[0]),
                        'bbox': [x1, y1, x2, y2],
                        'size': [(x2-x1), (y2-y1)]
                    })
            
            return detections
            
        except Exception as e:
            return []
    
    def run_analysis(self):
        """Run complete fashion analysis"""
        
        print("\n" + "="*70)
        print("👁️  YOLOV8 FASHION ANALYSIS - VIETNAMESE MARKET 🇻🇳")
        print("="*70 + "\n")
        
        # Scan images
        images = self.scan_fashion_folder()
        
        if not images:
            print("❌ No images found!")
            print("\n💡 Please add images to:")
            print("   - test_images/fashion/nam/")
            print("   - test_images/fashion/nu/")
            print("   - test_images/fashion/phu_kien/")
            print("\nSupported formats: .jpg, .jpeg, .png, .webp\n")
            return
        
        print(f"✅ Found {len(images)} fashion images\n")
        
        # Group by category (CHỈ HIỂN THỊ CATEGORIES CÓ ẢNH)
        by_category = defaultdict(list)
        by_subcategory = defaultdict(list)
        
        for img in images:
            by_category[img['category']].append(img)
            key = f"{img['category']}/{img['subcategory']}"
            by_subcategory[key].append(img)
        
        # Display distribution
        print("📊 Distribution by Category:")
        for cat in sorted(by_category.keys()):
            cat_name = self.category_names.get(cat, cat.upper())
            print(f"   {cat_name}: {len(by_category[cat])} images")
            
            # Show subcategories
            for subcat in sorted(set(img['subcategory'] for img in by_category[cat])):
                subcat_name = self.subcategory_names.get(subcat, subcat)
                count = len([img for img in by_category[cat] if img['subcategory'] == subcat])
                print(f"      └─ {subcat_name}: {count}")
        
        print()
        
        # Run detection
        print("="*70)
        print("🔍 RUNNING OBJECT DETECTION")
        print("="*70 + "\n")
        
        total_detections = 0
        all_detected_objects = []
        successful_detections = 0
        
        for i, img_info in enumerate(images, 1):
            cat_name = self.category_names.get(img_info['category'], img_info['category'])
            subcat_name = self.subcategory_names.get(img_info['subcategory'], img_info['subcategory'])
            
            print(f"📸 [{i}/{len(images)}] {cat_name} > {subcat_name}", flush=True)
            print(f"   📁 {img_info['filename']}", flush=True)
            
            detections = self.detect_image(img_info['path'])
            
            if detections:
                print(f"   ✅ Detected {len(detections)} objects:", flush=True)
                for det in detections[:5]:  # Show max 5
                    w, h = det['size']
                    print(f"      • {det['class']}: {det['confidence']:.1%} (size: {w:.0f}x{h:.0f}px)", flush=True)
                
                if len(detections) > 5:
                    print(f"      ... and {len(detections)-5} more", flush=True)
                
                # Collect stats
                for det in detections:
                    all_detected_objects.append({
                        'object': det['class'],
                        'category': img_info['category'],
                        'subcategory': img_info['subcategory'],
                        'confidence': det['confidence'],
                        'filename': img_info['filename']
                    })
                
                total_detections += len(detections)
                successful_detections += 1
            else:
                print(f"   ⚠️  No objects detected", flush=True)
            
            print()
        
        # Print summary
        self.print_summary(
            len(images), 
            successful_detections,
            total_detections, 
            all_detected_objects,
            by_category
        )
    
    def print_summary(self, total_images, successful, total_detections, all_objects, by_category):
        """Print detailed analysis summary"""
        
        print("="*70)
        print("📊 FASHION ANALYSIS SUMMARY")
        print("="*70 + "\n")
        
        print(f"📸 Total images analyzed: {total_images}")
        print(f"✅ Successful detections: {successful}/{total_images} ({successful/total_images*100:.1f}%)")
        print(f"🎯 Total objects detected: {total_detections}")
        print(f"📈 Average per image: {total_detections/total_images:.1f} objects\n")
        
        if all_objects:
            # Overall object frequency
            object_counts = Counter([obj['object'] for obj in all_objects])
            
            print("🏆 Top Detected Objects (Overall):")
            for obj, count in object_counts.most_common(10):
                percentage = count / len(all_objects) * 100
                print(f"   {count:3d}x ({percentage:5.1f}%) - {obj}")
            print()
            
            # Objects by fashion category
            print("📋 Detections by Fashion Category:\n")
            
            for cat in sorted(by_category.keys()):
                cat_name = self.category_names.get(cat, cat.upper())
                cat_objects = [obj['object'] for obj in all_objects if obj['category'] == cat]
                
                if cat_objects:
                    cat_counts = Counter(cat_objects)
                    print(f"   {cat_name} ({len(cat_objects)} detections):")
                    
                    for obj, count in cat_counts.most_common(5):
                        print(f"      • {obj}: {count}x")
                    
                    print()
            
            # Subcategory breakdown
            print("📂 Top Subcategories:\n")
            subcat_counts = Counter([obj['subcategory'] for obj in all_objects])
            
            for subcat, count in subcat_counts.most_common(10):
                subcat_name = self.subcategory_names.get(subcat, subcat)
                print(f"   {count:3d}x - {subcat_name}")
        
        print("\n" + "="*70)
        print("💡 INSIGHTS FOR TIKTOK FASHION TREND ANALYSIS")
        print("="*70)
        print("""
   ✅ Track trending fashion items by object frequency
   ✅ Compare trends: Nam vs Nữ vs Phụ kiện
   ✅ Identify popular accessories (handbag, backpack, etc.)
   ✅ Analyze outfit compositions
   ✅ Generate category-wise trend reports
   ✅ Predict emerging fashion trends
        """)
        print("="*70 + "\n")


def main():
    """Main execution"""
    
    detector = FashionDetector()
    detector.run_analysis()


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════╗
║     👁️  YOLOv8 FASHION DETECTOR - VIETNAMESE MARKET 🇻🇳         ║
║                                                                  ║
║  Phân tích xu hướng thời trang Việt Nam từ TikTok               ║
║  Automatically skips empty folders ✨                            ║
╚══════════════════════════════════════════════════════════════════╝
    """)
    
    main()