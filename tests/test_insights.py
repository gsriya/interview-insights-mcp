import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mcp import Client
from insights.corpus import load, BM25, verify_quote
from insights.server import mcp

_, P = load()

def test_passages_loaded():
    assert len(P) == 30 and P[0]["id"] == "INT01-1"

def test_bm25_finds_standing_charge():
    assert BM25(P).search("standing charge", 1)[0]["id"] == "INT04-1"

def test_verify_accepts_exact_quote_ignoring_case_and_punctuation():
    assert verify_quote(P, "INT04", "the standing charge alone, is more than")["verified"]

def test_verify_rejects_altered_and_misattributed_quotes():
    assert not verify_quote(P, "INT02", "the broker fee was completely hidden")["verified"]
    assert not verify_quote(P, "INT01", "the broker fee was hidden in the unit rate")["verified"]
    assert not verify_quote(P, "INT02", "hidden")["verified"]  # too short to prove anything

def _text(result):
    return result.content[0].text

def test_mcp_server_end_to_end():
    async def run():
        async with Client(mcp) as c:
            names = {t.name for t in (await c.list_tools()).tools}
            assert names == {"list_interviews", "search_transcripts", "get_passage", "verify_quote"}
            hits = await c.call_tool("search_transcripts", {"query": "energy broker", "k": 2})
            assert "INT02-2" in _text(hits) or "INT04-5" in _text(hits)
            p = await c.call_tool("get_passage", {"passage_id": "INT06-2"})
            assert "door seals" in _text(p)
            v = await c.call_tool("verify_quote", {"interview_id": "INT06", "quote": "replaced the cold room door seals"})
            assert '"verified":true' in _text(v).replace(" ", "")
    asyncio.run(run())
