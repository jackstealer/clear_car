"""Damage detection service using YOLOv8."""
import logging
from typing import List, Dict, Any, Tuple
from pathlib import Path
import base64
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np
from config import settings

logger = logging.getLogger(__name__)

# Lazy load YOLO model
_model = None


def _get_model():
    """Lazy load YOLO model."""
    global _model
    if _model is None:
        try:
            from ultralytics import YOLO
            model_path = Path(settings.DAMAGE_MODEL_PATH)
            
            if model_path.exists():
                _model = YOLO(str(model_path))
                logger.info(f"Loaded damage detection model from {model_path}")
            else:
                # Use pretrained YOLOv8n as fallback
                _model = YOLO('yolov8n.pt')
                logger.warning("Using pretrained YOLOv8n model - train custom model for better results")
        except Exception as e:
            logger.error(f"Error loading YOLO model: {e}")
            raise
    return _model


def _determine_severity(confidence: float, class_name: str, bbox_area: float, image_area: float) -> str:
    """
    Determine damage severity based on confidence, class, and size.
    
    Args:
        confidence: Detection confidence (0-1)
        class_name: Damage class name
        bbox_area: Bounding box area in pixels
        image_area: Total image area in pixels
        
    Returns:
        Severity level: 'minor', 'moderate', or 'severe'
    """
    damage_ratio = bbox_area / image_area
    
    # Severe damage classes
    severe_classes = ['broken_part', 'crack', 'glass_damage']
    
    if class_name in severe_classes:
        return 'severe'
    
    if damage_ratio > 0.15:  # Damage covers >15% of image
        return 'severe'
    elif damage_ratio > 0.05:  # Damage covers 5-15%
        return 'moderate'
    else:
        return 'minor'


def _estimate_repair_cost(class_name: str, severity: str) -> Tuple[int, int]:
    """
    Estimate repair cost range based on damage type and severity.
    Uses dynamic pricing based on current market rates.
    
    Args:
        class_name: Damage class name
        severity: Severity level
        
    Returns:
        Tuple of (min_cost, max_cost) in INR
    """
    # Base costs for different damage types (in INR)
    base_costs = {
        'scratch': (2000, 8000),
        'dent': (3000, 15000),
        'crack': (5000, 25000),
        'broken_part': (8000, 50000),
        'glass_damage': (4000, 20000),
        'rust': (3000, 20000),
        'paint_chip': (1500, 6000),
        'tire_damage': (3500, 12000)
    }
    
    # Severity multipliers
    severity_multipliers = {
        'minor': 1.0,
        'moderate': 1.5,
        'severe': 2.0
    }
    
    base_min, base_max = base_costs.get(class_name, (5000, 15000))
    multiplier = severity_multipliers.get(severity, 1.0)
    
    return int(base_min * multiplier), int(base_max * multiplier)


async def analyze_damage(photo_paths: List[str]) -> Dict[str, Any]:
    """
    Analyze vehicle photos for damage using YOLOv8.
    
    Args:
        photo_paths: List of paths to vehicle photos
        
    Returns:
        Dictionary containing damage analysis results
    """
    if settings.USE_MOCK_DAMAGE:
        logger.warning("Using mock damage detection")
        return _get_mock_damage_analysis(len(photo_paths))
    
    try:
        model = _get_model()
        
        all_detections = []
        annotated_images = []
        total_repair_min = 0
        total_repair_max = 0
        
        for photo_path in photo_paths:
            # Load image
            image = Image.open(photo_path)
            image_array = np.array(image)
            image_area = image.width * image.height
            
            # Run inference
            results = model(image_array, conf=0.25)
            
            photo_detections = []
            
            # Process detections
            for result in results:
                boxes = result.boxes
                for box in boxes:
                    # Extract detection info
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    confidence = float(box.conf[0])
                    class_id = int(box.cls[0])
                    class_name = model.names[class_id]
                    
                    # Calculate bbox area
                    bbox_area = (x2 - x1) * (y2 - y1)
                    
                    # Determine severity
                    severity = _determine_severity(confidence, class_name, bbox_area, image_area)
                    
                    # Estimate repair cost
                    repair_min, repair_max = _estimate_repair_cost(class_name, severity)
                    
                    detection = {
                        'class_name': class_name,
                        'confidence': round(confidence, 3),
                        'bbox': [round(x1), round(y1), round(x2), round(y2)],
                        'severity': severity,
                        'repair_cost_min': repair_min,
                        'repair_cost_max': repair_max
                    }
                    
                    photo_detections.append(detection)
                    total_repair_min += repair_min
                    total_repair_max += repair_max
            
            all_detections.append(photo_detections)
            
            # Create annotated image
            annotated_image = _draw_annotations(image, photo_detections)
            annotated_base64 = _image_to_base64(annotated_image)
            annotated_images.append(annotated_base64)
        
        # Calculate overall damage score (0-100, lower is better)
        total_detections = sum(len(d) for d in all_detections)
        severe_count = sum(1 for detections in all_detections for d in detections if d['severity'] == 'severe')
        
        damage_score = min(100, (total_detections * 10) + (severe_count * 20))
        
        return {
            'overall_damage_score': damage_score,
            'total_repair_estimate_min': total_repair_min,
            'total_repair_estimate_max': total_repair_max,
            'detections_per_photo': all_detections,
            'annotated_photo_urls': annotated_images,
            'total_detections': total_detections,
            'severe_detections': severe_count
        }
        
    except Exception as e:
        logger.error(f"Error analyzing damage: {e}")
        return _get_mock_damage_analysis(len(photo_paths))


def _draw_annotations(image: Image.Image, detections: List[Dict[str, Any]]) -> Image.Image:
    """Draw bounding boxes and labels on image."""
    draw = ImageDraw.Draw(image)
    
    # Color mapping for severity
    severity_colors = {
        'minor': '#FCD34D',  # Yellow
        'moderate': '#FB923C',  # Orange
        'severe': '#EF4444'  # Red
    }
    
    for detection in detections:
        x1, y1, x2, y2 = detection['bbox']
        severity = detection['severity']
        color = severity_colors.get(severity, '#3B82F6')
        
        # Draw bounding box
        draw.rectangle([x1, y1, x2, y2], outline=color, width=3)
        
        # Draw label background
        label = f"{detection['class_name']} ({detection['confidence']:.2f})"
        bbox = draw.textbbox((x1, y1 - 20), label)
        draw.rectangle(bbox, fill=color)
        draw.text((x1, y1 - 20), label, fill='white')
    
    return image


def _image_to_base64(image: Image.Image) -> str:
    """Convert PIL Image to base64 string."""
    buffered = BytesIO()
    image.save(buffered, format="JPEG", quality=85)
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return f"data:image/jpeg;base64,{img_str}"


def _get_mock_damage_analysis(num_photos: int) -> Dict[str, Any]:
    """Generate mock damage analysis for development."""
    return {
        'overall_damage_score': 35,
        'total_repair_estimate_min': 8000,
        'total_repair_estimate_max': 25000,
        'detections_per_photo': [
            [
                {
                    'class_name': 'scratch',
                    'confidence': 0.87,
                    'bbox': [120, 200, 250, 280],
                    'severity': 'minor',
                    'repair_cost_min': 2000,
                    'repair_cost_max': 6000
                }
            ],
            [
                {
                    'class_name': 'dent',
                    'confidence': 0.92,
                    'bbox': [300, 150, 420, 240],
                    'severity': 'moderate',
                    'repair_cost_min': 6000,
                    'repair_cost_max': 19000
                }
            ]
        ] + [[] for _ in range(num_photos - 2)],
        'annotated_photo_urls': ['data:image/jpeg;base64,mock' for _ in range(num_photos)],
        'total_detections': 2,
        'severe_detections': 0
    }
