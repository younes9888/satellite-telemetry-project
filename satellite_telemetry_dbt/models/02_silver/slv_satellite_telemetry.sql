{{
    config(
        materialized = 'incremental',
        unique_key = 'telemetry_id',
        incremental_strategy = 'merge',
        transient = false,
        tags = ['silver', 'satellite', 'telemetry']
    )
}}

WITH bronze AS (

    SELECT *
    FROM {{ ref('brz_satellite_telemetry') }}

    {% if is_incremental() %}

        WHERE ingestion_timestamp >= (
            SELECT DATEADD(
                day,
                -3,
                MAX(ingestion_timestamp)
            )
            FROM {{ this }}
        )

    {% endif %}

),

deduplicated AS (

    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY telemetry_id
            ORDER BY ingestion_timestamp DESC
        ) AS row_num

    FROM bronze

),

cleaned AS (

    SELECT
        telemetry_id,
        satellite_id,
        satellite_type,
        telemetry_timestamp,

        battery_voltage,
        battery_percentage,
        solar_panel_voltage,
        temperature,
        cpu_usage,
        memory_usage,
        signal_strength,
        altitude_km,
        velocity_km_s,

        attitude_roll,
        attitude_pitch,
        attitude_yaw,

        {{ normalize_satellite_status('raw_status') }}
            AS satellite_status,

        source_file,
        ingestion_timestamp,

        CASE
            WHEN battery_voltage < 0
              OR battery_percentage < 0
              OR battery_percentage > 100
              OR solar_panel_voltage < 0
              OR cpu_usage < 0
              OR cpu_usage > 100
              OR memory_usage < 0
              OR memory_usage > 100
              OR altitude_km < 0
              OR velocity_km_s < 0
            THEN FALSE
            ELSE TRUE
        END AS is_valid_measurement

    FROM deduplicated
    WHERE row_num = 1

)

SELECT *
FROM cleaned
