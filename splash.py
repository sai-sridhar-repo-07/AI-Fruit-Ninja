import random
import cv2

class Splash:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = random.randint(10, 25)
        self.life = 15
        self.color = (
            random.randint(50, 255),
            random.randint(50, 255),
            random.randint(50, 255)
        )

    def draw(self, img):
        if self.life > 0:
            overlay = img.copy()
            cv2.circle(overlay, (int(self.x), int(self.y)),
                       self.radius, self.color, -1)
            alpha = self.life / 15
            cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0, img)
            self.life -= 1
