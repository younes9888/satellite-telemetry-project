{% test is_between(model, column_name, min_value=none, max_value=none) %}

SELECT
    {{ column_name }} AS invalid_value
FROM {{ model }}
WHERE
    {% if min_value is not none and max_value is not none %}
        {{ column_name }} < {{ min_value }}
        OR {{ column_name }} > {{ max_value }}

    {% elif min_value is not none %}
        {{ column_name }} < {{ min_value }}

    {% elif max_value is not none %}
        {{ column_name }} > {{ max_value }}

    {% else %}
        FALSE
    {% endif %}

{% endtest %}