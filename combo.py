import time
from config import *

class ComboSystem:
    def __init__(self):
        self.last_slice = 0
        self.combo = 0
        self.max_combo = 0

    def register_slice(self):
        now = time.time()
        if now - self.last_slice < COMBO_TIME:
            self.combo += 1
        else:
            self.combo = 1

        self.max_combo = max(self.max_combo, self.combo)
        self.last_slice = now
        return self.combo
