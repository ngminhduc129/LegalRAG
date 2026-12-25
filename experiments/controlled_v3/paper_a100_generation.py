"""Optimized, separate A100 generation run. Frozen v3 inputs, NF4 FP16, batched greedy decoding."""
from __future__ import annotations
import argparse, gc, hashlib, json, os, shutil, sys, time, zipfile
from pathlib import Path
from collections import defaultdict
from copy import deepcopy
import paper_v2_generation as v
from paper_controlled_runner import validate_bundle, timestamp, environment, digest
from paper_v2_metrics import evaluate

PROTO="controlled_v3_a100_batch_v1"
PADDING_BUDGET=65536
PILOT_N=48

def atomic(path,obj): v._atomic_json(path,obj)
def read(path): return v._read_json(path)
def fingerprint(x): return v._fingerprint(x)

def budget_batches(items, limit, budget=PADDING_BUDGET):
    # Stable length-bucketed schedule. Fixed token budget avoids prefill spikes.
    ordered=sorted(items,key=lambda x:(x["plan"]["input_tokens"],x["record"]["query_id"]))
    batch=[]
    for item in ordered:
        if batch and (len(batch)>=limit or (item["plan"]["input_tokens"]+v.MAX_NEW_TOKENS)*(len(batch)+1)>budget):
            yield batch
            batch=[]
        batch.append(item)
    if batch: yield batch

def make_item(q,arm,cm,by_id,prompt,tok,fpr):
    qid=q["id"]; cids=None if cm is None else cm[qid]
    def rendered(msgs): return tok.apply_chat_template(msgs,tokenize=False,add_generation_prompt=True)
    def count(msgs): return len(tok(rendered(msgs),truncation=False,add_special_tokens=False)["input_ids"])
    p=v.plan_context(q["question"],cids,by_id,prompt,count,v.DEFAULT_INPUT_BUDGET)
    serialized=rendered(p["messages"])
    ids=tok(serialized,truncation=False,add_special_tokens=False)["input_ids"]
    if len(ids)!=p["input_tokens"]: raise RuntimeError("Token count drift")
    r={"arm":arm,"fingerprint":fpr,"query_id":qid,"question":q["question"],
       "candidate_chunk_ids":p["candidate_chunk_ids"],"chunk_ids":p["chunk_ids"],"omitted_chunks":p["omitted_chunks"],
       "input_tokens":p["input_tokens"],"base_prompt_tokens":p["base_prompt_tokens"],"generation_ms":None,
       "verification_ms":None,"raw_output":None,"serialized_prompt_sha256":hashlib.sha256(serialized.encode()).hexdigest()}
    if cids is None: r.update(candidate_retrieval=None,supplied_retrieval=None,supplied_sources=None)
    else:
        r["candidate_retrieval"]=evaluate([q],{qid:cids},by_id)["rows"][0]
        r["supplied_retrieval"]=evaluate([q],{qid:p["chunk_ids"]},by_id)["rows"][0]
        r["supplied_sources"]=[{"source":f"S{i}","chunk_id":cid,**{k:by_id[cid].get(k) for k in ("document_id","article","clause","point")},
          "content_sha256":hashlib.sha256(str(by_id[cid].get("content") or "").encode()).hexdigest(),
          "source_block_sha256":hashlib.sha256(v._source_block(by_id[cid],i).encode()).hexdigest()} for i,cid in enumerate(p["chunk_ids"],1)]
    return {"plan":p,"record":r,"ids":ids}

def decode_batch(items,tok,model,torch):
    if not items:return [],0.
    tok.padding_side="left"
    if tok.pad_token_id is None: tok.pad_token=tok.eos_token
    enc=tok.pad({"input_ids":[x["ids"] for x in items]},padding=True,return_tensors="pt",return_attention_mask=True)
    width=enc["input_ids"].shape[1]
    for i,x in enumerate(items):
        mask=enc["attention_mask"][i].bool()
        if enc["input_ids"][i][mask].tolist()!=x["ids"]: raise RuntimeError("Padding changed prompt token IDs")
    enc={k:t.to(model.device) for k,t in enc.items()}
    torch.cuda.synchronize(); t0=time.perf_counter()
    with torch.inference_mode():
        out=model.generate(**enc,max_new_tokens=v.MAX_NEW_TOKENS,do_sample=False,
                           pad_token_id=tok.pad_token_id,use_cache=True)
    torch.cuda.synchronize(); elapsed=(time.perf_counter()-t0)*1000
    raw=tok.batch_decode(out[:,width:],skip_special_tokens=True)
    del out,enc
    return raw,elapsed

def verify_many(items,raws,by_id,nli_tok,nli,threshold,torch):
    """Two passes reuse frozen verifier; aggregate its exact NLI input queues."""
    def count(quote,claim):return len(nli_tok(quote,claim,add_special_tokens=True,truncation=False)["input_ids"])
    queues=[]; pending=[]
    t0=time.perf_counter()
    for x,raw in zip(items,raws):
        queue=[]
        def capture(q):
            queue.extend(q)
            return [{"label":"neutral","score":0.0} for _ in q]
        if x["plan"]["base_overflow"]: pending.append(("context_overflow",[],[]));continue
        outcome,claims=v.verify_output(raw,x["plan"]["chunk_ids"],by_id,capture,threshold,count)
        pending.append((outcome,claims,queue));queues.extend(queue)
    scores=[]
    # Use same pinned NLI model and truncation, group 32 claims.
    if queues:
        with torch.inference_mode():
            scores=nli(queues,batch_size=32)
        if len(scores)!=len(queues):raise RuntimeError("NLI count mismatch")
    at=0; results=[]
    for x,raw,(outcome,claims,queue) in zip(items,raws,pending):
        if queue:
            cached=scores[at:at+len(queue)];at+=len(queue)
            def replay(q):
                if q!=queue:raise RuntimeError("NLI replay queue drift")
                return cached
            outcome,claims=v.verify_output(raw,x["plan"]["chunk_ids"],by_id,replay,threshold,count)
        results.append((outcome,claims))
    if at!=len(scores):raise RuntimeError("Unconsumed NLI results")
    torch.cuda.synchronize()
    return results,(time.perf_counter()-t0)*1000

def benchmark(items,tok,model,torch):
    sample=sorted([x for x in items if not x["plan"]["base_overflow"]],key=lambda x:x["plan"]["input_tokens"])
    if len(sample)<PILOT_N:raise RuntimeError("Insufficient benchmark prompts")
    sample=[sample[round(i*(len(sample)-1)/(PILOT_N-1))] for i in range(PILOT_N)]
    decode_batch(sample[:2],tok,model,torch)
    baseline=sample[::8]
    singles={}
    for x in baseline:
        raw,_=decode_batch([x],tok,model,torch); singles[x["record"]["query_id"]]=raw[0]
    results=[]
    for bs in (8,16,32,48):
        try:
            torch.cuda.reset_peak_memory_stats()
            t0=time.perf_counter(); outputs={};count=0
            for b in budget_batches(sample,bs):
                raws,_=decode_batch(b,tok,model,torch)
                outputs.update({x["record"]["query_id"]:r for x,r in zip(b,raws)});count+=len(b)
            secs=time.perf_counter()-t0
            rec={"batch_size":bs,"n":count,"wall_seconds":secs,"queries_per_minute":count*60/secs,
                 "peak_vram_gib":torch.cuda.max_memory_allocated()/2**30,
                 "greedy_exact_matches":sum(outputs[k]==r for k,r in singles.items()),"greedy_compared":len(singles)}
            results.append(rec); print("BENCHMARK",json.dumps(rec),flush=True)
        except torch.cuda.OutOfMemoryError:
            gc.collect();torch.cuda.empty_cache()
            results.append({"batch_size":bs,"oom":True}); print("BENCHMARK OOM",bs,flush=True)
    good=[r for r in results if not r.get("oom")]
    if not good: raise RuntimeError("No batch fits")
    chosen=max(good,key=lambda r:r["queries_per_minute"])["batch_size"]
    return {"chosen_batch":chosen,"benchmark":results,"note":"Same 48 stratified prompt lengths, greedy comparison diagnostic only. No benchmark output included in main results."}

def main(inp,source,out):
    import numpy as np
    import torch
    inp,source,out=map(Path,(inp,source,out))
    lock=validate_bundle(inp); hashes=v._validate_locked_inputs(inp,lock)
    old=read(source/"run_manifest.json")
    if old["identity"].get("smoke") or old["identity"]["lock_sha256"]!=digest(inp/"lock.json"):raise RuntimeError("Source run identity does not match full v3.")
    for s in ("audit","retrieval","rerank"):
        if old["stages"].get(s,{}).get("status")!="complete":raise RuntimeError(f"Source stage {s} incomplete")
    if not torch.cuda.is_available():raise RuntimeError("CUDA unavailable")
    runtime=v._runtime_metadata(torch)
    if "A100" not in runtime["gpu"]:raise RuntimeError(f"Expected A100, found {runtime['gpu']}; keep existing runtime")
    torch.manual_seed(v.SEED);np.random.seed(v.SEED)
    qas=[q for q in v._read_jsonl(inp/"gold_qa.jsonl") if q.get("split")=="test"]
    if len(qas)!=300 or len({q["id"] for q in qas})!=300:raise RuntimeError("Wrong cohort")
    qids=[q["id"] for q in qas]
    chunks=[c for c in v._read_jsonl(inp/"corpus_v1.jsonl") if c.get("retrieval_eligible",True)]
    by_id={c["chunk_id"]:c for c in chunks}
    if len(by_id)!=len(chunks):raise RuntimeError("Duplicate chunk IDs")
    ranks=v._read_rank_maps(source);maps={a:v._validated_candidates(a,qas,ranks,by_id) for a in v.ARMS}
    out.mkdir(parents=True,exist_ok=True)
    identity={**old["identity"],"execution_variant":PROTO,"optimized_code_sha256":digest(Path(__file__)),
              "source_rankings_sha256":{n:digest(source/n) for n in ("generation_rankings.json","generation_rerank_rankings.json")}}
    mp=out/"run_manifest.json"
    if mp.exists():
        manifest=read(mp)
        if manifest["identity"]!=identity:raise RuntimeError("Optimized run identity changed; use new directory")
    else:
        manifest={"identity":identity,"created_at":timestamp(),"stages":{s:old["stages"][s] for s in ("audit","retrieval","rerank")},
                  "source_run":source.name,"notes":"Original T4 generation checkpoints preserved separately; all 1800 optimized generation records use A100 and one batch policy. Retrieval/rerank reused byte-for-byte."}
    if manifest["stages"].get("generation",{}).get("status")=="complete":
        print("Generation already complete.");return
    manifest["stages"]["generation"]={"status":"running","start":timestamp(),"environment":environment()}
    atomic(mp,manifest)
    root=out/"generation_v2"; root.mkdir(exist_ok=True)
    try:
        tok,model,nli_tok,nli=v._load_models(torch,lock)
        chosen_path=out/"batch_benchmark.json"
        if chosen_path.exists():
            bench=read(chosen_path)
            if bench["runtime"]!=runtime:raise RuntimeError("Benchmark/runtime mismatch; no mixed GPU outcomes")
        else:
            # Span short prompts and long retrieved contexts; sample stratified by length.
            pilot=[]
            for arm in ("llm_only","rrf_rerank"):
                for q in qas[::5]:
                    x=make_item(q,arm,maps[arm],by_id,lock["prompt"],tok,"pilot")
                    # Arm prefix makes IDs unique for comparison across arms.
                    x["record"]["query_id"]=arm+":"+x["record"]["query_id"]
                    pilot.append(x)
            bench={**benchmark(pilot,tok,model,torch),"runtime":runtime}
            atomic(chosen_path,bench)
        bs=bench["chosen_batch"]
        base={"protocol":PROTO,"source_sha256":digest(Path(__file__)),"original_generation_source_sha256":digest(inp/"paper_v2_generation.py"),
              "input_sha256":hashes,"question_sha256":fingerprint(qas),"query_ids":qids,"generator":v.GENERATOR,
              "generator_revision":v.GENERATOR_REV,"verifier":v.VERIFIER,"nli_revision":v.VERIFIER_REV,
              "rag_prompt_sha256":lock["prompt_sha256"],"no_rag_prompt_sha256":hashlib.sha256(v.NO_RAG_PROMPT.encode()).hexdigest(),
              "seed":v.SEED,"threshold":lock["semantic_threshold"],"top_k":v.TOP_K,"input_budget":v.DEFAULT_INPUT_BUDGET,
              "max_new_tokens":v.MAX_NEW_TOKENS,"nli_max_length":v.NLI_MAX_LENGTH,"quantization":"NF4 double quant FP16",
              "do_sample":False,"batch_size_generation":bs,"batch_size_nli":32,"padding_budget":PADDING_BUDGET,
              "runtime":runtime,"cohort":"frozen_test_300","timing":"batch_wall_ms, batch size, amortized ms; not individual latency"}
        bh=fingerprint(base);rows={};mans={}
        for arm in v.ARMS:
            m={"arm":arm,"base_fingerprint":bh,"base":base,"query_ids":qids,"candidate_rankings_sha256":fingerprint(maps[arm])}
            m["fingerprint"]=fingerprint(m);mans[arm]=m
            rows[arm]=v._prepare_arm(root/arm,m)
            for r in rows[arm]:
                expected=None if maps[arm] is None else maps[arm][r["query_id"]]
                if r["candidate_chunk_ids"]!=expected:raise RuntimeError("Checkpoint candidate mismatch")
        def summary(final=False):
            summaries={}
            for arm in v.ARMS:
                s=v.summarize_arm(arm,rows[arm],len(qas))
                batches={r["batch_id"]:r for r in rows[arm] if r.get("batch_id")}
                secs=sum(r["batch_total_wall_ms"] for r in batches.values())/1000
                s.update(batch_count=len(batches),batch_wall_seconds=secs,throughput_queries_per_minute=len(rows[arm])*60/secs if secs else None,
                         timing_note="Batch wall time and amortized per-query time; not end-user single-query latency.")
                atomic(root/arm/"metrics.json",s);summaries[arm]=s
            report={"base":base,"base_fingerprint":bh,"expected_arms":list(v.ARMS),"arms":summaries,
                    "all_arms_complete":all(s["complete"] for s in summaries.values()),"paired":v._paired_summary(rows,len(qas)) if final else {},
                    "limitations":["Historically exposed test, not independent holdout.","NLI support is not legal correctness.",
                                   "LLM-only support not applicable.","Generation timings use batched A100; retrieval timings use T4; do not compare absolute timings across stages or old T4 generation."]}
            atomic(out/"generation_summary.json",report);return report
        summary()
        for arm in v.ARMS:
            done={r["query_id"] for r in rows[arm]}
            items=[make_item(q,arm,maps[arm],by_id,lock["prompt"],tok,mans[arm]["fingerprint"]) for q in qas if q["id"] not in done]
            for pack in budget_batches(items,bs):
                t0=time.perf_counter()
                valid=[x for x in pack if not x["plan"]["base_overflow"]]
                try:
                    generated,dt=decode_batch(valid,tok,model,torch)
                except torch.cuda.OutOfMemoryError as exc:
                    # A different effective batch policy would compromise timing comparison.
                    raise RuntimeError("Unexpected OOM; preserve results and benchmark a lower fixed batch in new run.") from exc
                rawmap={x["record"]["query_id"]:r for x,r in zip(valid,generated)}
                raws=[rawmap.get(x["record"]["query_id"]) for x in pack]
                audited,vt=verify_many(pack,raws,by_id,nli_tok,nli,float(lock["semantic_threshold"]),torch)
                wall=(time.perf_counter()-t0)*1000
                bid=fingerprint([x["record"]["query_id"] for x in pack])[:16]
                records=[]
                for x,raw,(outcome,claims) in zip(pack,raws,audited):
                    r=x["record"];any_,all_=v.support_flags(arm,outcome,claims)
                    r.update(batch_id=bid,batch_size=len(pack),batch_generation_wall_ms=dt,batch_verification_wall_ms=vt,
                             batch_total_wall_ms=wall,generation_ms=(dt/len(valid) if raw is not None else None),
                             verification_ms=(vt/len(pack) if raw is not None else None),latency_ms=wall/len(pack),
                             raw_output=raw,outcome=outcome,claims=claims,support_any=any_,support_all=all_)
                    records.append(r)
                # Atomic full-arm rewrite avoids partially saved batches and duplicate timing.
                dest=root/arm/"predictions.jsonl";newrows=rows[arm]+records
                temp=dest.with_suffix(".jsonl.tmp")
                with temp.open("w",encoding="utf-8",newline="\n") as f:
                    for r in newrows:f.write(json.dumps(r,ensure_ascii=False,allow_nan=False)+"\n")
                    f.flush()
                    try:os.fsync(f.fileno())
                    except OSError:pass
                os.replace(temp,dest);rows[arm]=newrows
                summary();print(f"{arm}: {len(newrows)}/300; batch={len(pack)}; wall={wall/1000:.1f}s",flush=True)
        result=summary(final=True)
        assert result["all_arms_complete"]
        manifest["stages"]["generation"].update(status="complete",finish=timestamp(),batch_size=bs)
        atomic(mp,manifest)
        print("A100_GENERATION_COMPLETE",flush=True)
    except BaseException as exc:
        manifest["stages"]["generation"].update(status="failed",error=f"{type(exc).__name__}: {exc}",finish=timestamp())
        atomic(mp,manifest);raise

def export(source,out):
    source,out=Path(source),Path(out)
    m=read(out/"run_manifest.json")
    if m["stages"]["generation"]["status"]!="complete" or not read(out/"generation_summary.json")["all_arms_complete"]:
        raise RuntimeError("Generation incomplete")
    dest=out.with_suffix(".zip")
    if dest.exists():
        with zipfile.ZipFile(dest) as z:
            if z.testzip() or f"{out.name}/generation_summary.json" not in z.namelist():raise RuntimeError("Existing export invalid; retain it.")
        print("Existing verified export:",dest);return
    temporary=dest.with_name(dest.name+".tmp")
    with zipfile.ZipFile(temporary,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(source.rglob("*")):
            rel=p.relative_to(source)
            if p.is_file() and rel.parts[0] not in {"generation_v2","run_manifest.json","generation_summary.json","rerank_checkpoints"} and not p.name.endswith(".tmp"):
                z.write(p,Path(out.name)/rel)
        for p in sorted(out.rglob("*")):
            if p.is_file() and not p.name.endswith(".tmp"):z.write(p,Path(out.name)/p.relative_to(out))
        z.write(Path(__file__),Path(out.name)/"paper_a100_generation.py")
    with zipfile.ZipFile(temporary) as z:
        if z.testzip():raise RuntimeError("Archive CRC failure")
    os.replace(temporary,dest);print("Finished:",dest,"bytes:",dest.stat().st_size,flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--inputs",type=Path,required=True);p.add_argument("--source",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
    a=p.parse_args();main(a.inputs,a.source,a.out);export(a.source,a.out)
