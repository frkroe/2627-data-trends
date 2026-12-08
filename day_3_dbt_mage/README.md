# Day 3 · Transformation with dbt and orchestration with Mage 🥇

**Goal of the day:** turn the clean silver data into business-ready **gold** tables with **dbt**, and let **Mage** run the whole pipeline automatically, from raw files to gold.

```
📄 raw files ──► 🥉 bronze ──► 🥈 silver ──► [ dbt ] ──► 🥇 gold (lake/gold/*.parquet)
└──────────────── all orchestrated by [ Mage ]: one pipeline, one click, one schedule ────────────────┘
```

---

## Step 0 — Start ⭐

In a terminal, in the repository folder:

```bash
git pull
docker compose --profile dia3 up -d
```

Open **Mage** in your browser: http://localhost:6789

Open a **terminal inside Mage**: http://localhost:6789/terminal. All `dbt` commands of today run there. (Alternative: `docker exec -it mage bash`.)

In the Mage terminal, prepare the data lake and check dbt:

```bash
mkdir -p /home/src/lake/gold
cp -rn /home/src/checkpoints/silver /home/src/lake/    # the silver layer of Day 2
cd /home/src/novashop/dbt/novashop_dbt
dbt debug
```

✅ **Expected:** `All checks passed!`

To edit files, open the folder `day_3_dbt_mage/novashop/dbt/novashop_dbt` of the repository in **VS Code**. The folder is shared with the container: what you save in VS Code, dbt sees immediately.

> Where is what? On your laptop `2627-data-trends/lake/` = in the container `/home/src/lake/`.

---

## Part 1 · dbt

The dbt project is ready, with some gaps for you to fill:

```
novashop_dbt/
├── dbt_project.yml            project settings          (Exercise 1)
├── profiles.yml               connection: DuckDB file in lake/gold/
├── models/
│   ├── staging/               one model per silver table (views)
│   │   ├── _sources.yml       where the silver Parquet files are
│   │   ├── _staging.yml       tests and docs                (Exercise 3)
│   │   ├── stg_orders.sql     ✔ example
│   │   ├── stg_products.sql   ✔ example
│   │   ├── stg_customers.sql                                (Exercise 1)
│   │   └── stg_order_items.sql                              (Exercise 1)
│   └── marts/                 business tables, written as Parquet to lake/gold/
│       ├── fct_orders.sql                                   (Exercise 2a)
│       ├── dim_customers.sql                                (Exercise 2b)
│       ├── mart_monthly_revenue.sql                         (Exercise 2c)
│       ├── dim_products.sql   ✔ complete
│       └── reviews_enriched.sql ✔ complete (input for Day 4)
├── tests/                     singular tests                (Exercise 3)
└── macros/                                                  (Exercise 5 🚀)
```

### Exercise 1 — Staging models ⭐

1. Read the two examples `stg_orders.sql` and `stg_products.sql`. What does `{{ source('silver', 'orders') }}` do?
2. Complete `stg_customers.sql` and `stg_order_items.sql` (replace every `___`).
3. In `dbt_project.yml`, staging models must be materialised as **views**: replace the `___`.
4. Build only the staging models:
   ```bash
   dbt build -s staging
   ```
5. Look at the data of one model:
   ```bash
   dbt show -s stg_customers
   ```

✅ **Expected:** `Done. PASS=17 WARN=0 ERROR=0` (6 views, 2 complete marts and their tests).

### Exercise 2 — Marts: the gold layer ⭐

Marts are the tables the business uses. Each mart file starts with a line `{{ config(enabled=false) }}`: **delete it** when you start that exercise.

- **2a · `fct_orders`**: one row per order with its totals. Complete the `ref()` and the join conditions.
- **2b · `dim_customers`**: one row per customer with lifetime value. Only **sold** orders count.
- **2c · `mart_monthly_revenue`**: revenue per month and category. Follow the hints in the file.

Build a model **and everything it needs** with the `+` in front:

```bash
dbt build -s +mart_monthly_revenue
dbt show --inline "select category, sum(revenue_eur) as revenue from {{ ref('mart_monthly_revenue') }} group by 1 order by 2 desc"
```

✅ **Expected:** Parquet files appear in `lake/gold/` on your laptop, and `Home & Kitchen` is the top category (≈ 490,000 €).

**Question:** we never told dbt in which order to run the models. How does dbt know that `dim_customers` must wait for `fct_orders`?

### Exercise 3 — Tests ⭐

1. Open `models/staging/_staging.yml`. `stg_orders` already has tests. Add the missing tests where the comments say `Exercise 3`.

   YAML is strict about **indentation** (spaces, never tabs). Copy the pattern and keep `data_tests:` exactly below the `description:` of its column. For example, the relationships test for `stg_order_items.product_id`:

   ```yaml
         - name: product_id
           data_tests:
             - not_null
             - relationships:
                 arguments:
                   to: ref('stg_products')
                   field: product_id
   ```

   For the ratings: `accepted_values` with `arguments:` → `values: [1, 2, 3, 4, 5]`.
2. Run all tests:
   ```bash
   dbt test
   ```
3. One test gives a **warning**: `assert_paid_matches_total` (in `tests/`). Read the SQL. 83 sold orders were not paid exactly their total. **Why?** (Hint: think about the quarantine of Day 2.)

✅ **Expected:** `PASS=…  WARN=1  ERROR=0`.

### Exercise 4 — Documentation ⭐

```bash
dbt docs generate
dbt docs serve --port 8081 --host 0.0.0.0 --no-browser
```

Open http://localhost:8081. Find the **lineage graph** (button bottom right): from the silver sources to `reviews_enriched`. Stop the server with `Ctrl+C`.

### Exercise 5 — 🚀 Macros

`macros/is_sold.sql` contains a macro: reusable SQL. Use it in `stg_orders.sql` instead of the hard-coded `status in (...)`: `{{ is_sold('status') }}`. Rebuild. Where else could you use it?

### Exercise 6 — 🚀 Selecting what to run

```bash
dbt build -s stg_orders+        # stg_orders and everything downstream
dbt build -s +dim_customers     # dim_customers and everything upstream
dbt ls -s +reviews_enriched     # only list, do not run
```

**Question:** you changed `stg_products.sql`. Which command rebuilds exactly what is affected?

### Exercise 7 — 🚀 Your own mart

Create `models/marts/mart_complaints.sql`: per product category, the number of bad reviews (rating ≤ 2) and the most frequent bad-review title. Add it to `_marts.yml` with a description.

---

## Part 2 · Mage

Mage is already running. Open http://localhost:6789 → **Pipelines** → **novashop_daily**.

The pipeline has three blocks:

```
ingest_raw_files ──► build_silver ──► dbt_build
  (data loader)       (transformer)      (custom)
  raw → bronze        bronze → silver    silver → gold
```

### Exercise 8 — Explore Mage ⭐

1. Open the pipeline. Find the **tree** of blocks on the right. Which block runs first? Why?
2. Open each block. What does the `@data_loader` / `@transformer` / `@custom` decorator mean? What does the function return?
3. Each block also has a `@test` function. When does it run?

### Exercise 9 — Complete and run the blocks ⭐

Each block has a few `___`. Complete them, then run each block with the **▶ (Run)** button, from top to bottom:

1. `ingest_raw_files`: read `orders.csv` and `order_items.csv` (look at how the other tables are read).
2. `build_silver`: the semi and anti joins of Day 2.
3. `dbt_build`: which dbt command builds all models **and** runs all tests?

✅ **Expected:** below each block, a small table with the row counts, and the block tests pass. After `dbt_build`: `Done. PASS=29 WARN=1 ERROR=0`.

### Exercise 10 — Run the whole pipeline ⭐

Go to **Triggers** → **Run@once**. Open the run and follow the logs.

✅ **Expected:** status `completed`, and on your laptop: `lake/bronze/`, `lake/silver/`, `lake/quarantine/` and `lake/gold/` with fresh files.

### Exercise 11 — Schedule ⭐

NovaShop exports new files every night at 02:00. Create a **schedule trigger** that runs `novashop_daily` every day at **06:00**.

**Questions:**
1. What should happen if the pipeline fails at 06:00? (Look at the retry settings of a block.)
2. Who should be notified, and how?

### Exercise 12 — 🚀 A quality-report block

Add a new **custom** block after `dbt_build` that reads `/home/src/lake/gold/mart_monthly_revenue.parquet` with Polars or DuckDB and prints the 3 best categories of the last month. Add a `@test` that fails if the revenue of the last month is 0.

### Exercise 13 — 🚀 Trigger by API

Create an **API trigger** for the pipeline and start it with `curl` from your laptop's terminal. When would another system start a pipeline by API instead of a schedule?

---

## You built today

🥇 **Gold layer:** `fct_orders`, `dim_customers`, `dim_products`, `mart_monthly_revenue` and `reviews_enriched` as tested, documented Parquet files in `lake/gold/`, and a Mage pipeline that rebuilds the whole platform with one click or on a schedule.

Missed something? The [`checkpoints/gold/`](../checkpoints/gold/) folder has the result.

At the end of the day: `docker compose --profile dia3 down`
