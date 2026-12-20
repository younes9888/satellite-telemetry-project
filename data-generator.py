
import pandas as pd
import random
import argparse
from pathlib import Path
from datetime import datetime, timedelta, timezone

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent

INITIAL_FILE = PROJECT_DIR / "telemetry_initial_2026-12-17_143946.csv"

SATELLITES = {
    "SAT-001": {
        "type": "Earth Observation",
        "altitude": 550.0
    },
    "SAT-002": {
        "type": "Communication",
        "altitude": 600.0
    },
    "SAT-003": {
        "type": "Scientific",
        "altitude": 700.0
    }
}

COLUMNS = [
    "telemetry_id",
    "satellite_id",
    "satellite_type",
    "timestamp",
    "battery_voltage",
    "battery_percentage",
    "solar_panel_voltage",
    "temperature",
    "cpu_usage",
    "memory_usage",
    "signal_strength",
    "altitude_km",
    "velocity_km_s",
    "attitude_roll",
    "attitude_pitch",
    "attitude_yaw",
    "status"
]


# --------------------------------------------------
# ANALYZE EXISTING CSV
# --------------------------------------------------

def analyze_csv():

    files = sorted(PROJECT_DIR.glob("*.csv"))

    if not files:
        print("No CSV files found.")
        return

    file = max(files, key=lambda f: f.stat().st_mtime)

    df = pd.read_csv(file)

    print("Analyzing:", file.name)
    print("Number of records:", len(df))

    print("\nRecords per satellite:")
    print(df["satellite_id"].value_counts())

    print("\nSatellite status:")
    print(df["status"].value_counts())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nStatistics:")
    print(df.describe())


# --------------------------------------------------
# GENERATE ONE TELEMETRY RECORD
# --------------------------------------------------

def generate_record(satellite_id, sequence, timestamp):

    satellite = SATELLITES[satellite_id]

    battery_percentage = round(random.uniform(40, 100), 2)
    battery_voltage = round(random.uniform(24, 30), 2)
    solar_panel_voltage = round(random.uniform(25, 35), 2)

    temperature = round(random.uniform(-5, 75), 2)
    cpu_usage = round(random.uniform(10, 95), 2)
    memory_usage = round(random.uniform(15, 95), 2)

    signal_strength = round(random.uniform(-130, -50), 2)

    altitude = round(
        random.gauss(satellite["altitude"], 1.5), 3
    )

    velocity = round(random.gauss(7.5, 0.08), 3)

    attitude_roll = round(random.uniform(-180, 180), 2)
    attitude_pitch = round(random.uniform(-90, 90), 2)
    attitude_yaw = round(random.uniform(-180, 180), 2)

    # Determine satellite operational status
    if (
        battery_percentage < 20
        or temperature > 80
        or cpu_usage > 90
    ):
        status = "CRITICAL"

    elif (
        battery_percentage < 40
        or temperature > 65
        or cpu_usage > 80
    ):
        status = "WARNING"

    else:
        status = "NOMINAL"

    # Add occasional operational anomalies
    if random.random() < 0.03:
        status = "WARNING"

    if random.random() < 0.01:
        status = "CRITICAL"

    telemetry_id = (
        f"TEL-{satellite_id}-{sequence:07d}"
    )

    return {
        "telemetry_id": telemetry_id,
        "satellite_id": satellite_id,
        "satellite_type": satellite["type"],
        "timestamp": timestamp.isoformat(timespec="seconds"),
        "battery_voltage": battery_voltage,
        "battery_percentage": battery_percentage,
        "solar_panel_voltage": solar_panel_voltage,
        "temperature": temperature,
        "cpu_usage": cpu_usage,
        "memory_usage": memory_usage,
        "signal_strength": signal_strength,
        "altitude_km": altitude,
        "velocity_km_s": velocity,
        "attitude_roll": attitude_roll,
        "attitude_pitch": attitude_pitch,
        "attitude_yaw": attitude_yaw,
        "status": status
    }


def load_existing_data():

    if not INITIAL_FILE.exists():
        raise FileNotFoundError(f"Initial file not found: {INITIAL_FILE}")

    files = [INITIAL_FILE]
    files.extend(sorted(PROJECT_DIR.glob("telemetry_incremental_*.csv")))

    dataframes = []

    for file in files:
        df = pd.read_csv(file)

        missing = set(COLUMNS) - set(df.columns)
        if missing:
            raise ValueError(f"{file.name}: missing columns {missing}")

        df = df[COLUMNS].copy()
        dataframes.append(df)

        print(f"Loaded: {file.name} ({len(df)} records)")

    all_data = pd.concat(dataframes, ignore_index=True)

    if all_data["telemetry_id"].isnull().any():
        raise ValueError("Null telemetry IDs found.")

    if all_data["telemetry_id"].duplicated().any():
        raise ValueError("Duplicate IDs found in historical files.")

    if not all_data["satellite_id"].isin(SATELLITES).all():
        raise ValueError("Unknown satellite ID found.")

    all_data["timestamp"] = pd.to_datetime(
        all_data["timestamp"], utc=True, errors="raise"
    )

    return all_data


def generate_incremental(rows):

    existing_df = load_existing_data()

    print("\nHistorical data summary:")
    print("Total existing records:", len(existing_df))

    last_timestamp = existing_df["timestamp"].max()
    base_time = last_timestamp + timedelta(minutes=1)

    last_sequences = {}

    for satellite_id in SATELLITES:

        satellite_records = existing_df[
            existing_df["satellite_id"] == satellite_id
        ]

        sequences = []

        for telemetry_id in satellite_records["telemetry_id"]:
            prefix = f"TEL-{satellite_id}-"

            if not str(telemetry_id).startswith(prefix):
                raise ValueError(f"Invalid telemetry ID: {telemetry_id}")

            sequences.append(int(str(telemetry_id)[len(prefix):]))

        last_sequences[satellite_id] = max(sequences)

    print("\nLast sequence per satellite:")
    for satellite_id, sequence in last_sequences.items():
        print(f"{satellite_id}: {sequence}")

    generated_rows = []
    satellite_ids = list(SATELLITES.keys())

    satellite_counts = {satellite_id: 0 for satellite_id in satellite_ids}

    for i in range(rows):

        satellite_id = satellite_ids[i % len(satellite_ids)]
        satellite_counts[satellite_id] += 1

        sequence = (
            last_sequences[satellite_id] + satellite_counts[satellite_id]
        )

        timestamp = base_time + timedelta(
            minutes=satellite_counts[satellite_id] - 1
        )

        generated_rows.append(
            generate_record(satellite_id, sequence, timestamp)
        )

    df = pd.DataFrame(generated_rows, columns=COLUMNS)

    if df["telemetry_id"].duplicated().any():
        raise ValueError("Duplicate IDs in generated batch.")

    if df["telemetry_id"].isin(existing_df["telemetry_id"]).any():
        raise ValueError("Generated IDs already exist in history.")

    timestamp_label = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")

    output_file = PROJECT_DIR / (
        f"telemetry_incremental_{timestamp_label}.csv"
    )

    df.to_csv(output_file, index=False)

    print("\nIncremental batch generated successfully!")
    print("Output file:", output_file.name)
    print("New records:", len(df))
    print("Historical records:", len(existing_df))
    print("Expected total records:", len(existing_df) + len(df))

    print("\nRecords per satellite:")
    print(df["satellite_id"].value_counts())

    print("\nStatus distribution:")
    print(df["status"].value_counts())

    print("\nFirst timestamp:", df["timestamp"].min())
    print("Last timestamp:", df["timestamp"].max())

    print("\nFirst records:")
    print(df.head().to_string(index=False))


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Satellite telemetry data generator"
    )

    parser.add_argument(
        "mode",
        choices=["analyze", "incremental"]
    )

    parser.add_argument(
        "--rows",
        type=int,
        default=500
    )

    args = parser.parse_args()

    if args.mode == "analyze":
        analyze_csv()

    elif args.mode == "incremental":
        if args.rows <= 0:
            parser.error("--rows must be greater than zero")

        random.seed()
        generate_incremental(args.rows)
