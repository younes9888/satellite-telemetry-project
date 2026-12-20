SELECT
    telemetry_id,
    battery_voltage,
    battery_percentage,
    solar_panel_voltage,
    cpu_usage,
    memory_usage,
    altitude_km,
    velocity_km_s
FROM {{ ref('brz_satellite_telemetry') }}
WHERE
       battery_voltage < 0
    OR battery_percentage < 0
    OR battery_percentage > 100
    OR solar_panel_voltage < 0
    OR cpu_usage < 0
    OR cpu_usage > 100
    OR memory_usage < 0
    OR memory_usage > 100
    OR altitude_km < 0
    OR velocity_km_s < 0
