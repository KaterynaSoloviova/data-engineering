
import os
from pathlib import Path

import pandas as pd
import snowflake.connector
from dotenv import load_dotenv


# Load environment variables
load_dotenv()


# Define project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DRYAD_PATH = PROJECT_ROOT / "data" / "raw" / "dryad"


def load_dryad_fix_to_snowflake():

    # Read FIX dataset
    df = pd.read_csv(
        DRYAD_PATH / "fix.csv",
        sep=";"
    )

    # Replace pandas missing values with None
    df = df.astype(object).where(pd.notna(df), None)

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
        cursor.execute("TRUNCATE TABLE DRYAD_FIX")

        # Prepare INSERT query
        insert_query = """
            INSERT INTO DRYAD_FIX (
                ROUND,
                PLAYER,
                ACTION_PLAYER,
                OPPONENT,
                ACTION_OPPONENT,
                PAYOFF,
                TIME_PHP,
                TIME_JS,
                TREATMENT,
                SESSION,
                PLAYER_ID,
                CONTEXT,
                PREV,
                PREV_PLAYER,
                PREV_OPP
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s
            )
        """

        # Convert DataFrame rows into tuples
        rows = list(
            df.itertuples(
                index=False,
                name=None
            )
        )

        # Insert records into Snowflake
        cursor.executemany(
            insert_query,
            rows
        )

        print("\nDRYAD FIX DATA LOADED!")
        print("Rows inserted:", len(rows))

        cursor.close()

    finally:
        connection.close()


if __name__ == "__main__":
    load_dryad_fix_to_snowflake()
