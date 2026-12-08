# Airbyte together 🤝

Airbyte is a popular open-source ingestion platform with a web UI and hundreds of ready-made connectors. It runs on Kubernetes and needs several GB of downloads, so **only the teacher runs it**. We configure it **together**: the teacher shares the screen and **you decide** what to click at each step.

There is nothing to install. Follow along and write down your answers. We compare them with dlt in notebook 1.

**Goal:** ingest NovaShop's `customers.csv` and `payments.jsonl` into a PostgreSQL database.

---

## Step 1 — Source

The raw files are published on GitHub, so Airbyte can download them from a URL.

- Which **source connector** fits a CSV file on a web server? → ______________
- URL: `https://raw.githubusercontent.com/frkroe/2627-data-trends/main/data/shop/customers.csv`
- **Question:** which file format setting do we need for `payments.jsonl`? → ______________

## Step 2 — Destination

- Destination connector: **Postgres** (running in Docker on the teacher's laptop).
- **Question:** the database runs in another container. Why can't we use `localhost` as host? → ______________

## Step 3 — Connection and sync mode

A **connection** links a source to a destination. Airbyte asks for a **sync mode** per stream:

| Sync mode | Meaning |
|---|---|
| Full refresh · Overwrite | Every sync deletes and reloads everything |
| Full refresh · Append | Every sync adds all rows again |
| Incremental · Append | Only new rows (needs a *cursor* column) |
| Incremental · Append + Deduped | New and changed rows, deduplicated by *primary key* |

- **Vote:** which sync mode would you choose for `customers`? Why? → ______________
- Which column could be the **cursor** for `payments`? And the **primary key**? → ______________

## Step 4 — Sync and check

We run the sync and look at the result in **Adminer** (a database UI).

- Which **extra columns** did Airbyte add to each table? → ______________
- What happened to the **nested** `details` object of the payments? → ______________

## Step 5 — Sync again

We switch `customers` to **Full refresh · Append** and sync a second time.

- How many customers are in the table now? Why? → ______________

## Step 6 — Schedule

- How do we make Airbyte sync **every night at 02:00**? → ______________

---

## Compare with dlt (after notebook 1)

| | Airbyte | dlt |
|---|---|---|
| Source for a CSV file | | `filesystem` + `read_csv()` |
| Extra columns added | | `_dlt_load_id`, `_dlt_id` |
| Nested JSON becomes … | | flattened columns (`details__currency`, …) |
| "Full refresh · Append" equals … | | `write_disposition="append"` |
| Schedule | | not built in → orchestrator (Day 3: Mage) |
