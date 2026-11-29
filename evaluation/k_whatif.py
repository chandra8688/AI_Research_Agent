"""Read-only what-if for Phase B planning: re-runs ONLY the local vector search (same
embedding model, same stores, the same tool queries the agent issued in the baseline) at
k = 3, 6, 10 and checks whether every reference passage would have been retrieved.
No LLM calls; no app code changed. Usage: python evaluation/k_whatif.py
"""
import json, os, sys
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "evaluation")); os.chdir(REPO)
from config import settings
from rag.loader import Document
from rag.embedder import embed_chunks
import rag.store as st
from metrics_baseline import covered
PHYS = os.path.join(REPO, "evaluation", ".chroma_physics")
base = settings.chroma_persist_directory
cases = [json.loads(l) for l in open("evaluation/quality_cases.jsonl", encoding="utf-8")]
out = {}
for c in cases:
    if not c["answerable"]:
        continue
    r = json.load(open(f"evaluation/results/baseline/{c['id']}.json", encoding="utf-8"))
    settings.chroma_persist_directory = PHYS if c["corpus"] == "B" else base
    for name in ("_store", "_vector_store", "_STORE"):
        if hasattr(st, name): setattr(st, name, None)
    if hasattr(st.get_vector_store, "cache_clear"): st.get_vector_store.cache_clear()
    store = st.get_vector_store()
    qs = [t["args"]["query"] for t in r["tool_calls"] if t["name"] == "search_local_knowledge"]
    row = {"n_chunks_in_store": store.count(), "queries": len(qs)}
    for k in (3, 6, 10):
        texts, ids = [], set()
        for q in qs:
            e = embed_chunks([Document(content=q.strip(), metadata={})])
            for d in store.search(e[0], k=k):
                if d.content not in texts: texts.append(d.content)
                ids.add((d.metadata.get("source"), str(d.metadata.get("chunk_index"))))
        res = [covered(p["quote"], texts) for p in c["reference_passages"]]
        row[f"k{k}"] = {"all": all(x[0] for x in res), "chunks": len(texts)}
        if k == 3:
            rec = {(x["source"], str(x["chunk_index"])) for x in r["retrieved"] if x.get("source_type", "local") != "web"}
            row["k3_matches_recorded"] = ids == rec
    out[c["id"]] = row
for k, v in out.items(): print(k, v)
for k in (3, 6, 10):
    print(f"k={k}: all-quotes covered {sum(v[f'k{k}']['all'] for v in out.values())}/{len(out)}")
print("k3 reproduces recorded retrieval:", sum(v["k3_matches_recorded"] for v in out.values()), "/", len(out))
