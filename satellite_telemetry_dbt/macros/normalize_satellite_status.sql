{% macro normalize_satellite_status(column_name) %}

    CASE UPPER(TRIM({{ column_name }}))

        WHEN 'NOMINAL' THEN 'NOMINAL'
        WHEN 'WARNING' THEN 'WARNING'
        WHEN 'CRITICAL' THEN 'CRITICAL'

        ELSE 'UNKNOWN'

    END

{% endmacro %}