# Herramientas de última generación para BigData

*State-of-the-art tools for big data* · **UPV · Master in Artificial Intelligence & Big Data Analytics · 2026/2027**
Teacher: Franzi Kröger (GFT Technologies)

> 👉 **Before the first class you only need a Google account** (e.g. Gmail). We set up Google Colab together in class. [Part B of the setup guide](setup/README.md) (Docker) follows during the Christmas break.

## The story of this course

**NovaShop** is a (fictional) online shop in Spain. It sells electronics, books, toys, garden tools and more. Its data is spread over files and systems, and nobody can answer simple questions such as *"What do customers complain about?"*

During four days we build NovaShop a **modern data platform**, one layer per day. At the end, a chatbot answers questions about real customer reviews.

```mermaid
flowchart LR
    S[("📄 Raw files<br/>CSV + JSON")] --> D1
    subgraph D1 ["Day 1 · Ingest"]
        A["dlt<br/>(Airbyte demo)"]
    end
    subgraph D2 ["Day 2 · Process"]
        B["Spark · Polars · DuckDB"]
    end
    subgraph D3 ["Day 3 · Transform + Orchestrate"]
        C["dbt + Mage"]
    end
    subgraph D4 ["Day 4 · Search + AI"]
        E["Embeddings → Qdrant → n8n chatbot"]
    end
    D1 -->|"🥉 bronze"| D2 -->|"🥈 silver"| D3 -->|"🥇 gold"| D4 --> U(("🙋 User"))
```

| Day | Date | Topic | You build | Runs in |
|---|---|---|---|---|
| 1 | Fri 18/12/2026 | Ingestion and cluster processing (Airbyte, dlt, Spark SQL) | 🥉 **Bronze**: raw NovaShop data in DuckDB | Colab |
| 2 | Sat 19/12/2026 | Single-node processing (Polars, DuckDB, RAPIDS) | 🥈 **Silver**: clean, validated data | Colab |
| 3 | Fri 08/01/2027 | Transformation and orchestration (dbt, Mage) | 🥇 **Gold**: business tables and an automated pipeline | Docker + VS Code |
| 4 | Sat 09/01/2027 | Vector search and RAG (Qdrant, n8n, Ollama, Gemini) | 🤖 **Chatbot** that answers questions about reviews | Docker + Colab |

Every day starts where the previous day ended. If you missed something, the [`checkpoints/`](checkpoints/) folder has the result of each day, so you can always continue.

**Exercises:** ⭐ = core (everybody does these in class) · 🚀 = extra (for fast students or at home).

**AI assistants** (Gemini in Colab, ChatGPT, Claude …) are allowed for syntax and error messages. Answer the questions in the notebooks yourself: the final assignment asks you to explain **why** you did each step.

## Repository structure

```
├── setup/        Setup guide and setup check: do this first!
├── data/         NovaShop data (data/shop/) and the script that generates it
├── checkpoints/  Result of each day, to catch up
├── day_1_…/      Day 1 exercises
├── day_2_…/      Day 2 exercises
├── day_3_…/      Day 3 exercises
├── day_4_…/      Day 4 exercises
├── assignment/   Final assignment
└── docker-compose.yml   Services for Days 3 and 4
```

## Final assignment

After the course you build the same pipeline on your own, with a different dataset (customer-support tickets). Details are in [`assignment/`](assignment/).
