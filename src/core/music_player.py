"""
Music player module with GUI and VLC backend.
"""

import random
import threading
import tkinter as tk
from typing import Optional, Callable
import vlc
import sys

from ..config import Config
from ..utils.logger import get_logger

logger = get_logger(__name__)


class MusicPlayer:
    """
    Simple music player with GUI controls.
    """

    def __init__(self, emotion: str, on_close_callback: Optional[Callable] = None):
        """
        Initialize the music player.

        Args:
            emotion: The emotion for which to play music
            on_close_callback: Callback function to call when player closes
        """
        self.emotion = emotion
        self.on_close_callback = on_close_callback
        self.music_dir = Config.get_music_dir(emotion)

        # VLC setup
        try:
            self.vlc_instance = vlc.Instance("--intf", "dummy", "--no-video")
            self.player = self.vlc_instance.media_player_new()
        except Exception as e:
            logger.error(f"Failed to initialize VLC: {e}")
            # Fallback
            self.vlc_instance = vlc.Instance()
            self.player = self.vlc_instance.media_player_new()

        # Playlist management
        self.playlist = []
        self.current_position = 0
        self.is_playing = False
        self.is_paused = False

        # GUI components
        self.root = None
        self.track_var = None
        self.status_var = None
        self.playlist_widget = None

        self._load_playlist()

        logger.info(f"MusicPlayer initialized for emotion: {emotion}")

    def _load_playlist(self) -> None:
        """Load music files for the specified emotion."""
        try:
            if not self.music_dir.exists():
                logger.warning(f"Music directory does not exist: {self.music_dir}")
                self.playlist = []
                return

            # Supported audio formats
            audio_extensions = {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aac"}

            # Load all audio files from the emotion directory
            self.playlist = [
                file
                for file in self.music_dir.iterdir()
                if file.is_file() and file.suffix.lower() in audio_extensions
            ]

            if not self.playlist:
                logger.warning(f"No audio files found in {self.music_dir}")
                return

            # Shuffle playlist for variety
            random.shuffle(self.playlist)

            logger.info(f"Loaded {len(self.playlist)} tracks for {self.emotion}")

        except Exception as e:
            logger.error(f"Failed to load playlist: {e}")
            self.playlist = []

    def _setup_gui(self) -> None:
        """Set up the GUI interface."""
        try:
            self.root = tk.Tk()
            self.root.title(f"EBMP - {self.emotion} Music")
            self.root.geometry("1000x300+200+200")
            self.root.configure(bg="#2C3E50")
            self.root.protocol("WM_DELETE_WINDOW", self._on_window_close)

            # Variables
            self.track_var = tk.StringVar()
            self.status_var = tk.StringVar()

            self._create_track_frame()
            self._create_control_frame()
            self._create_playlist_frame()

            # Auto-start playing if playlist is available
            if self.playlist:
                self._auto_play()
            else:
                self.status_var.set("No music files found")

        except Exception as e:
            logger.error(f"GUI setup failed: {e}")
            raise

    def _create_track_frame(self) -> None:
        """Create the track information frame."""
        track_frame = tk.LabelFrame(
            self.root,
            text="Now Playing",
            font=("Arial", 12, "bold"),
            bg="#34495E",
            fg="white",
            bd=3,
            relief=tk.GROOVE,
        )
        track_frame.place(x=10, y=10, width=620, height=80)

        # Current track label
        tk.Label(
            track_frame,
            textvariable=self.track_var,
            font=("Arial", 16, "bold"),
            bg="#34495E",
            fg="#F39C12",
            wraplength=400,
        ).grid(row=0, column=0, padx=10, pady=5, sticky="w")

        # Status label
        tk.Label(
            track_frame,
            textvariable=self.status_var,
            font=("Arial", 12),
            bg="#34495E",
            fg="#E74C3C",
        ).grid(row=1, column=0, padx=10, pady=2, sticky="w")

    def _create_control_frame(self) -> None:
        """Create the control buttons frame."""
        control_frame = tk.LabelFrame(
            self.root,
            text="Controls",
            font=("Arial", 12, "bold"),
            bg="#34495E",
            fg="white",
            bd=3,
            relief=tk.GROOVE,
        )
        control_frame.place(x=10, y=100, width=620, height=80)

        # Button style
        button_style = {
            "font": ("Arial", 10, "bold"),
            "fg": "#2C3E50",
            "bg": "#F39C12",
            "activebackground": "#E67E22",
            "relief": tk.RAISED,
            "bd": 2,
            "width": 8,
            "height": 2,
        }

        # Control buttons
        tk.Button(control_frame, text="PLAY", command=self.play, **button_style).grid(
            row=0, column=0, padx=5, pady=10
        )
        tk.Button(control_frame, text="PAUSE", command=self.pause, **button_style).grid(
            row=0, column=1, padx=5, pady=10
        )
        tk.Button(control_frame, text="STOP", command=self.stop, **button_style).grid(
            row=0, column=2, padx=5, pady=10
        )
        tk.Button(
            control_frame, text="NEXT", command=self.next_track, **button_style
        ).grid(row=0, column=3, padx=5, pady=10)
        tk.Button(
            control_frame, text="PREVIOUS", command=self.previous_track, **button_style
        ).grid(row=0, column=4, padx=5, pady=10)
        tk.Button(
            control_frame, text="SHUFFLE", command=self.shuffle, **button_style
        ).grid(row=0, column=5, padx=5, pady=10)

    def _create_playlist_frame(self) -> None:
        """Create the playlist frame."""
        playlist_frame = tk.LabelFrame(
            self.root,
            text="Playlist",
            font=("Arial", 12, "bold"),
            bg="#34495E",
            fg="white",
            bd=3,
            relief=tk.GROOVE,
        )
        playlist_frame.place(x=640, y=10, width=350, height=270)

        # Scrollbar
        scrollbar = tk.Scrollbar(playlist_frame, orient=tk.VERTICAL)

        # Playlist listbox
        self.playlist_widget = tk.Listbox(
            playlist_frame,
            yscrollcommand=scrollbar.set,
            selectbackground="#F39C12",
            selectmode=tk.SINGLE,
            font=("Arial", 10),
            bg="#ECF0F1",
            fg="#2C3E50",
            bd=2,
            relief=tk.SUNKEN,
        )

        scrollbar.config(command=self.playlist_widget.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.playlist_widget.pack(fill=tk.BOTH, expand=True)

        # Bind double-click to play selected track
        self.playlist_widget.bind("<Double-Button-1>", self._on_playlist_double_click)

        # Populate playlist
        for track in self.playlist:
            self.playlist_widget.insert(tk.END, track.name)

    def _auto_play(self) -> None:
        """Automatically start playing the first track."""
        if self.playlist:
            self.current_position = 0
            self._play_current_track()

    def _play_current_track(self) -> None:
        """Play the current track in the playlist."""
        if not self.playlist:
            self.status_var.set("No tracks available")
            return

        try:
            current_track = self.playlist[self.current_position]

            # Update GUI
            self.track_var.set(current_track.name)
            self.status_var.set(f"Playing {self.emotion} music...")

            # Highlight current track in playlist
            self.playlist_widget.selection_clear(0, tk.END)
            self.playlist_widget.selection_set(self.current_position)
            self.playlist_widget.see(self.current_position)

            # Load and play media
            media = self.vlc_instance.media_new(str(current_track))
            self.player.set_media(media)
            self.player.play()

            self.is_playing = True
            self.is_paused = False

            logger.info(f"Playing: {current_track.name}")

        except Exception as e:
            logger.error(f"Failed to play track: {e}")
            self.status_var.set("Playback error")

    def play(self) -> None:
        """Play or resume playback."""
        try:
            if self.is_paused:
                self.player.pause()
                self.is_paused = False
                self.status_var.set("Resumed")
            elif not self.is_playing:
                self._play_current_track()
            else:
                self.status_var.set("Already playing")
        except Exception as e:
            logger.error(f"Play failed: {e}")
            self.status_var.set("Play error")

    def pause(self) -> None:
        """Pause playback."""
        try:
            if self.is_playing and not self.is_paused:
                self.player.pause()
                self.is_paused = True
                self.status_var.set("Paused")
            else:
                self.status_var.set("Not playing")
        except Exception as e:
            logger.error(f"Pause failed: {e}")
            self.status_var.set("Pause error")

    def stop(self) -> None:
        """Stop playback."""
        try:
            self.player.stop()
            self.is_playing = False
            self.is_paused = False
            self.status_var.set("Stopped")
        except Exception as e:
            logger.error(f"Stop failed: {e}")
            self.status_var.set("Stop error")

    def next_track(self) -> None:
        """Play the next track."""
        if not self.playlist:
            return
        self.current_position = (self.current_position + 1) % len(self.playlist)
        self._play_current_track()

    def previous_track(self) -> None:
        """Play the previous track."""
        if not self.playlist:
            return
        self.current_position = (self.current_position - 1) % len(self.playlist)
        self._play_current_track()

    def shuffle(self) -> None:
        """Shuffle the playlist and play a random track."""
        if not self.playlist:
            return

        random.shuffle(self.playlist)
        self.current_position = 0

        # Update playlist widget
        self.playlist_widget.delete(0, tk.END)
        for track in self.playlist:
            self.playlist_widget.insert(tk.END, track.name)

        self._play_current_track()
        self.status_var.set("Shuffled")

    def _on_playlist_double_click(self, event) -> None:
        """Handle double-click on playlist item."""
        try:
            selection = self.playlist_widget.curselection()
            if selection:
                self.current_position = selection[0]
                self._play_current_track()
        except Exception as e:
            logger.error(f"Playlist selection failed: {e}")

    def _on_window_close(self) -> None:
        """Handle window close event."""
        try:
            self.stop()
            if self.player:
                self.player.release()

            if self.on_close_callback:
                self.on_close_callback()

            self.root.destroy()

        except Exception as e:
            logger.error(f"Window close failed: {e}")

    def run(self) -> None:
        """Start the music player GUI."""
        try:
            logger.info(f"Starting music player for {self.emotion}")

            # If we're not in the main thread on Windows, try fallback
            if (
                sys.platform.startswith("win")
                and threading.current_thread() != threading.main_thread()
            ):
                logger.warning(
                    "GUI cannot run in background thread on Windows - using fallback"
                )
                self._play_fallback()
                return

            # Setup and run GUI
            self._setup_gui()

            if self.root:
                self.root.mainloop()
            else:
                logger.error("GUI not initialized")
                self._play_fallback()

        except Exception as e:
            logger.error(f"Music player failed: {e}")
            self._play_fallback()

    def _play_fallback(self) -> None:
        """Fallback music playback without GUI."""
        try:
            if self.playlist:
                current_track = self.playlist[0]
                media = self.vlc_instance.media_new(str(current_track))
                self.player.set_media(media)
                self.player.play()
                logger.info(f"Playing {current_track.name} without GUI")
            else:
                logger.warning("No music files available for fallback playback")
        except Exception as e:
            logger.error(f"Fallback playback failed: {e}")
