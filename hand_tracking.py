import mediapipe as mp

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

class HandTracker:
    def __init__(self):
        self.hands = mp_hands.Hands(max_num_hands=1)

    def get_finger(self, img, width, height):
        rgb = img[:, :, ::-1]
        result = self.hands.process(rgb)
        finger = None

        if result.multi_hand_landmarks:
            for hand in result.multi_hand_landmarks:
                lm = hand.landmark[8]  # index finger tip
                finger = (int(lm.x * width), int(lm.y * height))
                mp_draw.draw_landmarks(img, hand, mp_hands.HAND_CONNECTIONS)

        return finger
