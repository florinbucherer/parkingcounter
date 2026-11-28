from datetime import datetime

from ui_interface import IUI


class LogUI(IUI):
    """Independent second UI: writes every change of the parking lot to a text file.

    It knows nothing about other UIs, the sensor or the counter. It only gets the numbers
    through show() and writes a line directly, no own thread needed because a short line is written very fast.
    The dictionary of the counter and the file are given when the instance is created, e.g. LogUI(counter.values, "parkingcounter.log").
    It is added to the program by putting it into the list UIs in main.py and removed by taking it out.

    One line per change:  time | event | free lots | occupied lots
    """

    def __init__(self, values, log_file):
        super().__init__(values)
        self.log_file = log_file   # path of the text file, given by the one who creates the LogUI
        self._last = None          # (occupied, free) from the last call of show()

    def start(self):
        pass   # nothing to start, the file is opened whenever a line is written

    # Compare with the last call and write a line only if the occupied number changed.
    # A change of the capacity alone is not logged, and an IN and an OUT between two
    # calls cancel each other out.
    def show(self, occupied, free):
        if self._last is None:
            self._log("Start", occupied, free)
        elif occupied > self._last[0]:
            cars = occupied - self._last[0]
            self._log("Car in" if cars == 1 else f"{cars} cars in", occupied, free)
        elif occupied < self._last[0]:
            cars = self._last[0] - occupied
            self._log("Car out" if cars == 1 else f"{cars} cars out", occupied, free)
        self._last = (occupied, free)

    # Write the final line, only once and only if something was logged before.
    def stop(self):
        if self._last is not None:
            self._log("Stop", *self._last)
            self._last = None

    # Append one line with time stamp to the log file.
    def _log(self, event, occupied, free):
        time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.log_file, "a", encoding="utf-8") as file:   # "a" = append, old lines stay
            file.write(f"{time_now} | {event:<12} | Free: {free:3d} | Occupied: {occupied:3d}\n")