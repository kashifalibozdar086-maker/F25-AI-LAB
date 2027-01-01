import re
from collections import Counter

WORD = re.compile(r"\w+(?:['\u2019]\w+)*", re.UNICODE)

DOCS = {
    "D1": "Library policy. Members may borrow five books for fourteen days. Renew once if nobody reserved the item. Exception: staff may extend a loan for accessibility needs, even if it is reserved.",
    "D2": "Password policy. Use a unique password and multi-factor authentication. Never share a one-time code. Exception: emergency accounts follow the approved incident procedure.",
    "D3": "Travel policy. Submit claims within thirty days with required receipts. Economy travel is the default. Exception: a director may approve a documented urgent booking outside the normal limit.",
}

EXTRA = "Keep a clear record of decisions and consult the responsible team when guidance is uncertain."

def count_words(text):
    return len(WORD.findall(text))

def full_documents():
    result = {}
    for name, text in DOCS.items():
        full = text
        while count_words(full) < 150:
            full = full + " " + EXTRA
        result[name] = full
    return result

def word_chunks(text, size=40, step=10):
    words = list(WORD.finditer(text))
    chunks = []
    i = 0
    while i < len(words):
        part = words[i:i + size]
        start = part[0].start()
        end = part[-1].end()
        chunks.append((start, end, text[start:end]))
        if i + size >= len(words):
            break
        i += step
    return chunks

def sentence_chunks(text, limit=40):
    sentences = []
    for match in re.finditer(r"[^.!?]+(?:[.!?]+|$)", text):
        clean = match.group().strip()
        if clean:
            start = match.start() + len(match.group()) - len(match.group().lstrip())
            sentences.append((start, match.end(), clean))

    chunks = []
    group = []
    group_words = 0

    for start, end, sentence in sentences:
        words_here = count_words(sentence)

        if words_here > limit:
            if group:
                s = group[0][0]
                e = group[-1][1]
                chunks.append((s, e, text[s:e].strip()))
                group = []
                group_words = 0
            for a, b, piece in word_chunks(sentence, limit, limit):
                chunks.append((start + a, start + b, piece))
        elif group_words + words_here > limit:
            s = group[0][0]
            e = group[-1][1]
            chunks.append((s, e, text[s:e].strip()))
            group = [(start, end, sentence)]
            group_words = words_here
        else:
            group.append((start, end, sentence))
            group_words += words_here

    if group:
        s = group[0][0]
        e = group[-1][1]
        chunks.append((s, e, text[s:e].strip()))

    return chunks

def show_all():
    docs = full_documents()
    print("Document word counts:")
    for name, text in docs.items():
        print(name, count_words(text))

    methods = [("word", word_chunks), ("sentence", sentence_chunks)]

    for method, func in methods:
        rows = []
        for doc_name, text in docs.items():
            number = 1
            for start, end, piece in func(text):
                chunk_id = doc_name + "-" + method[0].upper() + str(number)
                rows.append((chunk_id, doc_name, start, end, piece))
                number += 1

        repeated = 0
        for value in Counter(row[4] for row in rows).values():
            if value > 1:
                repeated += 1

        first_sizes = []
        for row in rows[:5]:
            first_sizes.append(count_words(row[4]))

        print()
        print(method, "chunks:", len(rows))
        print("First chunk sizes:", first_sizes)
        print("Repeated chunk texts:", repeated)

        for chunk_id, doc_name, start, end, piece in rows[:2]:
            print(chunk_id, doc_name, "characters", str(start) + ":" + str(end), repr(piece[:70]))

def edge_cases():
    print()
    print("Edge cases (40-word window):")
    tests = [
        ("empty text", ""),
        ("short document", "Only a few words are here."),
        ("sentence longer than 40 words", " ".join(["word"] * 55) + "."),
    ]
    for label, text in tests:
        sizes = []
        for start, end, piece in word_chunks(text):
            sizes.append(count_words(piece))
        print(label, "-> word counts per chunk:", sizes)

if __name__ == "__main__":
    show_all()
    edge_cases()