# Day 2 · Single-node processing 🥈

**Goal of the day:** answer the question *"do we really need a cluster?"*, clean the bronze data with **Polars** into a trustworthy **silver layer**, and analyse it with **DuckDB**.

```
🥉 bronze ──► Polars (clean, validate) ──► 🥈 silver + 🚫 quarantine ──► DuckDB (KPIs, SQL)
```

## Notebooks

| Notebook | Open in Colab | Topics |
|---|---|---|
| 1 · Do we need a cluster? | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/frkroe/2627-data-trends/blob/main/day_2_processing/01_do_we_need_a_cluster.ipynb) | Same query in Spark, Polars and DuckDB on 690,000 rows |
| 2 · Silver layer with Polars | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/frkroe/2627-data-trends/blob/main/day_2_processing/02_polars_silver.ipynb) | Expressions, lazy vs eager, cleaning, semi/anti joins, quarantine · 🚀 window functions, lazy pipelines |
| 3 · Analytics with DuckDB | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/frkroe/2627-data-trends/blob/main/day_2_processing/03_duckdb_analytics.ipynb) | SQL on Parquet, KPIs, window functions, DuckDB + Polars, data-quality report · 🚀 export, EXPLAIN ANALYZE |
| 4 · 🚀 GPU with RAPIDS | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/frkroe/2627-data-trends/blob/main/day_2_processing/04_rapids_gpu.ipynb) | pandas vs cuDF, Polars GPU engine (needs a Colab **T4 GPU** runtime) |

Each notebook works on its own: if your own `lake/` folder does not exist (e.g. a new Colab session), it reads the ready-made data from [`checkpoints/`](../checkpoints/).

## You built today

🥈 **Silver layer:** six clean tables in `lake/silver/` (no duplicates, valid references, consistent categories, correct types) and the rejected rows in `lake/quarantine/`.

## 🎄 Homework for the Christmas break: only installations

Days 3 and 4 run in **Docker** on your laptop. Follow **[part B of the setup guide](../setup/README.md#part-b--during-the-christmas-break-before-4-january-2027)** at home, with good wifi (about 60 minutes, mostly waiting):

1. Install Docker Desktop, Git and VS Code.
2. Clone the course repository (or `git pull` if you already have it).
3. `docker compose --profile all pull` (2–3 GB download, about 9 GB on disk: you need **15 GB free**).
4. Install **Ollama**, run `ollama pull bge-m3` (~1.2 GB) and create your free **Gemini API key** (setup B4): the AI part of Day 4.
5. Run the setup check and **send the screenshot before 4 January**. Problems? Write before 6 January.

Optional: finish today's 🚀 extra exercises.
