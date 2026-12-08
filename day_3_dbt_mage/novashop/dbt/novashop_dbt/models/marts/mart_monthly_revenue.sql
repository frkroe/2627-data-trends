{{ config(enabled=false) }}  -- Exercise 2c: delete this line when you start this exercise
-- Exercise 2: revenue per month and product category (only sold orders).
-- The joins are given: complete the 3 gaps.
select
    o.order_month,
    p.category,
    count(distinct o.order_id)          as n_orders,
    sum(i.quantity)                     as n_units,
    round(sum(___), 2)                  as revenue_eur   -- 1) which column of order items holds the money?
from {{ ref('stg_order_items') }} i
join {{ ref('stg_orders') }} o   on i.order_id = o.order_id
join {{ ref('stg_products') }} p on i.product_id = p.product_id
where ___                                                  -- 2) only sold orders (stg_orders has a flag for that)
group by ___                                               -- 3) the two columns that are not aggregated
order by o.order_month, p.category
