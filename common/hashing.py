from snowflake.snowpark.functions import sha2, concat_ws, coalesce, col, lit

from common.config_l1 import (
    HASH_COLUMNS,
    HASH_SEPARATOR,
    SURROGATE_KEY_COLUMNS,
    SURROGATE_KEY_SEPARATOR,
)


def concat_columns(column_names, separator):
    # Convert to string and replace NULL with an empty string
    cleaned = [coalesce(col(c).cast("string"), lit("")) for c in column_names]
    return concat_ws(lit(separator), *cleaned)


def add_keys(df):
    """Add SURROGATE_KEY (which row) and HASH_KEY (row contents)."""
    return (
        df.with_column("SURROGATE_KEY", concat_columns(SURROGATE_KEY_COLUMNS, SURROGATE_KEY_SEPARATOR))
          .with_column("HASH_KEY", sha2(concat_columns(HASH_COLUMNS, HASH_SEPARATOR), 256))
    )
