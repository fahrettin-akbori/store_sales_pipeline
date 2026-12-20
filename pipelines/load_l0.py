"""Copy the rows created or updated the day before from the source system into L0.

Usage (from the project root):
    python -m pipelines.load_l0                       today's run: yesterday's rows
    python -m pipelines.load_l0 2026-12-20            the run for that day: rows of 19 December
    python -m pipelines.load_l0 2026-12-01 --days 20  20 runs, starting with that day

A correction is a new row in the source, and L0 keeps the old row too. Rows
already in L0 are skipped, so it is safe to re-run. A missed day is not picked
up by the next run: load it by giving its date.
"""
import argparse
from datetime import date, datetime, time, timedelta

from snowflake.snowpark.functions import col, lit, when_not_matched

from common.config_l0 import COLUMNS, SOURCE_TABLE, TARGET_TABLE
from common.session import create_snowpark_session


def load_l0(session, run_date, days=1, source_table=SOURCE_TABLE, target_table=TARGET_TABLE):
    """Add the source rows from the day before each run. Returns the number of rows added."""
    start = datetime.combine(run_date - timedelta(days=1), time())
    end = start + timedelta(days=days)

    def in_period(column):
        return (col(column) >= lit(start)) & (col(column) < lit(end))

    source = session.table(source_table).select(COLUMNS).filter(in_period("CREATED_AT") | in_period("UPDATED_AT"))
    target = session.table(target_table)
    # UPDATED_AT tells the versions of one store and day apart
    same_version = (
        (target["REGION_ID"] == source["REGION_ID"])
        & (target["STORE_ID"] == source["STORE_ID"])
        & (target["BUSINESS_DATE"] == source["BUSINESS_DATE"])
        & (target["UPDATED_AT"] == source["UPDATED_AT"])
    )
    result = target.merge(source, same_version, [
        when_not_matched().insert({c: source[c] for c in COLUMNS}),
    ])
    return result.rows_inserted


def parse_args():
    parser = argparse.ArgumentParser(description="Load the rows of the day before into L0")
    parser.add_argument("date", type=date.fromisoformat, nargs="?", default=date.today(),
                        help="day of the run, YYYY-MM-DD, default today")
    parser.add_argument("--days", type=int, default=1, help="number of runs, starting with date")
    args = parser.parse_args()
    if args.days < 1:
        parser.error("--days must be at least 1")
    return args


def main():
    args = parse_args()
    session = create_snowpark_session()
    try:
        print(f"{TARGET_TABLE}: {load_l0(session, args.date, args.days)} rows added")
    finally:
        session.close()


if __name__ == "__main__":
    main()
