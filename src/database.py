import os
import sqlite3
from pathlib import Path


class Database:
    def __init__(self, database:str):
        self.database = database

    @staticmethod
    def get_path(db_name: str) -> Path:
        base_dir = Path(os.environ.get("APPDATA", Path.home()))
        app_dir = base_dir / db_name
        app_dir.mkdir(parents=True, exist_ok=True)
        db_name = db_name.lower() +  ".sqlite"
        return app_dir / db_name

    def __enter__(self):
        self.conn = sqlite3.connect(Database.get_path(self.database))
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self.create_table()
        return self

    def create_table(self)->None:
        self.execute("""
        CREATE TABLE IF NOT EXISTS operations(
            id char(10) primary key,
            type varchar(20),
            instrument varchar(20),
            ticker varchar(20),
            category varchar(20),
            time timestamp,
            amount numeric(7, 2) not null,
            volume numeric(10, 4),
            cost numeric(7, 2),
            product varchar(100),
            position_id char(10));
        """)
        self.execute(""" 
        CREATE TABLE IF NOT EXISTS settings(
            mode varchar(5) not null check(mode in("light", "dark")) default "light");
        """)
        self.execute("""
        INSERT INTO settings (mode)
        SELECT 'light'
        WHERE NOT EXISTS (SELECT 1 FROM settings);
        """)

        self.execute("""
        CREATE VIEW IF NOT EXISTS open AS
           select product, instrument, ticker, -sum(amount) as sum_amount, sum(volume) as sum_volume from operations
           where ticker is not null and ticker != ''
           group by product, instrument, ticker
           having sum_volume > 0
           order by product, instrument;
        """)

        self.execute("""
        CREATE VIEW IF NOT EXISTS closed AS
           select product, instrument, ticker, sum(amount) as sum_amount, sum(volume) as sum_volume from operations
           where ticker is not null and ticker != ''
           group by product, instrument, ticker
           having sum_volume = 0
           order by product, instrument;
        """)

    def __exit__(self, exc_type, exc_val, traceback):
        if exc_type is None:
            self.conn.commit()
        else:
            self.conn.rollback()

        self.conn.close()

    def execute(self, query, params=()):
        self.cursor.execute(query, params)
        return self.cursor

    @staticmethod
    def insert_or_ignore(table, conn, keys, data_iter):
        """Custom pandas to_sql method that skips duplicate primary keys in SQLite."""
        columns = ", ".join(f'"{k}"' for k in keys)
        placeholders = ", ".join("?" for _ in keys)
        sql = f'INSERT OR IGNORE INTO "{table.name}" ({columns}) VALUES ({placeholders})'
        conn.executemany(sql, data_iter)
