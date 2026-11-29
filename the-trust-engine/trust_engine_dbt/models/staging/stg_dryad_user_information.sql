
{{ config(materialized='view') }}

select
    user_id,
    age,
    gender,
    influenced_by_opponent_previous_action,
    influenced_by_own_previous_action,
    experiment_session,
    treatment

from {{ source('trust_engine_raw', 'DRYAD_USER_INFORMATION') }}
