"""Enquiry Lambda: receives the admissions form and emails the school via SES.
Nothing is stored in a database: the enquiry only goes to the school's inbox."""
import json
import os
import re

import boto3

ses = boto3.client("ses")
SENDER = os.environ["SENDER"]   # a verified SES identity, e.g. the school Gmail
TO = os.environ["TO"]           # where enquiries go (can be the same Gmail)


def reply(code, message):
    return {"statusCode": code, "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"message": message})}


def handler(event, context):
    try:
        data = json.loads(event.get("body") or "{}")
    except json.JSONDecodeError:
        return reply(400, "bad request")

    # Honeypot: people never see this field, bots fill it in. Pretend success.
    if data.get("website"):
        print("BOT blocked by honeypot")
        return reply(200, "ok")

    name = str(data.get("name", "")).strip()[:80]
    phone = re.sub(r"[^0-9+]", "", str(data.get("phone", "")))[:14]
    cls = str(data.get("cls", "")).strip()[:20]
    message = str(data.get("message", "")).strip()[:1000]
    if not name or len(phone) < 10:
        return reply(400, "name and phone are required")

    text = f"New admission enquiry\n\nParent: {name}\nPhone: {phone}\nClass: {cls}\n\nMessage:\n{message}\n"
    ses.send_email(
        Source=SENDER,
        Destination={"ToAddresses": [TO]},
        Message={"Subject": {"Data": f"Admission enquiry: {name}"},
                 "Body": {"Text": {"Data": text}}},
    )
    print("ENQUIRY sent")
    return reply(200, "ok")
