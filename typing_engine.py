from PySide6.QtCore import QThread, Signal
import time
import random
from pynput.keyboard import Controller
from special_keys import parse_special_keys

class TypingWorker(QThread):
    progress = Signal(int)
    status = Signal(object)  # Changed to emit tuple: (status_type, *args)
    finished = Signal()
    error = Signal(str)

    def __init__(self, text, wpm=60, random_delay_ms=0, human_like=True, start_delay=0,
                 show_progress=True, punctuation_pause_multiplier=2.0, newline_pause_multiplier=3.0):
        super().__init__()
        self.text = text
        # Characters plus special key commands like {DOWN 3}; progress counts these
        self.actions = parse_special_keys(text)
        self.wpm = wpm
        self.random_delay_ms = random_delay_ms
        self.human_like = human_like
        self.start_delay = start_delay
        self.show_progress = show_progress
        self.punctuation_pause_multiplier = punctuation_pause_multiplier
        self.newline_pause_multiplier = newline_pause_multiplier
        self._is_running = True
        self._is_paused = False
        self.keyboard = Controller()

    @staticmethod
    def _base_delay(wpm):
        """Calculate base delay per character from WPM."""
        return 60.0 / (wpm * 5) if wpm > 0 else 0

    def _key_delay(self, base_delay, char=None):
        """Calculate the delay after typing a character or pressing a special key."""
        delay = base_delay

        # Add human-like variation if enabled
        if self.human_like and self.random_delay_ms > 0:
            # Random variation: Gaussian distribution centered at 0 with sigma = random_delay_ms/3
            # but clamp to [-random_delay_ms, random_delay_ms]
            variation = random.gauss(0, self.random_delay_ms / 3)
            variation = max(-self.random_delay_ms, min(variation, self.random_delay_ms))
            delay += variation / 1000.0  # convert ms to seconds

        # Add extra pause for punctuation and newlines
        if self.human_like and char is not None:
            if char in '.!?;:':
                delay *= self.punctuation_pause_multiplier
            elif char in '\n\r':
                delay *= self.newline_pause_multiplier

        # Ensure delay is non-negative
        return max(0, delay)

    def _sleep(self, seconds):
        """Sleep in small chunks to be responsive to stop/pause."""
        remaining = seconds
        while remaining > 0 and self._is_running:
            chunk = min(0.1, remaining)
            time.sleep(chunk)
            remaining -= chunk
            # Check for pause during delay
            while self._is_paused and self._is_running:
                time.sleep(0.1)

    def _press_keys(self, modifiers, key, count, base_delay):
        """Press key count times while holding modifiers, pausing between presses."""
        for n in range(count):
            if n > 0:
                self._sleep(self._key_delay(base_delay))
            if not self._is_running:
                return
            with self.keyboard.pressed(*modifiers):
                self.keyboard.tap(key)

    def run(self):
        try:
            # Convert WPM to delay per character (assuming 5 characters per word)
            # Typical typing speed: 5 characters per word
            # So delay per character = 60 seconds / (wpm * 5) seconds
            base_delay = self._base_delay(self.wpm)

            # Initial delay
            if self.start_delay > 0:
                # Emit starting status with remaining time (in seconds)
                remaining = self.start_delay
                while remaining > 0 and self._is_running:
                    # Sleep in small chunks to be responsive to stop
                    time.sleep(0.1)
                    remaining -= 0.1
                    # Emit status every 0.5 seconds to avoid too many updates
                    if int(remaining * 2) % 2 == 0:  # Every 0.5 seconds
                        self.status.emit(('starting', remaining))
                if not self._is_running:
                    self.status.emit(('stopped',))
                    return

            if not self._is_running:
                self.status.emit(('stopped',))
                return

            self.status.emit(('typing',))

            for i, action in enumerate(self.actions):
                if not self._is_running:
                    self.status.emit(('stopped',))
                    return

                # Wait if paused
                while self._is_paused and self._is_running:
                    time.sleep(0.1)

                kind = action[0]
                if kind == 'wait':
                    # {WAIT n}: pause for exactly n seconds without typing
                    delay = action[1]
                elif kind == 'keys':
                    # Special key or combo, e.g. {DOWN 3} or {CTRL+A}
                    _, modifiers, key, count = action
                    try:
                        self._press_keys(modifiers, key, count, base_delay)
                    except Exception as e:
                        self.error.emit(f"Error pressing key: {e}")
                        return
                    delay = self._key_delay(base_delay)
                else:
                    char = action[1]
                    delay = self._key_delay(base_delay, char)

                    # Type the character
                    try:
                        self.keyboard.type(char)
                    except Exception as e:
                        self.error.emit(f"Error typing character: {e}")
                        return

                # Update progress if enabled
                if self.show_progress:
                    self.progress.emit(i + 1)

                # Wait for the calculated delay in small chunks to be responsive to stop/pause
                self._sleep(delay)

            if self._is_running:
                self.status.emit(('finished',))
                self.finished.emit()
        except Exception as e:
            self.error.emit(f"Unexpected error: {e}")

    def stop(self):
        self._is_running = False
        self.wait()  # Wait for the thread to finish

    def pause(self):
        self._is_paused = True

    def resume(self):
        self._is_paused = False