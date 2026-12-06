"""UI-laag: het menu in de terminal.

Deze laag vraagt gegevens aan de gebruiker met input(), roept de service op
en toont het resultaat. Er staat hier geen SQL en geen businesslogica.
"""

from laptracker.services.lap_tracker_service import DATE_FORMAT
from laptracker.services.report_service import FORMATS


def ask_text(question, default=""):
    """Vraagt tekst. Bij Enter zonder invoer wordt de default gebruikt."""
    if default:
        answer = input(f"{question} [{default}]: ").strip()
        return answer or default
    return input(f"{question}: ").strip()


def ask_int(question):
    """Blijft vragen tot de gebruiker een geheel getal invoert."""
    while True:
        answer = input(f"{question}: ").strip()
        try:
            return int(answer)
        except ValueError:
            print("Geef een getal in.")


def ask_yes_no(question):
    answer = input(f"{question} (j/n): ").strip().lower()
    return answer in ("j", "ja", "y", "yes")


def print_title(title):
    print()
    print(title)
    print("-" * len(title))


def print_lap_table(results, show_track=True):
    """Toont een lijst van (Track, Car, Lap) als tabel."""
    if not results:
        print("Nog geen laps gevonden.")
        return

    header = f"{'ID':>4}  "
    if show_track:
        header += f"{'Track':<35}"
    header += f"{'Auto':<32}{'Tijd':>10}  {'Datum':<10}  {'Omst.':<5}  Notitie"
    print(header)
    print("-" * len(header))

    for track, car, lap in results:
        line = f"{lap.id:>4}  "
        if show_track:
            line += f"{track.full_name()[:34]:<35}"
        line += (
            f"{car.name[:31]:<32}{lap.lap_time():>10}  "
            f"{lap.driven_on.strftime(DATE_FORMAT):<10}  "
            f"{lap.conditions:<5}  {lap.notes}"
        )
        print(line)


class Menu:
    """Hoofdmenu van de applicatie."""

    def __init__(self, service, report_service):
        self.service = service
        self.report_service = report_service
        # Menukeuze -> (omschrijving, methode)
        self.options = {
            "1": ("Snelste lap per track", self.show_fastest_per_track),
            "2": ("Alle laps van een track", self.show_laps_for_track),
            "3": ("Laptijd toevoegen", self.add_lap),
            "4": ("Track toevoegen", self.add_track),
            "5": ("Auto toevoegen", self.add_car),
            "6": ("Tracks en auto's bekijken", self.show_tracks_and_cars),
            "7": ("Laptijd wijzigen", self.update_lap),
            "8": ("Laptijd verwijderen", self.delete_lap),
            "9": ("Rapport exporteren (CSV/Excel)", self.export_report),
        }

    def run(self):
        print("=== iRacing Lap Tracker ===")
        while True:
            print()
            for key, (description, _) in self.options.items():
                print(f"  {key}. {description}")
            print("  0. Stoppen")

            choice = input("Keuze: ").strip()
            if choice == "0":
                print("Tot de volgende race!")
                break

            if choice not in self.options:
                print("Ongeldige keuze, probeer opnieuw.")
                continue

            _, action = self.options[choice]
            try:
                action()
            except ValueError as error:
                # Fouten uit de service tonen we als nette melding
                print(f"Fout: {error}")

    # ---------- Kiezen van track en auto ----------

    def choose_track(self):
        tracks = self.service.list_tracks()
        if not tracks:
            raise ValueError("Er zijn nog geen tracks. Voeg eerst een track toe.")
        print_title("Tracks")
        for track in tracks:
            print(f"{track.id:>4}. {track}")
        return self.service.get_track(ask_int("Id van de track"))

    def choose_car(self):
        cars = self.service.list_cars()
        if not cars:
            raise ValueError("Er zijn nog geen auto's. Voeg eerst een auto toe.")
        print_title("Auto's")
        for car in cars:
            print(f"{car.id:>4}. {car}")
        return self.service.get_car(ask_int("Id van de auto"))

    # ---------- Menukeuzes ----------

    def show_fastest_per_track(self):
        print_title("Snelste lap per track")
        print_lap_table(self.service.fastest_per_track())

    def show_laps_for_track(self):
        track = self.choose_track()
        print_title(f"Laps op {track.full_name()}")
        print_lap_table(self.service.laps_for_track(track.id), show_track=False)

    def add_lap(self):
        track = self.choose_track()
        car = self.choose_car()
        print_title("Nieuwe laptijd")
        lap_time = ask_text("Laptijd (m:ss.mmm, bv. 2:17.452)")
        date_text = ask_text("Datum (dd/mm/jjjj, Enter = vandaag)")
        conditions = ask_text("Omstandigheden (dry/wet)", "dry")
        notes = ask_text("Notitie (optioneel)")

        lap, is_record = self.service.add_lap(
            track.id, car.id, lap_time, date_text, conditions, notes
        )
        print(f"Opgeslagen: {lap.lap_time()} op {track.full_name()} met {car.name}.")
        if is_record:
            print("Nieuw trackrecord!")

    def choose_lap(self):
        """Toont de laps van een gekozen track en laat er één kiezen."""
        track = self.choose_track()
        results = self.service.laps_for_track(track.id)
        print_title(f"Laps op {track.full_name()}")
        print_lap_table(results, show_track=False)
        if not results:
            raise ValueError("Op deze track zijn nog geen laps.")
        lap = self.service.get_lap(ask_int("Id van de lap"))
        if lap.track_id != track.id:
            raise ValueError(f"Lap {lap.id} hoort niet bij deze track.")
        return lap

    def update_lap(self):
        lap = self.choose_lap()
        print_title(f"Lap {lap.id} wijzigen (Enter = niet wijzigen)")
        lap_time = ask_text("Laptijd", lap.lap_time())
        date_text = ask_text("Datum", lap.driven_on.strftime(DATE_FORMAT))
        conditions = ask_text("Omstandigheden (dry/wet)", lap.conditions)
        notes = ask_text("Notitie", lap.notes)

        lap = self.service.update_lap(lap.id, lap_time, date_text, conditions, notes)
        print(f"Lap {lap.id} gewijzigd: {lap}")

    def delete_lap(self):
        lap = self.choose_lap()
        if ask_yes_no(f"Lap {lap.id} ({lap.lap_time()}) echt verwijderen?"):
            self.service.delete_lap(lap.id)
            print(f"Lap {lap.id} verwijderd.")
        else:
            print("Niets verwijderd.")

    def add_track(self):
        print_title("Nieuwe track")
        name = ask_text("Naam (bv. Spa-Francorchamps)")
        configuration = ask_text("Configuratie (bv. Grand Prix, optioneel)")
        country = ask_text("Land (optioneel)")
        track = self.service.add_track(name, configuration, country)
        print(f"Track toegevoegd met id {track.id}: {track}")

    def add_car(self):
        print_title("Nieuwe auto")
        name = ask_text("Naam (bv. Porsche 911 GT3 R (992))")
        car_class = ask_text("Klasse", "GT3")
        car = self.service.add_car(name, car_class)
        print(f"Auto toegevoegd met id {car.id}: {car}")

    def show_tracks_and_cars(self):
        print_title("Tracks")
        for track in self.service.list_tracks():
            print(f"{track.id:>4}. {track}")
        print_title("Auto's")
        for car in self.service.list_cars():
            print(f"{car.id:>4}. {car}")

    def export_report(self):
        print_title("Rapport exporteren")
        print("  1. Snelste lap per track")
        print("  2. Alle laps (Excel: met extra blad 'Statistieken')")
        report = ask_text("Welk rapport", "1")
        file_format = ask_text(f"Formaat ({'/'.join(FORMATS)})", "xlsx").lower()

        if report == "1":
            path = self.report_service.export_fastest_per_track(file_format)
        elif report == "2":
            path = self.report_service.export_all_laps(file_format)
        else:
            raise ValueError("Kies 1 of 2.")
        print(f"Rapport opgeslagen: {path}")
