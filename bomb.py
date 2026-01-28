import cv2
from fruit import Fruit

class Bomb(Fruit):
    def __init__(self):
        super().__init__()
        self.color = (0, 0, 255)
