import importlib.util
import sys
import threading
from pathlib import Path
from typing import Optional, Tuple, Union

from sensor_interface import Direction, ISensor


# Folder of the adapted detection code. Its name is not a valid Python name,
# therefore it is loaded from the file path in _run().
TRACKING_DIR = (
    Path(__file__).resolve().parent
    / "CarDetector&Counter_Branch"
    / "Real-Time-Vehicle-Detection-Tracking-and-Counting-in-Python"
)
DEFAULT_VIDEO_PATH = 0      # 0 = default webcam (with several cameras 1, 2, ...)
DEFAULT_OUTPUT_PATH = None  # do not record an output video
Point = Tuple[int, int]     # (x, y) position in the camera picture, in pixels


class VehicleSensor(ISensor):
    """Runs vehicle detection and queues each detected crossing direction."""

    # video_path: camera number or video file, output_path: file for a recording (or None),
    # display: show the window "Vehicle Detection"
    def __init__(
        self,
        events: list,
        video_path: Union[str, Path, int] = DEFAULT_VIDEO_PATH,
        output_path: Optional[Union[str, Path]] = DEFAULT_OUTPUT_PATH,
        display: bool = True,
    ):
        super().__init__(events)
        self.video_path = video_path
        self.output_path = Path(output_path) if output_path is not None else None
        self.display = display
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

    # Start the detection in its own thread and return immediately.
    def start(self):
        if self._thread is not None and self._thread.is_alive():
            raise RuntimeError("Vehicle sensor is already running")
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    # Ask the detector to stop and wait until the thread has released the camera.
    def stop(self):
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join()
            self._thread = None

    # Decides if a car crossed the counting line between two pictures.
    # previous/current: centre of the car frame in the last and in the current picture.
    # The line is vertical at x = line_x, from y = line_top to y = line_bottom
    # (y grows downwards). The detector passes the values scaled to the picture size.
    # Returns Direction.IN, Direction.OUT or None (no crossing).
    @staticmethod
    def _crossing_direction(
        previous: Point,
        current: Point,
        line_x: int = 750,
        line_top: int = 200,
        line_bottom: int = 700,
    ) -> Optional[Direction]:
        # no horizontal movement: the line cannot be crossed (and no division by 0 below)
        if current[0] == previous[0]:
            return None
        if previous[0] < line_x <= current[0]:
            direction = Direction.OUT   # left -> right: car leaves
        elif previous[0] > line_x >= current[0]:
            direction = Direction.IN    # right -> left: car enters
        else:
            return None

        # linear interpolation: y position where the path of the car meets x = line_x
        crossing_y = previous[1] + (
            (current[1] - previous[1]) * (line_x - previous[0])
            / (current[0] - previous[0])
        )
        # count only if this point lies on the line segment
        return direction if line_top <= crossing_y <= line_bottom else None

    # Runs inside the thread: loads the detector and puts every crossing into the event list.
    def _run(self):
        # the detector imports the package deep_sort from its own folder
        if str(TRACKING_DIR) not in sys.path:
            sys.path.insert(0, str(TRACKING_DIR))

        # load the module from its file path (the heavy libraries are only imported later)
        module_path = TRACKING_DIR / "object_detection_tracking.py"
        spec = importlib.util.spec_from_file_location(
            "parkingcounter_object_detection_tracking", module_path
        )
        if spec is None or spec.loader is None:
            raise ImportError("Could not load detector module from {}".format(module_path))
        detector = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(detector)

        # detect_crossings() is a generator: the loop receives one direction per crossing
        # and ends when the video ends or the stop flag is set
        for direction in detector.detect_crossings(
            self._crossing_direction,
            self.video_path,
            output_path=self.output_path,
            stop_event=self._stop_event,
            display=self.display,
        ):
            self.events.append(direction)