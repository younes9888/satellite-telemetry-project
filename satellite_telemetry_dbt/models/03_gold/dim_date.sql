{{
    config(
        materialized = 'table',
        transient = false,
        tags = ['gold', 'dimension', 'date']
    )
}}

WITH dates AS (

    SELECT DISTINCT
        TO_DATE(telemetry_timestamp) AS full_date

    FROM {{ ref('slv_satellite_telemetry') }}

    WHERE telemetry_timestamp IS NOT NULL

)

SELECT
    TO_NUMBER(TO_CHAR(full_date, 'YYYYMMDD')) AS date_key,

    full_date,

    YEAR(full_date) AS year,
    QUARTER(full_date) AS quarter,
    MONTH(full_date) AS month,
    MONTHNAME(full_date) AS month_name,

    DAY(full_date) AS day,
    DAYOFWEEKISO(full_date) AS day_of_week,
    DAYNAME(full_date) AS day_name,

    CASE
        WHEN DAYOFWEEKISO(full_date) IN (6, 7)
        THEN TRUE
        ELSE FALSE
    END AS is_weekend

FROM dates
