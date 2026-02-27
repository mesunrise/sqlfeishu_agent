import base64
import hashlib
import hmac
import time

import requests


class FeishuNotifyError(RuntimeError):
    """Raised when Feishu webhook fails."""


def build_sign(secret: str, timestamp: str) -> str:
    string_to_sign = f"{timestamp}\n{secret}"
    hmac_code = hmac.new(
        string_to_sign.encode("utf-8"),
        digestmod=hashlib.sha256,
    ).digest()
    return base64.b64encode(hmac_code).decode("utf-8")


def send_text_message(webhook_url: str, message: str, secret: str | None = None) -> None:
    payload: dict[str, str | dict[str, str]] = {
        "msg_type": "text",
        "content": {"text": message},
    }

    if secret:
        timestamp = str(int(time.time()))
        payload["timestamp"] = timestamp
        payload["sign"] = build_sign(secret, timestamp)

    response = requests.post(webhook_url, json=payload, timeout=10)
    if response.status_code != 200:
        raise FeishuNotifyError(f"HTTP {response.status_code}: {response.text}")

    body = response.json()
    if body.get("code", 0) != 0:
        raise FeishuNotifyError(f"Feishu error: {body}")
