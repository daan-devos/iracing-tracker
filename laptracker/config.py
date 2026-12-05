"""Inlezen van de instellingen uit het .env-bestand (met environs)."""

import os

from environs import Env

# Hoofdmap van het project (de map boven de package "laptracker")
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_FILE = os.path.join(PROJECT_ROOT, ".env")


def to_absolute_path(path):
    """Maak van een relatief pad een pad vanaf de projectmap."""
    if os.path.isabs(path):
        return path
    return os.path.join(PROJECT_ROOT, path)


class Settings:
    """Bevat alle instellingen van de applicatie."""

    def __init__(self, env_file=ENV_FILE):
        if not os.path.exists(env_file):
            raise FileNotFoundError(
                f"Instellingenbestand niet gevonden: {env_file}\n"
                "Kopieer '.env.example' naar '.env' en pas de waarden aan."
            )

        env = Env()
        env.read_env(env_file)

        self.database_path = to_absolute_path(env.str("DATABASE_PATH"))
        self.export_folder = to_absolute_path(env.str("EXPORT_FOLDER", "exports"))

    def __str__(self):
        return (
            f"Database: {self.database_path}\n"
            f"Exportmap: {self.export_folder}"
        )


if __name__ == "__main__":
    print(Settings())
