from dataclasses import dataclass
from src.database import Database
from src.const import NAME

@dataclass
class SettingsData:
    mode: str

colors = {"light": {"bg": "#ffffff"}, "dark": {"bg": "#000000"}}


class Settings:
    def __init__(self):
        self.settings = self.load()

    def load(self)->SettingsData:
        with Database(NAME) as db:
            row = db.execute("select * from settings limit 1").fetchone()
        assert row is not None
        return SettingsData(**dict(row))

    def save(self):
        with Database(NAME) as db:
            db.execute("update settings set mode=(?)", (self.settings.mode,))