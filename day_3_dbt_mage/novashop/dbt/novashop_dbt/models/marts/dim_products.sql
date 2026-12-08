-- One row per product, with sales and review metrics (complete, read it!).
with sales as (
    select
        i.product_id,
        sum(i.quantity) filter (where o.is_sold)                       as units_sold,
        round(sum(i.line_total_eur) filter (where o.is_sold), 2)       as revenue_eur,
        round(100 * avg(case when o.status = 'returned' then 1 else 0 end), 1) as return_rate_pct
    from {{ ref('stg_order_items') }} i
    join {{ ref('stg_orders') }} o on i.order_id = o.order_id
    group by i.product_id
),

reviews as (
    select product_id, count(*) as n_reviews, round(avg(rating), 2) as avg_rating
    from {{ ref('stg_reviews') }}
    group by product_id
)

select
    p.*,
    coalesce(s.units_sold, 0)   as units_sold,
    coalesce(s.revenue_eur, 0)  as revenue_eur,
    s.return_rate_pct,
    coalesce(r.n_reviews, 0)    as n_reviews,
    r.avg_rating
from {{ ref('stg_products') }} p
left join sales s   on p.product_id = s.product_id
left join reviews r on p.product_id = r.product_id
