# interview-insights-mcp

An **MCP server and agent skill** that lets an AI agent analyse research interviews **with evidence**: search transcripts, read exact passages, and **verify every quote** before it goes into a report.

Built as a small example of the kind of tool an economics consultancy might use for qualitative research and interview analysis: it works with any MCP-capable agent, keeps the method in an editable skill file, and puts an assurance check between the model and the client report.

> The interviews in `data/` are **synthetic** (6 made-up small UK businesses talking about energy costs). No real people or client data.

## What's inside
| Part | File | What it does |
|---|---|---|
| MCP server | `insights/server.py` | 4 tools: `list_interviews`, `search_transcripts` (BM25), `get_passage`, `verify_quote` |
| Assurance check | `insights/corpus.py` | `verify_quote` accepts a quote only if it appears word for word in that interviewee's answers (ignores case/punctuation) |
| Skill | `skills/interview-analysis/SKILL.md` | How an agent should do the task: multiple search phrasings, quote only from passages, verify every quote, honest counts |
| Evaluation | `evaluate.py` | Retrieval quality vs a baseline, and quote-check accuracy |
| Tests | `tests/` | 5 tests, including an end-to-end MCP client session against the server |
| Deployment | `Dockerfile`, `deploy/terraform/main.tf` | Container (streamable HTTP) and an Azure Container Apps sketch (internal ingress) |
| Notes | `docs/mcp-notes.md` | Where MCP/skills help, and known limitations |

## Run it
```
pip install -r requirements.txt
python -m pytest -q tests          # 5 tests
python evaluate.py                 # evaluation
python -m insights.server          # stdio MCP server for a local agent
MCP_TRANSPORT=http python -m insights.server   # HTTP on :8000 (what Docker runs)
```
To use it from an MCP client, add a stdio server with command `python -m insights.server` run from this folder.

## Results
On 12 hand-labelled questions over 30 passages:

| Retrieval | Recall@3 | MRR |
|---|---|---|
| Keyword overlap (baseline) | 0.68 | 0.82 |
| BM25 | **0.78** | **0.94** |

Quote verification: **6/6** test cases correct: real quotes accepted; altered wording, a quote attributed to the wrong interviewee, a reversed claim and a wrong number all rejected.

**Where it fails:** BM25 misses answers phrased differently from the question, e.g. "cheap fixes that lowered the bill" doesn't find "replaced the cold room door seals". That is why the skill tells the agent to search with several phrasings, and why embeddings are the next thing to test (full list in `evaluate.py` output).

## Limitations and next steps
- Quote checking stops invented quotes, not quotes taken out of context: a human still reviews.
- No authentication yet; the Azure Terraform keeps ingress internal and has **not been applied or validated**.
- Next: add embedding search and compare on the same questions; Entra ID auth; a TypeScript client example; test with real anonymised interviews and the researchers who would use it.

Author: Sriya Gurrawar - github.com/gsriya
