-- Example staging model (complete)
select
    product_id,
    product_name,
    category,
    brand,
    price_eur,
    description,
    is_discontinued
from {{ source('silver', 'products') }}
