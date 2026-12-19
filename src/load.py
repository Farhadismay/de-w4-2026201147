import logging
import duckdb

log = logging.getLogger("pipeline")
DB = "gold.duckdb"

def load_gold(gold):
    gold = gold.copy()
    gold["sensor"] = gold["sensor"].astype(str)
    con = duckdb.connect(DB)
    con.execute("""
        CREATE TABLE IF NOT EXISTS gold (
            sensor VARCHAR,
            "day" DATE,
            avg_temp DOUBLE,
            max_pm25 DOUBLE,
            hours_pm25_over_35 INTEGER,
            PRIMARY KEY (sensor, "day")
        )
    """)
    con.register("g", gold)
    con.execute("""
        INSERT INTO gold
        SELECT sensor, CAST("day" AS DATE), avg_temp, max_pm25, hours_pm25_over_35
        FROM g
        ON CONFLICT (sensor, "day") DO UPDATE SET
            avg_temp = EXCLUDED.avg_temp,
            max_pm25 = EXCLUDED.max_pm25,
            hours_pm25_over_35 = EXCLUDED.hours_pm25_over_35
    """)
    count = con.execute("SELECT COUNT(*) FROM gold").fetchone()[0]
    con.close()
    log.info("load rows=%s total_in_table=%s", len(gold), count)
    return count