import math
import re
from collections import Counter

WORD = re.compile(r"\w+(?:['\u2019]\w+)*", re.UNICODE)

DOCS = {
    "D1": ("Library policy", "Members may borrow up to five books for fourteen days. Renew once if nobody reserved the item. Exception: staff may extend a loan for accessibility needs, even if it is reserved."),
    "D2": ("Password policy", "Use unique passwords and multi-factor authentication. Never share a one-time code. Report suspected compromise immediately. Exception: emergency accounts follow the approved incident procedure."),
    "D3": ("Travel policy", "Submit claims within thirty days with lodging and transport receipts. Economy travel is the default. Exception: a director may approve a documented urgent booking outside the normal limit."),
    "D4": ("Data retention policy", "Project files are kept seven years after closure. Legal holds pause deletion until released. Exception: a longer statutory period overrides the standard schedule."),
    "D5": ("Support policy", "Critical incidents are acknowledged within one hour; routine requests within two business days. Include affected service and contact details. Exception: safety outages are escalated immediately by phone."),
}

EXTRA = "Keep a clear record of decisions and consult the responsible team when guidance is uncertain."

DEV_QUESTIONS = [
    ("How often can I renew a library book?", "D1"),
    ("What if my password is compromised?", "D2"),
    ("Which receipts are required for travel?", "D3"),
    ("Does policy cover solar panels?", None),
]

TEST_QUESTIONS = [
    ("When does deletion pause?", "D4"),
    ("How soon are critical support incidents acknowledged?", "D5"),
    ("Can accessibility needs change a library loan?", "D1"),
    ("What is the annual leave allowance?", None),
]

def count_words(text):
    return len(WORD.findall(text))

def get_words(text):
    return [w.lower() for w in WORD.findall(text)]

def full_documents():
    result = {}
    for doc_id, pair in DOCS.items():
        title = pair[0]
        body = pair[1]
        text = title + ". " + body
        while count_words(text) < 150:
            text = text + " " + EXTRA
        result[doc_id] = text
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
        here = count_words(sentence)
        if here > limit:
            if group:
                s = group[0][0]
                e = group[-1][1]
                chunks.append((s, e, text[s:e].strip()))
                group = []
                group_words = 0
            for a, b, piece in word_chunks(sentence, limit, limit):
                chunks.append((start + a, start + b, piece))
        elif group_words + here > limit:
            s = group[0][0]
            e = group[-1][1]
            chunks.append((s, e, text[s:e].strip()))
            group = [(start, end, sentence)]
            group_words = here
        else:
            group.append((start, end, sentence))
            group_words += here

    if group:
        s = group[0][0]
        e = group[-1][1]
        chunks.append((s, e, text[s:e].strip()))
    return chunks

def make_chunks(documents, method):
    rows = []
    for doc_id, text in documents.items():
        if method == "word":
            pieces = word_chunks(text)
        else:
            pieces = sentence_chunks(text)
        number = 1
        for start, end, piece in pieces:
            row = {}
            row["id"] = doc_id + "-" + method[0].upper() + str(number)
            row["source"] = doc_id
            row["start"] = start
            row["end"] = end
            row["text"] = piece
            rows.append(row)
            number += 1
    return rows

def tfidf_model(texts):
    counts_list = []
    for text in texts:
        counts_list.append(Counter(get_words(text)))

    doc_freq = Counter()
    for counts in counts_list:
        for word in counts:
            doc_freq[word] += 1

    total = len(counts_list)
    idf = {}
    for word, count in doc_freq.items():
        idf[word] = math.log((total + 1) / (count + 1)) + 1

    def make_vector(counts):
        vector = {}
        for word, count in counts.items():
            tf = 1 + math.log(count)
            vector[word] = tf * idf.get(word, 0)
        length = math.sqrt(sum(v * v for v in vector.values()))
        if length == 0:
            length = 1
        normal = {}
        for word, value in vector.items():
            normal[word] = value / length
        return normal

    vectors = []
    for counts in counts_list:
        vectors.append(make_vector(counts))
    return vectors, make_vector

def best_match(question, chunks, model):
    vectors, make_vector = model
    q_vector = make_vector(Counter(get_words(question)))
    best_i = 0
    best_score = -1
    i = 0
    while i < len(vectors):
        score = 0
        for word, value in q_vector.items():
            score += value * vectors[i].get(word, 0)
        if score > best_score:
            best_score = score
            best_i = i
        i += 1
    return best_score, chunks[best_i]

def metrics(questions, chunks, model, limit):
    tp = 0
    fp = 0
    fn = 0
    for question, expected in questions:
        score, found = best_match(question, chunks, model)
        accepted = score >= limit
        correct = expected is not None and found["source"] == expected
        if accepted and correct:
            tp += 1
        elif accepted:
            fp += 1
        elif expected is not None:
            fn += 1

    if tp + fp > 0:
        precision = tp / (tp + fp)
    else:
        precision = 0
    if tp + fn > 0:
        recall = tp / (tp + fn)
    else:
        recall = 0
    if precision + recall > 0:
        f1 = 2 * precision * recall / (precision + recall)
    else:
        f1 = 0
    return precision, recall, f1

def choose_limit(chunks, model):
    scores = []
    for question, expected in DEV_QUESTIONS:
        score, found = best_match(question, chunks, model)
        scores.append(score)

    options = [0, max(scores) + 1]
    for score in scores:
        if score not in options:
            options.append(score)

    best_limit = options[0]
    best_f1 = -1
    for limit in sorted(options):
        p, r, f1 = metrics(DEV_QUESTIONS, chunks, model, limit)
        if f1 > best_f1 or (f1 == best_f1 and limit > best_limit):
            best_f1 = f1
            best_limit = limit
    return best_limit

def embedding_check(documents):
    try:
        from sentence_transformers import SentenceTransformer
        encoder = SentenceTransformer("all-MiniLM-L6-v2", local_files_only=True)
    except Exception:
        print("Optional embedding model is not available, so this part is skipped.")
        return

    for method in ["word", "sentence"]:
        chunks = make_chunks(documents, method)
        texts = []
        for chunk in chunks:
            texts.append(chunk["text"])
        raw = encoder.encode(texts, normalize_embeddings=True)
        vectors = []
        for vector in raw:
            item = {}
            for i, value in enumerate(vector):
                item[i] = float(value)
            vectors.append(item)

        def question_vector(counts):
            words = []
            for word, count in counts.items():
                for i in range(count):
                    words.append(word)
            vector = encoder.encode([" ".join(words)], normalize_embeddings=True)[0]
            item = {}
            for i, value in enumerate(vector):
                item[i] = float(value)
            return item

        model = (vectors, question_vector)
        limit = choose_limit(chunks, model)
        dev = metrics(DEV_QUESTIONS, chunks, model, limit)
        test = metrics(TEST_QUESTIONS, chunks, model, limit)
        print(method.title(), "chunks + embeddings; dev threshold =", round(limit, 3))
        print("Embedding development P/R/F1:", tuple(round(x, 2) for x in dev))
        print("Embedding held-out P/R/F1:", tuple(round(x, 2) for x in test))

def ask_questions(chunks, model, limit):
    while True:
        question = input("Document question (quit to stop): ").strip()
        if question.lower() == "quit":
            break
        if question == "":
            print("Please enter a question.")
            continue
        score, found = best_match(question, chunks, model)
        if score < limit:
            print("No reliable match. No answer asserted.")
            continue
        print("Possible source:", found["source"], "chunk:", found["id"])
        print("Character offsets:", found["start"], "to", found["end"])
        print("Text:", found["text"])
        choice = input("Is this the right current source? y/n: ").strip().lower()
        if choice == "y":
            print("Use only the shown text; check its exception and current version.")
        else:
            print("No answer asserted. Please rephrase or ask a human.")

def run(interactive=False):
    documents = full_documents()
    print("Document word counts:")
    for doc_id, text in documents.items():
        print(doc_id, count_words(text))

    saved = None
    for method in ["word", "sentence"]:
        chunks = make_chunks(documents, method)
        texts = []
        for chunk in chunks:
            texts.append(chunk["text"])
        model = tfidf_model(texts)
        limit = choose_limit(chunks, model)
        dev = metrics(DEV_QUESTIONS, chunks, model, limit)
        test = metrics(TEST_QUESTIONS, chunks, model, limit)

        print()
        print(method.title(), "chunks + TF-IDF; chunks =", len(chunks))
        print("Development threshold:", round(limit, 3))
        print("Development precision / recall / F1:", tuple(round(x, 2) for x in dev))
        print("Held-out precision / recall / F1:", tuple(round(x, 2) for x in test))
        print("Held-out questions were not used to choose the threshold.")

        if method == "sentence":
            saved = (chunks, model, limit)

    embedding_check(documents)
    print()
    print("These numbers check retrieval, not an answer-making AI model.")
    print("A low match on an unanswerable question should be refused.")
    print("FAQ matching is good for fixed questions; retrieval finds passages in long policies.")
    print("If FAQ and policy conflict, use the current approved policy and check exceptions.")
    print()

    if interactive and saved is not None:
        ask_questions(saved[0], saved[1], saved[2])

run(False)