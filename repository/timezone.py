import sqlite3
from model.timezone import Timezone


class TimezoneRepository:
    _drop = "DROP TABLE IF EXISTS timezone"

    _create = """CREATE TABLE IF NOT EXISTS timezone (
        id CHARACTER(20) PRIMARY KEY NOT NULL,
        name CHARACTER(20) NOT NULL,
        utc_adjustment TEXT NOT NULL
    );
    """
    _insert = "INSERT INTO timezone ( id, name, utc_adjustment) VALUES (?,?,?)"

    _find = "SELECT * FROM timezone WHERE id = ?"

    _view = "SELECT * FROM timezone"

    def __init__(self, conn: sqlite3.Connection):
        try:
            self.conn = conn
            self.cur = self.conn.cursor()
            self.cur.execute(self._create)
            self.conn.commit()
        except Exception as e:
            print("exception initialising timezone")
            print(e)
            exit(1)

    def find(self, timezone_id):
        cursor = self.conn.cursor()
        cursor.execute(self._find, (timezone_id,))
        return cursor.fetchone()

    def insert(self, timezone: Timezone):
        if not isinstance(timezone, Timezone):
            raise TypeError("Timezone must be not null")
        else:
            try:
                cursor = self.conn.cursor()
                cursor.execute(
                    self._insert, (timezone.id, timezone.name, timezone.utc_adjustment)
                )
                self.conn.commit()
                return timezone.id
            except sqlite3.IntegrityError:
                raise Exception(f"Timezone with IATA code {timezone.id} already exists")

    def view_all(self) -> list:
        cursor = self.conn.cursor()
        cursor.execute(self._view)
        result = cursor.fetchall()
        if not result:
            return []
        return result
