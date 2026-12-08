-- Reviews with product and customer context: the input for semantic search on Day 4 (complete).
select
    r.review_id,
    r.rating,
    r.title,
    r.review_text,
    r.reviewed_at,
    r.helpful_votes,
    p.product_id,
    p.product_name,
    p.category,
    p.brand,
    c.city                                   as customer_city,
    o.status                                 as order_status
from {{ ref('stg_reviews') }} r
join {{ ref('stg_products') }} p  on r.product_id = p.product_id
join {{ ref('stg_orders') }} o    on r.order_id = o.order_id
left join {{ ref('stg_customers') }} c on r.customer_id = c.customer_id
