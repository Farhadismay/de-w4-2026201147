# retry: exponential backoff + jitter + Retry-After
import json, logging, random, time
from pathlib import Path
import requests

BASE = "http://localhost:8000/v1/readings"
MAX_RETRIES = 6
BASE_DELAY = 1.0
log = logging.getLogger("pipeline")
# Retry: 429/503 və timeout-da eksponensial backoff + jitter, Retry-After-a hörmət
def fetch_page(day, page, per_page=20):
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            r = requests.get(BASE, params={"date": day, "page": page,
                             "per_page": per_page}, timeout=5)
        except (requests.Timeout, requests.ConnectionError) as e:
            wait = random.uniform(0, BASE_DELAY * 2 ** attempt)
            log.warning("day=%s page=%s attempt=%s error=%s wait=%.2f",
                        day, page, attempt, type(e).__name__, wait)
            time.sleep(wait)
            continue

        log.info("day=%s page=%s attempt=%s status=%s",
                 day, page, attempt, r.status_code)

        if r.status_code == 200:
            return r.json()
        if r.status_code in (429, 503):
            wait = random.uniform(0, BASE_DELAY * 2 ** attempt)
            if "Retry-After" in r.headers:
                wait = max(wait, float(r.headers["Retry-After"]))
            log.warning("day=%s page=%s retry status=%s wait=%.2f",
                        day, page, r.status_code, wait)
            time.sleep(wait)
            continue
        r.raise_for_status()

    raise RuntimeError(f"{day} page {page}: {MAX_RETRIES} cəhd uğursuz oldu")

def extract_day(day):
    page = 1
    while True:
        data = fetch_page(day, page)
        if not data["items"]:
            break
        out = Path("bronze") / day / f"page_{page}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        yield data
        page += 1