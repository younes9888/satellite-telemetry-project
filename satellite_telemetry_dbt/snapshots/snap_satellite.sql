
{% snapshot snap_satellite %}

{{
    config(
        target_schema = '02_SILVER',
        unique_key = 'satellite_id',
        strategy = 'check',
        check_cols = ['satellite_type']
    )
}}

SELECT DISTINCT
    satellite_id,
    satellite_type

FROM {{ ref('slv_satellite_telemetry') }}

{% endsnapshot %}
