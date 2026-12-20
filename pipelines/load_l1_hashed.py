"""Read the L0 table, add the key columns and overwrite the L1 hashed table.

Usage (from the project root): python -m pipelines.load_l1_hashed
"""
from common.config_l1 import SOURCE_TABLE, TARGET_TABLE
from common.hashing import add_keys
from common.session import create_snowpark_session


def main():
    session = create_snowpark_session()
    try:
        df_hashed = add_keys(session.table(SOURCE_TABLE))

        df_hashed.show()
        df_hashed.write.mode("overwrite").save_as_table(TARGET_TABLE)
    finally:
        session.close()


if __name__ == "__main__":
    main()
