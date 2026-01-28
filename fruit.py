import random
import cv2
from config import *

class Fruit:
    def __init__(self):
        self.x = random.randint(100, WIDTH - 100)
        self.y = HEIGHT + 50

        # Base velocities
        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-18, -12)

        self.alive = True

        # Random bright color 🌈
        self.color = (
            random.randint(80, 255),
            random.randint(80, 255),
            random.randint(80, 255)
        )

    def update(self, gravity, speed_multiplier=1.0):
        """
        gravity: current gravity (normal / slow-mo)
        speed_multiplier: difficulty scaling factor
        """
        self.vy += gravity
        self.x += self.vx * speed_multiplier
        self.y += self.vy * speed_multiplier

    def draw(self, img):
        if self.alive:
            cv2.circle(
                img,
                (int(self.x), int(self.y)),
                FRUIT_RADIUS,
                self.color,
                -1
            )
