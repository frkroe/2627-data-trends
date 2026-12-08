select
    payment_id,
    order_id,
    method,
    status          as payment_status,
    amount_eur,
    created_at      as paid_at
from {{ source('silver', 'payments') }}
