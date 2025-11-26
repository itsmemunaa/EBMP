"""
Emotion detection module using deep learning and computer vision.
"""

import cv2
import numpy as np
from tensorflow.keras.models import model_from_json
from typing import Optional, Tuple
import threading
import os

from ..config import Config
from ..utils.logger import get_logger

logger = get_logger(__name__)


class EmotionDetector:
    """
    Singleton class for emotion detection using facial recognition.
    """

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        """Ensure singleton pattern."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        """Initialize the emotion detector."""
        if hasattr(self, "_initialized"):
            return

        self._initialized = True
        self.model = None
        self.face_cascade = None
        self.emotion_dict = Config.EMOTION_DICT
        self._load_model()
        self._load_face_cascade()

        # Suppress TensorFlow logging
        os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"

        logger.info("EmotionDetector initialized successfully")

    def _load_model(self) -> None:
        """Load the pre-trained emotion recognition model."""
        try:
            # Load model architecture
            with open(Config.MODEL_JSON_PATH, "r") as json_file:
                model_json = json_file.read()

            self.model = model_from_json(model_json)

            # Load model weights
            self.model.load_weights(Config.MODEL_WEIGHTS_PATH)

            logger.info("Emotion recognition model loaded successfully")

        except Exception as e:
            logger.error(f"Failed to load emotion model: {e}")
            raise RuntimeError(f"Could not load emotion model: {e}")

    def _load_face_cascade(self) -> None:
        """Load the face detection cascade classifier."""
        try:
            self.face_cascade = cv2.CascadeClassifier(str(Config.FACE_CASCADE_PATH))

            if self.face_cascade.empty():
                raise ValueError("Face cascade classifier is empty")

            logger.info("Face cascade classifier loaded successfully")

        except Exception as e:
            logger.error(f"Failed to load face cascade: {e}")
            raise RuntimeError(f"Could not load face cascade: {e}")

    def detect_faces(self, frame: np.ndarray) -> list:
        """
        Detect faces in the given frame.

        Args:
            frame: Input image frame

        Returns:
            List of face coordinates (x, y, w, h)
        """
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=Config.FACE_DETECTION_SCALE_FACTOR,
                minNeighbors=Config.FACE_DETECTION_MIN_NEIGHBORS,
            )
            return faces

        except Exception as e:
            logger.error(f"Face detection failed: {e}")
            return []

    def predict_emotion(self, face_roi: np.ndarray) -> Tuple[str, float]:
        """
        Predict emotion from a face region of interest.

        Args:
            face_roi: Grayscale face region

        Returns:
            Tuple of (emotion_name, confidence)
        """
        try:
            # Preprocess the face ROI
            resized_face = cv2.resize(face_roi, Config.INPUT_IMAGE_SIZE)
            normalized_face = np.expand_dims(np.expand_dims(resized_face, -1), 0)

            # Make prediction
            prediction = self.model.predict(normalized_face, verbose=0)
            emotion_index = int(np.argmax(prediction))
            confidence = float(np.max(prediction))

            emotion_name = self.emotion_dict[emotion_index]

            return emotion_name, confidence

        except Exception as e:
            logger.error(f"Emotion prediction failed: {e}")
            return "Neutral", 0.0

    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Optional[str]]:
        """
        Process a video frame to detect faces and emotions.

        Args:
            frame: Input video frame

        Returns:
            Tuple of (processed_frame, detected_emotion)
        """
        detected_emotion = None
        processed_frame = frame.copy()

        try:
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.detect_faces(frame)

            for x, y, w, h in faces:
                # Draw rectangle around face
                cv2.rectangle(
                    processed_frame, (x, y - 50), (x + w, y + h + 10), (255, 0, 0), 2
                )

                # Extract face ROI
                face_roi = gray[y : y + h, x : x + w]

                # Predict emotion
                emotion, confidence = self.predict_emotion(face_roi)
                detected_emotion = emotion

                # Add emotion text to frame
                cv2.putText(
                    processed_frame,
                    f"{emotion} ({confidence:.2f})",
                    (x + 20, y - 60),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

        except Exception as e:
            logger.error(f"Frame processing failed: {e}")

        return processed_frame, detected_emotion

    def is_ready(self) -> bool:
        """Check if the detector is ready to use."""
        return (
            self.model is not None
            and self.face_cascade is not None
            and not self.face_cascade.empty()
        )
