import numpy as np
import pandas as pd
from pathlib import Path

DATA = Path("data")
SEED = 42


def read(name):
    return pd.read_csv(DATA / f"{name}.csv")


def unique(ids):
    if ids.empty or ids.isna().any() or not ids.is_unique:
        raise ValueError("Expected unique nonempty keys")


def finite(values):
    if not np.isfinite(values).all():
        raise ValueError("Nonfinite result")
import sqlite3


def columns(name, fields):
    return pd.read_csv(DATA / f"{name}.csv", usecols=fields, low_memory=False)


def peak():
    peaks = columns("peaks", ["peakid", "pkname"])
    unique(peaks.peakid)
    return peaks.loc[peaks.pkname.eq("Everest"), "peakid"].item()


def expeditions():
    x = columns("exped", ["expid", "peakid", "year", "season", "termreason", "o2used"])
    unique(x.expid + "-" + x.year.astype(str))
    return x.loc[x.peakid.eq(peak())].copy()


def members():
    x = columns("members", ["expid", "membid", "myear", "peakid", "msuccess"])
    return x.loc[x.peakid.eq(peak())]


def database():
    db = sqlite3.connect(":memory:")
    expeditions().to_sql("trips", db, index=False)
    members().to_sql("roster", db, index=False)
    return db

ROSTER = """
CREATE VIEW grouped AS
SELECT expid, myear AS year, COUNT(*) AS people, SUM(msuccess) AS summits
FROM roster GROUP BY expid, myear
"""

PANEL = """
CREATE VIEW panel AS
SELECT trips.*, year / 10 * 10 AS decade,
       CASE WHEN termreason = 'Success (main peak)' THEN 1 ELSE 0 END AS success,
       grouped.people, grouped.summits
FROM trips LEFT JOIN grouped USING (expid, year)
"""


def connect():
    db = database()
    db.execute(ROSTER)
    db.execute(PANEL)
    before, after = [db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                     for t in ("trips", "panel")]
    if before != after:
        raise ValueError("Duplicated trips")
    return db

RATES = """
COUNT(*) AS trips, SUM(success) AS successes, AVG(success) AS rate,
SUM(people) AS roster_entries, SUM(summits) AS member_summits
"""


def decades(db):
    return pd.read_sql(f"SELECT decade, {RATES} FROM panel GROUP BY decade ORDER BY decade", db)


def seasons(db):
    return pd.read_sql(f"SELECT season, {RATES} FROM panel GROUP BY season ORDER BY trips DESC", db)


def oxygen(db):
    return pd.read_sql(f"""SELECT decade, o2used, {RATES} FROM panel
                           GROUP BY decade, o2used ORDER BY decade, o2used""", db)


def coverage(db):
    return pd.read_sql("""SELECT decade, COUNT(*) - COUNT(people) AS missing_rosters
                          FROM panel GROUP BY decade ORDER BY decade""", db)


def reconcile(a, b):
    for col in ("trips", "successes", "roster_entries", "member_summits"):
        if a[col].sum() != b[col].sum():
            raise ValueError(col)


def main():
    db = connect()
    a, b = decades(db), seasons(db)
    reconcile(a, b)
    for name, table in [("scores", a), ("seasons", b), ("oxygen", oxygen(db)),
                        ("coverage", coverage(db))]:
        table.to_csv(name + ".csv", index=False)
    db.close()


if __name__ == "__main__":
    main()
