-- 🚀 Exercise 5: a macro is reusable SQL. Use it in stg_orders: {{ is_sold('status') }}
{% macro is_sold(status_column) %}
    {{ status_column }} in ('completed', 'shipped')
{% endmacro %}
