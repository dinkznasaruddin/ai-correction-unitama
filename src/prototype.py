"""Prototipe sistem koreksi bahasa artikel ilmiah mahasiswa.
CLI:  python prototype.py "teks yang salah" --engine rule|gpt
"""
import argparse
from rulebased import correct as rule_correct

def koreksi(teks: str, engine: str = "rule", model: str = "gpt-4o-mini", shots=None) -> str:
    if engine == "rule":
        return rule_correct(teks)
    from llm_corrector import GPTCorrector
    return GPTCorrector(model, shots or [], "llm_cache_proto.json").correct(teks)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("teks"); ap.add_argument("--engine", default="rule")
    ap.add_argument("--model", default="gpt-4o-mini"); a = ap.parse_args()
    print(koreksi(a.teks, a.engine, a.model))
