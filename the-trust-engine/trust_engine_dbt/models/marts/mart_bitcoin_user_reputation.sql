
{{
    config(materialized='table')
}}

select
    target as user_id,

    count(*) as ratings_received,

    round(avg(rating), 2) as mean_rating,

    sum(
        case
            when rating > 0 then 1
            else 0
        end
    ) as positive_ratings,

    round(
        100.0 * sum(
            case
                when rating > 0 then 1
                else 0
            end
        ) / count(*),
        2
    ) as positive_rate_pct

from {{ ref('stg_bitcoin_otc') }}

group by target
