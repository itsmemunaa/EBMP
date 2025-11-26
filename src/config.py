"""
Configuration management for EBMP application.
"""

import os
from pathlib import Path


class Config:
    """Application configuration class."""

    # Base paths
    BASE_DIR = Path(__file__).parent.parent
    DATA_DIR = BASE_DIR / "data"
    MODELS_DIR = BASE_DIR / "models"
    STATIC_DIR = BASE_DIR / "static"
    TEMPLATES_DIR = BASE_DIR / "templates"

    # Model configuration
    MODEL_JSON_PATH = MODELS_DIR / "model.json"
    MODEL_WEIGHTS_PATH = MODELS_DIR / "model.h5"
    FACE_CASCADE_PATH = MODELS_DIR / "haarcascade_frontalface_default.xml"

    # Emotion detection settings
    EMOTION_DETECTION_INTERVAL = 10  # seconds
    FACE_DETECTION_SCALE_FACTOR = 1.3
    FACE_DETECTION_MIN_NEIGHBORS = 5
    INPUT_IMAGE_SIZE = (48, 48)

    # Emotion mappings (matching folder names)
    EMOTION_DICT = {
        0: "Angry",
        1: "Disgusted",
        2: "Fearful",
        3: "Happy",
        4: "Neutral",
        5: "Sad",
        6: "Surprise",
    }

    # Music directories
    MUSIC_BASE_DIR = DATA_DIR / "music"

    # Flask configuration
    FLASK_HOST = os.getenv("FLASK_HOST", "127.0.0.1")
    FLASK_PORT = int(os.getenv("FLASK_PORT", 5000))
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-key-change-in-production")

    # Logging configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = BASE_DIR / "logs" / "ebmp.log"

    # Camera configuration
    CAMERA_INDEX = int(os.getenv("CAMERA_INDEX", 0))
    CAMERA_WIDTH = int(os.getenv("CAMERA_WIDTH", 640))
    CAMERA_HEIGHT = int(os.getenv("CAMERA_HEIGHT", 480))

    @classmethod
    def get_music_dir(cls, emotion: str) -> Path:
        """Get music directory for specific emotion."""
        return cls.MUSIC_BASE_DIR / emotion

    @classmethod
    def validate_paths(cls) -> bool:
        """Validate that all required paths exist."""
        required_paths = [
            cls.MODEL_JSON_PATH,
            cls.MODEL_WEIGHTS_PATH,
            cls.FACE_CASCADE_PATH,
            cls.DATA_DIR,
            cls.MUSIC_BASE_DIR,
        ]

        for path in required_paths:
            if not path.exists():
                print(f"Warning: Required path does not exist: {path}")
                return False
        return True

    @classmethod
    def ensure_directories(cls) -> None:
        """Ensure all required directories exist (except emotion-specific music folders)."""
        directories = [
            cls.DATA_DIR,
            cls.MODELS_DIR,
            cls.MUSIC_BASE_DIR,
            cls.BASE_DIR / "logs",
        ]

        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

    @classmethod
    def get_available_emotions(cls) -> list:
        """Get list of emotions that have music folders."""
        available_emotions = []

        if cls.MUSIC_BASE_DIR.exists():
            for emotion_folder in cls.MUSIC_BASE_DIR.iterdir():
                if emotion_folder.is_dir():
                    available_emotions.append(emotion_folder.name)

        return available_emotions
