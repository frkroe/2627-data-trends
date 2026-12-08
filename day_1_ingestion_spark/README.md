# Day 1 · Ingestion and cluster processing 🥉

**Goal of the day:** bring NovaShop's raw files into our platform (**bronze layer**) and take a first look at them with **Spark SQL**.

```
📄 raw files ──► Airbyte (demo) / dlt ──► 🥉 bronze ──► Spark SQL ──► first insights + data problems
```

## Airbyte together

Airbyte runs only on the teacher's laptop. We configure an ingestion together and you decide what to click: follow [airbyte_together.md](airbyte_together.md).

## Notebooks

| Notebook | Open in Colab | Topics |
|---|---|---|
| 1 · Ingestion with dlt | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/frkroe/2627-data-trends/blob/main/day_1_ingestion_spark/01_ingestion_dlt.ipynb) | Sources, destinations, pipelines, nested JSON, write dispositions, bronze layer in Parquet · 🚀 incremental loading, schema evolution |
| 2 · Spark SQL | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/frkroe/2627-data-trends/blob/main/day_1_ingestion_spark/02_spark_sql.ipynb) | DataFrame API, temp views, SQL, joins, UDFs, data-quality checks · 🚀 query plans, window functions, partitions, timing |

**How to open a notebook:** click the badge → *Run anyway* → **File → Save a copy in Drive** → run the first cell (Setup). Details in the [setup guide](../setup/README.md#how-we-open-the-exercises-in-class).

**Tips:**
- In Colab: **File → Save a copy in Drive** first, so your work is not lost.
- Each notebook works on its own. If you did not finish notebook 1, notebook 2 uses the ready-made bronze data from [`checkpoints/bronze/`](../checkpoints/bronze/).
- Stuck? Look at **✅ Expected** below each exercise, ask your neighbour, then ask the teacher.

## You built today

🥉 **Bronze layer:** all six NovaShop tables as Parquet files in `lake/bronze/`, plus a list of data-quality problems that we fix tomorrow.
