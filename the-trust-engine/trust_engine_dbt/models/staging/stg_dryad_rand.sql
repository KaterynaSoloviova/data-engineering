
{{
    config(materialized='view')
}}

select
    round,
    player,
    action_player,
    opponent,
    action_opponent,
    payoff,
    treatment,
    session,
    context,
    prev,
    prev_player,
    prev_opp

from {{ source('trust_engine_raw', 'DRYAD_RAND') }}
