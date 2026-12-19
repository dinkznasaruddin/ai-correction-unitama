"""Koreksi dengan LLM API (OpenAI atau Gemini)."""
import os, json, time, random, urllib.request, urllib.error, ssl

SYSTEM = ("Anda adalah penyunting bahasa untuk artikel ilmiah mahasiswa berbahasa Indonesia. "
          "Perbaiki HANYA kesalahan ejaan (PUEBI/EYD V), pembentukan kata, kata tidak baku, kata mubazir, "
          "tanda baca, spasi, dan kapitalisasi. Jangan mengubah makna, urutan kalimat, angka, atau istilah yang sudah benar. "
          "Jika kalimat sudah benar, keluarkan kalimat apa adanya. Keluarkan HANYA kalimat hasil koreksi tanpa penjelasan.")

def _ssl_ctx():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        return ctx

def build_messages(text, shots):
    m = [{"role":"system","content":SYSTEM}]
    for s, t in shots:
        m += [{"role":"user","content":s}, {"role":"assistant","content":t}]
    m.append({"role":"user","content":text}); return m

def pick_shots(train_rows, k=5, seed=0):
    """Few-shot: sampel dari TRAIN (bukan test) mencakup beragam tipe kesalahan."""
    r = random.Random(seed); seen, shots = set(), []
    for row in r.sample(train_rows, len(train_rows)):
        t = row["error_types"].split("|")[0]
        if t not in seen: seen.add(t); shots.append((row["source"], row["target"]))
        if len(shots) >= k: break
    return shots

class GPTCorrector:
    def __init__(self, model="gpt-4o-mini", shots=(), cache_path="llm_cache.json"):
        self.model, self.shots, self.cache_path = model, list(shots), cache_path
        self.cache = json.load(open(cache_path)) if os.path.exists(cache_path) else {}
        self._ctx = _ssl_ctx()
        self._gemini_key = os.environ.get("GEMINI_KEY") or os.environ.get("GEMINI_API_KEY")
        self._openai_key = os.environ.get("OPENAI_API_KEY")
        # auto-detect: gemini model name or gemini key present without openai key
        self._use_gemini = ("gemini" in model.lower() or "gemma" in model.lower() or (self._gemini_key and not self._openai_key))
        if not self._use_gemini:
            from openai import OpenAI
            self.client = OpenAI()

    def _call_gemini(self, text):
        key = self._gemini_key
        if not key:
            raise RuntimeError("GEMINI_KEY tidak ditemukan di environment/.env")
        # build contents with system+fewshot as conversation
        contents = []
        # prepend system as first user+model ack to keep it simple/compatible
        contents.append({"role":"user","parts":[{"text": SYSTEM}]})
        contents.append({"role":"model","parts":[{"text":"Baik, saya siap menyunting kalimat sesuai aturan tersebut."}]})
        for s, t in self.shots:
            contents.append({"role":"user","parts":[{"text": s}]})
            contents.append({"role":"model","parts":[{"text": t}]})
        contents.append({"role":"user","parts":[{"text": text}]})
        body = json.dumps({
            "contents": contents,
            "generationConfig": {"temperature": 0, "maxOutputTokens": 256}
        }).encode()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={key}"
        req = urllib.request.Request(url, data=body, headers={"Content-Type":"application/json"})
        resp = urllib.request.urlopen(req, timeout=60, context=self._ctx)
        data = json.loads(resp.read())
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()

    def _call_openai(self, text):
        resp = self.client.chat.completions.create(model=self.model, temperature=0,
                messages=build_messages(text, self.shots))
        return resp.choices[0].message.content.strip()

    def correct(self, text):
        key = f"{self.model}|{len(self.shots)}|{text}"
        if key in self.cache: return self.cache[key]
        out = text
        for attempt in range(6):
            try:
                out = self._call_gemini(text) if self._use_gemini else self._call_openai(text)
                # clean common wrappers
                if out.startswith('"') and out.endswith('"') and len(out) > 2: out = out[1:-1]
                break
            except urllib.error.HTTPError as e:
                body = ""
                try: body = e.read().decode()[:200]
                except: pass
                # rate limit / overload -> backoff
                if e.code in (429, 500, 503):
                    time.sleep(min(2 ** attempt, 30))
                    continue
                # other errors: keep original
                # print debug
                # print('HTTPERR', e.code, body)
                time.sleep(2**attempt)
            except Exception as e:
                time.sleep(min(2 ** attempt, 30))
        self.cache[key] = out
        try:
            json.dump(self.cache, open(self.cache_path, "w"), ensure_ascii=False)
        except Exception:
            pass
        return out
