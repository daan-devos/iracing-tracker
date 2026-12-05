"""Data Access-laag: alle SQL voor de tabel tracks."""

import sqlite3

from laptracker.domain import Track


class TrackRepository:
    """Opslaan en opvragen van tracks in de database."""

    def __init__(self, db):
        self.db = db

    def add(self, track):
        """Voegt een track toe en geeft hem terug met zijn nieuwe id."""
        try:
            track_id, _ = self.db.execute(
                """
                INSERT INTO tracks (name, configuration, country)
                VALUES (?, ?, ?)
                """,
                (track.name, track.configuration, track.country),
            )
        except sqlite3.IntegrityError:
            raise ValueError(f"De track '{track.full_name()}' bestaat al.")
        track.id = track_id
        return track

    def get_all(self):
        """Geeft een lijst met alle tracks, alfabetisch gesorteerd."""
        rows = self.db.fetch_all(
            """
            SELECT id, name, configuration, country
            FROM tracks
            ORDER BY name, configuration
            """
        )
        return [Track.from_row(row) for row in rows]

    def get_by_id(self, track_id):
        """Geeft de track met dit id, of None als die niet bestaat."""
        row = self.db.fetch_one(
            "SELECT id, name, configuration, country FROM tracks WHERE id = ?",
            (track_id,),
        )
        if row is None:
            return None
        return Track.from_row(row)
