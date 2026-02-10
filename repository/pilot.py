import sqlite3
from model.pilot import Pilot


class PilotRepository:
    _drop = "DROP TABLE IF EXISTS pilot"

    _drop_pilot_assignment = "DROP TABLE IF EXISTS pilot_assignment"

    _create = """CREATE TABLE IF NOT EXISTS pilot (
        licence CHARACTER PRIMARY KEY,
        first_name VARCHAR(255) NOT NULL,
        last_name VARCHAR(255) NOT NULL,
        nationality VARCHAR(255) NOT NULL,
        phone_number VARCHAR(255) NOT NULL,
        airport TEXT NOT NULL,

        FOREIGN KEY (airport) REFERENCES airport(id)
        
    );
    """

    _create_pilot_assignment = """CREATE TABLE IF NOT EXISTS pilot_assignment (
        flight_id INTEGER NOT NULL,
        pilot_id CHARACTER NOT NULL,

        PRIMARY KEY (flight_id, pilot_id),
        FOREIGN KEY (flight_id) REFERENCES flight(id) ON DELETE CASCADE,
        FOREIGN KEY (pilot_id) REFERENCES pilot(licence)
    );
    """

    # Create indexes for pilot-related queries
    _create_indexes = """
        CREATE INDEX IF NOT EXISTS idx_pilot_location ON pilot(airport);
    """

    _insert = "INSERT INTO pilot (licence, first_name, last_name, nationality, phone_number, airport) VALUES (?,?,?,?,?,?)"

    _find = "SELECT licence, first_name, last_name, nationality, phone_number, airport FROM pilot WHERE licence = ?"

    _view = "SELECT licence, first_name, last_name, nationality, phone_number, airport FROM pilot"

    _delete = "DELETE FROM pilot WHERE licence = ?"

    # Checks that a pilot is available at the origin airport, and assigns them to the flight if they are
    _auto_assign_pilot_trigger = """
        CREATE TRIGGER IF NOT EXISTS auto_assign_pilot_to_flight
            AFTER INSERT ON flight
        FOR EACH ROW
        BEGIN
            INSERT INTO pilot_assignment (flight_id, pilot_id)
            SELECT NEW.id, pilot_licence
            FROM (
                -- Pilots with no flights assigned, at the origin airport
                SELECT p.licence as pilot_licence, 1 as priority
                FROM pilot p
                LEFT JOIN pilot_assignment fp
                    ON p.licence = fp.pilot_id
                WHERE p.airport = NEW.origin_id
                    AND fp.pilot_id IS NULL

                UNION

                -- Pilots arriving at origin within 2 hours of new flight departure (return flights)
                SELECT p.licence as pilot_licence, 2 as priority
                FROM pilot p
                INNER JOIN pilot_assignment fp
                    ON p.licence = fp.pilot_id
                INNER JOIN flight f
                    ON fp.flight_id = f.id
                WHERE f.destination_id = NEW.origin_id
                    AND datetime(f.arrival, '+2 hours') >= NEW.departure
                    AND f.arrival <= NEW.departure

                UNION

                -- Pilots who can be reassigned (last flight more than 48 hours before)
                SELECT p.licence as pilot_licence, 3 as priority
                FROM pilot p
                WHERE p.licence IN (
                    SELECT fp.pilot_id
                    FROM pilot_assignment fp
                    INNER JOIN flight f ON fp.flight_id = f.id
                    GROUP BY fp.pilot_id
                    HAVING MAX(datetime(f.arrival)) < datetime(NEW.departure, '-48 hours')
                )
            )
            ORDER BY priority
            LIMIT 1;

            SELECT CASE
                WHEN (SELECT COUNT(*) FROM pilot_assignment WHERE flight_id = NEW.id) = 0
                THEN RAISE(ABORT, 'No available pilot at origin airport')
            END;
        END;
    """

    def __init__(self, conn: sqlite3.Connection):
        try:
            self.conn = conn
            self.cur = self.conn.cursor()

            self.cur.execute(self._create)
            self.cur.execute(self._create_pilot_assignment)
            self.cur.execute(self._auto_assign_pilot_trigger)

            # Create indexes for performance
            for index_statement in self._create_indexes.strip().split(";"):
                if index_statement.strip():
                    self.cur.execute(index_statement)

            self.conn.commit()
        except Exception as e:
            print("exception initialising pilot")
            print(e)
            exit(1)

    def insert(self, pilot: Pilot):
        if not isinstance(pilot, Pilot):
            raise TypeError("Pilot must be not null")

        cursor = self.conn.cursor()
        cursor.execute(
            self._insert,
            (
                pilot.licence,
                pilot.first_name,
                pilot.last_name,
                pilot.nationality,
                pilot.phone_number,
                pilot.airport,
            ),
        )
        self.conn.commit()

    def find(self, licence) -> Pilot | None:
        cursor = self.conn.cursor()

        cursor.execute(self._find, (licence,))
        result = cursor.fetchone()
        if result is None:
            return None
        else:
            return Pilot(*result)

    def view(self) -> list[Pilot]:
        cursor = self.conn.cursor()
        cursor.execute(self._view)
        result = cursor.fetchall()
        if len(result) == 0:
            return []
        return [Pilot(*row) for row in result]

    def delete(self, licence: str):
        cursor = self.conn.cursor()
        cursor.execute(self._delete, (licence,))
        self.conn.commit()

    def check_available_pilots(self, origin_id: str, departure_time: str):
        query = """
            SELECT pilot_licence
            FROM (
                -- Pilots with no flights assigned, at the origin airport
                SELECT p.licence as pilot_licence, 1 as priority
                FROM pilot p
                LEFT JOIN pilot_assignment fp
                    ON p.licence = fp.pilot_id
                WHERE p.airport = ?
                    AND fp.pilot_id IS NULL

                UNION

                -- Pilots arriving at origin within 2 hours of new flight departure (return flights)
                SELECT p.licence as pilot_licence, 2 as priority
                FROM pilot p
                INNER JOIN pilot_assignment fp
                    ON p.licence = fp.pilot_id
                INNER JOIN flight f
                    ON fp.flight_id = f.id
                WHERE f.destination_id = ?
                    AND datetime(f.arrival, '+2 hours') >= ?
                    AND f.arrival <= ?

                UNION

                -- Pilots who can be reassigned (last flight more than 48 hours before)
                SELECT p.licence AS pilot_licence, 3 AS priority
                FROM pilot p
                WHERE NOT EXISTS (
                    SELECT 1
                    FROM pilot_assignment fp
                    JOIN flight f ON fp.flight_id = f.id
                    WHERE fp.pilot_id = p.licence
                    AND datetime(f.arrival)
                        BETWEEN datetime(?, '-48 hours')
                            AND datetime(?, '+48 hours')
                )
            )
            ORDER BY priority
            LIMIT 1
        """

        cursor = self.conn.cursor()
        cursor.execute(
            query,
            (
                origin_id,
                origin_id,
                departure_time,
                departure_time,
                departure_time,
                departure_time,
            ),
        )
        result = cursor.fetchall()
        if not result:
            return []
        return result

    def search_by_last_name(self, last_name: str) -> list[Pilot]:
        query = """
            SELECT licence, first_name, last_name,nationality, phone_number, airport
            FROM pilot
            WHERE last_name LIKE ?
            ORDER BY last_name, first_name
        """
        cursor = self.conn.cursor()
        cursor.execute(query, (f"%{last_name}%",))
        result = cursor.fetchall()
        if not result:
            return []
        return [Pilot(*row) for row in result]

    def get_pilot_schedule(self, pilot_licence: str):

        query = """
            SELECT
                origin.name as origin_name,
                strftime('%Y-%m-%d %H:%M', f.departure) as departure_time,
                destination.name as destination_name,
                strftime('%Y-%m-%d %H:%M', f.arrival) as arrival_time,
                f.call_sign,
                pl.capacity as plane_capacity,
                COALESCE(
                    (SELECT COUNT(*)
                     FROM boarding_information bi
                     WHERE bi.flight_id = f.id),
                    0
                ) as passenger_count
            FROM pilot_assignment fp
            INNER JOIN flight f ON fp.flight_id = f.id
            INNER JOIN airport origin ON f.origin_id = origin.id
            INNER JOIN airport destination ON f.destination_id = destination.id
            INNER JOIN plane pl ON f.call_sign = pl.call_sign
            WHERE fp.pilot_id = ?
                AND datetime(f.departure) >= datetime('now')
            ORDER BY f.departure
        """
        cursor = self.conn.cursor()
        cursor.execute(query, (pilot_licence,))
        result = cursor.fetchall()
        if not result:
            return []
        return result
