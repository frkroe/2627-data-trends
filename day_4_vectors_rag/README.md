# Day 4 · Vector search and RAG 🤖

**Goal of the day:** finally answer the CEO's question *"What do our customers complain about?"*: with **embeddings**, a **vector database** (Qdrant) and a **chatbot** (n8n + an LLM) on top of our gold layer.

```
🥇 gold.reviews_enriched ──► embeddings (Ollama) ──► Qdrant ──► AI agent (n8n + Gemini) ──► 💬 "Customers mainly complain about…"
```

## Notebook (first part, before the break)

| Notebook | Open in Colab |
|---|---|
| 1 · Embeddings, semantic search and RAG | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/frkroe/2627-data-trends/blob/main/day_4_vectors_rag/01_semantic_search.ipynb) |

Everything today is **free**. You need the two things you prepared at home ([setup, part B](../setup/README.md)):

| What | Used for | Check |
|---|---|---|
| **Ollama** with the model `bge-m3` | embeddings in n8n (runs on your laptop) | `ollama list` shows `bge-m3:latest` |
| Your own **Gemini API key** (free) | the LLM that writes the answers | it starts with `AIza…` |

Your key is **personal**: never share it, never put it in a notebook, a screenshot or Git. In Colab it goes into the 🔑 **Secrets** (step 0 of the notebook).

---

## n8n (exercise 1 just before the break, then after the break)

Services today: **Qdrant** (vector database) and **n8n** (workflow automation with AI nodes), in Docker, plus **Ollama** natively on your laptop.

```
                 your laptop                                  internet
  ┌──────────────────────────────────────────────┐
  │  Docker:  n8n ───────► Qdrant                 │
  │            │  ▲                               │
  │            ▼  │ vectors                       │
  │  Ollama (bge-m3): text → vectors              │
  └────────────┼─────────────────────────────────┘
               └── question + retrieved reviews ──► Gemini (free tier) ──► answer
```

| Service | URL |
|---|---|
| n8n | http://localhost:5678 |
| Qdrant dashboard | http://localhost:6333/dashboard |

### Exercise 1 — Set up n8n ⭐ (before the break)

1. Ollama is running (macOS/Windows: the Ollama app is open; Linux: `systemctl status ollama`), then `docker compose --profile dia4 up -d`.
2. Check that n8n (in Docker) can reach Ollama (on your laptop):
   ```bash
   docker exec n8n wget -qO- http://host.docker.internal:11434/api/version
   ```
   ✅ **Expected:** something like `{"version":"0.40.21"}`. An error? See the troubleshooting below.
3. Open http://localhost:5678 and create the local owner account. Any e-mail works: it stays on your laptop.
4. Create three **credentials** (left menu → **Credentials** → **Add credential**):
   - **Ollama**: base URL `http://host.docker.internal:11434`. (`host.docker.internal` = "the laptop outside the container".)
   - **Qdrant**: URL `http://qdrant:6333`, no API key. (`qdrant` is the name of the container: inside Docker, containers find each other by name.)
   - **Google Gemini(PaLM) API**: host `https://generativelanguage.googleapis.com`, API key = your Gemini key.

<details>
<summary><b>Troubleshooting: n8n cannot reach Ollama</b></summary>

- Is Ollama running? `ollama list` must work. macOS/Windows: start the Ollama app. Linux: `sudo systemctl status ollama`.
- **Linux:** did you set `OLLAMA_HOST=0.0.0.0` (setup part B)? Check with `ss -ltnp | grep 11434`: it must show `*:11434` or `0.0.0.0:11434`, not `127.0.0.1:11434`. A firewall (e.g. `ufw`) may also block port 11434 from Docker: `sudo ufw allow from 172.16.0.0/12 to any port 11434`.
- **Windows:** if the check fails, set a user environment variable `OLLAMA_HOST` = `0.0.0.0` (Start → "environment variables"), quit Ollama in the system tray, and start it again.
- Was n8n started with the course's `docker-compose.yml`? It contains the `host.docker.internal` mapping that Linux needs.
- `model not found` in n8n: the model name must match `ollama list` exactly (`bge-m3:latest`).
- No Ollama at all (e.g. the download failed)? Work in pairs with your neighbour today, and install it at home for the assignment.
</details>

### Exercise 2 — Load the reviews into Qdrant ⭐

1. **Workflows** → **Create** → menu **⋯** → **Import from file** → choose `day_4_vectors_rag/n8n/01_ingest_reviews.json`.
2. Open the nodes **Embeddings Ollama** and **Qdrant: insert reviews** and select your credentials.
3. Look at the workflow before you run it:
   - Which file does it read? (The gold layer of Day 3, exported as JSON.)
   - In **Review → document**: which text is embedded? Which fields are stored as **metadata**?
4. Click **Execute workflow**. Your laptop embeds 2,192 reviews with `bge-m3` (about 1–3 minutes).
5. Open the Qdrant dashboard → collection **novashop_reviews**. How many points? Open one: find the vector and the payload.

✅ **Expected:** the collection `novashop_reviews` with 2,192 points of 1,024 dimensions.

**Question:** why do we compute the embeddings locally with Ollama and not with Gemini? (Hint: the free tier allows about 100 requests per minute, and n8n sends one request per review.)

### Exercise 3 — Build the chatbot ⭐

1. Import `day_4_vectors_rag/n8n/02_chatbot_start.json`. It contains a **chat trigger** and an **AI Agent**. Open the agent and read its **system message**.
2. Connect to the agent, using the **+** below it:
   - **Chat Model**: *Google Gemini Chat Model*, your Gemini credential, model `models/gemini-flash-lite-latest`
   - **Memory**: *Simple Memory*, so the agent remembers the conversation
   - **Tool**: *Qdrant Vector Store*:
     - Operation mode: **Retrieve documents (as tool for AI agent)**
     - Name: `customer_reviews`
     - Description: *Customer reviews of NovaShop products, with rating, product, category and city. Use it for any question about what customers like, dislike or complain about.*
     - Credential: Qdrant · Collection: `novashop_reviews` · Limit: 15 · Include metadata: on
   - Below the Qdrant tool, the **Embeddings** it needs: *Embeddings Ollama* with `bge-m3:latest`. It must be the **same model** as in exercise 2. Why?
3. **Save**, then click **Open chat** at the bottom.

### Exercise 4 — Ask the CEO's questions ⭐

Ask, for example:
- *What do our customers complain about most?*
- *¿Qué problemas tienen los clientes con los productos de electrónica?* (in Spanish on purpose: the multilingual model still finds the English reviews)
- *Which products get the best reviews?*
- *Are there problems with payments?*

After each answer, open the **logs** of the agent (right panel). Which query did the agent send to Qdrant? Which reviews came back? Is the answer based on them? Which parts ran on your laptop, and which on Google's servers?

✅ **Expected:** the agent answers with double charges, wrong items, lost or late packages and devices that stop working as the main complaints, plus product problems per category, and you can trace every claim to the retrieved reviews.

`429 Resource exhausted`? You reached the free-tier limit of your key: wait one minute (limit per minute) or until tomorrow (limit per day).

### Exercise 5 — 🚀 Fully local: no key, no internet

Replace Gemini with a small chat model that also runs in Ollama. Then **nothing** leaves your laptop: interesting for private company data.

1. Download a chat model (~1 GB, at home or with good wifi):
   ```bash
   ollama pull qwen2.5:1.5b    # 16 GB RAM? qwen2.5:3b answers a bit better
   ```
2. Import `day_4_vectors_rag/n8n/03_chatbot_local.json`, select the credentials in **Ollama Chat Model**, **Qdrant: reviews** and **Embeddings Ollama**, save, and click **Open chat**. It uses the same collection `novashop_reviews` as exercise 3. Ask the questions of exercise 4.

**Why a "Question and Answer Chain" and not the AI Agent?** The agent of exercise 3 lets the model decide when to call the Qdrant tool. Small local models are bad at that: they call the tool with the wrong format, or not at all. The chain **always** searches Qdrant first and then lets the model answer from the results. That is RAG without tool calling, and it works well with small models.

**Questions:**
1. Compare the answers with Gemini in exercise 4. What do you gain, and what do you lose?
2. What is the difference between the agent and the chain? When would you prefer the agent?

### Exercise 6 — 🚀 Filters

Make a second tool `complaints` that only searches reviews with **rating ≤ 2**: in the Qdrant node → **Options** → **Metadata Filter**. When does the agent use which tool?

### Exercise 7 — 🚀 pgvector: vectors in PostgreSQL

Vector search also exists as an extension of PostgreSQL. Start it with `docker compose --profile pgvector up -d`, open **Adminer** (http://localhost:8080, server `postgres`, user/password/database `novashop`) → **SQL command**:

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE toy (id serial PRIMARY KEY, label text, embedding vector(3));
INSERT INTO toy (label, embedding) VALUES
  ('cat',   '[0.9, 0.1, 0.0]'),
  ('dog',   '[0.8, 0.2, 0.1]'),
  ('car',   '[0.0, 0.1, 0.9]');

-- nearest neighbours of a "kitten" vector: <=> cosine distance, <-> euclidean, <#> negative dot product
SELECT label, embedding <=> '[0.85, 0.15, 0.0]' AS cosine_distance
FROM toy
ORDER BY cosine_distance
LIMIT 3;
```

**Question:** when would you choose pgvector instead of a dedicated vector database like Qdrant?

---

## You built today

🤖 **A RAG chatbot** that answers questions about NovaShop's customers from the gold layer: the last piece of the platform.

## 🎓 Final assignment

See [`assignment/`](../assignment/). Deadline: **9 February 2027**.

At the end of the day: `docker compose --profile all down`
