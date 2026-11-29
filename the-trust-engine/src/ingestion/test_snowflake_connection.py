
import os

import snowflake.connector
from dotenv import load_dotenv

load_dotenv()


def test_connection():

    print("Connecting to Snowflake using OAuth...")

    connection = snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        authenticator=os.getenv("SNOWFLAKE_AUTHENTICATOR"),
        role=os.getenv("SNOWFLAKE_ROLE")
    )

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                CURRENT_USER(),
                CURRENT_ROLE(),
                CURRENT_VERSION()
        """)

        result = cursor.fetchone()

        print("\nSNOWFLAKE CONNECTION SUCCESSFUL!")
        print("User:", result[0])
        print("Role:", result[1])
        print("Version:", result[2])

        cursor.close()

    finally:
        connection.close()


if __name__ == "__main__":
    test_connection()
