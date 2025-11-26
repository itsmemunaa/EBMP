# 🎵 EBMP - Emotion-Based Music Player

[![Python](https://img.shields.io/badge/Python-3.7%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.3%2B-green.svg)](https://flask.palletsprojects.com/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.13%2B-orange.svg)](https://tensorflow.org/)
[![License](https://img.shields.io/badge/License-MIT-red.svg)](LICENSE)

An intelligent music player that uses **real-time facial emotion recognition** to automatically play music matching your current emotional state. Built with modern web technologies, deep learning, and a clean, modular architecture.

## ✨ Features

- 🧠 **AI-Powered Emotion Detection**: Advanced CNN model recognizes 7 emotions in real-time
- 🎵 **Smart Music Selection**: Automatically plays music based on detected emotions
- 🌐 **Modern Web Interface**: Clean, responsive UI with real-time video streaming
- 🎮 **Interactive Music Player**: Full-featured GUI with playlist management
- 🔧 **Modular Architecture**: Well-organized, maintainable codebase
- 📱 **Responsive Design**: Works on desktop and mobile devices
- 🔒 **Production Ready**: Proper error handling, logging, and security

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- Webcam
- VLC Media Player (for audio playback)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/EBMP.git
   cd EBMP
   ```

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux  
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install VLC Media Player**
   - **Windows**: Download from [VLC official website](https://www.videolan.org/vlc/)
   - **macOS**: `brew install vlc`
   - **Linux**: `sudo apt-get install vlc`

5. **Run the application**
   ```bash
   python main.py
   ```

6. **Open your browser**
   Navigate to `http://localhost:5000`

## 🏗️ Project Structure

```
EBMP/
├── src/                          # Source code
│   ├── __init__.py
│   ├── config.py                 # Configuration management
│   ├── core/                     # Core modules
│   │   ├── __init__.py
│   │   ├── emotion_detector.py   # Emotion recognition
│   │   ├── camera_manager.py     # Camera handling
│   │   └── music_player.py       # Music player GUI
│   ├── utils/                    # Utility modules
│   │   ├── __init__.py
│   │   └── logger.py             # Logging utilities
│   └── web/                      # Web interface
│       ├── __init__.py
│       └── app.py                # Flask application
├── models/                       # AI/ML models and cascade files
│   ├── model.json                # CNN model architecture
│   ├── model.h5                  # Trained model weights
│   └── haarcascade_frontalface_default.xml  # Face detection classifier
├── templates/                    # HTML templates
│   ├── base.html
│   └── index.html
├── static/                       # Static files (CSS, JS, images)
├── data/                         # Application data
│   └── music/                    # Music files organized by emotion
│       ├── Happy/
│       ├── Sad/
│       ├── Neutral/
│       ├── Angry/
│       ├── Fearful/
│       ├── Disgusted/
│       └── Surprised/
├── logs/                         # Application logs
├── main.py                       # Application entry point
├── requirements.txt              # Dependencies
└── README.md
```

## 🎭 Supported Emotions

The AI model can detect and respond to 7 different emotions:

| Emotion | Description | Music Style |
|---------|-------------|-------------|
| 😊 **Happy** | Smiling, joyful expressions | Upbeat, energetic music |
| 😢 **Sad** | Downturned mouth, droopy eyes | Melancholic, slow music |
| 😠 **Angry** | Frowning, furrowed brows | Intense, aggressive music |
| 😨 **Fearful** | Wide eyes, worried expression | Calming, soothing music |
| 🤢 **Disgusted** | Nose wrinkled, upper lip raised | Alternative, diverse music |
| 😐 **Neutral** | Relaxed, no strong expression | Ambient, background music |
| 😲 **Surprised** | Raised eyebrows, wide eyes | Dynamic, surprising music |

## 🎵 Adding Your Music

1. **Organize by emotion**: Place music files in the corresponding directories:
   ```
   data/music/
   ├── Happy/          # Upbeat songs
   ├── Sad/            # Melancholic songs  
   ├── Neutral/        # Calm songs
   ├── Angry/          # Intense songs
   ├── Fearful/        # Calming songs
   ├── Disgusted/      # Alternative songs
   └── Surprised/      # Dynamic songs
   ```

2. **Supported formats**: WAV, MP3, FLAC, OGG, M4A, AAC

3. **File naming**: Use descriptive names (e.g., `happy_song_1.mp3`)

## ⚙️ Configuration

The application can be configured through environment variables or by modifying `src/config.py`:

```python
# Camera settings
CAMERA_INDEX = 0              # Camera device index
CAMERA_WIDTH = 640            # Camera resolution width
CAMERA_HEIGHT = 480           # Camera resolution height

# Detection settings  
EMOTION_DETECTION_INTERVAL = 10  # Detection time in seconds

# Flask settings
FLASK_HOST = '127.0.0.1'      # Server host
FLASK_PORT = 5000             # Server port
FLASK_DEBUG = False           # Debug mode

# Logging
LOG_LEVEL = 'INFO'            # Logging level
```

## 🤖 Model Architecture

### Face Detection
- **Haar Cascade Classifier**: `haarcascade_frontalface_default.xml`
- **Purpose**: Detects frontal faces in video frames
- **Input**: Raw camera frames
- **Output**: Face bounding boxes (x, y, width, height)

### Emotion Recognition
- **Model Type**: Convolutional Neural Network (CNN)
- **Architecture**: Defined in `model.json`
- **Weights**: Stored in `model.h5`
- **Input**: 48x48 grayscale face images
- **Output**: 7-class emotion probabilities
- **Classes**: Angry, Disgusted, Fearful, Happy, Neutral, Sad, Surprised

## 🔧 Development

### Project Architecture

The application follows a modular architecture with clear separation of concerns:

- **Core Modules**: Handle emotion detection, camera management, and music playback
- **Web Interface**: Flask-based REST API with real-time video streaming
- **Configuration**: Centralized configuration management
- **Utilities**: Logging, error handling, and helper functions

### Key Design Patterns

- **Singleton Pattern**: Emotion detector for resource efficiency
- **Factory Pattern**: Application factory for Flask
- **Context Manager**: Camera resource management
- **Observer Pattern**: Music player callbacks

## 🧪 Testing

To test the system:

1. **Emotion Detection**: Make different facial expressions in front of the camera
2. **Music Playback**: Verify music starts playing after detection period
3. **Web Interface**: Test all buttons and controls
4. **Error Handling**: Test with camera disconnected or missing music files