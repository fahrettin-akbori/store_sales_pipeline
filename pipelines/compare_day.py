"""Compare one day of the source table with the hashed table.

Usage (from the project root): python -m pipelines.compare_day YYYY-MM-DD

Prints the source rows that are NEW (not in the hashed table) or CHANGED
(same surrogate key, different hash). A corrected day has several rows per store;
only the latest is compared. Read-only: no table is modified.
Run it before load_l1_hashed.py, which overwrites the hashed table.
"""
import sys
from datetime import date

from snowflake.snowpark import Window
from snowflake.snowpark.functions import col, lit, row_number, when

from common.config_l1 import SOURCE_TABLE, TARGET_TABLE
from common.hashing import add_keys
from common.session import create_snowpark_session


def _latest_rows(session, table, business_date):
    """The current row per store for the day: the one with the latest UPDATED_AT."""
    newest_first = Window.partition_by("REGION_ID", "STORE_ID").order_by(col("UPDATED_AT").desc())
    return (
        session.table(table)
        .filter(col("BUSINESS_DATE") == lit(business_date))
        .with_column("VERSION_RANK", row_number().over(newest_first))
        .filter(col("VERSION_RANK") == 1)
        .drop("VERSION_RANK")
    )


def compare_day(session, business_date, source_table=SOURCE_TABLE, target_table=TARGET_TABLE):
    # Source rows for the day, hashed with the same function as the stored rows
    source = add_keys(_latest_rows(session, source_table, business_date)).select(
        col("SURROGATE_KEY").alias("SRC_KEY"),
        col("HASH_KEY").alias("SRC_HASH"),
        col("AMOUNT").alias("SOURCE_AMOUNT"),
    )

    # Stored rows for the same day. Filter before the join: the surrogate key
    # has no date in it, so it is only unique among the latest rows of one day.
    target = _latest_rows(session, target_table, business_date).select(
        col("SURROGATE_KEY").alias("TGT_KEY"),
        col("HASH_KEY").alias("TGT_HASH"),
        col("AMOUNT").alias("TARGET_AMOUNT"),
    )

    # The left join keeps every source row; TGT_* is NULL when there is no match
    return (
        source.join(target, col("SRC_KEY") == col("TGT_KEY"), "left")
        .with_column(
            "STATUS",
            when(col("TGT_KEY").is_null(), lit("NEW"))
            .when(col("SRC_HASH") != col("TGT_HASH"), lit("CHANGED"))
            .otherwise(lit("UNCHANGED")),
        )
        .filter(col("STATUS") != lit("UNCHANGED"))
        .select("SRC_KEY", "SOURCE_AMOUNT", "TARGET_AMOUNT", "STATUS")
    )


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m pipelines.compare_day YYYY-MM-DD")
    try:
        business_date = date.fromisoformat(sys.argv[1])
    except ValueError:
        sys.exit(f"Invalid date: {sys.argv[1]} (expected YYYY-MM-DD)")

    session = create_snowpark_session()
    try:
        compare_day(session, business_date).show(100)
    finally:
        session.close()


if __name__ == "__main__":
    main()
