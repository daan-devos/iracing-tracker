"""Domeinklasse Car."""

from dataclasses import dataclass


@dataclass
class Car:
    name: str
    car_class: str = "GT3"
    id: int | None = None

    @classmethod
    def from_row(cls, row):
        """Maakt een Car van een databaserij (id, name, car_class)."""
        car_id, name, car_class = row
        return cls(name, car_class, car_id)

    def __str__(self):
        return f"{self.name} [{self.car_class}]"
