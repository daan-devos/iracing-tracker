"""Domeinklasse Track."""

from dataclasses import dataclass


@dataclass
class Track:
    name: str
    configuration: str = ""
    country: str = ""
    id: int | None = None

    @classmethod
    def from_row(cls, row):
        """Maakt een Track van een databaserij (id, name, configuration, country)."""
        track_id, name, configuration, country = row
        return cls(name, configuration, country, track_id)

    def full_name(self):
        if self.configuration:
            return f"{self.name} - {self.configuration}"
        return self.name

    def __str__(self):
        if self.country:
            return f"{self.full_name()} ({self.country})"
        return self.full_name()
