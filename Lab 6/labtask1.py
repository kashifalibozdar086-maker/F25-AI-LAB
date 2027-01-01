import math
import re
from collections import Counter

TEXTS = [
    "Hello, world!",
    "I can't believe it's working.",
    "Email sara.test@example.com",
    "https://example.org/page?q=1",
    "Good morning \U0001F600\U0001F44D\U0001F3FD\U0001F469\u200d\U0001F4BB",
    "\u0627\u0644\u0633\u0644\u0627\u0645 \u0639\u0644\u06cc\u06a9\u0645\u060c \u0622\u067e \u06a9\u06cc\u0633\u06d2 \u06c1\u06cc\u06ba\u061f",
]

QUESTIONS = {
    "How do I reset my password?": "Use the reset link on the sign-in page.",
    "When is the library open?": "The library is open Monday to Saturday.",
    "How do I contact support?": "Use the support portal or email.",
}

def make_tokens(text):
    pattern = r"\w+(?:['\u2019]\w+)*|[^\w\s]"
    return re.findall(pattern, text, flags=re.UNICODE)

def token_part():
    print("=== TOKENIZATION ===")
    for line in TEXTS:
        parts = make_tokens(line)
        print("Text:", ascii(line))
        print("Tokens:", ascii(parts))
        print("Total tokens:", len(parts))
        print()

    try:
        import tiktoken
        enc = tiktoken.get_encoding("cl100k_base")
        counts = []
        for line in TEXTS:
            counts.append(len(enc.encode(line)))
        print("Model token counts:", counts)
    except ImportError:
        print("tiktoken is not installed, so only regex tokens are shown.")

    print("Note: Regex tokenization is simple. A model tokenizer can split text in a different way.")
    print()

def get_words(text):
    return re.findall(r"\w+", text.lower())

def find_reply(user_text):
    clean = user_text.strip().lower()

    for q, ans in QUESTIONS.items():
        if clean == q.lower():
            return "Answer: " + ans

    user_words = set(get_words(user_text))
    if len(user_words) == 0:
        return "Please write a question."

    all_question_words = []
    for q in QUESTIONS:
        all_question_words.append(set(get_words(q)))

    word_count = Counter()
    for word_set in all_question_words:
        for word in word_set:
            word_count[word] += 1

    total = len(QUESTIONS)
    best_q = None
    best_score = 0

    for q in QUESTIONS:
        score = 0
        for word in user_words:
            if word in get_words(q):
                idf = math.log((total + 1) / (word_count[word] + 1)) + 1
                score += idf
        if score > best_score:
            best_score = score
            best_q = q

    if best_q is None:
        return "Sorry, I do not know this question. Please contact support."

    return "Did you mean '" + best_q + "'? Please confirm."

def faq_part():
    print("=== FAQ CHATBOT ===")
    tests = ["How do I reset my password?", "I forgot my password", ""]
    for item in tests:
        print("Question:", repr(item))
        print("Reply:", find_reply(item))
        print()

def ask_faq():
    while True:
        q = input("Ask FAQ question (quit to stop): ").strip()
        if q.lower() == "quit":
            break
        reply = find_reply(q)
        print(reply)
        if reply.startswith("Did you mean"):
            choice = input("Use this question? y/n: ").strip().lower()
            if choice == "y":
                suggested = reply.split("'", 2)[1]
                print(QUESTIONS[suggested])
            else:
                print("Okay, please ask in another way.")

token_part()
faq_part()