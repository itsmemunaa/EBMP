"""
Camera management module for video capture and streaming.
"""

import cv2
import threading
import time
from typing import Optional, Generator, Tuple
import numpy as np

from ..config import Config
from ..utils.logger import get_logger

logger = get_logger(__name__)


class CameraManager:
    """
    Manages camera operations including video capture and streaming.
    """

    def __init__(self, camera_index: int = None):
        """
        Initialize camera manager.

        Args:
            camera_index: Camera device index (defaults to config value)
        """
        self.camera_index = camera_index or Config.CAMERA_INDEX
        self.camera = None
        self.is_active = False
        self._lock = threading.Lock()
        self._last_frame = None

    def initialize_camera(self) -> bool:
        """
        Initialize the camera device.

        Returns:
            True if camera initialized successfully, False otherwise
        """
        try:
            with self._lock:
                if self.camera is not None:
                    self.camera.release()

                self.camera = cv2.VideoCapture(self.camera_index)

                if not self.camera.isOpened():
                    logger.error(f"Failed to open camera {self.camera_index}")
                    return False

                # Set camera properties
                self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, Config.CAMERA_WIDTH)
                self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.CAMERA_HEIGHT)
                self.camera.set(cv2.CAP_PROP_FPS, 30)

                # Test frame capture
                success, test_frame = self.camera.read()
                if not success or test_frame is None:
                    logger.error("Camera test frame capture failed")
                    self.camera.release()
                    return False

                self.is_active = True
                logger.info(f"Camera {self.camera_index} initialized successfully")
                return True

        except Exception as e:
            logger.error(f"Camera initialization failed: {e}")
            return False

    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        Read a frame from the camera.

        Returns:
            Tuple of (success, frame)
        """
        if not self.is_active or self.camera is None:
            return False, None

        try:
            with self._lock:
                success, frame = self.camera.read()
                if success and frame is not None:
                    self._last_frame = frame.copy()
                return success, frame

        except Exception as e:
            logger.error(f"Frame reading failed: {e}")
            return False, None

    def get_last_frame(self) -> Optional[np.ndarray]:
        """Get the last successfully captured frame."""
        return self._last_frame

    def generate_frames(self) -> Generator[bytes, None, None]:
        """
        Generate video frames for streaming.

        Yields:
            Encoded frame bytes for HTTP streaming
        """
        while self.is_active:
            try:
                success, frame = self.read_frame()

                if not success or frame is None:
                    logger.warning("Failed to read frame, retrying...")
                    time.sleep(0.1)
                    continue

                # Encode frame as JPEG
                ret, buffer = cv2.imencode(".jpg", frame)
                if not ret:
                    logger.warning("Failed to encode frame")
                    continue

                frame_bytes = buffer.tobytes()

                # Yield frame in multipart format for streaming
                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n\r\n"
                )

                # Small delay to control frame rate
                time.sleep(0.033)  # ~30 FPS

            except Exception as e:
                logger.error(f"Frame generation failed: {e}")
                break

    def release(self) -> None:
        """Release camera resources."""
        try:
            with self._lock:
                self.is_active = False
                if self.camera is not None:
                    self.camera.release()
                    self.camera = None
                    logger.info("Camera released successfully")

        except Exception as e:
            logger.error(f"Camera release failed: {e}")

    def is_available(self) -> bool:
        """Check if camera is available and active."""
        return self.is_active and self.camera is not None and self.camera.isOpened()

    def __enter__(self):
        """Context manager entry."""
        if not self.initialize_camera():
            raise RuntimeError("Failed to initialize camera")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.release()
