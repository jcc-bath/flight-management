import sqlite3
from model.flight import Flight, FlightViewDto


class FlightRepository:
    _drop = "DROP TABLE IF EXISTS flight"

    _create = """CREATE TABLE IF NOT EXISTS flight (
        id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
        departure DATETIME NOT NULL,
        arrival DATETIME NOT NULL,
        origin_id TEXT NOT NULL,
        destination_id TEXT NOT NULL,
        status TEXT NOT NULL,
        call_sign TEXT NOT NULL,

        FOREIGN KEY (origin_id) REFERENCES airport(id),
        FOREIGN KEY (destination_id) REFERENCES airport(id),
        FOREIGN KEY (call_sign) REFERENCES plane(call_sign),

        CHECK (arrival > departure),
        CHECK (status IN ('SCHEDULED','BOARDING','DEPARTED','CANCELLED','ARRIVED'))
    );
    """

    # Create a view for flight details with timezone information
    _create_flight_details_view = """
        CREATE VIEW IF NOT EXISTS flight_details_view AS
        SELECT
            f.id,
            f.departure,
            origin_timezone.utc_adjustment AS departure_tz,
            f.arrival,
            destination_timezone.utc_adjustment AS arrival_tz,
            f.origin_id,
            f.destination_id,
            f.status,
            f.call_sign,
            fp.pilot_id
        FROM flight f
        INNER JOIN airport origin ON origin.id = f.origin_id
        INNER JOIN airport destination ON destination.id = f.destination_id
        INNER JOIN timezone origin_timezone ON origin_timezone.id = origin.timezone_id
        INNER JOIN timezone destination_timezone ON destination_timezone.id = destination.timezone_id
        LEFT JOIN pilot_assignment fp ON fp.flight_id = f.id;
    """

    # Create indexes for performance optimization
    _create_indexes = """
        CREATE INDEX IF NOT EXISTS idx_flight_origin_id ON flight(origin_id);
        CREATE INDEX IF NOT EXISTS idx_flight_destination_id ON flight(destination_id);
        CREATE INDEX IF NOT EXISTS idx_flight_call_sign ON flight(call_sign);
    """

    _insert = "INSERT INTO flight (departure, arrival, origin_id, destination_id, status, call_sign) VALUES (?,?,?,?,?,?)"

    _view = "SELECT * FROM flight_details_view"

    _find = "SELECT * FROM flight_details_view WHERE id = ?"

    _delete = "DELETE FROM flight WHERE id = ?"

    _pilot_update_trigger = """
        CREATE TRIGGER IF NOT EXISTS update_pilot_location_on_flight_completed
            AFTER UPDATE OF status ON flight
        FOR EACH ROW
        WHEN NEW.status = 'ARRIVED'
            AND OLD.status IS NOT 'ARRIVED'
        BEGIN
            UPDATE pilot
            SET airport = NEW.destination_id
            WHERE licence = (SELECT pilot_id FROM pilot_assignment WHERE flight_id = NEW.id);
        END;
    """

    _plane_update_trigger = """
        CREATE TRIGGER IF NOT EXISTS update_plane_location_on_flight_completed
            AFTER UPDATE OF status ON flight
        FOR EACH ROW
        WHEN NEW.status = 'ARRIVED'
            AND OLD.status IS NOT 'ARRIVED'
        BEGIN
            UPDATE plane
            SET airport = NEW.destination_id
            WHERE call_sign = NEW.call_sign;
        END;
    """

    # Queries for passenger capacity management
    _count_passengers = "SELECT COUNT(*) FROM boarding_information WHERE flight_id = ?"

    _get_capacity = """
        SELECT p.capacity
        FROM flight f
        INNER JOIN plane p ON f.call_sign = p.call_sign
        WHERE f.id = ?
    """

    def __init__(self, conn: sqlite3.Connection):
        try:
            self.conn = conn
            self.cur = self.conn.cursor()
            self.cur.execute(self._create)
            self.cur.execute(self._plane_update_trigger)
            self.cur.execute(self._pilot_update_trigger)

            # Create indexes for performance
            for index_statement in self._create_indexes.strip().split(";"):
                if index_statement.strip():
                    self.cur.execute(index_statement)

            self.conn.commit()
        except Exception as e:
            print("exception initialising flight")
            print(e)
            exit(1)

    def create_views(self):
        """Create views after all tables have been initialized"""
        try:
            self.cur.execute(self._create_flight_details_view)
            self.conn.commit()
        except Exception as e:
            print("exception creating flight views")
            print(e)
            exit(1)

    def insert(self, flight: Flight) -> str:
        if not isinstance(flight, Flight):
            raise TypeError("Flight must be not null")

        try:
            cursor = self.conn.cursor()
            cursor.execute(
                self._insert,
                (
                    flight.departure_time,
                    flight.arrival_time,
                    flight.origin_id,
                    flight.destination_id,
                    flight.status,
                    flight.call_sign,
                ),
            )
            id = cursor.lastrowid
            self.conn.commit()
            return str(id)

        except sqlite3.IntegrityError as ie:
            if "arrival > departure" in str(ie):
                raise Exception("Arrival is after or equal to departure in UTC")
            else:
                raise Exception(f"Unknown error {ie}")

    def custom_sql(self, sql, params) -> list[Flight]:
        cursor = self.conn.cursor()
        cursor.execute(sql, params)
        self.conn.commit()
        result = cursor.fetchall()
        if result is None or len(result) == 0:
            return []
        else:
            return [Flight(*row) for row in result]

    def view(self) -> list[FlightViewDto]:
        cursor = self.conn.cursor()
        cursor.execute(self._view)
        result = cursor.fetchall()
        if not result:
            return []
        return [FlightViewDto(*row) for row in result]

    def find(self, flight_id: str) -> FlightViewDto | None:
        cursor = self.conn.cursor()
        cursor.execute(self._find, (flight_id,))
        result = cursor.fetchone()
        if result:
            return FlightViewDto(*result)
        else:
            return None

    def delete(self, flight_id: str):
        cursor = self.conn.cursor()
        cursor.execute(self._delete, (flight_id,))
        self.conn.commit()

    def find_departures_by_airport_and_date_range(
        self, airport_code: str, start_date: str, end_date: str
    ) -> list[FlightViewDto]:
        query = """
            SELECT *
            FROM flight_details_view
            WHERE origin_id = ?
            AND date(departure) >= date(?)
            AND date(departure) <= date(?)
            ORDER BY departure;
        """
        cursor = self.conn.cursor()
        cursor.execute(query, (airport_code, start_date, end_date))
        result = cursor.fetchall()
        if not result:
            return []
        return [FlightViewDto(*row) for row in result]

    def find_arrivals_by_airport_and_date_range(
        self, airport_code: str, start_date: str, end_date: str
    ) -> list[FlightViewDto]:
        query = """
            SELECT *
            FROM flight_details_view
            WHERE destination_id = ?
            AND date(arrival) >= date(?)
            AND date(arrival) <= date(?)
            ORDER BY arrival;
        """
        cursor = self.conn.cursor()
        cursor.execute(query, (airport_code, start_date, end_date))
        result = cursor.fetchall()
        if not result:
            return []
        return [FlightViewDto(*row) for row in result]

    def count_passengers(self, flight_id: str) -> int:
        cursor = self.conn.cursor()
        cursor.execute(self._count_passengers, (flight_id,))
        result = cursor.fetchone()
        return result[0] if result else 0

    def get_capacity(self, flight_id: str) -> int:
        cursor = self.conn.cursor()
        cursor.execute(self._get_capacity, (flight_id,))
        result = cursor.fetchone()
        return result[0] if result else 0

    def has_capacity(self, flight_id: str) -> bool:
        current = self.count_passengers(flight_id)
        capacity = self.get_capacity(flight_id)
        return current < capacity
