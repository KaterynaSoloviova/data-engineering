
{{
    config(materialized='view')
}}

select
    source,
    target,
    rating,
    timestamp,
    datetime,
    timestamp_precise

from {{ source('trust_engine_raw', 'BITCOIN_OTC') }}
