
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
    player_id,
    context,
    prev,
    prev_player,
    prev_opp

from {{ source('trust_engine_raw', 'DRYAD_FIX') }}
