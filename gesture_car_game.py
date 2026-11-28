
import cv2
import mediapipe as mp
import pygame
import json
import math
import random
import sys

from collections import Counter, deque

# =========================================
# 1. INITIALIZATION
# =========================================

print("AI GESTURE CAR RACING GAME STARTING...")

pygame.init()

WIDTH = 900
HEIGHT = 650

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI HAND GESTURE CAR RACING")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 25, bold=True)
small_font = pygame.font.SysFont("Arial", 17)

# Colors
BLACK = (15, 18, 25)
WHITE = (255, 255, 255)
GREEN = (30, 180, 80)
YELLOW = (255, 220, 30)
RED = (230, 50, 50)
BLUE = (40, 130, 255)
GREY = (75, 75, 75)

# =========================================
# 2. LOAD KNN MODEL
# =========================================

with open("gesture_model.json", "r") as file:
    model = json.load(file)

train_X = model["features"]
train_y = model["labels"]
K = model["k"]

print("KNN MODEL LOADED SUCCESSFULLY")

# =========================================
# 3. MEDIAPIPE SETUP
# =========================================

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("ERROR: CAMERA NOT FOUND")
    hands.close()
    pygame.quit()
    raise SystemExit

print("WEBCAM READY")

# =========================================
# 4. KNN PREDICTION
# =========================================

def predict_gesture(sample):

    distances = []

    for features, label in zip(train_X, train_y):

        distance = math.sqrt(
            sum(
                (a - b) ** 2
                for a, b in zip(sample, features)
            )
        )

        distances.append((distance, label))

    nearest = sorted(distances)[:min(K, len(distances))]

    votes = Counter(
        label for _, label in nearest
    )

    prediction, count = votes.most_common(1)[0]

    confidence = count / len(nearest) * 100

    return prediction, confidence


# =========================================
# 5. GAME SETTINGS
# =========================================

ROAD_LEFT = 170
ROAD_RIGHT = 730
ROAD_WIDTH = ROAD_RIGHT - ROAD_LEFT

car_width = 55
car_height = 90

car_x = WIDTH // 2
car_y = HEIGHT - 135

car_speed = 0

obstacles = []

score = 0
road_line_y = 0

game_over = False
paused = False

history = deque(maxlen=5)

current_gesture = "NO HAND"
confidence = 0

previous_gesture = None

# =========================================
# 6. DRAW CAR
# =========================================

def draw_car(x, y):

    pygame.draw.rect(
        screen,
        BLUE,
        (int(x - car_width / 2),
         y,
         car_width,
         car_height),
        border_radius=12
    )

    # Windshield
    pygame.draw.rect(
        screen,
        (160, 220, 255),
        (int(x - 19), y + 13, 38, 25),
        border_radius=5
    )

    # Front lights
    pygame.draw.rect(
        screen,
        WHITE,
        (int(x - 23), y + 3, 12, 7)
    )

    pygame.draw.rect(
        screen,
        WHITE,
        (int(x + 11), y + 3, 12, 7)
    )

    # Wheels
    pygame.draw.rect(
        screen,
        BLACK,
        (int(x - 30), y + 20, 8, 22)
    )

    pygame.draw.rect(
        screen,
        BLACK,
        (int(x + 22), y + 20, 8, 22)
    )

    pygame.draw.rect(
        screen,
        BLACK,
        (int(x - 30), y + 62, 8, 22)
    )

    pygame.draw.rect(
        screen,
        BLACK,
        (int(x + 22), y + 62, 8, 22)
    )


# =========================================
# 7. DRAW ROAD
# =========================================

def draw_road(speed):

    global road_line_y

    screen.fill(GREEN)

    pygame.draw.rect(
        screen,
        GREY,
        (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT)
    )

    pygame.draw.line(
        screen,
        WHITE,
        (ROAD_LEFT, 0),
        (ROAD_LEFT, HEIGHT),
        5
    )

    pygame.draw.line(
        screen,
        WHITE,
        (ROAD_RIGHT, 0),
        (ROAD_RIGHT, HEIGHT),
        5
    )

    road_line_y += speed

    if road_line_y >= 80:
        road_line_y = 0

    for y in range(-80, HEIGHT, 80):

        current_y = y + road_line_y

        pygame.draw.rect(
            screen,
            YELLOW,
            (WIDTH // 2 - 4, current_y, 8, 40)
        )


# =========================================
# 8. RESET GAME
# =========================================

def reset_game():

    global car_x, car_speed
    global obstacles, score, game_over

    car_x = WIDTH // 2
    car_speed = 0

    obstacles = []

    score = 0

    game_over = False


# =========================================
# 9. MAIN GAME LOOP
# =========================================

running = True

print("GAME STARTED")
print("Show your hand to control the car")

try:

    while running:

        clock.tick(30)

        # ---------------------------------
        # PYGAME EVENTS
        # ---------------------------------

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_q:
                    running = False

                if event.key == pygame.K_r and game_over:
                    reset_game()

        # ---------------------------------
        # CAMERA INPUT
        # ---------------------------------

        success, frame = camera.read()

        steering = "CENTER"

        if success:

            frame = cv2.flip(frame, 1)

            rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            result = hands.process(rgb)

            if result.multi_hand_landmarks:

                hand = result.multi_hand_landmarks[0]

                mp_draw.draw_landmarks(
                    frame,
                    hand,
                    mp_hands.HAND_CONNECTIONS
                )

                landmarks = hand.landmark

                wrist_x = landmarks[0].x
                wrist_y = landmarks[0].y
                wrist_z = landmarks[0].z

                sample = []

                for point in landmarks:

                    sample.extend([
                        point.x - wrist_x,
                        point.y - wrist_y,
                        point.z - wrist_z
                    ])

                prediction, confidence = predict_gesture(sample)

                history.append(prediction)

                current_gesture = Counter(
                    history
                ).most_common(1)[0][0]

                # LEFT / RIGHT based on index finger position
                hand_x = landmarks[8].x

                if hand_x < 0.42:
                    steering = "LEFT"

                elif hand_x > 0.58:
                    steering = "RIGHT"

                else:
                    steering = "CENTER"

                # Show camera preview
                cv2.putText(
                    frame,
                    "GESTURE: " + current_gesture,
                    (15, 35),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    "STEERING: " + steering,
                    (15, 70),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 255),
                    2
                )

                cv2.imshow(
                    "AI GESTURE CAMERA",
                    frame
                )

            else:

                history.clear()
                current_gesture = "NO HAND"
                confidence = 0
                steering = "CENTER"

        # ---------------------------------
        # GESTURE ACTIONS
        # ---------------------------------

        if not game_over:

            # PINCH toggles pause
            if (
                current_gesture == "PINCH"
                and previous_gesture != "PINCH"
                and confidence >= 60
            ):

                paused = not paused

            previous_gesture = current_gesture

            if not paused:

                # Normal driving
                car_speed = 5

                # OPEN PALM = SPRINT
                if current_gesture == "OPEN_PALM":
                    car_speed = 9

                # PEACE = TURBO BOOST
                elif current_gesture == "PEACE":
                    car_speed = 12

                # FIST = BRAKE
                elif current_gesture == "FIST":
                    car_speed = 2

                # POINTING = NORMAL SPEED
                elif current_gesture == "POINTING":
                    car_speed = 5

                # Steering
                if steering == "LEFT":
                    car_x -= 9

                elif steering == "RIGHT":
                    car_x += 9

                # Road boundaries
                car_x = max(
                    ROAD_LEFT + 35,
                    min(ROAD_RIGHT - 35, car_x)
                )

                # ---------------------------------
                # OBSTACLE GENERATION
                # ---------------------------------

                if random.randint(1, 30) == 1:

                    obstacle_x = random.randint(
                        ROAD_LEFT + 40,
                        ROAD_RIGHT - 40
                    )

                    obstacles.append(
                        pygame.Rect(
                            obstacle_x - 25,
                            -100,
                            50,
                            75
                        )
                    )

                # ---------------------------------
                # OBSTACLE MOVEMENT
                # ---------------------------------

                for obstacle in obstacles:

                    obstacle.y += car_speed

                obstacles = [
                    obstacle
                    for obstacle in obstacles
                    if obstacle.y < HEIGHT
                ]

                # ---------------------------------
                # COLLISION DETECTION
                # ---------------------------------

                car_rect = pygame.Rect(
                    int(car_x - car_width / 2 + 5),
                    car_y + 5,
                    car_width - 10,
                    car_height - 10
                )

                for obstacle in obstacles:

                    if car_rect.colliderect(obstacle):

                        game_over = True
                        car_speed = 0
                        print("GAME OVER")

                # Score
                score += car_speed // 3

        # ---------------------------------
        # DRAW GAME
        # ---------------------------------

        draw_road(car_speed)

        # Draw obstacles
        for obstacle in obstacles:

            pygame.draw.rect(
                screen,
                RED,
                obstacle,
                border_radius=8
            )

            pygame.draw.rect(
                screen,
                WHITE,
                (
                    obstacle.x + 8,
                    obstacle.y + 10,
                    34,
                    18
                )
            )

        draw_car(car_x, car_y)

        # ---------------------------------
        # HUD DISPLAY
        # ---------------------------------

        pygame.draw.rect(
            screen,
            BLACK,
            (10, 10, 320, 145),
            border_radius=10
        )

        screen.blit(
            font.render(
                "AI GESTURE RACING",
                True,
                WHITE
            ),
            (25, 20)
        )

        screen.blit(
            small_font.render(
                "Gesture: " + current_gesture,
                True,
                GREEN
            ),
            (25, 58)
        )

        screen.blit(
            small_font.render(
                "Steering: " + steering,
                True,
                WHITE
            ),
            (25, 83)
        )

        screen.blit(
            small_font.render(
                "Speed: " + str(car_speed),
                True,
                YELLOW
            ),
            (25, 108)
        )

        screen.blit(
            small_font.render(
                "Score: " + str(score),
                True,
                WHITE
            ),
            (180, 108)
        )

        # Pause message
        if paused and not game_over:

            text = font.render(
                "GAME PAUSED - PINCH TO RESUME",
                True,
                YELLOW
            )

            screen.blit(
                text,
                (WIDTH // 2 - 220, HEIGHT // 2)
            )

        # Game over
        if game_over:

            text = font.render(
                "GAME OVER",
                True,
                RED
            )

            restart = small_font.render(
                "Press R to Restart | Q to Quit",
                True,
                WHITE
            )

            screen.blit(
                text,
                (WIDTH // 2 - 100, HEIGHT // 2 - 30)
            )

            screen.blit(
                restart,
                (WIDTH // 2 - 140, HEIGHT // 2 + 15)
            )

        pygame.display.flip()

finally:

    camera.release()
    hands.close()

    cv2.destroyAllWindows()

    pygame.quit()

    print("GAME CLOSED")
s