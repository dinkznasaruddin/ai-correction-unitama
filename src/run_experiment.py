"""Eksperimen: Rule-Based vs LLM (Gemini/GPT) pada data UJI yang sama.
python run_experiment.py --data ../data/dataset_koreksi_artikel_ilmiah.csv --split test --out ../results --gpt --model gemini-flash-lite-latest --shots 0 5
"""
import csv, json, time, argparse, collections, os, pathlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from rulebased import correct as rule_correct
from metrics import evaluate

def load_env():
    # load .env from cwd or parent
    for p in [pathlib.Path('.env'), pathlib.Path('../.env')]:
        if p.exists():
            for line in p.read_text().splitlines():
                line=line.strip()
                if not line or line.startswith('#'): continue
                if '=' in line:
                    k,v = line.split('=',1)
                elif ':' in line:
                    k,v = line.split(':',1)
                else:
                    continue
                k=k.strip(); v=v.strip().strip('"').strip("'")
                if k: os.environ.setdefault(k,v)
            break

def load(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))

def run(system_fn, rows, workers=1):
    hyps = [None] * len(rows)
    times = [0.0] * len(rows)
    if workers <= 1:
        for i, r in enumerate(rows):
            t0 = time.perf_counter(); hyps[i] = system_fn(r["source"]); times[i] = time.perf_counter()-t0
        return hyps, times
    def work(i, src):
        t0 = time.perf_counter(); out = system_fn(src); return i, out, time.perf_counter()-t0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(work, i, r["source"]) for i, r in enumerate(rows)]
        done = 0
        for f in as_completed(futs):
            i, out, dt = f.result()
            hyps[i] = out; times[i] = dt
            done += 1
            if done % 25 == 0 or done == len(rows):
                print(f"  ... {done}/{len(rows)}", flush=True)
    return hyps, times

def by_type(rows, hyps):
    d = collections.defaultdict(lambda: [0, 0])
    for r, h in zip(rows, hyps):
        for t in r["error_types"].split("|"):
            d[t][1] += 1; d[t][0] += int(h == r["target"])
    return {t: {"n": n, "exact_match": c/n} for t, (c, n) in sorted(d.items())}

def main():
    load_env()
    ap = argparse.ArgumentParser(); ap.add_argument("--data", default="../data/dataset_koreksi_artikel_ilmiah.csv")
    ap.add_argument("--split", default="test"); ap.add_argument("--gpt", action="store_true")
    ap.add_argument("--model", default="gemini-flash-lite-latest"); ap.add_argument("--shots", type=int, nargs="+", default=[0])
    ap.add_argument("--out", default="../results"); ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = load(a.data); test = [r for r in rows if r["split"] == a.split]; train = [r for r in rows if r["split"] == "train"]
    src, ref = [r["source"] for r in test], [r["target"] for r in test]
    systems = {"Tanpa koreksi": lambda s: s, "Rule-Based": rule_correct}
    if a.gpt:
        from gpt_corrector import GPTCorrector, pick_shots
        for k in a.shots:
            g = GPTCorrector(a.model, pick_shots(train, k) if k else [], f"{a.out}/gpt_cache_{a.model}_{k}shot.json")
            label = f"LLM ({a.model}, {k}-shot)"
            systems[label] = g.correct
    res, preds = {}, {"id": [r["id"] for r in test], "source": src, "target": ref}
    for name, fn in systems.items():
        workers = 1 if name in ("Tanpa koreksi","Rule-Based") else a.workers
        print(f"Menjalankan: {name} (workers={workers})", flush=True)
        hyps, times = run(fn, test, workers=workers)
        res[name] = {"metrics": evaluate(src, hyps, ref, times), "by_error_type": by_type(test, hyps)}
        preds[name] = hyps
    json.dump(res, open(f"{a.out}/hasil_{a.split}.json", "w"), ensure_ascii=False, indent=1)
    keys = list(preds)
    with open(f"{a.out}/prediksi_{a.split}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(keys); w.writerows(zip(*[preds[k] for k in keys]))
    print(f"{'Sistem':40}{'Acc':>7}{'P':>7}{'R':>7}{'F1':>7}{'F0.5':>7}{'CER':>8}{'WER':>8}{'ms/kal':>9}")
    for n, v in res.items():
        m = v["metrics"]; print(f"{n:40}{m['Accuracy']:7.3f}{m['Precision']:7.3f}{m['Recall']:7.3f}{m['F1']:7.3f}{m['F0.5']:7.3f}{m['CER']:8.4f}{m['WER']:8.4f}{m.get('Waktu_ms_per_kalimat',0):9.3f}")
if __name__ == "__main__": main()
