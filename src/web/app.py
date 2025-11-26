"""
Flask web application for EBMP.
"""

import threading
import time
import cv2
from flask import Flask, render_template, Response, jsonify

from ..config import Config
from ..core.emotion_detector import EmotionDetector
from ..core.camera_manager import CameraManager
from ..core.music_player import MusicPlayer
from ..utils.logger import setup_logger

# Setup logging
logger = setup_logger("ebmp_web", Config.LOG_FILE, Config.LOG_LEVEL)


class EBMPApp:
    """
    Main EBMP Flask application class.
    """

    def __init__(self):
        """Initialize the EBMP web application."""
        self.app = Flask(
            __name__,
            template_folder=str(Config.TEMPLATES_DIR),
            static_folder=str(Config.STATIC_DIR),
        )

        # Configure Flask app
        self.app.config.update(
            SECRET_KEY=Config.SECRET_KEY,
            SEND_FILE_MAX_AGE_DEFAULT=1,
            MAX_CONTENT_LENGTH=16 * 1024 * 1024,  # 16MB max file size
        )

        # Initialize components
        self.emotion_detector = None
        self.camera_manager = None
        self.current_emotion = "Neutral"
        self.music_player = None
        self.music_thread = None
        self.emotion_log_file = Config.BASE_DIR / "emotion.txt"

        # Thread safety
        self._lock = threading.Lock()

        # Detection state
        self.detection_start_time = None
        self.is_detecting = False

        self._setup_routes()
        self._initialize_components()

        logger.info("EBMP web application initialized")

    def _setup_routes(self) -> None:
        """Set up Flask routes."""

        @self.app.route("/")
        def index():
            """Main page route."""
            return render_template("index.html")

        @self.app.route("/video")
        def video_feed():
            """Video streaming route."""
            if not self.camera_manager or not self.camera_manager.is_available():
                logger.error("Camera not available for video feed")
                return "Camera not available", 503

            return Response(
                self._generate_video_stream(),
                mimetype="multipart/x-mixed-replace; boundary=frame",
            )

        @self.app.route("/start_detection", methods=["POST"])
        def start_detection():
            """Start emotion detection."""
            try:
                with self._lock:
                    if not self.is_detecting:
                        self.detection_start_time = time.time()
                        self.is_detecting = True
                        logger.info("Emotion detection started")
                        return jsonify(
                            {
                                "status": "started",
                                "message": "Emotion detection started",
                            }
                        )
                    else:
                        return jsonify(
                            {
                                "status": "already_running",
                                "message": "Detection already running",
                            }
                        )

            except Exception as e:
                logger.error(f"Failed to start detection: {e}")
                return jsonify({"status": "error", "message": str(e)}), 500

        @self.app.route("/stop_detection", methods=["POST"])
        def stop_detection():
            """Stop emotion detection."""
            try:
                with self._lock:
                    self.is_detecting = False
                    self.detection_start_time = None
                    logger.info("Emotion detection stopped")
                    return jsonify(
                        {"status": "stopped", "message": "Emotion detection stopped"}
                    )

            except Exception as e:
                logger.error(f"Failed to stop detection: {e}")
                return jsonify({"status": "error", "message": str(e)}), 500

    def _initialize_components(self) -> None:
        """Initialize core components."""
        try:
            # Ensure required directories exist
            Config.ensure_directories()

            # Validate paths
            if not Config.validate_paths():
                logger.warning("Some required paths are missing, but continuing...")

            # Initialize emotion detector
            logger.info("Initializing emotion detector...")
            self.emotion_detector = EmotionDetector()

            if not self.emotion_detector.is_ready():
                raise RuntimeError("Emotion detector is not ready")

            # Initialize camera
            logger.info("Initializing camera...")
            self.camera_manager = CameraManager()

            if not self.camera_manager.initialize_camera():
                raise RuntimeError("Failed to initialize camera")

            logger.info("All components initialized successfully")

        except Exception as e:
            logger.error(f"Component initialization failed: {e}")
            raise

    def _generate_video_stream(self):
        """Generate video stream with emotion detection."""
        emotion_log = []

        try:
            while True:
                # Read frame from camera
                success, frame = self.camera_manager.read_frame()

                if not success or frame is None:
                    logger.warning("Failed to read camera frame")
                    time.sleep(0.1)
                    continue

                # Process frame for emotion detection
                processed_frame, detected_emotion = self.emotion_detector.process_frame(
                    frame
                )

                # Handle emotion detection
                if detected_emotion and self.is_detecting:
                    emotion_log.append(detected_emotion)
                    self._log_emotion(detected_emotion)

                    # Check if detection period is complete
                    if (
                        self.detection_start_time
                        and time.time() - self.detection_start_time
                        >= Config.EMOTION_DETECTION_INTERVAL
                    ):

                        # Determine dominant emotion
                        if emotion_log:
                            dominant_emotion = max(
                                set(emotion_log), key=emotion_log.count
                            )
                            self._launch_music_player(dominant_emotion)

                        # Reset detection state
                        with self._lock:
                            self.is_detecting = False
                            self.detection_start_time = None
                            emotion_log.clear()

                # Encode frame for streaming
                ret, buffer = cv2.imencode(".jpg", processed_frame)
                if not ret:
                    continue

                frame_bytes = buffer.tobytes()

                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n\r\n"
                )

                # Control frame rate
                time.sleep(0.033)  # ~30 FPS

        except Exception as e:
            logger.error(f"Video stream generation failed: {e}")

    def _log_emotion(self, emotion: str) -> None:
        """Log detected emotion to file."""
        try:
            with open(self.emotion_log_file, "a", encoding="utf-8") as f:
                f.write(f"{emotion}\n")
                f.flush()

        except Exception as e:
            logger.error(f"Failed to log emotion: {e}")

    def _launch_music_player(self, emotion: str) -> None:
        """Launch music player for detected emotion."""
        try:
            # Stop any existing music player
            if self.music_player and self.music_thread and self.music_thread.is_alive():
                logger.info("Music player already running")
                return

            logger.info(f"Launching music player for emotion: {emotion}")

            # Check if music directory exists and has files
            music_dir = Config.get_music_dir(emotion)
            if not music_dir.exists():
                logger.warning(f"Music directory doesn't exist: {music_dir}")
                logger.info(f"Please add music directory: {music_dir}")
                return

            # Check for music files
            audio_extensions = {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aac"}
            music_files = [
                f
                for f in music_dir.iterdir()
                if f.is_file() and f.suffix.lower() in audio_extensions
            ]

            if not music_files:
                logger.warning(f"No music files found in {music_dir}")
                logger.info(
                    f"Please add music files to {music_dir} for {emotion} emotion"
                )
                return

            # Create and start music player in separate thread
            self.music_player = MusicPlayer(
                emotion=emotion, on_close_callback=self._on_music_player_close
            )

            self.music_thread = threading.Thread(
                target=self.music_player.run, daemon=True, name=f"MusicPlayer-{emotion}"
            )
            self.music_thread.start()

            logger.info(f"Music player thread started for {emotion}")

        except Exception as e:
            logger.error(f"Failed to launch music player: {e}")

    def _on_music_player_close(self) -> None:
        """Handle music player close event."""
        logger.info("Music player closed")
        self.music_player = None
        self.music_thread = None

    def run(self, host: str = None, port: int = None, debug: bool = None) -> None:
        """
        Run the Flask application.

        Args:
            host: Host address (defaults to config)
            port: Port number (defaults to config)
            debug: Debug mode (defaults to config)
        """
        try:
            # Suppress Flask request logging in production
            if not Config.FLASK_DEBUG:
                import logging

                log = logging.getLogger("werkzeug")
                log.setLevel(logging.ERROR)

            logger.info(
                f"Starting EBMP web server on {Config.FLASK_HOST}:{Config.FLASK_PORT}"
            )

            self.app.run(
                host=host or Config.FLASK_HOST,
                port=port or Config.FLASK_PORT,
                debug=debug if debug is not None else Config.FLASK_DEBUG,
                threaded=True,
                use_reloader=False,  # Disable reloader to prevent duplicate initialization
            )

        finally:
            # Cleanup resources
            if self.camera_manager:
                self.camera_manager.release()

    def cleanup(self) -> None:
        """Clean up application resources."""
        try:
            if self.camera_manager:
                self.camera_manager.release()

            if self.music_player:
                self.music_player.stop()

            logger.info("Application cleanup completed")

        except Exception as e:
            logger.error(f"Cleanup failed: {e}")


def create_app() -> Flask:
    """
    Application factory function.

    Returns:
        Flask application instance
    """
    ebmp_app = EBMPApp()
    return ebmp_app.app


# Global application instance
app_instance = None


def get_app() -> EBMPApp:
    """Get or create the global application instance."""
    global app_instance
    if app_instance is None:
        app_instance = EBMPApp()
    return app_instance
