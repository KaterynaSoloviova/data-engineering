
import os
import re
from pathlib import Path
from decimal import Decimal

import pandas as pd
import snowflake.connector
from dotenv import load_dotenv


# Load environment variables
load_dotenv()


# Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "bitcoin_otc.csv"
)


def load_bitcoin_to_snowflake():

    # Read processed CSV
    df = pd.read_csv(
        CSV_PATH,
        dtype={"timestamp": str}
    )

    # Connect to Snowflake
    connection = snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        authenticator=os.getenv("SNOWFLAKE_AUTHENTICATOR"),
        role=os.getenv("SNOWFLAKE_ROLE"),
        database="TRUST_ENGINE_DB",
        schema="RAW"
    )

    try:
        cursor = connection.cursor()

        # Clear previous data before reloading
        cursor.execute("TRUNCATE TABLE BITCOIN_OTC")

        # Prepare SQL INSERT statement
        insert_query = """
            INSERT INTO BITCOIN_OTC
            (
                SOURCE,
                TARGET,
                RATING,
                TIMESTAMP,
                DATETIME,
                TIMESTAMP_PRECISE
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        # Prepare rows for insertion
        rows = []

        for row in df.itertuples(index=False):

            # Read original datetime string
            datetime_text = row.datetime

            # Extract date, whole seconds and fractional seconds
            match = re.fullmatch(
                r"(.+):(\d{2})\.(\d+)\+00:00",
                datetime_text
            )

            if not match:
                raise ValueError(
                    f"Unexpected datetime format: {datetime_text}"
                )

            date_and_time = match.group(1)
            seconds = int(match.group(2))
            fraction = Decimal("0." + match.group(3))

            # Convert whole date and time to Unix seconds
            base_datetime = pd.Timestamp(
                date_and_time + ":" + f"{seconds:02d}",
                tz="UTC"
            )

            epoch = pd.Timestamp("1970-01-01", tz="UTC")

            whole_seconds = int(
                (base_datetime - epoch).total_seconds()
            )

            # Reconstruct precise Unix timestamp
            precise_timestamp = (
                Decimal(whole_seconds) + fraction
            )

            # Add prepared record
            rows.append((
                int(row.source),
                int(row.target),
                int(row.rating),
                whole_seconds,
                datetime_text,
                precise_timestamp
            ))

        # Insert all records into Snowflake
        cursor.executemany(
            insert_query,
            rows
        )

        print("\nBITCOIN OTC DATA LOADED!")
        print("Rows inserted:", len(rows))

        cursor.close()

    finally:
        connection.close()


if __name__ == "__main__":
    load_bitcoin_to_snowflake()
