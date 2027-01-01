import re
from collections import deque

def split_words(sentence):
    return re.findall(r"\w+", sentence.lower())

help_topics = {
    "Registration": ["registration", "enroll", "admission"],
    "Library": ["library", "book", "borrow"],
    "Fee": ["fee", "fees", "challan"],
    "Internet": ["wifi", "internet", "password"],
    "Result": ["result", "marks", "exam"],
}

campus_map = {
    "Main Gate": ["Help Desk"],
    "Help Desk": ["Admissions Office", "Library", "Accounts Office", "IT Lab", "Exam Cell"],
    "Admissions Office": [],
    "Library": [],
    "Accounts Office": [],
    "IT Lab": [],
    "Exam Cell": [],
}

office_for = {
    "Registration": "Admissions Office",
    "Library": "Library",
    "Fee": "Accounts Office",
    "Internet": "IT Lab",
    "Result": "Exam Cell",
}

def choose_topic(words):
    for topic, keywords in help_topics.items():
        for word in words:
            if word in keywords:
                return topic
    return None

def find_route(start, target):
    waiting = deque()
    waiting.append([start])
    seen = {start}

    while waiting:
        route = waiting.popleft()
        current = route[-1]

        if current == target:
            return route

        for place in campus_map[current]:
            if place not in seen:
                seen.add(place)
                waiting.append(route + [place])

    return []

def student_help(question):
    words = split_words(question)
    topic = choose_topic(words)

    if topic is None:
        print("I could not match this question. Please ask at the Help Desk.")
        return

    office = office_for[topic]
    route = find_route("Main Gate", office)

    print("Topic:", topic)
    print("Route:", " -> ".join(route))
    print("Please go to", office)

question = input("Write your question: ")
student_help(question)
