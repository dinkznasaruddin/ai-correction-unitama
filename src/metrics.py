"""Metrik evaluasi: Accuracy (exact match), Precision/Recall/F1/F0.5 (level suntingan), CER, WER, waktu."""
import re, difflib

def _tok(t): return re.findall(r"\s+|\w+|[^\w\s]", t)
def _edits(a, b):
    ta, tb = _tok(a), _tok(b)
    sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
    return {(i1, i2, "".join(tb[j1:j2])) for tag,i1,i2,j1,j2 in sm.get_opcodes() if tag != "equal"}

def lev(a, b):
    if len(a) < len(b): a, b = b, a
    prev = list(range(len(b)+1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j]+1, cur[j-1]+1, prev[j-1]+(ca != cb)))
        prev = cur
    return prev[-1]

def evaluate(sources, hyps, refs, times=None):
    tp = fp = fn = 0; em = 0; ce = cl = we = wl = 0
    for s, h, r in zip(sources, hyps, refs):
        g, p = _edits(s, r), _edits(s, h)
        tp += len(g & p); fp += len(p - g); fn += len(g - p)
        em += int(h == r)
        ce += lev(h, r); cl += len(r)
        hw, rw = h.split(), r.split(); we += lev(hw, rw); wl += len(rw)
    P = tp/(tp+fp) if tp+fp else 0.0; R = tp/(tp+fn) if tp+fn else 0.0
    f = lambda b: (1+b*b)*P*R/(b*b*P+R) if P+R else 0.0
    out = {"Accuracy": em/len(refs), "Precision": P, "Recall": R, "F1": f(1), "F0.5": f(0.5),
           "CER": ce/cl, "WER": we/wl, "TP": tp, "FP": fp, "FN": fn}
    if times: out["Waktu_ms_per_kalimat"] = 1000*sum(times)/len(times)
    return out
