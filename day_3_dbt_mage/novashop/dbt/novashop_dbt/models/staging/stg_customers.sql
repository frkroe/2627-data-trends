-- Exercise 1: one row per customer.
-- Columns: customer_id, first_name, last_name, full_name (first + ' ' + last), email, city, signup_date, is_active
select
    customer_id,
    first_name,
    last_name,
    ___                             as full_name,
    email,
    city,
    signup_date,
    is_active
from {{ source('silver', '___') }}
