"""Service-laag: de logica van de applicatie.

De service controleert de invoer, zet tekst om naar de juiste types en
gebruikt de repositories om gegevens op te slaan of op te vragen.
De UI-laag praat alleen met deze service, nooit rechtstreeks met de database.
"""

from datetime import date, datetime

from laptracker.data_access.car_repository import CarRepository
from laptracker.data_access.lap_repository import LapRepository
from laptracker.data_access.track_repository import TrackRepository
from laptracker.domain import Car, Lap, Track
from laptracker.utils.time_format import parse_lap_time

CONDITIONS = ("dry", "wet")
DATE_FORMAT = "%d/%m/%Y"


def parse_date(text):
    """Zet 'dd/mm/jjjj' om naar een date. Lege tekst wordt vandaag."""
    text = text.strip()
    if not text:
        return date.today()
    try:
        driven_on = datetime.strptime(text, DATE_FORMAT).date()
    except ValueError:
        raise ValueError(f"Ongeldige datum '{text}'. Gebruik dd/mm/jjjj.")
    if driven_on > date.today():
        raise ValueError("De datum mag niet in de toekomst liggen.")
    return driven_on


def check_conditions(text):
    """Controleert de omstandigheden. Lege tekst wordt 'dry'."""
    text = text.strip().lower() or "dry"
    if text not in CONDITIONS:
        raise ValueError(f"Kies een van: {', '.join(CONDITIONS)}.")
    return text


class LapTrackerService:
    def __init__(self, db):
        self.tracks = TrackRepository(db)
        self.cars = CarRepository(db)
        self.laps = LapRepository(db)

    # ---------- Tracks ----------

    def add_track(self, name, configuration="", country=""):
        name = name.strip()
        if not name:
            raise ValueError("De naam van de track mag niet leeg zijn.")
        track = Track(name, configuration.strip(), country.strip())
        return self.tracks.add(track)

    def list_tracks(self):
        return self.tracks.get_all()

    def get_track(self, track_id):
        track = self.tracks.get_by_id(track_id)
        if track is None:
            raise ValueError(f"Er bestaat geen track met id {track_id}.")
        return track

    # ---------- Auto's ----------

    def add_car(self, name, car_class="GT3"):
        name = name.strip()
        if not name:
            raise ValueError("De naam van de auto mag niet leeg zijn.")
        car = Car(name, car_class.strip() or "GT3")
        return self.cars.add(car)

    def list_cars(self):
        return self.cars.get_all()

    def get_car(self, car_id):
        car = self.cars.get_by_id(car_id)
        if car is None:
            raise ValueError(f"Er bestaat geen auto met id {car_id}.")
        return car

    # ---------- Laps ----------

    def add_lap(self, track_id, car_id, lap_time_text, date_text="",
                conditions="", notes=""):
        """Voegt een laptijd toe.

        Geeft een tuple (lap, is_record) terug. is_record is True als dit de
        snelste lap ooit op deze track is.
        """
        # Bestaan de track en de auto? (geeft anders een ValueError)
        self.get_track(track_id)
        self.get_car(car_id)

        lap = Lap(
            track_id,
            car_id,
            parse_lap_time(lap_time_text),
            parse_date(date_text),
            check_conditions(conditions),
            notes.strip(),
        )

        previous_best = self.laps.get_fastest_time(track_id)
        is_record = previous_best is None or lap.lap_ms < previous_best

        self.laps.add(lap)
        return lap, is_record

    def laps_for_track(self, track_id):
        """Alle laps op een track als lijst van (Track, Car, Lap), snelste eerst."""
        self.get_track(track_id)
        return self.laps.get_by_track(track_id)

    def fastest_per_track(self):
        """De snelste lap per track als lijst van (Track, Car, Lap)."""
        return self.laps.get_fastest_per_track()

    def all_laps(self):
        """Alle laps als lijst van (Track, Car, Lap)."""
        return self.laps.get_all_details()

    def get_lap(self, lap_id):
        lap = self.laps.get_by_id(lap_id)
        if lap is None:
            raise ValueError(f"Er bestaat geen lap met id {lap_id}.")
        return lap

    def update_lap(self, lap_id, lap_time_text="", date_text="",
                   conditions="", notes=None):
        """Wijzigt een lap. Lege tekst (of None bij notes) = niet wijzigen."""
        lap = self.get_lap(lap_id)

        if lap_time_text.strip():
            lap.lap_ms = parse_lap_time(lap_time_text)
        if date_text.strip():
            lap.driven_on = parse_date(date_text)
        if conditions.strip():
            lap.conditions = check_conditions(conditions)
        if notes is not None:
            lap.notes = notes.strip()

        self.laps.update(lap)
        return lap

    def delete_lap(self, lap_id):
        if not self.laps.delete(lap_id):
            raise ValueError(f"Er bestaat geen lap met id {lap_id}.")
