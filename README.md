
# AI Gesture Controlled 3D-Style Car Racing Game 🏎️

An AI-powered car racing game that uses real-time hand gesture recognition to control the car without a keyboard or mouse.

Built using Python, OpenCV, MediaPipe, and Pygame, this project combines Artificial Intelligence, Computer Vision, and interactive gaming.

## 🚀 Features

- Real-time hand detection using MediaPipe.
- AI-based hand gesture recognition.
- Gesture-controlled left and right steering.
- Sprint and turbo speed controls.
- Brake and pause functionality.
- 3D-style perspective racing road.
- Opponent cars and collision detection.
- Live score and speed display.
- Keyboard backup controls.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| OpenCV | Webcam video processing |
| MediaPipe | Hand landmark detection |
| Pygame | Racing game development |
| NumPy | Numerical operations |

## ✋ Gesture Controls

| Hand Gesture | Game Action |
|---|---|
| Move hand left | Turn Left |
| Move hand right | Turn Right |
| Pointing Finger | Normal Speed |
| Open Palm | Sprint |
| Fist | Brake |
| Peace Sign | Turbo |
| Pinch | Pause Game |

## 📁 Project Structure

```text
AI-Gesture-Car-Racing/
│
├── gesture_car_game.py
├── README.md
│
└── requirements.txt
```

## ⚙️ Installation

### 1. Install Python

Install Python 3.11 or a compatible version.

### 2. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/AI-Gesture-Car-Racing.git
```

### 3. Open the Project Folder

```bash
cd AI-Gesture-Car-Racing
```

### 4. Install Required Libraries

```bash
pip install pygame opencv-python mediapipe numpy
```

### 5. Run the Project

```bash
python gesture_car_game.py
```

## 🎮 How to Play

1. Connect your webcam.
2. Run the Python program.
3. Show your hand in front of the webcam.
4. Move your hand left or right to steer.
5. Use different gestures to control speed.
6. Avoid opponent cars and increase your score.

## ⌨️ Keyboard Controls

| Key | Action |
|---|---|
| Left Arrow | Move Left |
| Right Arrow | Move Right |
| R | Restart |
| ESC | Exit |

## 🧠 How It Works

1. The webcam captures real-time video.
2. OpenCV processes the camera frames.
3. MediaPipe detects hand landmarks.
4. Hand position determines steering direction.
5. Finger positions identify gestures.
6. Pygame converts these inputs into racing game actions.

## 🎯 Project Objective

The main objective is to develop a touchless gaming system using Artificial Intelligence and Computer Vision. It demonstrates how natural hand movements can replace traditional keyboard and mouse controls.

## 🔮 Future Enhancements

- Realistic 3D graphics using Unity or Ursina Engine.
- Advanced vehicle physics.
- Voice-controlled racing.
- Multiple racing levels and environments.
- Improved gesture recognition accuracy.
- Integration with a holographic display for spatial interaction.

## 👨‍💻 Developer

**Gurukarthick P**

Diploma in Computer Engineering (DCE)

## 📜 License

This project is developed for educational and academic purposes.
