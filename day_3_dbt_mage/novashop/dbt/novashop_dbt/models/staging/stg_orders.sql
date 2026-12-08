-- Example staging model (complete): one row per order, renamed and typed columns.
select
    order_id,
    customer_id,
    order_date                          as ordered_at,
    cast(order_date as date)            as order_day,
    cast(date_trunc('month', order_date) as date) as order_month,
    status,
    channel,
    status in ('completed', 'shipped')  as is_sold
from {{ source('silver', 'orders') }}
