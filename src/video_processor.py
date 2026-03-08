import os
from typing import Tuple, List, Set
import cv2
from ultralytics import YOLO

# Local imports
from src import config, logger, timer
from src.utils import draw_roi, draw_tracking_bboxes

class VideoProcessor:
    def __init__(self):
        self.config = config
        self.model = YOLO(self.config['model']['model_path'])
        self.timer = timer
        self.roi_points = config['video']['polygon_roi']

        # metrics tracking
        self._seen_ids = set()          # all unique object IDs seen by tracker
        self._entered_ids = set()       # IDs that have been inside ROI at least once

    def _point_in_polygon(self, centroid: Tuple[float, float], polygon: List[List[int]]):
        """
        Determine if a point lies inside a polygon using the ray casting algorithm.
        
        Reference: https://rosettacode.org/wiki/Ray-casting_algorithm
        
        Args:
            centroid: The (x, y) coordinates of the point
            polygon: List of (x, y) tuples representing polygon vertices
            
        Returns:
            bool: True if the point is inside the polygon, False otherwise
        """

        # get no. of vertices
        n = len(polygon)

        #  start outside
        inside = False

        # centroid coords of the object
        x, y = centroid

        # start with first vertex
        p1x, p1y = polygon[0]

        # Loop through all edges
        for i in range(1, n+1):
            # get next vertex
            p2x, p2y = polygon[i % n]

            #  the point must be above the lower endpoint of the edge
            if y > min(p1y, p2y):
                # the point must be below the upper endpoint
                if y <= max(p1y, p2y):
                    # check if the point is left to the edge, if the point is right to the 
                    # edge then no intersection between them
                    if x <= max(p1x, p2x):
                        # Calculate insection between point and the edge (i.e. point -> line)
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        # Validate the intersection
                        if p1x == p2x or x <= xinters:
                            inside = not inside

            p1x, p1y = p2x, p2y

        return inside

    def _in_roi(self, bbox: Tuple[int, int, int, int]) -> bool:

        if not self.roi_points:
            return True

        x1, y1, x2, y2 = bbox
        
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2

        return self._point_in_polygon((cx, cy), self.roi_points)
    
    def process(self):
        try:
            inputpath = self.config['video']['input_path']
            outputpath = self.config['video']['output_path']
            
            if not os.path.exists(inputpath):
                logger.error(f"Input file {inputpath} does not exist.")
                return
            
            output_dir = os.path.dirname(outputpath)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
            elif os.path.exists(outputpath):
                logger.warning(f"Output file {outputpath} already exists and will be overwritten.")

            cap = cv2.VideoCapture(inputpath)

            if not cap.isOpened():
                logger.error(f"Failed to open input {inputpath}")
                return
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

            out = cv2.VideoWriter(
                self.config['video']['output_path'],
                cv2.VideoWriter_fourcc(*"mp4v"),
                fps,
                (width, height),
            )


            if not out.isOpened():
                logger.error(f"Failed to open VideoWriter for {self.config['video']['output_path']}")
                cap.release()
                return

            frame_idx = 0
            while True:
                ret, frame = cap.read()

                if not ret:
                    logger.info("End of video reached or failed to read frame.")
                    break
                frame_idx += 1

                # Inference results
                results = self.model.track(frame, persist= True,
                                           tracker="bytetrack.yaml", 
                                           conf=self.config['model']['confidence_threshold'])

                #  Tracking bboxes + IDs
                track_data = []
                boxes = results[0].boxes

                if boxes is not None and boxes.id is not None:
                    ids = boxes.id.cpu().numpy()
                    boxes = boxes.xyxy.cpu().numpy()

                    for box, id in zip(boxes, ids):
                        x1, y1, x2, y2 = map(int, box)
                        track_data.append((int(id), (x1, y1, x2, y2)))

                #  ROI filtering and metrics
                inside_ids = set()
                for id, box in track_data:
                    # record every id we see
                    self._seen_ids.add(id)

                    if self._in_roi(box):
                        inside_ids.add(id)
                        # once in roi count it
                        self._entered_ids.add(id)

                # Update Object timer
                self.timer.update(inside_ids)

                # Draw ROI and tracking bboxes
                draw_roi(frame, self.roi_points)
                draw_tracking_bboxes(frame, track_data, inside_ids, self.timer)

                out.write(frame)

                if frame_idx % 100 == 0:
                    logger.debug(f"Processed {frame_idx} frames")

            cap.release()
            out.release()

            logger.info(f"Finished processing, output at {self.config['video']['output_path']}")

        except Exception as e:
            logger.error(f"Error during video processing: {e}")