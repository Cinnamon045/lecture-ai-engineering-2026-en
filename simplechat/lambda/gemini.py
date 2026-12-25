"""Gemini API backend (Advanced 1).

Kept separate from index.py so the Bedrock path stays untouched.
The Lambda zip includes every file in lambda/, so no packaging change
is needed. urllib is in the standard library.
"""
import json
import os
import urllib.error
import urllib.request

import boto3

GEMINI_SECRET_ARN = os.environ.get("GEMINI_SECRET_ARN", "")
GEMINI_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
)
# Fail before API Gateway's 29 s limit so the error is ours, not the gateway's.
TIMEOUT_SECONDS = 25

secrets_client = None
api_key = None


def get_api_key():
    """Read the key from Secrets Manager once per container."""
    global secrets_client, api_key
    if api_key is None:
        if not GEMINI_SECRET_ARN:
            raise Exception("GEMINI_SECRET_ARN is not set")
        if secrets_client is None:
            secrets_client = boto3.client("secretsmanager")
        api_key = secrets_client.get_secret_value(
            SecretId=GEMINI_SECRET_ARN
        )["SecretString"]
        print("Fetched Gemini API key from Secrets Manager")
    return api_key


def to_contents(messages):
    """messages -> contents, content -> parts, assistant -> model."""
    return [
        {
            "role": "model" if m["role"] == "assistant" else "user",
            "parts": [{"text": m["content"]}],
        }
        for m in messages
    ]


def extract_text(candidate):
    """Join every part that carries text. A part may hold only
    reasoning metadata, so parts[0]['text'] is not safe."""
    parts = candidate.get("content", {}).get("parts", [])
    return "".join(p["text"] for p in parts if isinstance(p.get("text"), str))


def call(messages, model_id, max_tokens, temperature, top_p):
    """Call generateContent and return the reply text."""
    payload = {
        "contents": to_contents(messages),
        "generationConfig": {
            "maxOutputTokens": max_tokens,
            "temperature": temperature,
            "topP": top_p,
        },
    }
    print("Calling Gemini generateContent with payload:",
          json.dumps(payload, ensure_ascii=False))

    request = urllib.request.Request(
        GEMINI_ENDPOINT.format(model=model_id),
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": get_api_key(),
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            body = json.loads(response.read())
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")
        print(f"Error: Gemini returned HTTP {error.code}: {detail}")
        raise

    print("Gemini response:", json.dumps(body, default=str, ensure_ascii=False))

    candidates = body.get("candidates") or []
    if not candidates:
        raise Exception("No response content from the model")

    finish_reason = candidates[0].get("finishReason")
    if finish_reason and finish_reason != "STOP":
        print("Warning: finishReason:", finish_reason)

    text = extract_text(candidates[0])
    if not text:
        raise Exception("No response content from the model")
    return text
