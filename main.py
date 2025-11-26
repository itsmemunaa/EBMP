#!/usr/bin/env python3
"""
Main entry point for EBMP (Emotion-Based Music Player).
"""

import sys
from pathlib import Path

# Add src to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.web.app import get_app
from src.utils.logger import setup_logger
from src.config import Config


def main():
    """Main application entry point."""
    # Setup logging
    logger = setup_logger("ebmp_main", Config.LOG_FILE, Config.LOG_LEVEL)

    try:
        logger.info("Starting EBMP web application")
        print("🎵 EBMP - Emotion-Based Music Player")
        print(
            f"🌐 Starting web server at http://{Config.FLASK_HOST}:{Config.FLASK_PORT}"
        )
        print("📹 Make sure your camera is connected and accessible")
        print("⏹️  Press Ctrl+C to stop the server\n")

        # Get and run application
        app = get_app()
        app.run()

    except KeyboardInterrupt:
        print("\n⏹️  Server stopped by user")
        logger.info("Application interrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        logger.error(f"Application failed to start: {e}")
        sys.exit(1)
    finally:
        logger.info("Application shutdown")


if __name__ == "__main__":
    main()
