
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
    / "UserInformation.csv"
)


def load_dryad_users_to_snowflake():

    # Read participant information
    df = pd.read_csv(CSV_PATH, sep=";")

    # Rename columns to match the Snowflake table
    df = df.rename(columns={
        "UserID": "USER_ID",
        "Age": "AGE",
        "Gender": "GENDER",
        "Was your decision influenced by what the other player did in the previous round":
            "INFLUENCED_BY_OPPONENT_PREVIOUS_ACTION",
        "Was your decision influenced by what you did in the previous round":
            "INFLUENCED_BY_OWN_PREVIOUS_ACTION",
        "Experiment Session": "EXPERIMENT_SESSION",
        "Treatment": "TREATMENT"
    })

    # Replace missing values with None (SQL NULL)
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
        cursor.execute("TRUNCATE TABLE DRYAD_USER_INFORMATION")

        insert_query = """
            INSERT INTO DRYAD_USER_INFORMATION (
                USER_ID,
                AGE,
                GENDER,
                INFLUENCED_BY_OPPONENT_PREVIOUS_ACTION,
                INFLUENCED_BY_OWN_PREVIOUS_ACTION,
                EXPERIMENT_SESSION,
                TREATMENT
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        rows = list(
            df.itertuples(index=False, name=None)
        )

        cursor.executemany(insert_query, rows)

        print("\nDRYAD USER INFORMATION LOADED!")
        print("Rows inserted:", len(rows))

        cursor.close()

    finally:
        connection.close()


if __name__ == "__main__":
    load_dryad_users_to_snowflake()
