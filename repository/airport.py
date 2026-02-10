import sqlite3
from model.airport import Airport


class LocationRepository:
    _drop = "DROP TABLE IF EXISTS airport"

    _create = """CREATE TABLE IF NOT EXISTS airport (
        id TEXT PRIMARY KEY NOT NULL,
        name TEXT NOT NULL,
        timezone_id TEXT NOT NULL,
        FOREIGN KEY (timezone_id) REFERENCES timezone(id)
    );
    """

    # Create indexes for airport-related queries
    _create_indexes = """
        CREATE INDEX IF NOT EXISTS idx_location_timezone_id ON airport(timezone_id);
    """

    _insert = "INSERT INTO airport (id, name, timezone_id) VALUES (?,?,?)"

    _view = "SELECT id, name, timezone_id FROM airport"

    _find = "SELECT DISTINCT id, name, timezone_id FROM airport where id = ?"

    _find_utc_adjustment = "SELECT utc_adjustment FROM timezone INNER JOIN airport ON airport.timezone_id = timezone.id WHERE airport.id = ?"

    _delete = "DELETE FROM airport WHERE id = ?"

    def __init__(self, conn: sqlite3.Connection):
        try:
            self.conn = conn
            self.cur = self.conn.cursor()
            self.cur.execute(self._create)

            # Create indexes for performance
            for index_statement in self._create_indexes.strip().split(";"):
                if index_statement.strip():
                    self.cur.execute(index_statement)

            self.conn.commit()
        except Exception as e:
            print(f"exception initialising airport {e}")
            exit(1)

    def insert(self, airport: Airport):
        if not isinstance(airport, Airport):
            raise Exception("Airport must be not null")
        else:
            try:
                cursor = self.conn.cursor()
                cursor.execute(
                    self._insert,
                    (airport.id, airport.name, airport.timezone),
                )
                self.conn.commit()
            except sqlite3.IntegrityError:
                raise Exception(f"Airport with IATA code {airport.id} already exists")

    def find(self, code: str) -> Airport | None:
        cursor = self.conn.cursor()
        cursor.execute(self._find, (code,))
        result = cursor.fetchone()
        if result is None:
            return None
        else:
            return Airport(*result)

    def find_utc_adjustment_for_location(self, code: str) -> str | None:
        cursor = self.conn.cursor()
        cursor.execute(self._find_utc_adjustment, (code,))
        result = cursor.fetchone()
        if result is None:
            return None
        else:
            return result[0]

    def view(self) -> list[Airport]:
        cursor = self.conn.cursor()
        cursor.execute(self._view)
        result = cursor.fetchall()
        if not result:
            return []
        return [Airport(*row) for row in result]

    def delete(self, location_id: str):
        try:
            cursor = self.conn.cursor()
            cursor.execute(self._delete, (location_id,))
            self.conn.commit()
        except sqlite3.IntegrityError:
            raise Exception(
                f"Cannot delete airport {location_id} as it is in use by flights or planes"
            )
