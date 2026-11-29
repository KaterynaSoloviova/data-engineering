
{{
    config(materialized='table')
}}

with fix_data as (

    select
        'FIX' as treatment,
        action_player
    from {{ ref('stg_dryad_fix') }}

),

rand_data as (

    select
        'RAND' as treatment,
        action_player
    from {{ ref('stg_dryad_rand') }}

),

combined_data as (

    select * from fix_data

    union all

    select * from rand_data

)

select
    treatment,

    count(*) as total_interactions,

    sum(
        case
            when action_player = 'C' then 1
            else 0
        end
    ) as cooperation_count,

    sum(
        case
            when action_player = 'D' then 1
            else 0
        end
    ) as defection_count,

    round(
        100.0 * sum(
            case
                when action_player = 'C' then 1
                else 0
            end
        ) / count(*),
        2
    ) as cooperation_rate

from combined_data

group by treatment
