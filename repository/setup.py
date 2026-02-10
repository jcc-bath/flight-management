import sqlite3
from datetime import datetime


def adapt_datetime_iso(val):
    return val.isoformat()


def convert_datetime(val):
    return datetime.fromisoformat(val.decode())


sqlite3.register_adapter(datetime, adapt_datetime_iso)
sqlite3.register_converter("DATETIME", convert_datetime)


class DatabaseSetup:
    def __init__(self, reset_database=False):
        self.conn = sqlite3.connect("DBName.db", detect_types=sqlite3.PARSE_DECLTYPES)
        self.conn.cursor().execute("PRAGMA foreign_keys = ON;")
        self.conn.commit()

        if reset_database:
            self._drop_all_tables()

    def _drop_all_tables(self):

        cursor = self.conn.cursor()

        drop_statements = [
            # Drop views first
            "DROP VIEW IF EXISTS flight_details_view",
            # Drop triggers
            "DROP TRIGGER IF EXISTS auto_assign_pilot_to_flight",
            "DROP TRIGGER IF EXISTS update_plane_location_on_flight_completed",
            "DROP TRIGGER IF EXISTS update_pilot_location_on_flight_completed",
            "DROP TRIGGER IF EXISTS validate_plane_insert",
            # Drop tables
            "DROP TABLE IF EXISTS boarding_information",
            "DROP TABLE IF EXISTS pilot_assignment",
            "DROP TABLE IF EXISTS passenger",
            "DROP TABLE IF EXISTS flight",
            "DROP TABLE IF EXISTS pilot",
            "DROP TABLE IF EXISTS plane",
            "DROP TABLE IF EXISTS airport",
            "DROP TABLE IF EXISTS timezone",
        ]

        for statement in drop_statements:
            cursor.execute(statement)

        self.conn.commit()
