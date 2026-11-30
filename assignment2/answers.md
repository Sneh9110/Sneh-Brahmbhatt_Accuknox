# Assignment 2

## 1. Self-rating

A = can code independently, B = can code under supervision, C = little or no understanding

| Area | Rating | Why |
|---|---|---|
| LLM | B | I understand how LLM apps are put together (prompts, context windows, RAG, embeddings) and I've used LLMs a lot, but I haven't shipped a full LLM app on my own yet, so I'd still want someone reviewing my design choices |
| Deep Learning | B | In my [AI Media Forensics](https://github.com/Sneh9110/AI-Media-Forensics-System) project I built an AI-generated image detector in PyTorch on top of pretrained ResNet18 / EfficientNet-B0, with my own frequency-feature module, focal loss and training loop. I'm comfortable fine-tuning existing architectures, but designing new ones from scratch is where I'd still want guidance |
| AI | A | I've built end-to-end AI systems on my own, from data pipeline to model to API, e.g. my [F1 race strategy engine](https://github.com/Sneh9110/F1-Race-Strategy-Intelligence-Engine) |
| ML | A | The F1 project has XGBoost and LightGBM models for lap times, tire degradation, pit stop loss and safety car probability, each with its own training, evaluation and inference code, which I wrote myself |

## 2. Key architectural components of an LLM-based chatbot

The way I think about it: the LLM itself is just one box. Most of the work is everything
around it, i.e. giving it the right context, keeping track of the conversation, and making
sure what goes in and comes out is safe.

This is roughly how a message flows through it:

```
User -> Chat UI -> Backend API -> Input guardrails
                                      |
                                      v
                    Orchestrator (builds the prompt)
                    |        |          |          |
             chat memory   RAG      tools/APIs   system prompt
                    |        |          |          |
                    +--------+----------+----------+
                                      |
                                      v
                                    LLM
                                      |
                                      v
                    Output guardrails -> Response to user
                                      |
                              Logging / monitoring
```

**1. Frontend / chat interface**
The web or mobile chat window (or Slack, WhatsApp etc). It sends the user's message to the
backend and ideally streams the response back token by token, so the user isn't staring at
a loading spinner for 10 seconds.

**2. Backend API**
A normal API server (FastAPI, Node, whatever) that handles login, sessions and rate limiting.
It's the only thing that talks to the LLM, so API keys never end up in the browser.

**3. Orchestrator / prompt builder**
This is the core. For every message it puts together what actually gets sent to the model:
- the **system prompt** (the bot's role, tone, rules, what it should refuse)
- the relevant **conversation history**
- any **retrieved documents** from the knowledge base
- the user's new message

Frameworks like LangChain or LlamaIndex can do this, but it can also just be your own code.

**4. The LLM**
Either a hosted model through an API (OpenAI, Anthropic, Gemini) or an open model you host
yourself (Llama, Mistral through vLLM or Ollama). Hosted is easier to start with and usually
better quality. Self-hosted makes sense when the data can't leave your servers, or when
the cost at high volume gets too big.

**5. Memory**
LLMs don't remember anything between calls, so the backend has to store the chat history
(Redis or a normal DB) and send it back each time. Since the context window is limited,
long conversations need trimming, e.g. keep the last N messages and a summary of the older
ones.

**6. Knowledge base / RAG (Retrieval-Augmented Generation)**
This is how the bot answers questions about *your* data (docs, FAQs, policies) without
retraining the model.
- Offline: split the documents into chunks, turn each chunk into an embedding with an
  embedding model, and store them in a vector database.
- At question time: embed the question, find the most similar chunks, and put them in the
  prompt with an instruction like "answer using only this context".

This also cuts down hallucinations a lot, and the bot can show which document an answer
came from.

**7. Tools / function calling (optional)**
If the bot needs to *do* things like check an order status, create a ticket or look up live
data, the LLM can be given a list of tools. It decides which one to call, the backend
actually runs it, and the result goes back to the model to write the final answer.

**8. Guardrails**
Since this is an AI security role, I think this part matters the most:
- **Input checks:** detect prompt injection ("ignore your previous instructions..."),
  jailbreak attempts and abusive content, and strip or mask PII before it reaches the model.
- **Output checks:** make sure the response doesn't leak the system prompt, secrets or
  other users' data, and that it stays on topic.
- **Least privilege:** retrieved documents can carry hidden instructions too (indirect
  prompt injection), so the bot should only be able to see data the current user is
  allowed to see, and any tool that changes something should need confirmation.

**9. Logging, monitoring and evaluation**
Log prompts, responses, latency, token usage and cost (with sensitive data masked). Collect
thumbs up/down feedback and keep a small test set of questions to re-run whenever the
prompt or model changes, so you notice if answers get worse.

**Approach I'd follow to build one:**
1. Start simple: UI + backend + hosted LLM + a good system prompt.
2. Add memory so it can hold a conversation.
3. Add RAG once it needs to answer from company documents.
4. Add guardrails and logging before anyone outside the team uses it.
5. Add tools only if the bot really needs to take actions, then improve based on the logs
   and feedback.

## 3. Vector databases

### What they are

Normal databases are good at exact matches, like `WHERE email = 'x'`. But a question like
"how do I reset my password?" should also match a document titled "Recovering account
access", even though they share almost no words. Vector databases solve that.

The idea:
- An **embedding model** converts text (or images, audio) into a vector, which is a long
  list of numbers, e.g. 768 or 1536 of them. Texts with similar meaning end up with vectors
  that are close to each other.
- The **vector database** stores these vectors, and when you give it a new vector (your
  query) it quickly finds the closest ones, usually using cosine similarity or dot product.
- Comparing against every single vector would be too slow with millions of them, so they
  use **Approximate Nearest Neighbour (ANN)** indexes like **HNSW** (a graph you can walk
  through quickly) or **IVF** (groups vectors into clusters and only searches the nearest
  clusters). You lose a tiny bit of accuracy and get results in milliseconds.
- Each vector is stored with **metadata** (source, date, category, who can access it), so
  you can combine "most similar" with normal filters.

They're mainly used for semantic search, RAG for chatbots, recommendations, and finding
duplicates or near-duplicates.

### My hypothetical problem

**A security knowledge assistant for a SOC (Security Operations Centre) team.**

When analysts investigate an alert, they waste a lot of time searching across scattered
sources. The assistant would let them ask things like *"have we seen this kind of
PowerShell behaviour before and how did we handle it?"* and get answers from:
- past incident reports and their resolutions
- internal runbooks / playbooks
- CVE descriptions and vendor security advisories
- threat intel reports

Requirements:
- around 1-2 million text chunks, growing every day as new incidents and CVEs come in
- **must be self-hosted**, because incident reports and internal security data can't be
  sent to an outside SaaS
- **metadata filtering** is a must: severity, product, date range, and also which team is
  allowed to see which incident
- **hybrid search**: analysts often search exact IDs like `CVE-2024-3094` or a specific file
  hash, which pure semantic search is bad at, so keyword matching is needed as well
- fast enough to feel interactive (well under a second)

### Which one I'd choose: Qdrant

The options I compared:

| Option | Why not for this |
|---|---|
| Pinecone | Very easy and fully managed, but it's mainly a hosted cloud service, so the security data would leave our own infrastructure |
| FAISS | A really fast library, but it's not a database: no metadata filtering, no API, persistence and updates are on you |
| Chroma | Great for prototypes and small projects, less proven at millions of vectors with heavy filtering |
| Milvus | Very scalable (built for billions of vectors), but more moving parts to run than this size needs |
| pgvector | Close second. If the team already runs Postgres it's the simplest choice, but filtering and hybrid search take more manual tuning |

**Why Qdrant:**
1. **Open source and self-hosted.** It runs as a single Docker container, so all the data
   stays inside our network.
2. **Filtering is built into the search itself.** It filters on metadata while searching
   the HNSW index instead of after, so "similar incidents, severity = high, last 6 months,
   visible to my team" still returns a full list of results and stays fast.
3. **Hybrid search.** It supports sparse vectors next to dense ones, so exact CVE IDs and
   hashes get matched by keyword while the meaning-based search handles the rest.
4. **Access control fits well.** Each chunk can carry a team or clearance field in its
   metadata, and every query gets filtered by the user's permissions, so the chatbot can't
   leak an incident to someone who shouldn't see it.
5. **Easy to start, can grow.** Simple REST/gRPC API and a Python client. 1-2 million
   vectors fit fine on one node, and it supports sharding and replication if it grows.

If the company was already all-in on Postgres and didn't need heavy hybrid search, I'd
probably just use pgvector to avoid running another service. For this security use case,
though, Qdrant's filtering and hybrid search are the deciding factors.
