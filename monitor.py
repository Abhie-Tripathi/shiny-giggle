
import os
import requests
from datetime import datetime, timezone

URL = "https://cmkamal.up.gov.in/"
STATE_FILE = "monitor_state.txt"

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]


def check_service():
    try:
        response = requests.get(
            URL,
            timeout=25,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        body = response.text.lower()

        error_markers = [
            "503 service temporarily unavailable",
            "502 bad gateway",
            "504 gateway timeout",
            "500 internal server error"
        ]

        is_up = (
            response.status_code == 200
            and not any(x in body for x in error_markers)
        )

        return "UP" if is_up else "DOWN", response.status_code

    except requests.RequestException:
        return "DOWN", "CONNECTION ERROR"


def send_telegram(message):
    api = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    response = requests.post(
        api,
        json={
            "chat_id": CHAT_ID,
            "text": message
        },
        timeout=15
    )

    response.raise_for_status()


def main():
    status, http_code = check_service()

    previous = None
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            previous = f.read().strip()

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    print(f"{now} | {status} | HTTP {http_code}")

    # Notify only on initial check or status change.
    if previous != status:
        if previous is None:
            message = (
                f"🔎 CMKAMAL Monitor Started\n"
                f"Status: {status}\n"
                f"HTTP: {http_code}\n"
                f"Time: {now}"
            )
        else:
            emoji = "🟢" if status == "UP" else "🔴"

            message = (
                f"{emoji} CMKAMAL SERVICE STATUS CHANGED\n"
                f"{previous} → {status}\n"
                f"HTTP: {http_code}\n"
                f"Time: {now}\n"
                f"{URL}"
            )

        send_telegram(message)

    with open(STATE_FILE, "w") as f:
        f.write(status)


if __name__ == "__main__":
    main()
