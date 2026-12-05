"""Data Access-laag: verbinding met de SQLite-database en de tabellen."""

import os
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS tracks (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    configuration TEXT NOT NULL DEFAULT '',
    country       TEXT NOT NULL DEFAULT '',
    UNIQUE (name, configuration)
);

CREATE TABLE IF NOT EXISTS cars (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT NOT NULL UNIQUE,
    car_class TEXT NOT NULL DEFAULT 'GT3'
);

CREATE TABLE IF NOT EXISTS laps (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    track_id   INTEGER NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
    car_id     INTEGER NOT NULL REFERENCES cars(id) ON DELETE CASCADE,
    lap_ms     INTEGER NOT NULL CHECK (lap_ms > 0),
    driven_on  TEXT NOT NULL,
    conditions TEXT NOT NULL DEFAULT 'dry',
    notes      TEXT NOT NULL DEFAULT ''
);
"""


class Database:
    """Opent per opdracht een verbinding, voert de query uit en sluit weer."""

    def __init__(self, db_path):
        self.db_path = db_path
        # Map van de database aanmaken als die nog niet bestaat
        folder = os.path.dirname(db_path)
        if folder:
            os.makedirs(folder, exist_ok=True)

    def connect(self):
        dbconnectie = sqlite3.connect(self.db_path)
        # SQLite controleert foreign keys pas als je dit per verbinding aanzet
        dbconnectie.execute("PRAGMA foreign_keys = ON")
        return dbconnectie

    def create_tables(self):
        """Maakt de tabellen aan als ze nog niet bestaan."""
        dbconnectie = self.connect()
        try:
            dbconnectie.executescript(SCHEMA)
            dbconnectie.commit()
        finally:
            dbconnectie.close()

    def execute(self, query, parameters=()):
        """Voert een INSERT, UPDATE of DELETE uit.

        Geeft een tuple (lastrowid, rowcount) terug: het id van een nieuwe
        rij en het aantal gewijzigde rijen.
        """
        dbconnectie = self.connect()
        try:
            cursor = dbconnectie.cursor()
            cursor.execute(query, parameters)
            dbconnectie.commit()
            return cursor.lastrowid, cursor.rowcount
        finally:
            dbconnectie.close()

    def fetch_all(self, query, parameters=()):
        """Voert een SELECT uit en geeft alle rijen terug (lijst van tuples)."""
        dbconnectie = self.connect()
        try:
            cursor = dbconnectie.cursor()
            cursor.execute(query, parameters)
            return cursor.fetchall()
        finally:
            dbconnectie.close()

    def fetch_one(self, query, parameters=()):
        """Voert een SELECT uit en geeft één rij terug (of None)."""
        dbconnectie = self.connect()
        try:
            cursor = dbconnectie.cursor()
            cursor.execute(query, parameters)
            return cursor.fetchone()
        finally:
            dbconnectie.close()

    def table_names(self):
        """Lijst met de namen van alle tabellen (handig om te testen)."""
        rows = self.fetch_all(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' "
            "ORDER BY name"
        )
        return [row[0] for row in rows]
