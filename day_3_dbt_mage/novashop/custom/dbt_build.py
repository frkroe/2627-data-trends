"""Block 3 · Transform: run `dbt build` on the silver layer → gold layer (lake/gold/).

`dbt build` runs every model and every test in the order of the DAG.
Mage also has native dbt blocks; we call dbt directly so you see exactly what happens.
"""
import subprocess
from pathlib import Path

if 'custom' not in globals():
    from mage_ai.data_preparation.decorators import custom
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

DBT_PROJECT = '/home/src/novashop/dbt/novashop_dbt'


@custom
def dbt_build(silver_summary, *args, **kwargs):
    Path('/home/src/lake/gold').mkdir(parents=True, exist_ok=True)   # DuckDB needs the folder to exist
    command = ['dbt', ___, '--project-dir', DBT_PROJECT, '--profiles-dir', DBT_PROJECT]
    result = subprocess.run(command, capture_output=True, text=True)
    print(result.stdout[-4000:])
    if result.returncode != 0:
        print(result.stderr[-2000:])
        raise RuntimeError('dbt build failed: read the log above')
    return {'dbt': 'ok'}


@test
def test_gold_files_exist(output, *args) -> None:
    gold = Path('/home/src/lake/gold')
    for model in ['fct_orders', 'dim_customers', 'dim_products', 'mart_monthly_revenue', 'reviews_enriched']:
        assert (gold / f'{model}.parquet').exists(), f'missing gold file {model}.parquet'
