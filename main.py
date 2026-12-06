"""Startpunt van de iRacing Lap Tracker."""

from laptracker.config import Settings
from laptracker.data_access.database import Database
from laptracker.services.lap_tracker_service import LapTrackerService
from laptracker.services.report_service import ReportService
from laptracker.ui.menu import Menu


def main():
    try:
        settings = Settings()
    except (FileNotFoundError, ValueError) as error:
        print(error)
        return

    db = Database(settings.database_path)
    db.create_tables()

    service = LapTrackerService(db)
    report_service = ReportService(service, settings.export_folder)
    menu = Menu(service, report_service)
    try:
        menu.run()
    except (KeyboardInterrupt, EOFError):
        print("\nProgramma gestopt.")


if __name__ == "__main__":
    main()
