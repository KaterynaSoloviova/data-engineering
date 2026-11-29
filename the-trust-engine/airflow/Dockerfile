
FROM apache/airflow:3.4.0

USER airflow

# Create an isolated Python environment for dbt
RUN python -m venv /home/airflow/dbt-venv

# Install dbt and the Snowflake adapter separately
RUN /home/airflow/dbt-venv/bin/pip install --no-cache-dir \
    "dbt-core==1.13.0b1" \
    "dbt-snowflake==1.12.5"
