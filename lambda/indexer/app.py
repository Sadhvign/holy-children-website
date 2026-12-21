"""Indexer Lambda: runs automatically when a PDF is added to or removed from S3.

Expected file names (all lowercase, no spaces):
  papers/class-10/science/2024-annual.pdf           -> question paper
  papers/class-10/science/2024-annual-answers.pdf   -> answer key
Exam types: annual, midterm, preparatory, unit
"""
import os
import re
import urllib.parse

import boto3

table = boto3.resource("dynamodb").Table(os.environ["TABLE"])
PATTERN = re.compile(r"^papers/class-(\d{1,2})/([a-z]+)/(\d{4})-([a-z]+)(-answers)?\.pdf$")


def handler(event, context):
    for record in event.get("Records", []):
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        match = PATTERN.match(key)
        if not match:
            print(f"SKIP (name does not follow the pattern): {key}")
            continue
        cls, subject, year, exam, answers = match.groups()
        kind = "answers" if answers else "question"
        sort_key = f"{subject}#{year}#{exam}#{kind}"

        if record["eventName"].startswith("ObjectCreated"):
            table.put_item(Item={
                "cls": cls, "sk": sort_key, "subject": subject, "year": year,
                "exam": exam, "kind": kind, "s3Key": key,
            })
            print(f"ADDED: {key}")
        elif record["eventName"].startswith("ObjectRemoved"):
            table.delete_item(Key={"cls": cls, "sk": sort_key})
            print(f"REMOVED: {key}")
    return {"ok": True}
