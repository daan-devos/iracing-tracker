from laptracker.config import Settings
from laptracker.data_access.database import Database
from laptracker.domain import Car, Lap, Track
from laptracker.utils.time_format import parse_lap_time


def main():
    settings = Settings()
    print(settings)

    db = Database(settings.database_path)
    db.create_tables()
    print("Tabellen:", ", ".join(db.table_names()))

    # Tijdelijke test van de domeinklassen (wordt later vervangen door het menu)
    track = Track("Spa-Francorchamps", "Grand Prix", "België")
    car = Car("Porsche 911 GT3 R (992)")
    lap = Lap(track_id=1, car_id=1, lap_ms=parse_lap_time("2:17.452"))
    print(track)
    print(car)
    print(lap)


if __name__ == "__main__":
    main()
