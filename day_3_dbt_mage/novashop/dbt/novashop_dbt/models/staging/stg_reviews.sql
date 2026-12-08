select
    review_id,
    order_id,
    product_id,
    customer_id,
    rating,
    title,
    text            as review_text,
    created_at      as reviewed_at,
    helpful_votes
from {{ source('silver', 'reviews') }}
