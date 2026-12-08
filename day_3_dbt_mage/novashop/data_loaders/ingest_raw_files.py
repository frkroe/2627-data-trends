"""Block 1 · Ingest: raw NovaShop files → bronze layer (lake/bronze/<table>/<table>.parquet).

On Day 1 we used dlt for this. Here Mage itself does the ingestion with Polars,
and writes the same layout and types as dlt, so the next block works unchanged.
"""
from pathlib import Path

import polars as pl

if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

RAW = Path('/home/src/data/shop')
BRONZE = Path('/home/src/lake/bronze')


def to_utc(column):
    return pl.col(column).str.to_datetime('%Y-%m-%d %H:%M:%S', time_zone='UTC')


def flatten(df, column):
    """Nested JSON object → columns named like dlt does: details.currency → details__currency."""
    fields = df.schema[column].fields
    return df.with_columns(
        pl.col(column).struct.field(f.name).alias(f'{column}__{f.name}') for f in fields
    ).drop(column)


@data_loader
def ingest_raw_files(*args, **kwargs):
    tables = {
        'customers': pl.read_csv(RAW / 'customers.csv', infer_schema=False)
                       .with_columns(pl.col('is_active') == 'true'),
        'products': pl.read_csv(RAW / 'products.csv')
                       .with_columns(pl.col('is_discontinued').cast(pl.String) == 'true'),
        'orders': pl.read_csv(RAW / ___, infer_schema=False)
                       .with_columns(to_utc(___)),
        'order_items': pl.read_csv(RAW / ___),
        'payments': flatten(pl.read_ndjson(RAW / 'payments.jsonl'), 'details')
                       .with_columns(to_utc('created_at')),
        'reviews': flatten(pl.read_ndjson(RAW / 'reviews.jsonl'), 'metadata')
                       .with_columns(to_utc('created_at')),
    }
    rows = []
    for name, df in tables.items():
        folder = BRONZE / name
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob('*.parquet'):   # replace = full refresh
            old.unlink()
        df.write_parquet(folder / f'{name}.parquet')
        rows.append({'table': name, 'bronze_rows': df.height})
    return pl.DataFrame(rows).to_pandas()


@test
def test_all_tables_loaded(output, *args) -> None:
    assert len(output) == 6, 'expected 6 bronze tables'
    assert (output['bronze_rows'] > 0).all(), 'a bronze table is empty'
