# Final assignment 🎓

**Deadline: 9 February 2027, 23:59** · Individual · You hand in **one PDF report** (Spanish or English)

## The story

The IT support team of a software company receives thousands of tickets per month, in English and German. New agents spend a lot of time answering questions that colleagues have already solved before.

Your job: build the **same data platform as in class**, but for **support tickets**. At the end, a support agent can ask a chatbot *"How did we solve similar problems before?"* and get answers based on past tickets.

```
📄 tickets.csv ──► 🥉 bronze ──► 🥈 silver ──► 🥇 gold ──► 🔎 Qdrant ──► 🤖 support chatbot
    dlt             Polars        dbt         embeddings     n8n
                    DuckDB                    └──── orchestrated by Mage ────┘ (ingest → silver → dbt)
```

## The data

**Multilingual Customer Support Tickets** by Tobias Bueck: ~20,000 tickets with `subject`, `body`, `answer`, `type`, `queue`, `priority`, `language` and up to 8 tags.

Download (18.8 MB, no login needed):

```bash
curl -L -o tickets.csv "https://huggingface.co/datasets/Tobi-Bueck/customer-support-tickets/resolve/main/dataset-tickets-multi-lang-4-20k.csv"
```

Source and licence: [Hugging Face](https://huggingface.co/datasets/Tobi-Bueck/customer-support-tickets) (CC BY-NC 4.0) · [Kaggle](https://www.kaggle.com/datasets/tobiasbueck/multilingual-customer-support-tickets). Use it for this course only, and do not commit it to a public repository.

⚠️ The text fields contain line breaks and commas: read the file with a real CSV parser (Polars, DuckDB, pandas), not line by line.

## What you have to build

**Steps 1–3 and the report are enough to pass. Steps 4–6 bring you to a good grade.** So build the pipeline in order, and describe in your report what works, with a good explanation. Use the notebooks, the dbt project, the Mage pipeline and the n8n workflows of the course as your starting point: adapting them is exactly the point.

| # | Step | Tool | What your report must show |
|---|---|---|---|
| 1 | **Ingestion** | dlt | The raw CSV loaded into a bronze layer (DuckDB or Parquet), with the load information |
| 2 | **Processing** | Polars + DuckDB | A silver layer: your own cleaning rules (e.g. empty texts, duplicates, normalised values, the 8 tag columns turned into one tags table), rejected rows in a quarantine. At least **2 analyses** with DuckDB (e.g. tickets per queue and priority, most frequent tags per language) |
| 3 | **Transformation** | dbt | Staging models and at least **one mart**, at least **3 tests**, and generated documentation (screenshot of the dbt docs) |
| 4 | **Orchestration** | Mage | A pipeline that runs ingestion → processing → dbt in order (Mage may read the file itself, like on Day 3), and a successful run |
| 5 | **Vector search** | Embeddings + Qdrant | The tickets embedded (e.g. subject + body) in a Qdrant collection with a useful payload (answer, queue, priority, language…), and an example semantic search |
| 6 | **Chatbot** | n8n | A chatbot that answers support questions using similar past tickets from Qdrant (like the chatbot of Day 4, exercise 3; with a local chat model: a Question and Answer Chain, like workflow 03): a chat with the tickets it found |
| 7 | **Report** | PDF | Your only deliverable: see below |

### Embeddings and LLM: free, like on Day 4

Use the same free setup as on Day 4:

- **Embeddings: Ollama with `bge-m3`**, on your laptop. It understands English **and German**, like the tickets. Start from `01_ingest_reviews.json` and change the file and the fields. Embedding thousands of tickets takes a few minutes; test with a sample first (n8n **Limit** node).
- **Chat: your free Gemini key** with `models/gemini-flash-lite-latest` and the AI Agent, like the chatbot you built on Day 4 (exercise 3). If you hit the free-tier limit (`429`), wait a minute or continue the next day.
- **Fully local alternative:** `qwen2.5:1.5b` (or `3b`) in Ollama with a Question and Answer Chain, like `03_chatbot_local.json`. No key, no limits; the answers are simpler.
- In a notebook (step 5), the free open-source model of the Day 4 notebook also works for the embeddings.
- Do **not** use Gemini for the embeddings: the free tier allows about 100 requests per minute, and n8n sends one per ticket.
- On Linux, do not forget `OLLAMA_HOST=0.0.0.0` (setup, part B).

## The report

The report is the **only thing you hand in**, so it must show **what** you built and explain **why** you built it that way. Screenshots prove that a step works; your text shows that you understand it. A report with only screenshots is not enough.

A PDF of about **6–12 pages**, in Spanish or English:

1. **Architecture**: a diagram of your pipeline, and for each component why it is there (why this tool and not another one from the course?)
2. **One section per step (1–6)**, each with:
   - **What** you did, in a few sentences
   - **Why**: your decisions and the alternatives you considered (e.g. "why these cleaning rules?", "why is this model a view and that one a table?", "why subject + body for the embeddings?")
   - **Screenshots** that show it works (result tables, test results, dbt docs, Mage run, Qdrant search, chat), each with a short caption: what does it show?
3. **Problems and limits**: what did not work and why, what you would do with more time or more data
4. **Reflection** (half a page): which tool would you use in a real project, and which not? Why?

## What to hand in

Only the **PDF report**, on PoliformaT, before the deadline. No code, no ZIP, no data files.

⚠️ Check your screenshots before you hand in: no API keys, passwords or personal data may be visible (e.g. in the n8n credentials or in a terminal).

## Tips

- Start from your class material: copy, rename, adapt. Most steps need only small changes.
- Save your work often. Take screenshots while you work, not on the last evening, and write down **why** you made each decision while you still remember it.
- A step that does not fully work, with a good explanation of why, is worth more than a perfect screenshot without explanation.
- Questions? Write to the teacher through the UPV platform (PoliformaT), at least one week before the deadline.
