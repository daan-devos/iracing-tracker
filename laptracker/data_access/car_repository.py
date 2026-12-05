"""Data Access-laag: alle SQL voor de tabel cars."""

import sqlite3

from laptracker.domain import Car


class CarRepository:
    """Opslaan en opvragen van auto's in de database."""

    def __init__(self, db):
        self.db = db

    def add(self, car):
        """Voegt een auto toe en geeft hem terug met zijn nieuwe id."""
        try:
            car_id, _ = self.db.execute(
                "INSERT INTO cars (name, car_class) VALUES (?, ?)",
                (car.name, car.car_class),
            )
        except sqlite3.IntegrityError:
            raise ValueError(f"De auto '{car.name}' bestaat al.")
        car.id = car_id
        return car

    def get_all(self):
        """Geeft een lijst met alle auto's, alfabetisch gesorteerd."""
        rows = self.db.fetch_all(
            "SELECT id, name, car_class FROM cars ORDER BY name"
        )
        return [Car.from_row(row) for row in rows]

    def get_by_id(self, car_id):
        """Geeft de auto met dit id, of None als die niet bestaat."""
        row = self.db.fetch_one(
            "SELECT id, name, car_class FROM cars WHERE id = ?",
            (car_id,),
        )
        if row is None:
            return None
        return Car.from_row(row)
