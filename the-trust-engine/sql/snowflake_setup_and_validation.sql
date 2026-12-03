
-- ============================================================
-- THE TRUST ENGINE
-- Snowflake Database Setup, Data Validation and Analysis
-- ============================================================
--
-- Purpose:
-- 1. Create the database and RAW schema.
-- 2. Create tables for the Bitcoin OTC and Dryad datasets.
-- 3. Inspect and validate the loaded raw data.
-- 4. Create a warehouse for data processing.
-- 5. Verify dbt staging and mart models.
--
-- Note:
-- Data ingestion was performed separately using Python.
-- This script prepares the Snowflake structure and validates
-- the data and transformation results.
-- ============================================================


-- ============================================================
-- 1. DATABASE AND RAW SCHEMA SETUP
-- ============================================================

-- Create the main project database if it does not exist.
CREATE DATABASE IF NOT EXISTS TRUST_ENGINE_DB;

-- Create the RAW schema for storing source data.
CREATE SCHEMA IF NOT EXISTS TRUST_ENGINE_DB.RAW;

-- Verify that the schema was created.
SHOW SCHEMAS IN DATABASE TRUST_ENGINE_DB;


-- ============================================================
-- 2. BITCOIN OTC DATASET
-- ============================================================

-- Create the raw table for Bitcoin OTC trust ratings.
-- SOURCE: user who submitted the rating.
-- TARGET: user who received the rating.
-- RATING: trust score from -10 to +10.
-- TIMESTAMP: original Unix timestamp.
-- DATETIME: timestamp converted to a timezone-aware format.

CREATE TABLE IF NOT EXISTS TRUST_ENGINE_DB.RAW.BITCOIN_OTC (
    SOURCE NUMBER,
    TARGET NUMBER,
    RATING NUMBER,
    TIMESTAMP NUMBER,
    DATETIME TIMESTAMP_TZ
);

-- Inspect the table structure.
DESCRIBE TABLE TRUST_ENGINE_DB.RAW.BITCOIN_OTC;

-- Check the total number of loaded records.
SELECT COUNT(*) AS TOTAL_ROWS
FROM TRUST_ENGINE_DB.RAW.BITCOIN_OTC;

-- Preview the first 10 records.
SELECT *
FROM TRUST_ENGINE_DB.RAW.BITCOIN_OTC
LIMIT 10;

-- Check the distribution of trust ratings.
SELECT
    RATING,
    COUNT(*) AS TOTAL
FROM TRUST_ENGINE_DB.RAW.BITCOIN_OTC
GROUP BY RATING
ORDER BY RATING;


-- ------------------------------------------------------------
-- 2.1. Timestamp Precision
-- ------------------------------------------------------------

-- Add a column to preserve fractional timestamp precision.
ALTER TABLE TRUST_ENGINE_DB.RAW.BITCOIN_OTC
ADD COLUMN TIMESTAMP_PRECISE NUMBER(20,9);

-- Inspect the original and additional timestamp fields.
SELECT
    SOURCE,
    TARGET,
    RATING,
    TIMESTAMP,
    TIMESTAMP_PRECISE,
    DATETIME
FROM TRUST_ENGINE_DB.RAW.BITCOIN_OTC
LIMIT 5;

-- Display the timezone-aware datetime with nanosecond precision.
SELECT
    TO_VARCHAR(
        DATETIME,
        'YYYY-MM-DD HH24:MI:SS.FF9 TZHTZM'
    ) AS PRECISE_DATETIME,
    TIMESTAMP_PRECISE
FROM TRUST_ENGINE_DB.RAW.BITCOIN_OTC
LIMIT 5;

-- Recheck the total number of records.
SELECT COUNT(*) AS TOTAL_ROWS
FROM TRUST_ENGINE_DB.RAW.BITCOIN_OTC;


-- ============================================================
-- 3. DRYAD DATASET
-- ============================================================

-- Create the table for the FIX treatment.
-- FIX represents interactions between fixed partners.

CREATE TABLE IF NOT EXISTS TRUST_ENGINE_DB.RAW.DRYAD_FIX (
    ROUND NUMBER,
    PLAYER VARCHAR,
    ACTION_PLAYER VARCHAR,
    OPPONENT VARCHAR,
    ACTION_OPPONENT VARCHAR,
    PAYOFF NUMBER,
    TIME_PHP VARCHAR,
    TIME_JS NUMBER,
    TREATMENT VARCHAR,
    SESSION VARCHAR,
    PLAYER_ID NUMBER,
    CONTEXT VARCHAR,
    PREV VARCHAR,
    PREV_PLAYER VARCHAR,
    PREV_OPP VARCHAR
);

-- Inspect the FIX table structure.
DESCRIBE TABLE TRUST_ENGINE_DB.RAW.DRYAD_FIX;

-- Check the number of records.
SELECT COUNT(*) AS TOTAL_ROWS
FROM TRUST_ENGINE_DB.RAW.DRYAD_FIX;

-- Check the availability of previous-action information.
SELECT
    COUNT(*) AS TOTAL_ROWS,
    COUNT(PREV_PLAYER) AS NON_NULL_PREV_PLAYER,
    COUNT(PREV_OPP) AS NON_NULL_PREV_OPP
FROM TRUST_ENGINE_DB.RAW.DRYAD_FIX;


-- ------------------------------------------------------------
-- 3.1. Dryad Random Treatment
-- ------------------------------------------------------------

-- Create the table for the RAND treatment.
-- RAND represents interactions between randomly selected partners.

CREATE TABLE IF NOT EXISTS TRUST_ENGINE_DB.RAW.DRYAD_RAND (
    ROUND NUMBER,
    PLAYER VARCHAR,
    ACTION_PLAYER VARCHAR,
    OPPONENT VARCHAR,
    ACTION_OPPONENT VARCHAR,
    PAYOFF NUMBER,
    TIME_PHP VARCHAR,
    TIME_JS NUMBER,
    TREATMENT VARCHAR,
    SESSION VARCHAR,
    CONTEXT VARCHAR,
    PREV VARCHAR,
    PREV_PLAYER VARCHAR,
    PREV_OPP VARCHAR
);

-- Inspect the RAND table structure.
DESCRIBE TABLE TRUST_ENGINE_DB.RAW.DRYAD_RAND;

-- Check the number of records and previous-action fields.
SELECT
    COUNT(*) AS TOTAL_ROWS,
    COUNT(PREV_PLAYER) AS NON_NULL_PREV_PLAYER,
    COUNT(PREV_OPP) AS NON_NULL_PREV_OPP
FROM TRUST_ENGINE_DB.RAW.DRYAD_RAND;


-- ------------------------------------------------------------
-- 3.2. Dryad User Information
-- ------------------------------------------------------------

-- Create a table for participant-level information.
-- It contains demographic and questionnaire information.

CREATE TABLE IF NOT EXISTS TRUST_ENGINE_DB.RAW.DRYAD_USER_INFORMATION (
    USER_ID VARCHAR,
    AGE NUMBER,
    GENDER VARCHAR,
    INFLUENCED_BY_OPPONENT_PREVIOUS_ACTION VARCHAR,
    INFLUENCED_BY_OWN_PREVIOUS_ACTION VARCHAR,
    EXPERIMENT_SESSION VARCHAR,
    TREATMENT VARCHAR
);

-- Inspect the participant information table.
DESCRIBE TABLE TRUST_ENGINE_DB.RAW.DRYAD_USER_INFORMATION;

-- Check the availability of participant information.
SELECT
    COUNT(*) AS TOTAL_PARTICIPANTS,
    COUNT(AGE) AS PARTICIPANTS_WITH_AGE,
    COUNT(INFLUENCED_BY_OPPONENT_PREVIOUS_ACTION)
        AS ANSWERS_ABOUT_OPPONENT,
    COUNT(INFLUENCED_BY_OWN_PREVIOUS_ACTION)
        AS ANSWERS_ABOUT_OWN_ACTION
FROM TRUST_ENGINE_DB.RAW.DRYAD_USER_INFORMATION;


-- ============================================================
-- 4. COMPUTE WAREHOUSE
-- ============================================================

-- Create a small warehouse for project data processing.
-- AUTO_SUSPEND reduces unnecessary compute costs.
-- AUTO_RESUME starts the warehouse when queries are executed.
-- INITIALLY_SUSPENDED prevents automatic startup after creation.

CREATE WAREHOUSE IF NOT EXISTS TRUST_ENGINE_WH
    WAREHOUSE_SIZE = 'X-SMALL'
    AUTO_SUSPEND = 60
    AUTO_RESUME = TRUE
    MIN_CLUSTER_COUNT = 1
    MAX_CLUSTER_COUNT = 1
    INITIALLY_SUSPENDED = TRUE;

-- Verify the warehouse configuration.
SHOW WAREHOUSES LIKE 'TRUST_ENGINE_WH';


-- ============================================================
-- 5. DBT STAGING MODELS VALIDATION
-- ============================================================

-- Check the number of records in the Bitcoin OTC staging model.
SELECT COUNT(*) AS TOTAL_ROWS
FROM TRUST_ENGINE_DB.DBT_DEV.STG_BITCOIN_OTC;

-- Compare the record counts across the three staging models.
-- This helps verify that the source datasets were processed.

SELECT
    'BITCOIN OTC' AS DATASET,
    COUNT(*) AS TOTAL_ROWS
FROM TRUST_ENGINE_DB.DBT_DEV.STG_BITCOIN_OTC

UNION ALL

SELECT
    'DRYAD FIX',
    COUNT(*)
FROM TRUST_ENGINE_DB.DBT_DEV.STG_DRYAD_FIX

UNION ALL

SELECT
    'DRYAD RAND',
    COUNT(*)
FROM TRUST_ENGINE_DB.DBT_DEV.STG_DRYAD_RAND;


-- ============================================================
-- 6. DBT MART MODELS VALIDATION
-- ============================================================

-- Inspect the Dryad cooperation analysis.
-- Results are grouped by treatment.

SELECT *
FROM TRUST_ENGINE_DB.DBT_DEV.MART_DRYAD_COOPERATION
ORDER BY TREATMENT;

-- Inspect the users with the highest number of received ratings.
-- This helps explore user activity and reputation.

SELECT *
FROM TRUST_ENGINE_DB.DBT_DEV.MART_BITCOIN_USER_REPUTATION
ORDER BY RATINGS_RECEIVED DESC
LIMIT 10;

-- Check the number of users in the reputation mart.
SELECT COUNT(*) AS TOTAL_USERS
FROM TRUST_ENGINE_DB.DBT_DEV.MART_BITCOIN_USER_REPUTATION;


-- ============================================================
-- 7. SNOWFLAKE CONNECTION DIAGNOSTICS
-- ============================================================

-- Display the current Snowflake account and user information.
-- Used to verify the active connection.

SELECT
    CURRENT_ACCOUNT() AS ACCOUNT_LOCATOR,
    CURRENT_ORGANIZATION_NAME() AS ORGANIZATION_NAME,
    CURRENT_REGION() AS REGION,
    CURRENT_USER() AS CURRENT_USER;

-- Check the account name.
SELECT CURRENT_ACCOUNT_NAME();


-- ============================================================
-- END OF SCRIPT
-- ============================================================
