"""Compare one day of the source table with the hashed table.

Usage (from the project root): python -m pipelines.compare_day YYYY-MM-DD

Prints the source rows that are NEW (not in the hashed table) or CHANGED
(same surrogate key, different hash). Read-only: no table is modified.
Run it before load_l1_hashed.py, which overwrites the hashed table.
"""
import sys
from datetime import date

from snowflake.snowpark.functions import col, lit, when

from common.config_l1 import SOURCE_TABLE, TARGET_TABLE
from common.hashing import add_keys
from common.session import create_snowpark_session


def compare_day(session, business_date):
    # Source rows for the day, hashed with the same function as the stored rows
    source = add_keys(session.table(SOURCE_TABLE).filter(col("BUSINESS_DATE") == lit(business_date))).select(
        col("SURROGATE_KEY").alias("SRC_KEY"),
        col("HASH_KEY").alias("SRC_HASH"),
        col("AMOUNT").alias("SOURCE_AMOUNT"),
    )

    # Stored rows for the same day. Filter before the join: the surrogate key
    # has no date in it, so it is only unique within a single day.
    target = session.table(TARGET_TABLE).filter(col("BUSINESS_DATE") == lit(business_date)).select(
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
