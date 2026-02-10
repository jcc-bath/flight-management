import sqlite3
from model.passenger import Passenger, PassengerManifest


class PassengerRepository:
    _drop = "DROP TABLE IF EXISTS passenger;"

    _drop_boarding_information = "DROP TABLE IF EXISTS boarding_information;"

    _create = """
    CREATE TABLE IF NOT EXISTS passenger (
        passport_number VARCHAR(255) PRIMARY KEY NOT NULL,
        first_name VARCHAR(255) NOT NULL,
        last_name VARCHAR(255) NOT NULL,
        nationality VARCHAR(255) NOT NULL,
        phone_number VARCHAR(255) NOT NULL
    );
    """
    _create_boarding_information = """
        CREATE TABLE IF NOT EXISTS boarding_information (
            flight_id INTEGER NOT NULL,
            passenger_id VARCHAR(255) NOT NULL,
            seat_number VARCHAR(255) NOT NULL,

            PRIMARY KEY (flight_id, passenger_id),
            FOREIGN KEY (flight_id) REFERENCES flight(id) ON DELETE CASCADE,
            FOREIGN KEY (passenger_id) REFERENCES passenger(passport_number) ON UPDATE CASCADE,
            UNIQUE (flight_id, seat_number)
        );
    """

    # Create indexes for passenger-related queries
    _create_indexes = """
        CREATE INDEX IF NOT EXISTS idx_boarding_info_flight_id ON boarding_information(flight_id);
        CREATE INDEX IF NOT EXISTS idx_boarding_info_passenger_id ON boarding_information(passenger_id);
    """

    # Use INSERT OR REPLACE to handle duplicate passengers
    _insert = """
        INSERT INTO passenger (passport_number, first_name, last_name, nationality, phone_number)
        VALUES (?,?,?,?,?)
        ON CONFLICT(passport_number) DO UPDATE SET
            first_name = excluded.first_name,
            last_name = excluded.last_name,
            nationality = excluded.nationality,
            phone_number = excluded.phone_number
    """

    _boarding_information_insert = "INSERT INTO boarding_information (flight_id, passenger_id, seat_number) VALUES (?,?,?)"

    _view = "SELECT passport_number, first_name, last_name, nationality, phone_number FROM passenger"

    _find = "SELECT passport_number, first_name, last_name, nationality, phone_number FROM passenger WHERE passport_number = ?"

    _delete_from_flight = (
        "DELETE FROM boarding_information WHERE flight_id = ? AND passenger_id = ?"
    )

    _delete_passenger = "DELETE FROM passenger WHERE passport_number = ?"

    _view_passengers_on_flight = """
        SELECT p.passport_number, p.first_name, p.last_name,
               p.nationality, p.phone_number, bi.seat_number
        FROM passenger p
        JOIN boarding_information bi ON p.passport_number = bi.passenger_id
        WHERE bi.flight_id = ?
    """

    def __init__(self, conn: sqlite3.Connection):
        try:
            self.conn = conn
            self.cur = self.conn.cursor()
            self.cur.execute(self._create)
            self.cur.execute(self._create_boarding_information)

            for index_statement in self._create_indexes.strip().split(";"):
                if index_statement.strip():
                    self.cur.execute(index_statement)

            self.conn.commit()
        except Exception as e:
            print("exception initialising passenger")
            print(e)
            exit(1)

    def insert(self, passenger: Passenger, flight_id, seat_number) -> None:
        if not isinstance(passenger, Passenger):
            raise TypeError("Passenger must be not null")

        cursor = self.conn.cursor()
        try:
            # Insert passenger or update if already exists
            cursor.execute(
                self._insert,
                (
                    passenger.passport_number,
                    passenger.first_name,
                    passenger.last_name,
                    passenger.nationality,
                    passenger.phone_number,
                ),
            )
            cursor.execute(
                self._boarding_information_insert,
                (flight_id, passenger.passport_number, seat_number),
            )
            self.conn.commit()
        except sqlite3.IntegrityError as e:
            self.conn.rollback()
            error_msg = str(e).lower()

            # Check for duplicate passenger on same flight
            if (
                "unique constraint failed: boarding_information.flight_id, boarding_information.passenger_id"
                in error_msg
            ):
                raise Exception(
                    f"Passenger with passport {passenger.passport_number} is already booked on this flight. "
                    "Please check the passenger list or use a different passport number."
                )
            # Check for duplicate seat number
            elif (
                "unique constraint failed: boarding_information.flight_id, boarding_information.seat_number"
                in error_msg
            ):
                raise Exception(
                    f"Seat {seat_number} is already taken on this flight. "
                    "Please choose a different seat."
                )
            else:
                # Re-raise other integrity errors with original message
                raise Exception(f"Database error: {str(e)}")
        except Exception as e:
            self.conn.rollback()
            raise e

    def view_passengers_on_flight(self, flight_id: str) -> list[PassengerManifest]:
        cursor = self.conn.cursor()
        cursor.execute(self._view_passengers_on_flight, (flight_id,))
        result = cursor.fetchall()
        if not result:
            return []
        return [PassengerManifest(*row) for row in result]

    def remove_from_flight(self, flight_id: str, passport_number: str) -> None:
        cursor = self.conn.cursor()
        cursor.execute(self._delete_from_flight, (flight_id, passport_number))
        self.conn.commit()
