import threading

from ui_interface import IUI


class ConsoleUI(IUI):
    """Prints the result to the console.

    At start it asks for the capacity and for the cars already inside.
    Afterwards: type a number (e.g. 60) and press Enter to change the
    capacity, or type q to quit the program.
    """

    # _last remembers what was printed last
    def __init__(self, values: dict):
        super().__init__(values)
        self._last = None

    # Ask for the start values, then read further input in a background thread.
    def start(self):
        # the defaults in the questions are the current numbers of the counter
        capacity = self._ask("Number of parking spaces", self.values["capacity"], minimum=1)
        self.values["capacity"] = capacity
        self.values["occupied"] = self._ask(
            "Spaces already occupied",
            min(self.values["occupied"], capacity),
            minimum=0,
            maximum=capacity,
        )
        print("Type a number to change the capacity, or q to quit.")
        threading.Thread(target=self._read_input, daemon=True).start()

    def _ask(self, prompt: str, default: int, minimum: int, maximum: int = None) -> int:
        """Ask until a valid whole number is entered. Enter alone keeps the default."""
        while True:
            try:
                text = input(f"{prompt} [{default}]: ").strip()
            except EOFError:
                return default           # no input possible: keep the default
            if text == "":
                return default
            value = self._parse(text, minimum)
            if value is not None and (maximum is None or value <= maximum):
                return value
            if maximum is None:
                print(f"Please enter a whole number of at least {minimum}.")
            else:
                print(f"Please enter a whole number from {minimum} to {maximum}.")

    @staticmethod
    def _parse(text: str, minimum: int):
        """Return the number as int, or None if it is not a whole number >= minimum."""
        try:
            value = int(text)
        except ValueError:
            return None
        return value if value >= minimum else None

    # Print one line, but only if occupied, free or capacity changed.
    def show(self, occupied: int, free: int):
        capacity = self.values["capacity"]
        state = (occupied, free, capacity)
        if state == self._last:          # only print when something changed
            return
        self._last = state
        full = "  -> FULL" if free == 0 else ""
        print(f"Free: {free:3d} | Occupied: {occupied:3d} / {capacity}{full}")

    # Runs in its own thread: a number changes the capacity, q/quit/exit ends the program.
    def _read_input(self):
        while True:
            try:
                text = input()
            except EOFError:
                return
            if text.strip().lower() in ("q", "quit", "exit"):
                self.running = False
                return
            value = self._parse(text, 1)
            if value is None:
                print("Please enter a positive whole number, or q to quit.")
            else:
                self.values["capacity"] = value