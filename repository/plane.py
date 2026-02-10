import sqlite3
from model.plane import Plane


class PlaneRepository:
    _drop = """DROP TABLE IF EXISTS plane"""

    _create = """

    CREATE TABLE IF NOT EXISTS plane (
        call_sign CHARACTER(20) PRIMARY KEY NOT NULL,
        model CHARACTER(20) NOT NULL,
        capacity INTEGER NOT NULL,
        airport CHARACTER(20) NOT NULL,

        CHECK(call_sign != ''),
        CHECK(model != ''),
        CHECK(capacity > 0),
        CHECK(airport != ''),

        FOREIGN KEY (airport) REFERENCES airport(id)
    );
    """
    # Trigger to validate plane insertions, ensuring that the call sign is unique, not blank, model is not blank, capacity is greater than 0, and airport exists in the airport table
    _plane_validation_trigger = """

    CREATE TRIGGER IF NOT EXISTS validate_plane_insert
    BEFORE INSERT ON plane
    BEGIN

    SELECT CASE WHEN EXISTS ( SELECT 1 FROM plane WHERE call_sign = NEW.call_sign) THEN RAISE(ABORT, 'Plane exists in database') END;
   
    SELECT CASE WHEN trim(NEW.call_sign) = '' THEN RAISE(ABORT, 'Call sign must not be blank') END;

    SELECT CASE WHEN trim(NEW.model) = '' THEN RAISE(ABORT, 'Model must not be blank') END;

    SELECT CASE WHEN NEW.capacity < 1 THEN RAISE(ABORT, 'Plane must have at least 1 seat')  END;

    SELECT CASE WHEN NOT EXISTS ( SELECT 1 FROM airport WHERE airport.id = NEW.airport) THEN RAISE(ABORT, 'Unknown airport: airport does not exist') END;

    END;

    """

    # Create indexes for plane-related queries
    _create_indexes = """
        CREATE INDEX IF NOT EXISTS idx_plane_location ON plane(airport);
    """

    _insert = "INSERT INTO plane (call_sign, model, capacity, airport) VALUES (?,?,?,?)"

    _view = "SELECT call_sign, model, capacity, airport FROM plane"

    # Returns all planes that are available at the origin airport, and not assigned to a flight that departs within 48 hours
    _available_planes = """

        SELECT DISTINCT call_sign, model, capacity, airport FROM plane where call_sign in (
            -- Planes that are not assigned to a flight
            SELECT p.call_sign
            FROM plane p
            LEFT JOIN flight f
                ON p.call_sign = f.call_sign
            WHERE f.call_sign IS NULL

            UNION ALL

            -- Planes that are landing within 2 hours of the departure of the desired flight
            SELECT p.call_sign -- Planes that are landing within 2 hours of the departure of the desired flight
            FROM plane p
            INNER JOIN flight f
                ON p.call_sign = f.call_sign
            INNER JOIN airport l
                ON f.destination_id = l.id
            WHERE datetime(f.arrival, '+2 hours') > ?
                AND l.id = ?

            UNION ALL

            -- Planes who can be reassigned as they do not have a flight within 48 hours
            SELECT p.call_sign
            FROM plane p
            WHERE NOT EXISTS (
                SELECT 1
                FROM flight f
                WHERE f.call_sign = p.call_sign
                    AND datetime(f.arrival) BETWEEN datetime(?, '-48 hours') AND datetime(?, '+48 hours')
            )

        )
    """

    def __init__(self, conn: sqlite3.Connection):
        try:
            self.conn = conn
            self.cur = self.conn.cursor()
            self.cur.execute(self._create)
            self.cur.execute(self._plane_validation_trigger)

            # Create indexes for performance
            for index_statement in self._create_indexes.strip().split(";"):
                if index_statement.strip():
                    self.cur.execute(index_statement)

            self.conn.commit()
        except Exception as e:
            print("exception initialising plane")
            print(e)
            exit(1)

    def available_planes(self, origin_id, desired_departure):
        print(
            f"Checking for available planes at {origin_id} for departure at {desired_departure}"
        )
        cursor = self.conn.cursor()
        result = cursor.execute(
            self._available_planes,
            (desired_departure, origin_id, desired_departure, desired_departure),
        ).fetchall()
        if not result:
            return []
        return [Plane(*row) for row in result]

    def add(self, plane: Plane):
        if not isinstance(plane, Plane):
            raise TypeError("Plane must be not null")
        else:
            cursor = self.conn.cursor()
            cursor.execute(
                self._insert,
                (plane.call_sign, plane.model, plane.capacity, plane.airport),
            )
            self.conn.commit()

    def view(self) -> list[Plane]:
        cursor = self.conn.cursor()
        cursor.execute(self._view)
        result = cursor.fetchall()
        if not result:
            return []
        return [Plane(*row) for row in result]
