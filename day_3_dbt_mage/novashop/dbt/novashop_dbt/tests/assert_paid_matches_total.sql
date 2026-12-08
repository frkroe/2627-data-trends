-- Singular test (Exercise 3): a sold order should be paid in full.
-- dbt reports every row this query returns as a failure.
-- severity 'warn': show the problem, but do not stop the pipeline.
{{ config(severity='warn') }}

select order_id, order_total_eur, paid_eur
from {{ ref('fct_orders') }}
where is_sold
  and abs(order_total_eur - paid_eur) > 0.01
