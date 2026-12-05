# -*- coding: utf-8 -*-
from laptracker.config import Settings
from laptracker.data_access.database import Database

settings = Settings()
db = Database(settings.database_path)
db.create_tables()
print("Tabellen:", ", ".join(db.table_names()))