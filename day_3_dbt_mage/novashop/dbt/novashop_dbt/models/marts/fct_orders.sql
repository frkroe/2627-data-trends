{{ config(enabled=false) }}  -- Exercise 2a: delete this line when you start this exercise
-- Exercise 2: one row per order, with its totals.
-- Uses ref() so dbt knows the dependencies (the DAG).
with items as (
    select
        order_id,
        count(*)             as n_lines,
        sum(quantity)        as n_units,
        sum(line_total_eur)  as order_total_eur
    from {{ ref('stg_order_items') }}
    group by order_id
),

payments as (
    select
        order_id,
        sum(amount_eur) as paid_eur
    from {{ ref('stg_payments') }}
    where payment_status = 'success'
    group by order_id
)

select
    o.order_id,
    o.customer_id,
    o.ordered_at,
    o.order_day,
    o.order_month,
    o.status,
    o.channel,
    o.is_sold,
    coalesce(i.n_lines, 0)               as n_lines,
    coalesce(i.n_units, 0)               as n_units,
    round(coalesce(i.order_total_eur, 0), 2) as order_total_eur,
    round(coalesce(p.paid_eur, 0), 2)    as paid_eur
from {{ ref('___') }} o
left join items i    on ___
left join payments p on ___
