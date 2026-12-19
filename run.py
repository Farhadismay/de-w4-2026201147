import logging
from src.extract import extract_day

logging.basicConfig(filename="logs/pipeline.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s",
                    encoding="utf-8")

rows = []
for page in extract_day("2026-11-03"):
    rows += page["items"]
print(len(rows), "sətir")