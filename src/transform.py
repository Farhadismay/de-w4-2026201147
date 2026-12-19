import json, logging
from pathlib import Path
import pandas as pd

log = logging.getLogger("pipeline")

def build_silver(day):
    rows = []
    for f in sorted(Path("bronze", day).glob("page_*.json")):
        rows += json.loads(f.read_text(encoding="utf-8"))["items"]
    df = pd.DataFrame(rows)
    df["ts"] = pd.to_datetime(df["ts"])
    df["temp_c"] = df["temp_c"].astype("float64")
    df["pm25"] = df["pm25"].astype("float64")
    df["sensor"] = df["sensor"].astype("string")
    df["city"] = df["city"].astype("string")
    out = Path("silver") / f"{day}.parquet"
    out.parent.mkdir(exist_ok=True)
    df.to_parquet(out, index=False)
    log.info("silver day=%s rows=%s file=%s", day, len(df), out)
    return df

def build_gold(df, day):
    g = df.groupby("sensor").agg(
        avg_temp=("temp_c", "mean"),
        max_pm25=("pm25", "max"),
        hours_pm25_over_35=("pm25", lambda s: int((s > 35).sum())),
    ).reset_index()
    g["avg_temp"] = g["avg_temp"].round(2)
    g.insert(1, "day", day)
    log.info("gold day=%s rows=%s", day, len(g))
    return g