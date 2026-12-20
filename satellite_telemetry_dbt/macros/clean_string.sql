
{% macro clean_string(column_name, uppercase=false) %}

    {% if uppercase %}
        UPPER(NULLIF(TRIM(CAST({{ column_name }} AS VARCHAR)), ''))
    {% else %}
        NULLIF(TRIM(CAST({{ column_name }} AS VARCHAR)), '')
    {% endif %}

{% endmacro %}
