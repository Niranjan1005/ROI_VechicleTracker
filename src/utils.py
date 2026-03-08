import json
import os
from typing import List
import cv2
import numpy as np
import logging

# local logger helper
def _get_logger():
    return logging.getLogger()

def get_device():
    try:
        import torch
        if torch.cuda.is_available():
            return "cuda"
        elif torch.backends.mps.is_available():
            return "mps"
        else:
            return "cpu"
    except ImportError:
        return "cpu"

def create_default_config(config_path: str = 'configs/config.json'):
    try:
        os.makedirs(os.path.dirname(config_path), exist_ok=True)

        default_config = {
            "video": {
                "input_path": "path/to/input/video.mp4",
                "output_path": "path/to/output/video.mp4",
                "polygon_roi": [[342, 68] , [495, 54], [607, 184], [671, 302], [714, 464], [722, 543], [86, 508], [296, 230], [326, 183]]
            },
            "model": {
                "name": "yolov5s.pt",
                "confidence_threshold": 0.5,
                "iou_threshold": 0.5,
                "device": get_device()
            },
            "logging": {
                "level": "INFO",
                "console": True
            },
            "tracking": {
                "max_lost": 30,
                "min_confidence": 0.3,
                "max_distance": 0.5
            }
        }

        with open(config_path, 'w') as f:
            json.dump(default_config, f, indent=4)

        _get_logger().info(f"Default config created at {config_path}")

    except Exception as e:
        _get_logger().error(f"Error creating default config: {e}")

def load_config(config_path: str = 'configs/config.json'):
    try:
        if not os.path.exists(config_path):
            create_default_config(config_path)
            
        with open(config_path, 'r') as f:
            config_dict = json.load(f)
        return config_dict
    except Exception as e:
        _get_logger().error(f"Error loading config: {e}")
        return {}


def draw_roi(frame: np.ndarray, polygon: List[List[int]]):
    if polygon:
        pts = np.array(polygon, np.int32).reshape((-1, 1, 2))
        cv2.polylines(frame, [pts], isClosed=True, color=(0, 255, 255), thickness=2)
    else:
        _get_logger().warning("No ROI points defined in the configuration.")


from typing import Tuple, Set


def draw_tracking_bboxes(frame: np.ndarray, track_data: List[Tuple[int, Tuple[int, int, int, int]]], inside_ids: Set[int], timer):
    try:
        for id, bbox in track_data:
            x1, y1, x2, y2 = bbox

            color = (0, 255, 0) if id in inside_ids else (255, 0, 0)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

            dur = timer.format_duration(timer.get_duration(id))

            label = f"ID {id} {dur}"

            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)

            cv2.rectangle(frame,(x1, max(y1 - th - 10, 0)), (x1 + tw + 10, y1), (0, 0, 0), -1)
            cv2.putText(frame, label, (x1 + 5, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX,
                        0.7, (255, 255, 255), 2)
            
    except Exception as e:
        _get_logger().error(f"Error drawing tracking bboxes: {e}")