"""Domeinklasse Lap."""

from dataclasses import dataclass, field
from datetime import date

from laptracker.utils.time_format import format_lap_time


@dataclass
class Lap:
    track_id: int
    car_id: int
    lap_ms: int
    driven_on: date = field(default_factory=date.today)
    conditions: str = "dry"
    notes: str = ""
    id: int | None = None

    def __post_init__(self):
        if self.lap_ms <= 0:
            raise ValueError("Laptijd moet groter zijn dan 0.")
        # Een datum uit de database komt binnen als tekst 'YYYY-MM-DD'
        if isinstance(self.driven_on, str):
            self.driven_on = date.fromisoformat(self.driven_on)

    @classmethod
    def from_row(cls, row):
        """Maakt een Lap van een databaserij
        (id, track_id, car_id, lap_ms, driven_on, conditions, notes)."""
        lap_id, track_id, car_id, lap_ms, driven_on, conditions, notes = row
        return cls(track_id, car_id, lap_ms, driven_on, conditions, notes, lap_id)

    def lap_time(self):
        """Laptijd als tekst, bv. '2:17.452'."""
        return format_lap_time(self.lap_ms)

    def __str__(self):
        return f"{self.lap_time()} op {self.driven_on:%d/%m/%Y} ({self.conditions})"
