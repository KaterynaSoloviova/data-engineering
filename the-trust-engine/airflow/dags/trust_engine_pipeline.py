
# Airflow DAG definition for THE TRUST ENGINE

from datetime import datetime
from pathlib import Path
import csv
import subprocess

from airflow.sdk import dag, task


DATA_DIR = Path("/opt/airflow/project/data/processed")

REQUIRED_FILES = [
    "bitcoin_otc.csv",
    "dryad_fix.csv",
    "dryad_rand.csv",
    "dryad_user_information.csv",
    "simulation_events.csv",
]

REQUIRED_COLUMNS = {
    "bitcoin_otc.csv": [
        "source", "target", "rating", "timestamp", "datetime"
    ],
    "dryad_fix.csv": [
        "round", "player", "action_player", "opponent",
        "action_opponent", "payoff", "treatment", "session",
        "interaction_type", "player_id"
    ],
    "dryad_rand.csv": [
        "round", "player", "action_player", "opponent",
        "action_opponent", "payoff", "treatment", "session",
        "interaction_type"
    ],
    "dryad_user_information.csv": [
        "UserID", "Age", "Treatment"
    ],
    "simulation_events.csv": [
        "event_timestamp", "event_number", "agent_1_id",
        "agent_2_id", "round", "agent_1_action",
        "agent_2_action", "agent_1_score", "agent_2_score"
    ],
}


@dag(
    dag_id="trust_engine_pipeline",
    description="Validate THE TRUST ENGINE datasets and run dbt transformations",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["trust-engine", "data-pipeline"],
)
def trust_engine_pipeline():

    # TASK 1: Check that all required data files exist
    @task
    def check_data_files():
        print("Checking THE TRUST ENGINE datasets...")

        for filename in REQUIRED_FILES:
            file_path = DATA_DIR / filename

            if not file_path.exists():
                raise FileNotFoundError(
                    f"Required dataset not found: {filename}"
                )

            if file_path.stat().st_size == 0:
                raise ValueError(
                    f"Dataset is empty: {filename}"
                )

            print(f"OK: {filename}")

        print("All required datasets are available!")

    # TASK 2: Check CSV column structures
    @task
    def check_csv_schemas():
        print("Checking CSV column structures...")

        for filename, required_columns in REQUIRED_COLUMNS.items():
            file_path = DATA_DIR / filename

            with open(
                file_path,
                mode="r",
                encoding="utf-8-sig",
                newline=""
            ) as csv_file:
                reader = csv.reader(csv_file)
                actual_columns = next(reader, [])

            missing_columns = (
                set(required_columns) - set(actual_columns)
            )

            if missing_columns:
                raise ValueError(
                    f"{filename} is missing columns: "
                    f"{sorted(missing_columns)}"
                )

            print(f"OK: {filename} — schema is valid")

        print("All CSV schemas are valid!")

    # TASK 3: Check data values
    @task
    def check_data_quality():
        print("Checking data values...")

        # Validate Bitcoin OTC ratings
        with open(
            DATA_DIR / "bitcoin_otc.csv",
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as csv_file:
            rows = csv.DictReader(csv_file)
            count = 0

            for row in rows:
                count += 1

                try:
                    rating = int(row["rating"])
                except (ValueError, TypeError):
                    raise ValueError(
                        f"Invalid Bitcoin rating at row {count + 1}"
                    )

                if not -10 <= rating <= 10:
                    raise ValueError(
                        f"Unexpected Bitcoin rating: {rating}"
                    )

                if not row["source"] or not row["target"]:
                    raise ValueError(
                        f"Missing Bitcoin user ID at row {count + 1}"
                    )

            if count == 0:
                raise ValueError("Bitcoin OTC contains no data rows")

        print(f"OK: Bitcoin OTC — {count} rows checked")

        # Validate Dryad player actions
        for filename in ["dryad_fix.csv", "dryad_rand.csv"]:
            with open(
                DATA_DIR / filename,
                mode="r",
                encoding="utf-8-sig",
                newline=""
            ) as csv_file:
                rows = csv.DictReader(csv_file)
                count = 0

                for row in rows:
                    count += 1

                    for column in ["action_player", "action_opponent"]:
                        action = row[column].strip()

                        if action not in {"C", "D"}:
                            raise ValueError(
                                f"Invalid action in {filename}, "
                                f"row {count + 1}, column {column}: "
                                f"{action}"
                            )

                if count == 0:
                    raise ValueError(
                        f"{filename} contains no data rows"
                    )

            print(f"OK: {filename} — {count} rows checked")

        # Validate simulation actions
        with open(
            DATA_DIR / "simulation_events.csv",
            mode="r",
            encoding="utf-8-sig",
            newline=""
        ) as csv_file:
            rows = csv.DictReader(csv_file)
            count = 0

            for row in rows:
                count += 1

                for column in ["agent_1_action", "agent_2_action"]:
                    action = row[column].strip()

                    if action not in {"C", "D"}:
                        raise ValueError(
                            f"Invalid simulation action at row "
                            f"{count + 1}: {action}"
                        )

            if count == 0:
                raise ValueError(
                    "Simulation events contain no data rows"
                )

        print(f"OK: Simulation events — {count} rows checked")
        print("All data quality checks passed!")

    # TASK 4: Run dbt models and tests in Snowflake
    @task
    def run_dbt_build():
        print("Starting dbt build...")

        dbt_command = [
            "/home/airflow/dbt-venv/bin/dbt",
            "build",
            "--project-dir",
            "/opt/airflow/project/trust_engine_dbt",
            "--profiles-dir",
            "/home/airflow/.dbt",
            "--log-path",
            "/tmp/dbt-logs",
            "--target-path",
            "/tmp/dbt-target",
        ]

        subprocess.run(
            dbt_command,
            check=True,
            cwd="/opt/airflow/project/trust_engine_dbt",
        )

        print("dbt build completed successfully!")

    # Define task dependencies
    files_check = check_data_files()
    schema_check = check_csv_schemas()
    quality_check = check_data_quality()
    dbt_build = run_dbt_build()

    files_check >> schema_check >> quality_check >> dbt_build


trust_engine_pipeline()
