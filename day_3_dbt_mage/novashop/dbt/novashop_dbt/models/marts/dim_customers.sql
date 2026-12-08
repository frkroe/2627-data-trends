{{ config(enabled=false) }}  -- Exercise 2b: delete this line when you start this exercise
-- Exercise 2: one row per customer, with lifetime metrics (only sold orders count).
with customer_orders as (
    select
        customer_id,
        min(order_day)          as first_order_day,
        max(order_day)          as last_order_day,
        count(*)                as n_orders,
        sum(order_total_eur)    as lifetime_value_eur
    from {{ ref('fct_orders') }}
    where ___
    group by customer_id
)

select
    c.customer_id,
    c.full_name,
    c.email,
    c.city,
    c.signup_date,
    c.is_active,
    co.first_order_day,
    co.last_order_day,
    coalesce(co.n_orders, 0)                      as n_orders,
    round(coalesce(co.lifetime_value_eur, 0), 2)  as lifetime_value_eur
from {{ ref('stg_customers') }} c
left join customer_orders co on ___
