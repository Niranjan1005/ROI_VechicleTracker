import time
from typing import Dict

class ObjectTimer:
    def __init__(self):
        self.start_times: Dict[int, float] = {}
        self.durations: Dict[int, float] = {}

    def get_duration(self, obj_id: int):
        if obj_id in self.start_times:
            return time.time() - self.start_times[obj_id]
        return self.durations.get(obj_id, 0.0)

    def format_duration(self, sec: float):
        m, s = int(sec // 60), int(sec % 60)
        return f"{m:02d}:{s:02d}"
    
    def update(self, inside_ids: set):
        now = time.time()

        # start timers for newly arrived objects
        # start timers for newly arrived objects
        for obj_id in inside_ids:
            if obj_id not in self.start_times:
                self.start_times[obj_id] = now

        # stop timers for objects that left
        gone = [obj_id for obj_id in self.start_times if obj_id not in inside_ids]

        for obj_id in gone:
            self.durations[obj_id] = now - self.start_times.pop(obj_id)
