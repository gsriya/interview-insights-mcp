# Notes: where MCP, skills and agent harnesses help, and where they don't

**Why MCP here.** The tools (search, get passage, verify quote) are written once and any MCP-capable agent harness can use them: a desktop assistant, an IDE agent or a custom agent loop. The research team doesn't need a new app for each workflow, which fits an internal "AI marketplace" idea.

**Why a skill as well.** Tools say *what* an agent can do; the skill (`skills/interview-analysis/SKILL.md`) says *how* to do the task well: search with several phrasings, quote only from `get_passage`, verify every quote, report counts honestly. Keeping the method in a short file means economists can read and edit it without touching code.

**Limitations I know about**
- *Retrieval is keyword-based (BM25).* It misses answers that use different words (e.g. "door seals" for "cheap fixes"). The evaluation shows these misses. Next step: add embeddings and compare on the same questions.
- *Quote verification checks wording, not meaning.* A real quote can still be used out of context. It stops invented quotes, not misleading ones; a human reviewer is still needed.
- *Prompt injection.* Transcript text is untrusted. The server instructions and skill tell the agent to treat it as data, but that is a mitigation, not a guarantee.
- *No authentication yet.* Fine for local stdio use; the Azure deployment keeps ingress internal for that reason. Before real use it needs Entra ID auth and per-project access control, because interviews can contain personal data.
- *Small synthetic data.* 6 made-up interviews and 12 labelled questions are enough to test the plumbing, not to claim performance on real research.
