
import pandas as pd

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "simulation"
    / "kafka_interactions.csv"
)

OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "simulation_events.csv"
)


def prepare_simulation_data():

    df = pd.read_csv(INPUT_PATH)

    # Keep events with timestamps and event numbers
    df = df.dropna(
        subset=["event_timestamp", "event_number"]
    ).copy()

    # Convert event number to integer
    df["event_number"] = df["event_number"].astype(int)

    # Sort events by event number
    df = df.sort_values("event_number")

    # Remove duplicate events
    df = df.drop_duplicates(
        subset=["event_number"]
    )

    # Save processed data
    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(OUTPUT_PATH, index=False)

    print("SIMULATION DATA PREPARED")
    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Saved to:", OUTPUT_PATH)


if __name__ == "__main__":
    prepare_simulation_data()

