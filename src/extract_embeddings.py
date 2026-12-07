"""Phase II: save Laya's internal representations of MASSIVE utterances.

Same input as Phase I (src/run_all.py): the 20-intent choice question + the utterance.
Laya builds one sequence per utterance:
    [CLS] choice question: ... [SEP] [MASK] opt0 [MASK] opt1 ... [SEP] <utterance> [SEP]
We run the mmBERT encoder ourselves with output_hidden_states=True and mean-pool
over the UTTERANCE tokens only (question and options are identical for every row).

Sample: N_PER_INTENT ids per intent (seed 42), every id in all 52 locales,
so translations stay aligned (same id = same meaning).

Output (data/processed/embeddings/):
    meta.csv          one row per vector: id, locale, scenario, intent, utt, pred, confidence, correct
    layer_00.npy ...  [rows, 768] float16, encoder hidden state after layer k (00 = token embeddings)
    last.npy          final encoder output (after mmBERT's final norm) = what the decision head sees
    head.npy          after Laya's 2-layer decision head (the representation the options are scored from)
Row i of every .npy belongs to row i of meta.csv.

Run:  python src/extract_embeddings.py            (resumable: one part file per locale)
      python src/extract_embeddings.py --test     (2 locales, 2 ids per intent, quick check)
"""
import argparse, io, json, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data import load_massive, locales
from src.model import load_model, intent_question
from laya.common import collate_items

LAYERS = [0, 4, 8, 12, 16, 20, 22]  # hidden_states index; 22 = last encoder layer (before final norm)
SEED = 42


def sample_ids(n_per_intent, intents):
    en = load_massive(["en-US"])
    en = en[en["intent"].isin(intents)]
    return sorted(en.groupby("intent")["id"]
                  .apply(lambda s: s.sample(min(n_per_intent, len(s)), random_state=SEED))
                  .explode().astype(int))


@torch.no_grad()
def embed(agent, utts, q, batch_size):
    """Returns dict name -> [n, 768] float32 arrays, plus predicted label and confidence."""
    model, tok = agent.model, agent.tok
    internal = {"intent": agent._to_internal(q["intent"])}
    labels = list(internal["intent"]["crit"].keys())
    out = {f"layer_{k:02d}": [] for k in LAYERS} | {"last": [], "head": []}
    preds, confs = [], []
    for s in range(0, len(utts), batch_size):
        chunk = utts[s:s + batch_size]
        # state exactly as in Phase I: {"body": utt}, which Laya serializes to '{"body": "<utt>"}'
        items = [agent._encode_state({"body": u}, ["intent"], internal) for u in chunk]
        b = collate_items(items, tok.pad_token_id)
        att = b["attention_mask"]
        # pool only over the utterance's own tokens, not the '{"body": "' ... '"}' wrapper
        span = torch.zeros(att.shape, dtype=torch.bool)
        for i, ((it,), u) in enumerate(zip(items, chunk)):
            text = json.dumps({"body": u}, ensure_ascii=False)
            offs = tok(text, add_special_tokens=False, return_offsets_mapping=True)["offset_mapping"]
            assert it["state_stats"]["state_tokens_used"] == len(offs), "state got truncated"
            lo, hi = len('{"body": "'), len(text) - 2
            inside = [a >= lo and e <= hi for a, e in offs] if any(a >= lo and e <= hi for a, e in offs) \
                else [e > lo and a < hi for a, e in offs]  # fallback: tokens overlapping the utterance
            start = len(it["ids"]) - 1 - len(offs)  # state sits right before the final [SEP]
            span[i, start:start + len(offs)] = torch.tensor(inside)
        w = (span.float() / span.sum(1, keepdim=True)).unsqueeze(-1)  # mean-pool weights

        enc = model.encoder(input_ids=b["input_ids"], attention_mask=att, output_hidden_states=True)
        for k in LAYERS:
            out[f"layer_{k:02d}"].append((enc.hidden_states[k].float() * w).sum(1))
        h = enc.last_hidden_state
        out["last"].append((h.float() * w).sum(1))

        # Laya's decision head, same as DecisionModel.forward
        h = h + model.type_emb(b["qtype"])[:, None, :]
        pad = ~att.bool()
        for layer in model.head.layers:
            h = layer(h, src_key_padding_mask=pad)
        out["head"].append((h.float() * w).sum(1))
        m = torch.gather(h, 1, b["marker_pos"][:, :, None].expand(-1, -1, h.size(-1)))
        logits = model.scorer(m).squeeze(-1).float().masked_fill(~b["marker_mask"], -1e4)
        p = torch.softmax(logits, -1)
        conf, idx = p.max(-1)
        preds += [labels[i] for i in idx.tolist()]
        confs += conf.tolist()
    return {k: torch.cat(v).numpy() for k, v in out.items()}, preds, confs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-intent", type=int, default=15)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--test", action="store_true")
    args = ap.parse_args()

    out_dir = ROOT / "data" / "processed" / ("embeddings_test" if args.test else "embeddings")
    parts = out_dir / "parts"
    parts.mkdir(parents=True, exist_ok=True)

    intents = (ROOT / "data" / "processed" / "intents.txt").read_text().split()
    ids = sample_ids(2 if args.test else args.per_intent, intents)
    locs = ["en-US", "de-DE"] if args.test else locales()
    print(f"{len(ids)} ids x {len(locs)} locales = {len(ids) * len(locs)} rows")

    q = intent_question({i: i.replace("_", " ") for i in intents})  # identical to run_all.py
    agent = load_model()
    agent.model.eval()

    for n, loc in enumerate(locs, 1):
        part = parts / f"{loc}.npz"
        if part.exists():
            continue
        t0 = time.time()
        df = load_massive([loc])
        df = df[df["id"].isin(ids)].sort_values("id").reset_index(drop=True)
        vecs, preds, confs = embed(agent, df["utt"].tolist(), q, args.batch_size)
        df["pred"], df["confidence"] = preds, np.round(confs, 4)
        df["correct"] = df["pred"] == df["intent"]
        np.savez(part, meta=df.to_json(orient="records", force_ascii=False),
                 **{k: v.astype(np.float16) for k, v in vecs.items()})
        print(f"[{n}/{len(locs)}] {loc}: acc {df['correct'].mean():.3f}, {time.time() - t0:.0f}s", flush=True)

    # combine parts -> meta.csv + one .npy per layer
    files = [parts / f"{loc}.npz" for loc in locs]
    loaded = [np.load(f) for f in files]
    meta = pd.concat(pd.read_json(io.StringIO(str(z["meta"])), orient="records") for z in loaded)
    meta.to_csv(out_dir / "meta.csv", index=False, encoding="utf-8")
    for k in [f"layer_{k:02d}" for k in LAYERS] + ["last", "head"]:
        np.save(out_dir / f"{k}.npy", np.concatenate([z[k] for z in loaded]))
    print("saved", len(meta), "rows to", out_dir)

    # sanity check: do our recomputed predictions match Phase I's run?
    p1 = ROOT / "data" / "processed" / "predictions.csv"
    if p1.exists():
        old = pd.read_csv(p1)[["id", "locale", "pred"]]
        m = meta.merge(old, on=["id", "locale"], suffixes=("", "_phase1"))
        print(f"agreement with Phase I predictions: {(m['pred'] == m['pred_phase1']).mean():.3f} "
              f"(n={len(m)}); accuracy here {meta['correct'].mean():.3f}")


if __name__ == "__main__":
    main()
