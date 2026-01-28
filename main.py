import cv2
import time
import math
import random
import pygame
import numpy as np

from config import *
from hand_tracking import HandTracker
from fruit import Fruit
from bomb import Bomb
from combo import ComboSystem
from splash import Splash
from leaderboard import save_score, load_scores

# ---------------- INIT ----------------
cap = cv2.VideoCapture(0)
cap.set(3, WIDTH)
cap.set(4, HEIGHT)

tracker = HandTracker()
combo_system = ComboSystem()

# ---------------- GAME STATE ----------------
STATE_MENU = "MENU"
STATE_PLAYING = "PLAYING"
STATE_PAUSED = "PAUSED"
STATE_GAME_OVER = "GAME_OVER"

state = STATE_MENU
player_name = ""
score_saved = False

# ---------------- MENU STATE ----------------
menu_time = 0
cursor_timer = 0
cursor_visible = True

sound_enabled = True
menu_difficulties = ["Easy", "Medium", "Hard", "Insane"]
menu_diff_index = 0
selected_difficulty = "Easy"

# ---------------- OBJECTS ----------------
fruits = []
finger_path = []
splashes = []

score = 0
spawned = 0
sliced = 0

gravity = GRAVITY_NORMAL
slow_motion = False
slow_start = 0

last_spawn = time.time()
start_time = time.time()

# ---------------- FPS ----------------
prev_time = time.time()
fps = 0

# ---------------- DIFFICULTY (runtime) ----------------
difficulty = "Easy"
spawn_interval = 1.2
bomb_probability = 0.10
speed_multiplier = 1.0

# ---------------- SOUND ----------------
pygame.mixer.init()
slice_sound = pygame.mixer.Sound("assets/sounds/slice.wav")
bomb_sound = pygame.mixer.Sound("assets/sounds/bomb.wav")

def apply_sound():
    slice_sound.set_volume(0.5 if sound_enabled else 0)
    bomb_sound.set_volume(0.7 if sound_enabled else 0)

apply_sound()

# ---------------- COMBO VISUAL ----------------
def draw_combo(img, combo):
    if combo > 1:
        scale = min(1 + combo * 0.05, 2)
        color = tuple(random.randint(100,255) for _ in range(3))
        cv2.putText(img, f"COMBO x{combo}!",
                    (WIDTH//2 - 180, HEIGHT//3),
                    cv2.FONT_HERSHEY_DUPLEX, scale, color, 4)

# ---------------- RESET GAME ----------------
def reset_game():
    global fruits, finger_path, splashes
    global score, spawned, sliced
    global gravity, slow_motion, score_saved
    global start_time, last_spawn, state
    global spawn_interval, bomb_probability, speed_multiplier, difficulty

    fruits.clear()
    finger_path.clear()
    splashes.clear()

    score = spawned = sliced = 0
    gravity = GRAVITY_NORMAL
    slow_motion = False
    score_saved = False

    # Apply selected menu difficulty
    difficulty = selected_difficulty
    if difficulty == "Easy":
        spawn_interval, bomb_probability, speed_multiplier = 1.2, 0.10, 1.0
    elif difficulty == "Medium":
        spawn_interval, bomb_probability, speed_multiplier = 0.9, 0.15, 1.2
    elif difficulty == "Hard":
        spawn_interval, bomb_probability, speed_multiplier = 0.6, 0.22, 1.4
    else:
        spawn_interval, bomb_probability, speed_multiplier = 0.4, 0.30, 1.6

    start_time = time.time()
    last_spawn = time.time()
    combo_system.combo = 0
    state = STATE_PLAYING

# ---------------- MAIN LOOP ----------------
while True:
    ret, img = cap.read()
    if not ret:
        continue

    img = cv2.flip(img, 1)

    # ---------- FPS ----------
    curr_time = time.time()
    fps = 0.9 * fps + 0.1 * (1 / max(curr_time - prev_time, 0.001))
    prev_time = curr_time

    key = cv2.waitKey(1)


    # ================== MAIN MENU ==================
    if state == STATE_MENU:
        menu_time += 0.05
        cursor_timer += 1
        if cursor_timer % 30 == 0:
            cursor_visible = not cursor_visible

        # ---------- INPUT ----------
        # ---------- MENU INPUT ----------
        # ---------- MENU INPUT (macOS FIXED) ----------
        if key != -1:
            print("KEY:", key)
            if key == ord("m"):
                sound_enabled = not sound_enabled
                apply_sound()
            elif key == 2 :   # LEFT
                menu_diff_index = (menu_diff_index - 1) % len(menu_difficulties)

            elif key == 3:   # RIGHT
                menu_diff_index = (menu_diff_index + 1) % len(menu_difficulties)


            elif key == 13 and player_name:   # ENTER
                reset_game()

            elif key in (8, 127):             # BACKSPACE
                player_name = player_name[:-1]

            elif 32 <= key <= 126 and len(player_name) < 12:
                player_name += chr(key)

        selected_difficulty = menu_difficulties[menu_diff_index]



        # ---------- DRAW ----------
        cv2.rectangle(img, (0,0), (WIDTH,HEIGHT), (0,0,0), -1)

        float_y = int(12 * math.sin(menu_time))
        scale = 2.4 + 0.1 * math.sin(menu_time)

        cv2.putText(img, "AR FRUIT NINJA",
                    (WIDTH//2 - 280, HEIGHT//2 - 150 + float_y),
                    cv2.FONT_HERSHEY_DUPLEX, scale, (0,255,255), 5)

        cv2.putText(img, "Enter Your Name",
                    (WIDTH//2 - 180, HEIGHT//2 - 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.1, (255,255,255), 2)

        cv2.rectangle(img, (WIDTH//2 - 220, HEIGHT//2),
                      (WIDTH//2 + 220, HEIGHT//2 + 60),
                      (255,255,255), 2)

        name_display = player_name + ("|" if cursor_visible else "")
        cv2.putText(img, name_display,
                    (WIDTH//2 - 200, HEIGHT//2 + 45),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0,255,0), 3)

        cv2.putText(img, f"< {selected_difficulty} >",
                    (WIDTH//2 - 120, HEIGHT//2 + 110),
                    cv2.FONT_HERSHEY_DUPLEX, 1.3, (255,200,0), 3)

        cv2.putText(img, "ENTER = Start   M = Sound   < > Difficulty",
                    (WIDTH//2 - 320, HEIGHT - 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (200,200,200), 2)

        cv2.putText(img,
                    "Sound: ON" if sound_enabled else "Sound: OFF",
                    (30, HEIGHT - 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9,
                    (0,255,0) if sound_enabled else (0,0,255), 2)

        cv2.imshow("AR Fruit Ninja", img)
        if key in [ord("q"), 27]:
            break
        continue

    # ================== PLAYING ==================
    if state == STATE_PLAYING:
        if key == ord("p"):
            state = STATE_PAUSED

        # Hand tracking
        finger = tracker.get_finger(img, WIDTH, HEIGHT)
        if finger:
            finger_path.append(finger)
            if len(finger_path) > 5:
                finger_path.pop(0)

        # Spawn
        if time.time() - last_spawn > spawn_interval:
            spawned += 1
            fruits.append(Bomb() if random.random() < bomb_probability else Fruit())
            last_spawn = time.time()

        # Update
        for obj in fruits[:]:
            obj.update(gravity, speed_multiplier)
            obj.draw(img)

            if finger and obj.alive:
                if math.hypot(obj.x - finger[0], obj.y - finger[1]) < FRUIT_RADIUS:
                    obj.alive = False
                    sliced += 1
                    splashes.extend(Splash(obj.x, obj.y) for _ in range(6))

                    if isinstance(obj, Bomb):
                        bomb_sound.play()
                        slow_motion = True
                        slow_start = time.time()
                    else:
                        slice_sound.play()
                        score += 10 * combo_system.register_slice()

        fruits = [f for f in fruits if f.y < HEIGHT + 100 and f.alive]

        # Slow motion
        if slow_motion:
            gravity = GRAVITY_SLOW
            if time.time() - slow_start > SLOW_MO_DURATION:
                gravity = GRAVITY_NORMAL
                slow_motion = False

        # Trails & splashes
        for i in range(1, len(finger_path)):
            cv2.line(img, finger_path[i-1], finger_path[i], (255,0,0), 3)

        for splash in splashes[:]:
            splash.draw(img)
            if splash.life <= 0:
                splashes.remove(splash)

        accuracy = (sliced / spawned) * 100 if spawned else 100
        if spawned >= 15 and accuracy < 40:
            state = STATE_GAME_OVER

        # UI
        cv2.putText(img, f"{player_name}", (30, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255,255,0), 2)
        cv2.putText(img, f"Score: {score}", (30, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)
        cv2.putText(img, f"Difficulty: {difficulty}", (30, 110),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255,100,255), 2)
        cv2.putText(img, f"FPS: {int(fps)}",
                    (WIDTH-150, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,255), 2)

        draw_combo(img, combo_system.combo)

    # ================== PAUSED ==================
    elif state == STATE_PAUSED:
        cv2.putText(img, "PAUSED",
                    (WIDTH//2 - 140, HEIGHT//2),
                    cv2.FONT_HERSHEY_DUPLEX, 2, (255,255,0), 4)
        cv2.putText(img, "Press P to Resume",
                    (WIDTH//2 - 170, HEIGHT//2 + 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (200,200,200), 2)
        if key == ord("p"):
            state = STATE_PLAYING

    # ================== GAME OVER ==================
    elif state == STATE_GAME_OVER:
        if not score_saved:
            save_score(player_name, score, accuracy)
            score_saved = True

        scores = load_scores()
        cv2.rectangle(img, (0,0), (WIDTH,HEIGHT), (0,0,0), -1)

        cv2.putText(img, "GAME OVER",
                    (WIDTH//2 - 220, HEIGHT//2 - 80),
                    cv2.FONT_HERSHEY_DUPLEX, 2.5, (0,0,255), 4)

        cv2.putText(img, f"Score: {score}",
                    (WIDTH//2 - 120, HEIGHT//2 - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255,255,255), 3)

        y = HEIGHT//2 + 40
        for i, s in enumerate(scores[:5]):
            cv2.putText(img, f"{i+1}. {s['name']} - {s['score']}",
                        (WIDTH//2 - 200, y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255,255,255), 2)
            y += 30

        cv2.putText(img, "R = Menu   Q = Quit",
                    (WIDTH//2 - 160, HEIGHT - 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (200,200,200), 2)

        if key == ord("r"):
            state = STATE_MENU
            player_name = ""

    cv2.imshow("AR Fruit Ninja", img)
    if key in [ord("q"), 27]:
        break

# ---------------- CLEANUP ----------------
cap.release()
cv2.destroyAllWindows()
pygame.quit()
