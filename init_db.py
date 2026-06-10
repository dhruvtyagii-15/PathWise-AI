"""
RouteWise AI — SQLite Database Initializer
Loads transport data from JSON files into the SQLite database.
Usage: python init_db.py
"""
import json
import os
import sys
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Resolve paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(SCRIPT_DIR, ".env"))

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
if not DATABASE_URL:
    DATABASE_URL = f"sqlite:///{os.path.join(SCRIPT_DIR, 'routewise.db')}"

if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
    engine = create_engine(DATABASE_URL)


def create_tables():
    """Creates all required tables."""
    is_sqlite = DATABASE_URL.startswith("sqlite")
    with engine.connect() as conn:
        if is_sqlite:
            conn.execute(text("DROP TABLE IF EXISTS challans"))
            conn.execute(text("DROP TABLE IF EXISTS vehicles"))
            conn.execute(text("DROP TABLE IF EXISTS transport_options"))
            # Don't drop users — preserve existing accounts
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    hashed_password VARCHAR(255) NOT NULL,
                    age VARCHAR(10),
                    gender VARCHAR(20),
                    nationality VARCHAR(50),
                    license VARCHAR(50),
                    address TEXT
                )
            """))
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS vehicles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    vehicle_type VARCHAR(20) NOT NULL,
                    license_plate VARCHAR(50),
                    model VARCHAR(100),
                    color VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS challans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    challan_number VARCHAR(50) UNIQUE NOT NULL,
                    amount INTEGER NOT NULL,
                    status VARCHAR(50),
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE
                )
            """))
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS transport_options (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    transport_type VARCHAR(10) NOT NULL,
                    origin_city VARCHAR(100) NOT NULL,
                    destination_city VARCHAR(100) NOT NULL,
                    operator_name VARCHAR(100),
                    departure_time VARCHAR(50),
                    arrival_time VARCHAR(50),
                    duration VARCHAR(50),
                    fare INTEGER,
                    seats_available INTEGER,
                    details TEXT
                )
            """))
        else:
            # PostgreSQL
            conn.execute(text("DROP TABLE IF EXISTS challans CASCADE"))
            conn.execute(text("DROP TABLE IF EXISTS vehicles CASCADE"))
            conn.execute(text("DROP TABLE IF EXISTS transport_options CASCADE"))
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    hashed_password VARCHAR(255) NOT NULL,
                    age VARCHAR(10),
                    gender VARCHAR(20),
                    nationality VARCHAR(50),
                    license VARCHAR(50),
                    address TEXT
                )
            """))
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS vehicles (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    vehicle_type VARCHAR(20) NOT NULL,
                    license_plate VARCHAR(50),
                    model VARCHAR(100),
                    color VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """))
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS challans (
                    id SERIAL PRIMARY KEY,
                    challan_number VARCHAR(50) UNIQUE NOT NULL,
                    amount INTEGER NOT NULL,
                    status VARCHAR(50),
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE
                )
            """))
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS transport_options (
                    id SERIAL PRIMARY KEY,
                    transport_type VARCHAR(10) NOT NULL,
                    origin_city VARCHAR(100) NOT NULL,
                    destination_city VARCHAR(100) NOT NULL,
                    operator_name VARCHAR(100),
                    departure_time VARCHAR(50),
                    arrival_time VARCHAR(50),
                    duration VARCHAR(50),
                    fare INTEGER,
                    seats_available INTEGER,
                    details TEXT
                )
            """))
        conn.commit()
    print("✅ Tables created successfully.")


def insert_data(file_path, transport_type):
    """Reads a JSON dataset and inserts into transport_options table."""
    full_path = os.path.join(SCRIPT_DIR, file_path)
    if not os.path.exists(full_path):
        print(f"⚠️  Skipping {file_path} — file not found.")
        return

    with open(full_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    records = []
    for route in data.get("routes", []):
        origin = route.get("from")
        destination = route.get("to")

        for operator in route.get("operators", []):
            operator_name = operator.get("airline") or operator.get("operator") or "N/A"
            departures = operator.get("departures", [operator])

            for dep in departures:
                fare = dep.get("fare")
                if not fare:
                    continue

                details_dict = {
                    "bus_type": operator.get("bus_type"),
                    "train_class": operator.get("train_class"),
                    "cabin_class": operator.get("cabin_class"),
                    "operator_type": operator.get("operator_type"),
                    "distance_km_est": operator.get("distance_km_est"),
                }
                details_json = json.dumps({k: v for k, v in details_dict.items() if v is not None})

                records.append({
                    "tt": transport_type,
                    "origin": origin,
                    "dest": destination,
                    "op_name": operator_name,
                    "dep_time": dep.get("departure"),
                    "arr_time": dep.get("arrival"),
                    "dur": dep.get("duration"),
                    "fare": int(fare),
                    "seats": dep.get("seats_available"),
                    "details": details_json,
                })

    if records:
        with engine.connect() as conn:
            insert_q = text("""
                INSERT INTO transport_options (
                    transport_type, origin_city, destination_city, operator_name,
                    departure_time, arrival_time, duration, fare, seats_available, details
                ) VALUES (
                    :tt, :origin, :dest, :op_name, :dep_time, :arr_time, :dur, :fare, :seats, :details
                )
            """)
            for r in records:
                conn.execute(insert_q, r)
            conn.commit()

    print(f"✅ Inserted {len(records)} {transport_type} records from {file_path}")


if __name__ == "__main__":
    print("=" * 50)
    print("  RouteWise AI — Database Initializer")
    print("=" * 50)
    print(f"  DB: {DATABASE_URL}")
    print()

    create_tables()
    insert_data("flight_dataset_india.json", "flight")
    insert_data("train_dataset_india.json", "train")
    insert_data("bus_dataset_india.json", "bus")

    print()
    print("🚀 Database population complete!")
