"""Copy new and changed rows from the source system into the L0 table.

Usage (from the project root): python -m pipelines.load_l0

New rows are inserted. Existing rows are updated only when the source row has a
later UPDATED_AT. Nothing is deleted, so it is safe to re-run.
"""
from snowflake.snowpark.functions import when_matched, when_not_matched

from common.config_l0 import COLUMNS, SOURCE_TABLE, TARGET_TABLE
from common.session import create_snowpark_session


def load_l0(session, source_table=SOURCE_TABLE, target_table=TARGET_TABLE):
    source = session.table(source_table).select(COLUMNS)
    target = session.table(target_table)
    same_row = (
        (target["REGION_ID"] == source["REGION_ID"])
        & (target["STORE_ID"] == source["STORE_ID"])
        & (target["BUSINESS_DATE"] == source["BUSINESS_DATE"])
    )
    return target.merge(source, same_row, [
        when_matched(target["UPDATED_AT"] < source["UPDATED_AT"]).update({
            "AMOUNT": source["AMOUNT"],
            "UPDATED_AT": source["UPDATED_AT"],
        }),
        when_not_matched().insert({c: source[c] for c in COLUMNS}),
    ])


def main():
    session = create_snowpark_session()
    try:
        result = load_l0(session)
        print(f"{TARGET_TABLE}: {result.rows_inserted} inserted, {result.rows_updated} updated")
    finally:
        session.close()


if __name__ == "__main__":
    main()
