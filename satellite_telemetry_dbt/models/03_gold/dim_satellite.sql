{{
    config(
        materialized = 'table',
        transient = false,
        tags = ['gold', 'dimension', 'satellite']
    )
}}

WITH satellites AS (

    SELECT DISTINCT
        satellite_id,
        satellite_type

    FROM {{ ref('slv_satellite_telemetry') }}

)

SELECT
    MD5(UPPER(TRIM(satellite_id))) AS satellite_key,
    satellite_id,
    satellite_type

FROM satellites
