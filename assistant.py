"""Offline question answering over one PDF, with page citations.

    python assistant.py data/document.pdf                      # Ollama (default)
    python assistant.py data/document.pdf --backend bundled    # SmolLM2-135M from pip
"""
import argparse, collections, json, math, os, re, sys, time, urllib.error, urllib.request

from pypdf import PdfReader


class BM25:
    """Standard BM25 keyword ranking, written here so there is one package less to install."""
    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.tf = [collections.Counter(d) for d in docs]
        self.len = [len(d) for d in docs]
        self.avg = sum(self.len) / len(docs)
        df = collections.Counter(t for c in self.tf for t in c)
        self.idf = {t: math.log(1 + (len(docs) - n + 0.5) / (n + 0.5)) for t, n in df.items()}

    def get_scores(self, query):
        return [sum(self.idf.get(t, 0) * c[t] * (self.k1 + 1)
                    / (c[t] + self.k1 * (1 - self.b + self.b * n / self.avg)) for t in query)
                for c, n in zip(self.tf, self.len)]

REFUSAL = "Not found in the document."
SYSTEM = ("You answer questions using only the passages given. Answer in one or two sentences. "
          f"If the passages do not contain the answer, reply exactly: {REFUSAL}")
STOP = set("a an and are as at be by for from how in is it of on or the this to was what when where which who "
           "why with does do did many much".split())


def tokens(text):
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP]


def load_chunks(pdf_path, chunk_words=180, overlap=40):
    """Chunks never cross a page, so every citation is one exact page."""
    if not 0 <= overlap < chunk_words:
        raise ValueError("overlap must be smaller than chunk_words")
    if not os.path.isfile(pdf_path):
        sys.exit(f"PDF not found: {pdf_path}. Save your document there (see README).")
    reader = PdfReader(pdf_path)
    if len(reader.pages) < 40:
        print(f"Warning: {len(reader.pages)} pages. The assignment needs at least 40.")
    chunks = []
    for page_no, page in enumerate(reader.pages, 1):
        words = (page.extract_text() or "").split()
        for start in range(0, len(words), chunk_words - overlap):
            chunks.append({"page": page_no, "text": " ".join(words[start:start + chunk_words])})
            if start + chunk_words >= len(words):
                break
    if not chunks:
        sys.exit("No text found. The PDF is probably scanned images; use a text PDF.")
    return chunks, len(reader.pages)


class Retriever:
    def __init__(self, chunks):
        self.chunks = chunks
        self.bm25 = BM25([tokens(c["text"]) or ["_"] for c in chunks])

    def search(self, question, k=3):
        scores = self.bm25.get_scores(tokens(question))
        best = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
        return [dict(self.chunks[i], score=float(scores[i])) for i in best]


class OllamaLLM:
    def __init__(self, model, host="http://127.0.0.1:11434"):
        self.model, self.host = model, host

    def _call(self, path, body=None):
        req = urllib.request.Request(self.host + path, json.dumps(body).encode() if body else None,
                                     {"Content-Type": "application/json"})
        # Ignore any system proxy: the model is on this machine.
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with opener.open(req, timeout=600) as r:
                return json.load(r)
        except urllib.error.URLError as e:
            sys.exit(f"Ollama request failed ({e}). Is Ollama running? Try: ollama pull {self.model}")

    def chat(self, system, user):
        out = self._call("/api/chat", {"model": self.model, "stream": False,
                         "options": {"temperature": 0, "seed": 1, "num_ctx": 4096, "num_predict": 200},
                         "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]})
        return out["message"]["content"].strip()

    def memory_mb(self):
        for m in self._call("/api/ps").get("models", []):
            if m.get("name", "").startswith(self.model):
                return m.get("size", 0) / 2**20
        return None


class BundledLLM:
    """SmolLM2-135M shipped inside the llm-smollm2 pip package. No separate download."""
    def __init__(self):
        try:
            import llm_smollm2
            from llama_cpp import Llama
        except ImportError:
            sys.exit("Run: pip install -r requirements-bundled.txt")
        path = os.path.join(os.path.dirname(llm_smollm2.__file__), "SmolLM2-135M-Instruct.Q4_1.gguf")
        self.llm = Llama(model_path=path, n_ctx=4096, seed=1, verbose=False)

    def chat(self, system, user):
        out = self.llm.create_chat_completion(
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=0, max_tokens=120, repeat_penalty=1.1)
        return out["choices"][0]["message"]["content"].strip()

    def memory_mb(self):
        import psutil
        return psutil.Process().memory_info().rss / 2**20


class Assistant:
    def __init__(self, pdf, backend="ollama", model="qwen2.5:1.5b", chunk_words=180, k=3, min_score=0.0):
        chunks, self.pages = load_chunks(pdf, chunk_words)
        self.retriever, self.k, self.min_score = Retriever(chunks), k, min_score
        self.llm = OllamaLLM(model) if backend == "ollama" else BundledLLM()

    def ask(self, question):
        start = time.perf_counter()
        hits = self.retriever.search(question, self.k)
        if not hits or hits[0]["score"] <= self.min_score:
            answer = REFUSAL
        else:
            context = "\n\n".join(f"[page {h['page']}] {h['text']}" for h in hits)
            answer = self.llm.chat(SYSTEM, f"Passages:\n{context}\n\nQuestion: {question}")
        return {"answer": answer, "passages": hits, "seconds": time.perf_counter() - start}


def add_model_args(p):
    p.add_argument("pdf")
    p.add_argument("--backend", choices=["ollama", "bundled"], default="ollama")
    p.add_argument("--model", default="qwen2.5:1.5b", help="Ollama model, under 4B parameters")
    p.add_argument("--chunk-words", type=int, default=180)
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--min-score", type=float, default=0.0, help="refuse below this retrieval score")


def build(a):
    return Assistant(a.pdf, a.backend, a.model, a.chunk_words, a.k, a.min_score)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    add_model_args(p)
    bot = build(p.parse_args())
    print(f"Indexed {bot.pages} pages. Ask a question (blank line to quit).")
    while True:
        try:
            q = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q:
            break
        r = bot.ask(q)
        print(f"\n{r['answer']}\n\n({r['seconds']:.1f} s) Passages used:")
        for h in r["passages"]:
            print(f"  page {h['page']}: {h['text'][:300]}...")


if __name__ == "__main__":
    main()
