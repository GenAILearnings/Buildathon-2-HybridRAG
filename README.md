# 🌾 Tamil Nadu Agri Schemes Assistant
### Hybrid RAG GenAI Chatbot on Tamil Nadu Agricultural Schemes using Streamlit

**Project folder:** `RAG-CHAT-TNAUAgritech`  
**Learning focus:** Python · Streamlit · multilingual RAG · FAISS · BM25 · Neo4j · Docker · evaluation

## Project introduction

This is a bilingual, Tamil-first agricultural scheme information assistant intended to help Tamil Nadu farmers explore **Tamil Nadu State Government schemes and applicable Central Government schemes only**. It retrieves evidence from source documents and can use an LLM API to produce a concise, source-linked explanation. Without an API key, the learning prototype can display retrieved evidence in demonstration mode.

> **Important:** This is a learning assignment, not an official government service. Historic scheme descriptions are not proof of current availability. Verify current eligibility, benefits and application procedures with the local Agriculture Department.

## Problem statement

Agricultural information is often distributed across long pages and official notifications. Farmers may find it difficult to locate relevant schemes, interpret administrative terms, identify missing documents, and check whether old scheme descriptions still apply.

## Objectives

1. Collect and clean official scheme source text while preserving provenance.
2. Generate structured JSON, Markdown and searchable text chunks.
3. Compare multilingual semantic retrieval with BM25 exact-term retrieval.
4. Enrich retrieval with optional evidence-backed Neo4j graph relationships.
5. Fuse retrieval results, deduplicate evidence and cite sources.
6. Provide a readable Tamil-first Streamlit interface and paddy sowing calendar.
7. Test, document and package the application for local or Docker demonstration.

## Scope

**Included:** Tamil Nadu State Government agricultural schemes; Central Government agricultural schemes applicable to Tamil Nadu, with paddy as the initial focus.  
**Excluded:** Kerala and other state-exclusive schemes, unsupported current-status claims, invented scheme details.

## Data sources

- [TNAU Paddy Schemes](https://agritech.tnau.ac.in/expert_system/paddy/Schemes.html#cs)
- [TNAU Rice Seasons and Varieties](https://agritech.tnau.ac.in/agriculture//agri_seasonandvarieties_rice.html)
- [Government of Tamil Nadu](https://www.tn.gov.in/) for future official notification verification.

The learning prototype's initial scraper targets the TNAU paddy schemes page. Additional official notifications require a reviewed ingestion process; they are **not automatically included**.

## Technology stack

| Component | Technology | Purpose |
|---|---|---|
| UI | Streamlit | Tamil/English chat, topic cards, filters and calendar |
| Language | Python 3.11 | Application code |
| Collection | Requests, BeautifulSoup | HTML retrieval and cleaning |
| Storage | JSON, Markdown | Saved records and evidence |
| Embeddings | Multilingual Sentence Transformers | Semantic representation |
| Vector retrieval | FAISS | Nearest-neighbor search |
| Keyword retrieval | rank-bm25 | Exact-term search |
| Knowledge Graph | Neo4j Python driver | Verified entity relationships |
| Generation | Environment-configured LLM API | Grounded answer composition |
| Testing | Pytest | Automated component tests |
| Packaging | Docker Compose | Streamlit + optional Neo4j services |

## Architecture

```mermaid
flowchart TD
    A[Official TNAU and approved TN/Central sources] --> B[Scrape and clean]
    B --> C[Scheme JSON and Markdown]
    C --> D[Chunk and preserve metadata]
    D --> E[FAISS vector index]
    D --> F[BM25 keyword index]
    C --> G[Optional Neo4j graph]
    H[Farmer query in Tamil or English] --> I[Streamlit]
    I --> E
    I --> F
    I --> G
    E --> J[Reciprocal Rank Fusion]
    F --> J
    G --> J
    J --> K[Deduplicated cited evidence]
    K --> L[LLM answer or evidence-only demo]
    L --> I
```

## Project files

```text
RAG-CHAT-TNAUAgritech/
├── app.py
├── prepare.py,
├── evaluate.py
├── requirements.txt
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── data/{raw,processed,indexes}/
├── src/
│   ├── scraper.py
│   ├── chunking.py
│   ├── bm25_store.py
│   ├── vector_store.py
│   ├── graph_builder.py
│   ├── graph_retriever.py
│   ├── hybrid_retriever.py
│   ├── llm_service.py
│   └── calendar_service.py
└── tests/
```

## Installation (VS Code Command Prompt on Windows)

Open the project root in VS Code and run:

```bat
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` locally. Keep keys and passwords private.

```env
OPENAI_API_KEY=
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=
```

### Data preparation

```bat
python -m scripts.prepare
```

This step retrieves source data and attempts to generate chunks and indexes. It may require internet access and a model download. Check the printed **actual chunk count**; 375–400 is a learning target, not a requirement to duplicate data. Review generated `schemes.json` for navigation-text contamination, scheme boundaries, and jurisdiction before treating results as trusted.

### Start Streamlit

```bat
python -m streamlit run app.py
```

Open `http://localhost:8501`. Tamil is the default language. Use the retrieval switches to compare FAISS and BM25. Neo4j is optional.

### Docker

Set a Neo4j password in `.env`, then:

```bat
docker compose config -q
docker compose up --build -d
docker compose ps
docker compose logs --tail=50 neo4j
docker compose down
```

The Docker app service uses `bolt://neo4j:7687`, whereas a Python process running on the Windows host uses `bolt://localhost:7687`.

### Tests

```bat
python -m pytest -q
python -m scripts.evaluate
```

The evaluation script requires saved chunks and FAISS index files. It compares retrieval result coverage and latency, not automatically judged factual correctness.

## Sample questions

- நெல் விதை மானியம் பெற யார் தகுதியானவர்கள்?
- நெல் பயிரிடும் விவசாயிகளுக்கு என்னென்ன திட்டங்கள் உள்ளன?
- விவசாய இயந்திர மானியத்திற்கு யாரை அணுக வேண்டும்?
- What benefits are listed under the Seed Village Scheme?
- What documents are required for this scheme?

## Status and limitations

The earlier learning-project run reported **8 passing automated tests** for a small component test suite. This is not proof of full end-to-end readiness. Live ingestion, current-scheme verification, complete graph relationships, Docker operation, language quality, and production deployment are not established by that result. The scraper has previously produced navigation-like titles (`HOME | ABOUT US | CONTACT US`), so its outputs need manual review and a stronger cleaner. The current graph model is a basic scheme-to-crop prototype.

## Further documentation

- [RTCFR prompt guide](prompts/RTCFR_PROMPT.md) and [JSON prompt specification](prompts/rtcfr_prompt.json)
- [Learning guide and Q&A](docs/LEARNING_GUIDE.md)
- [Technical design and evaluation](docs/TECHNICAL_DESIGN.md)

## Future improvements

Verify current notifications, add more reviewed official sources, enrich graph entities with evidence-backed relations, implement strict citation validation, add human-labelled Tamil/English evaluation data, improve mobile accessibility, and deploy only after security and source-freshness review.

**Visual credit:** Visual in this file was generated with Microsoft Copilot (app hero image, when included in the project).
