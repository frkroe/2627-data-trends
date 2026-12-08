"""Block 2 · Process: bronze → silver + quarantine, with the Polars rules from Day 2."""
from pathlib import Path

import polars as pl

if 'transformer' not in globals():
    from mage_ai.data_preparation.decorators import transformer
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

BRONZE = Path('/home/src/lake/bronze')
SILVER = Path('/home/src/lake/silver')
QUARANTINE = Path('/home/src/lake/quarantine')


def read_bronze(table):
    return pl.read_parquet(BRONZE / table / '*.parquet').drop('_dlt_load_id', '_dlt_id', strict=False)


@transformer
def build_silver(bronze_summary, *args, **kwargs):
    customers = (
        read_bronze('customers')
        .unique(subset='customer_id', keep='first', maintain_order=True)
        .with_columns(
            pl.col('email').str.strip_chars().str.to_lowercase(),
            pl.col('city').fill_null('Unknown'),
            pl.col('signup_date').str.to_date(),
        )
    )
    products = read_bronze('products').with_columns(pl.col('category').str.strip_chars().str.to_titlecase())

    orders_dedup = (
        read_bronze('orders')
        .unique(subset='order_id', keep='first', maintain_order=True)
        .with_columns(pl.col('status').fill_null('unknown'))
    )
    orders = orders_dedup.join(customers, on='customer_id', how=___)
    orders_quarantine = orders_dedup.join(customers, on='customer_id', how=___)

    items_bronze = read_bronze('order_items')
    order_items = (
        items_bronze
        .filter(pl.col('quantity') > 0)
        .join(products.select('product_id'), on='product_id', how='semi')
        .join(orders.select('order_id'), on='order_id', how='semi')
        .with_columns((pl.col('quantity') * pl.col('unit_price_eur')).round(2).alias('line_total_eur'))
    )
    items_quarantine = items_bronze.join(order_items, on=['order_id', 'line_number'], how='anti')

    payments = (
        read_bronze('payments')
        .join(orders.select('order_id'), on='order_id', how='semi')
        .with_columns((pl.col('amount_cents') / 100).alias('amount_eur'))
        .rename({'details__currency': 'currency', 'details__card_brand': 'card_brand', 'details__installments': 'installments'})
        .drop('amount_cents')
    )
    reviews = (
        read_bronze('reviews')
        .join(orders.select('order_id'), on='order_id', how='semi')
        .rename({'metadata__verified_purchase': 'verified_purchase', 'metadata__device': 'device', 'metadata__helpful_votes': 'helpful_votes'})
    )

    SILVER.mkdir(parents=True, exist_ok=True)
    QUARANTINE.mkdir(parents=True, exist_ok=True)
    silver = {'customers': customers, 'products': products, 'orders': orders,
              'order_items': order_items, 'payments': payments, 'reviews': reviews}
    for name, df in silver.items():
        df.write_parquet(SILVER / f'{name}.parquet')
    orders_quarantine.write_parquet(QUARANTINE / 'orders.parquet')
    items_quarantine.write_parquet(QUARANTINE / 'order_items.parquet')

    return pl.DataFrame({'table': list(silver), 'silver_rows': [df.height for df in silver.values()]}).to_pandas()


@test
def test_silver_is_clean(output, *args) -> None:
    orders = pl.read_parquet(SILVER / 'orders.parquet')
    assert orders['order_id'].n_unique() == orders.height, 'duplicate orders in silver'
    assert pl.read_parquet(SILVER / 'products.parquet')['category'].n_unique() == 8, 'expected 8 categories'
