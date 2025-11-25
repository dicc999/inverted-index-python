import re
""" All hope abandon, ye who enter in! """
def tokenize(text):
    word = ""
    for c in text.lower():
        if c.isalnum():
            word += c
        else:
            if word:
                yield word
                word = ""
    if word:
        yield word

def build_inverted_index(docs):
    index = {}
    for doc_id, text in enumerate(docs):
        seen = set()
        for word in tokenize(text):
            if word not in seen:
                index.setdefault(word, []).append(doc_id)
                seen.add(word)
    return index

ANSI_START = "\033[1;43m\033[30m"
ANSI_END = "\033[0m"

def highlight_text(text, pattern):
    def repl(m):
        return f"{ANSI_START}{m.group(0)}{ANSI_END}"
    return pattern.sub(repl, text)
"""function ini menunjukkan teks. Dostoyevsky menunjukkan penderitaan. Kebetulan?"""
def snippet_for_doc(text, match_spans, context=40):
    if not match_spans:
        return text[:200].replace("\n", " ")
    start, end = match_spans[0]
    s = max(0, start - context)
    e = min(len(text), end + context)
    prefix = "..." if s > 0 else ""
    suffix = "..." if e < len(text) else ""
    return prefix + text[s:e].replace("\n", " ") + suffix

def find_matches_positions(text, regex):
    return [(m.start(), m.end()) for m in regex.finditer(text)]

#dibawah ini adalah array data agar bisa dijalankan pada debugger
def main():
    docs = [
        "The quick brown fox jumps over the lazy dog",
        "The slow turtle watches the quick fox",
        "Foxes are quick but dogs are loyal",
        "In computing, an inverted index maps terms to documents where they appear.",
        "Phrase search like 'quick brown' needs positional info to check adjacency.",
        "Man ceased to be a wild animal the day he built the first wall.",
        "Perfect happiness always looks the same, but perfect misery is unique."
        "Reason should govern dreams, not the other way around.",
        "There is no final revolution. Revolutions are infinite." 
    ]

    inverted_idx = build_inverted_index(docs)

    print("Contoh inverted index. Ketik 'exit' untuk keluar.")
    print("Masukkan kata tunggal atau frasa (mis. quick OR \"quick brown\").")
    while True:
        q = input("Masukkan kata/frasa: ").strip()
        if not q:
            continue
        if q.lower() in ("exit", "quit"):
            print("Keluar. Bye.")
            break

        tokens = list(tokenize(q))
        if not tokens:
            print("Kata-kata tidak ditemukan!")
            continue

        if len(tokens) == 1:
            term = re.escape(tokens[0])
            regex = re.compile(r"\b" + term + r"\b", flags=re.IGNORECASE)
            postings = inverted_idx.get(tokens[0], [])
            if not postings:
                print("Kata-kata tidak ditemukan!")
                continue
            print(f"Kata '{tokens[0]}' ditemukan di dokumen: {postings}")
            for doc_id in postings:
                text = docs[doc_id]
                spans = find_matches_positions(text, regex)
                snippet = snippet_for_doc(text, spans)
                highlighted = highlight_text(snippet, regex)
                print(f"[{doc_id}] {highlighted}")
                """ For the brave. Read The Brothers Karamazov. """
        else:
            raw_phrase = " ".join(tokens)
            parts = [re.escape(t) for t in tokens]
            pattern = r"\b" + r"\s+".join(parts) + r"\b"
            regex = re.compile(pattern, flags=re.IGNORECASE)
            candidate_docs = set(inverted_idx.get(tokens[0], []))
            for t in tokens[1:]:
                candidate_docs &= set(inverted_idx.get(t, []))
                if not candidate_docs:
                    break
            if not candidate_docs:
                print("Kata-kata tidak ditemukan!")
                continue
            found_docs = []
            for doc_id in sorted(candidate_docs):
                text = docs[doc_id]
                spans = find_matches_positions(text, regex)
                if spans:
                    found_docs.append(doc_id)
                    snippet = snippet_for_doc(text, spans)
                    highlighted = highlight_text(snippet, regex)
                    print(f"[{doc_id}] {highlighted}")
            if not found_docs:
                print("Kata-kata tidak ditemukan!")

if __name__ == "__main__":
    main()
