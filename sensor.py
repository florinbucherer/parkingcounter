import random
import threading
import time

from sensor_interface import ISensor, Direction


class Sensor(ISensor):
    """Emits random IN/OUT events. For developing without a camera."""

    # _running is a thread-safe flag that keeps the loop alive
    def __init__(self, events: list):
        super().__init__(events)
        self._running = threading.Event()
        self._thread = None

    # Run the loop in a background thread, so start() returns immediately.
    def start(self):
        self._running.set()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    # Clear the flag and wait for the thread to end (up to about 2 s because of the sleep).
    def stop(self):
        self._running.clear()
        if self._thread:
            self._thread.join()

    # Every 0.5 to 2 seconds a random car drives in or out.
    def _loop(self):
        while self._running.is_set():
            time.sleep(random.uniform(0.5, 2.0))
            self.events.append(random.choice([Direction.IN, Direction.OUT]))