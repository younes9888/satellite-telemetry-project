{{
    config(
        materialized = 'view',
        tags = ['bronze', 'satellite', 'telemetry']
    )
}}

WITH source_data AS (

    SELECT *
    FROM {{ source('satellite_raw', 'satellite_telemetry') }}

),

bronze AS (

    SELECT
        -- Primary identifiers
        TELEMETRY_ID::VARCHAR          AS telemetry_id,
        SATELLITE_ID::VARCHAR          AS satellite_id,
        SATELLITE_TYPE::VARCHAR        AS satellite_type,

        -- Measurement timestamp
        "TELEMETRY_TIMESTAMP"::TIMESTAMP_TZ      AS telemetry_timestamp,

        -- Electrical measurements
        BATTERY_VOLTAGE::FLOAT         AS battery_voltage,
        BATTERY_PERCENTAGE::FLOAT      AS battery_percentage,
        SOLAR_PANEL_VOLTAGE::FLOAT     AS solar_panel_voltage,

        -- Satellite system measurements
        TEMPERATURE::FLOAT             AS temperature,
        CPU_USAGE::FLOAT               AS cpu_usage,
        MEMORY_USAGE::FLOAT            AS memory_usage,
        SIGNAL_STRENGTH::FLOAT         AS signal_strength,

        -- Orbital measurements
        ALTITUDE_KM::FLOAT             AS altitude_km,
        VELOCITY_KM_S::FLOAT           AS velocity_km_s,

        -- Satellite attitude
        ATTITUDE_ROLL::FLOAT           AS attitude_roll,
        ATTITUDE_PITCH::FLOAT          AS attitude_pitch,
        ATTITUDE_YAW::FLOAT            AS attitude_yaw,

        -- Original operational status
        UPPER(TRIM(STATUS))            AS raw_status,

        -- Data lineage
        SOURCE_FILE::VARCHAR           AS source_file,
        INGESTION_TIMESTAMP::TIMESTAMP_TZ
                                        AS ingestion_timestamp

    FROM source_data

)

SELECT *
FROM bronze
