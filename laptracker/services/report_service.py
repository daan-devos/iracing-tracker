"""Service-laag: rapporten exporteren naar CSV of Excel met pandas."""

import os
from datetime import datetime

import pandas as pd

from laptracker.services.lap_tracker_service import DATE_FORMAT

FORMATS = ("csv", "xlsx")


def results_to_dataframe(results):
    """Zet een lijst van (Track, Car, Lap) om naar een pandas DataFrame."""
    rows = []
    for track, car, lap in results:
        rows.append({
            "Track": track.name,
            "Configuratie": track.configuration,
            "Land": track.country,
            "Auto": car.name,
            "Klasse": car.car_class,
            "Laptijd": lap.lap_time(),
            "Laptijd (s)": lap.lap_ms / 1000,
            "Datum": lap.driven_on.strftime(DATE_FORMAT),
            "Omstandigheden": lap.conditions,
            "Notitie": lap.notes,
        })
    return pd.DataFrame(rows)


def statistics_per_track(df):
    """Per track: aantal laps, snelste, gemiddelde en traagste tijd (in s)."""
    stats = (
        df.groupby(["Track", "Configuratie"])["Laptijd (s)"]
        .agg(["count", "min", "mean", "max"])
        .round(3)
        .reset_index()
    )
    stats.columns = ["Track", "Configuratie", "Aantal laps",
                     "Snelste (s)", "Gemiddelde (s)", "Traagste (s)"]
    return stats


class ReportService:
    def __init__(self, lap_tracker_service, export_folder):
        self.service = lap_tracker_service
        self.export_folder = export_folder

    def _file_path(self, name, file_format):
        """Pad voor een nieuw rapport, bv. exports/snelste_laps_20261206_1430.csv"""
        os.makedirs(self.export_folder, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return os.path.join(self.export_folder, f"{name}_{timestamp}.{file_format}")

    def _save(self, df, name, file_format, extra_sheets=None):
        if file_format not in FORMATS:
            raise ValueError(f"Kies een van: {', '.join(FORMATS)}.")
        if df.empty:
            raise ValueError("Er zijn nog geen laps om te exporteren.")

        path = self._file_path(name, file_format)
        if file_format == "csv":
            # ; en utf-8-sig zodat Excel (Belgische instellingen) het juist opent
            df.to_csv(path, sep=";", decimal=",", index=False, encoding="utf-8-sig")
        else:
            with pd.ExcelWriter(path) as writer:
                df.to_excel(writer, sheet_name="Laps", index=False)
                for sheet_name, sheet_df in (extra_sheets or {}).items():
                    sheet_df.to_excel(writer, sheet_name=sheet_name, index=False)
        return path

    def export_fastest_per_track(self, file_format):
        df = results_to_dataframe(self.service.fastest_per_track())
        return self._save(df, "snelste_laps", file_format)

    def export_all_laps(self, file_format):
        """Alle laps. In Excel komt er een extra blad met statistieken per track."""
        df = results_to_dataframe(self.service.all_laps())
        extra_sheets = None
        if not df.empty:
            extra_sheets = {"Statistieken": statistics_per_track(df)}
        return self._save(df, "alle_laps", file_format, extra_sheets)
