{{
    config(
        materialized = 'incremental',
        unique_key = 'telemetry_id',
        incremental_strategy = 'merge',
        transient = false,
        tags = ['gold', 'fact', 'telemetry']
    )
}}

WITH telemetry AS (

    SELECT *
    FROM {{ ref('slv_satellite_telemetry') }}

    {% if is_incremental() %}
        WHERE ingestion_timestamp >= (
            SELECT DATEADD(day, -3, MAX(ingestion_timestamp))
            FROM {{ this }}
        )
    {% endif %}

),

satellites AS (

    SELECT *
    FROM {{ ref('dim_satellite') }}

),

dates AS (

    SELECT *
    FROM {{ ref('dim_date') }}

)

SELECT
    telemetry.telemetry_id,

    satellites.satellite_key,
    dates.date_key,

    telemetry.telemetry_timestamp,

    telemetry.battery_voltage,
    telemetry.battery_percentage,
    telemetry.solar_panel_voltage,
    telemetry.temperature,

    telemetry.cpu_usage,
    telemetry.memory_usage,
    telemetry.signal_strength,

    telemetry.altitude_km,
    telemetry.velocity_km_s,

    telemetry.attitude_roll,
    telemetry.attitude_pitch,
    telemetry.attitude_yaw,

    telemetry.satellite_status,
    telemetry.is_valid_measurement,

    telemetry.source_file,
    telemetry.ingestion_timestamp

FROM telemetry

LEFT JOIN satellites
    ON telemetry.satellite_id = satellites.satellite_id

LEFT JOIN dates
    ON TO_DATE(telemetry.telemetry_timestamp) = dates.full_date
