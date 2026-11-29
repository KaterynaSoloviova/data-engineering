
import os
from pathlib import Path

import pandas as pd
import snowflake.connector
from dotenv import load_dotenv


load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "dryad"
    / "rand.csv"
)


def load_dryad_rand_to_snowflake():

    # Read the original RAND dataset
    df = pd.read_csv(CSV_PATH, sep=";")

    # Convert missing values to None (SQL NULL)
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

        # Clear the table before reloading
        cursor.execute("TRUNCATE TABLE DRYAD_RAND")

        insert_query = """
            INSERT INTO DRYAD_RAND (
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
                CONTEXT,
                PREV,
                PREV_PLAYER,
                PREV_OPP
            )
            VALUES (
                %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s
            )
        """

        rows = list(
            df.itertuples(index=False, name=None)
        )

        cursor.executemany(insert_query, rows)

        print("\nDRYAD RAND DATA LOADED!")
        print("Rows inserted:", len(rows))

        cursor.close()

    finally:
        connection.close()


if __name__ == "__main__":
    load_dryad_rand_to_snowflake()

