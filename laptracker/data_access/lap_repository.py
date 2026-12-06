"""Data Access-laag: alle SQL voor de tabel laps."""

from laptracker.domain import Car, Lap, Track

# Gemeenschappelijk begin van de queries die een lap samen met zijn track
# en auto ophalen. De kolomvolgorde is belangrijk voor _split_row().
SELECT_LAP_DETAILS = """
    SELECT t.id, t.name, t.configuration, t.country,
           c.id, c.name, c.car_class,
           l.id, l.track_id, l.car_id, l.lap_ms, l.driven_on,
           l.conditions, l.notes
    FROM laps l
    JOIN tracks t ON t.id = l.track_id
    JOIN cars c ON c.id = l.car_id
"""


def _split_row(row):
    """Splitst een rij uit SELECT_LAP_DETAILS in (Track, Car, Lap)."""
    track = Track.from_row(row[0:4])
    car = Car.from_row(row[4:7])
    lap = Lap.from_row(row[7:14])
    return track, car, lap


class LapRepository:
    """Opslaan en opvragen van laptijden in de database."""

    def __init__(self, db):
        self.db = db

    def add(self, lap):
        """Voegt een lap toe en geeft hem terug met zijn nieuwe id."""
        lap_id, _ = self.db.execute(
            """
            INSERT INTO laps (track_id, car_id, lap_ms, driven_on, conditions, notes)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                lap.track_id,
                lap.car_id,
                lap.lap_ms,
                lap.driven_on.isoformat(),   # datum als tekst 'YYYY-MM-DD'
                lap.conditions,
                lap.notes,
            ),
        )
        lap.id = lap_id
        return lap

    def get_by_id(self, lap_id):
        """Geeft de lap met dit id, of None als die niet bestaat."""
        row = self.db.fetch_one(
            """
            SELECT id, track_id, car_id, lap_ms, driven_on, conditions, notes
            FROM laps
            WHERE id = ?
            """,
            (lap_id,),
        )
        if row is None:
            return None
        return Lap.from_row(row)

    def get_by_track(self, track_id):
        """Alle laps op één track, snelste eerst, als lijst van (Track, Car, Lap)."""
        rows = self.db.fetch_all(
            SELECT_LAP_DETAILS + " WHERE l.track_id = ? ORDER BY l.lap_ms",
            (track_id,),
        )
        return [_split_row(row) for row in rows]

    def get_all_details(self):
        """Alle laps, gesorteerd per track en dan op tijd, als (Track, Car, Lap)."""
        rows = self.db.fetch_all(
            SELECT_LAP_DETAILS
            + " ORDER BY t.name, t.configuration, l.lap_ms"
        )
        return [_split_row(row) for row in rows]

    def get_fastest_per_track(self):
        """De snelste lap per track, als lijst van (Track, Car, Lap).

        De subquery zoekt per track de kleinste laptijd. Rijden twee laps
        exact dezelfde snelste tijd, dan worden ze allebei getoond.
        """
        rows = self.db.fetch_all(
            SELECT_LAP_DETAILS
            + """
            WHERE l.lap_ms = (
                SELECT MIN(l2.lap_ms)
                FROM laps l2
                WHERE l2.track_id = l.track_id
            )
            ORDER BY t.name, t.configuration
            """
        )
        return [_split_row(row) for row in rows]

    def get_fastest_time(self, track_id):
        """Snelste laptijd in ms op een track, of None als er nog geen is."""
        row = self.db.fetch_one(
            "SELECT MIN(lap_ms) FROM laps WHERE track_id = ?",
            (track_id,),
        )
        return row[0]

    def update(self, lap):
        """Slaat de gewijzigde gegevens van een bestaande lap op."""
        _, rowcount = self.db.execute(
            """
            UPDATE laps
            SET lap_ms = ?, driven_on = ?, conditions = ?, notes = ?
            WHERE id = ?
            """,
            (
                lap.lap_ms,
                lap.driven_on.isoformat(),
                lap.conditions,
                lap.notes,
                lap.id,
            ),
        )
        return rowcount == 1

    def delete(self, lap_id):
        """Verwijdert een lap. Geeft True als er een rij verwijderd werd."""
        _, rowcount = self.db.execute("DELETE FROM laps WHERE id = ?", (lap_id,))
        return rowcount == 1
