import logging
from src.extract import extract_day
from src.transform import build_silver, build_gold
from src.load import load_gold

logging.basicConfig(filename="logs/pipeline.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s",
                    encoding="utf-8")

day = "2026-11-03"
for _ in extract_day(day):
    pass
silver = build_silver(day)
gold = build_gold(silver, day)
print(gold)
count = load_gold(gold)
print("COUNT(*) =", count)