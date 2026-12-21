"""Search Lambda: answers GET /search?q=10 sci 2024 from the website."""
import json
import os
import re

import boto3
from boto3.dynamodb.conditions import Key

table = boto3.resource("dynamodb").Table(os.environ["TABLE"])

# Subject folder name -> words a student might type. Add new words here.
ALIASES = {
    "science": ["science", "sci", "vijnana", "vignana", "ವಿಜ್ಞಾನ"],
    "maths": ["maths", "math", "mathematics", "ganita", "ಗಣಿತ"],
    "english": ["english", "eng", "ಇಂಗ್ಲಿಷ್"],
    "kannada": ["kannada", "kan", "ಕನ್ನಡ"],
    "hindi": ["hindi", "hin", "ಹಿಂದಿ"],
    "social": ["social", "soc", "sst", "socialscience", "samaja", "ಸಮಾಜ"],
    "evs": ["evs", "environment", "environmental", "parisara", "ಪರಿಸರ"],
}
EXAMS = {"annual": ["annual", "final"], "midterm": ["midterm", "mid", "half"],
         "preparatory": ["preparatory", "prep"], "unit": ["unit", "test"]}


def find(token, table_of_words):
    """Exact alias match first, then 'first three letters' prefix match."""
    for name, words in table_of_words.items():
        if token in words:
            return name
    if len(token) >= 3:
        for name, words in table_of_words.items():
            if any(w.startswith(token) or token.startswith(w[:3]) for w in words):
                return name
    return None


def parse(q):
    cls = subject = year = exam = None
    for token in [x for x in re.split(r"[\s,./\-]+", q.lower().strip()) if x]:
        m = re.fullmatch(r"(?:class)?(\d{1,2})(?:st|nd|rd|th)?", token)
        if m and 1 <= int(m.group(1)) <= 12:
            cls = str(int(m.group(1)))
        elif re.fullmatch(r"20\d\d", token):
            year = token
        elif token == "class":
            continue
        else:
            subject = subject or find(token, ALIASES)
            exam = exam or find(token, EXAMS)
    return cls, subject, year, exam


def handler(event, context):
    q = ((event.get("queryStringParameters") or {}).get("q") or "")[:100]
    cls, subject, year, exam = parse(q)

    if cls:
        cond = Key("cls").eq(cls)
        if subject:
            cond = cond & Key("sk").begins_with(subject + "#")
        items = table.query(KeyConditionExpression=cond)["Items"]
    else:
        items = table.scan()["Items"]  # small table, so a scan is fine
        if subject:
            items = [i for i in items if i["subject"] == subject]

    if year:
        items = [i for i in items if i["year"] == year]
    if exam:
        items = [i for i in items if i["exam"] == exam]

    items.sort(key=lambda i: (i["cls"], i["subject"], i["year"], i["exam"], i["kind"]), reverse=True)
    body = {"query": q, "understood": {"cls": cls, "subject": subject, "year": year, "exam": exam},
            "results": items[:30]}
    print(json.dumps(body["understood"]))
    return {"statusCode": 200, "headers": {"Content-Type": "application/json"},
            "body": json.dumps(body, ensure_ascii=False)}
