"""Vult de database met voorbeeldgegevens.

Uitvoeren vanuit de hoofdmap van het project:
    python -m laptracker.seed_data

Tracks en auto's die al bestaan worden overgeslagen. Laps worden alleen
toegevoegd als de database nog geen laps bevat, zodat er geen dubbels komen.
"""

from laptracker.config import Settings
from laptracker.data_access.database import Database
from laptracker.services.lap_tracker_service import LapTrackerService

TRACKS = [
    ("Spa-Francorchamps", "Grand Prix", "België"),
    ("Monza", "Grand Prix", "Italië"),
    ("Nürburgring", "Grand Prix", "Duitsland"),
    ("Silverstone Circuit", "Grand Prix", "Verenigd Koninkrijk"),
    ("Circuit Zandvoort", "Grand Prix", "Nederland"),
    ("Suzuka", "Grand Prix", "Japan"),
]

CARS = [
    "Porsche 911 GT3 R (992)",
    "BMW M4 GT3",
    "Ferrari 296 GT3",
    "Mercedes-AMG GT3 2020",
    "McLaren 720S GT3 EVO",
    "Audi R8 LMS EVO II GT3",
]

# (track, auto, laptijd, datum, omstandigheden, notitie)
LAPS = [
    ("Spa-Francorchamps", "Porsche 911 GT3 R (992)", "2:18.412", "02/11/2026", "dry", "Eerste stint"),
    ("Spa-Francorchamps", "Porsche 911 GT3 R (992)", "2:17.655", "09/11/2026", "dry", "Betere lijn in Pouhon"),
    ("Spa-Francorchamps", "BMW M4 GT3", "2:17.981", "16/11/2026", "dry", ""),
    ("Spa-Francorchamps", "Ferrari 296 GT3", "2:26.304", "23/11/2026", "wet", "Regen vanaf ronde 3"),
    ("Monza", "Ferrari 296 GT3", "1:47.702", "04/11/2026", "dry", "Weinig downforce"),
    ("Monza", "Mercedes-AMG GT3 2020", "1:48.115", "05/11/2026", "dry", ""),
    ("Monza", "McLaren 720S GT3 EVO", "1:47.958", "18/11/2026", "dry", "Officiële race"),
    ("Nürburgring", "Audi R8 LMS EVO II GT3", "1:54.870", "07/11/2026", "dry", ""),
    ("Nürburgring", "BMW M4 GT3", "1:54.312", "14/11/2026", "dry", "Nieuwe setup"),
    ("Nürburgring", "Porsche 911 GT3 R (992)", "1:55.104", "21/11/2026", "dry", ""),
    ("Silverstone Circuit", "McLaren 720S GT3 EVO", "1:59.233", "10/11/2026", "dry", ""),
    ("Silverstone Circuit", "Mercedes-AMG GT3 2020", "1:58.876", "24/11/2026", "dry", "Maggotts-Becketts vlot"),
    ("Silverstone Circuit", "Mercedes-AMG GT3 2020", "2:07.540", "28/11/2026", "wet", ""),
    ("Circuit Zandvoort", "Porsche 911 GT3 R (992)", "1:35.811", "12/11/2026", "dry", ""),
    ("Circuit Zandvoort", "Ferrari 296 GT3", "1:35.402", "26/11/2026", "dry", "Arie Luyendyk-bocht vol"),
    ("Circuit Zandvoort", "BMW M4 GT3", "1:36.020", "30/11/2026", "dry", ""),
    ("Suzuka", "Audi R8 LMS EVO II GT3", "2:01.660", "19/11/2026", "dry", ""),
    ("Suzuka", "McLaren 720S GT3 EVO", "2:00.987", "01/12/2026", "dry", "Snelste sector 2"),
    ("Suzuka", "Porsche 911 GT3 R (992)", "2:01.245", "03/12/2026", "dry", ""),
]


def seed(service):
    for name, configuration, country in TRACKS:
        try:
            service.add_track(name, configuration, country)
        except ValueError:
            pass  # bestaat al

    for name in CARS:
        try:
            service.add_car(name)
        except ValueError:
            pass  # bestaat al

    if service.all_laps():
        print("De database bevat al laps: voorbeeldlaps worden overgeslagen.")
        return

    # Opzoektabellen naam -> id, met een dictionary (hoofdstuk 5)
    track_ids = {track.name: track.id for track in service.list_tracks()}
    car_ids = {car.name: car.id for car in service.list_cars()}

    for track_name, car_name, lap_time, date_text, conditions, notes in LAPS:
        service.add_lap(track_ids[track_name], car_ids[car_name],
                        lap_time, date_text, conditions, notes)
    print(f"{len(LAPS)} voorbeeldlaps toegevoegd.")


def main():
    settings = Settings()
    db = Database(settings.database_path)
    db.create_tables()
    seed(LapTrackerService(db))
    print(f"Voorbeelddata staat in {settings.database_path}")


if __name__ == "__main__":
    main()
