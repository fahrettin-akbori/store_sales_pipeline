# store_sales_pipeline

Loads store sales into Snowflake (`STORES_DW`) and adds hash keys to detect changed rows.

## Layout

- `sql/`: database and table scripts
- `common/`: settings per layer (`config_l0.py`, `config_l1.py`, `config_l2.py`), Snowflake session and hashing functions
- `pipelines/`: scripts you run

## Setup

Needs `snowflake-snowpark-python` and a `[stores_dw]` section in `~/.snowflake/connections.toml`.
Set `SNOWFLAKE_CONNECTION` to use another connection.

## First-time setup

Run in Snowflake:

1. `sql/CREATE_DATABASE.sql`
2. `sql/L0_SALES_BY_REGION.sql` (drops and recreates the L0 table)
3. `sql/L1_SALES_BY_REGION_HASHED.sql` (drops and recreates the L1 table)

The source table `STORES_SOURCE.PUBLIC.SALES` comes from the [store_sales_generator](https://github.com/fahrettin-akbori/store_sales_generator) project.

## Daily run

From the project root, after the generator has run:

```bash
python -m pipelines.load_l0                  # source -> L0, rows created or updated yesterday
python -m pipelines.compare_day 2026-12-20   # optional: L0 rows that differ from L1
python -m pipelines.load_l1_hashed           # L0 -> L1, overwrites L1
```

`load_l0` only takes the rows of the day before. For a missed day, give its date: `python -m pipelines.load_l0 2026-12-20`. For several days, add `--days 5`.

## Corrections

A corrected amount is a new row; L0 and L1 keep the old row too. The current amount is the row with the latest `UPDATED_AT`:

```sql
SELECT *
FROM STORES_DW.SALES_L1.SALES_BY_REGION_HASHED
QUALIFY ROW_NUMBER() OVER (PARTITION BY REGION_ID, STORE_ID, BUSINESS_DATE ORDER BY UPDATED_AT DESC) = 1;
```

## Tests

`python -m unittest` (needs `pip install "snowflake-snowpark-python[localtest]"`)
