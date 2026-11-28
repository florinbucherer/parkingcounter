from abc import ABC, abstractmethod
from enum import Enum


# Direction of a car. The value is added directly to the number of occupied lots.
class Direction(Enum):
    IN = 1      # car drives into the parking area
    OUT = -1    # car drives out of the parking area


class ISensor(ABC):
    """Interface (superclass) for every sensor.

    A sensor appends a Direction event to the list it is given
    whenever a car passes. How it detects the car is its own business.
    """

    # events: list owned by main. The sensor only appends, main removes.
    def __init__(self, events: list):
        self.events = events

    @abstractmethod
    def start(self):
        """Start detecting. Must return immediately (run a thread inside if needed)."""

    @abstractmethod
    def stop(self):
        """Stop detecting and clean up."""