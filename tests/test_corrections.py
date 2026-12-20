"""Runs the pipeline in Snowpark's local testing mode; no Snowflake connection."""
import hashlib
import unittest
from datetime import date, datetime
from decimal import Decimal

from snowflake.snowpark import Session
from snowflake.snowpark.functions import sha2
from snowflake.snowpark.mock import ColumnEmulator, ColumnType, patch
from snowflake.snowpark.types import (
    DateType, DecimalType, StringType, StructField, StructType,
    TimestampTimeZone, TimestampType,
)

from common.hashing import add_keys
from pipelines.compare_day import compare_day
from pipelines.load_l0 import load_l0


@patch(sha2)
def _local_sha2(column, num_digits):
    # Local testing mode has no SHA2
    hashes = ColumnEmulator([hashlib.sha256(v.encode()).hexdigest() for v in column], index=column.index)
    hashes.sf_type = ColumnType(StringType(), True)
    return hashes


SCHEMA = StructType([
    StructField("REGION_ID", StringType()),
    StructField("STORE_ID", StringType()),
    StructField("BUSINESS_DATE", DateType()),
    StructField("AMOUNT", DecimalType(12, 2)),
    StructField("CREATED_AT", TimestampType(TimestampTimeZone.NTZ)),
    StructField("UPDATED_AT", TimestampType(TimestampTimeZone.NTZ)),
])
DAY = date(2026, 12, 13)
FIRST, LATER = datetime(2026, 12, 12, 23, 18, 30), datetime(2026, 12, 19, 22, 6, 18)
ORIGINAL = ("AKDENIZ", "ANTALYA", DAY, Decimal("12000.00"), FIRST, FIRST)
CORRECTION = ("AKDENIZ", "ANTALYA", DAY, Decimal("13500.00"), LATER, LATER)


class CorrectionsTest(unittest.TestCase):
    def setUp(self):
        self.session = Session.builder.config("local_testing", True).create()
        self.save([ORIGINAL, CORRECTION], "SOURCE_T")
        self.save([], "L0_T")

    def tearDown(self):
        self.session.close()

    def save(self, rows, table):
        self.session.create_dataframe(rows, schema=SCHEMA).write.mode("overwrite").save_as_table(table)

    def load(self, run_date, days=1):
        return load_l0(self.session, run_date, days, "SOURCE_T", "L0_T")

    def l0(self):
        return sorted(map(tuple, self.session.table("L0_T").collect()), key=str)

    def test_each_run_loads_the_day_before(self):
        self.assertEqual(self.load(date(2026, 12, 12)), 0)
        self.assertEqual(self.load(date(2026, 12, 13)), 1)
        self.assertEqual(self.l0(), [ORIGINAL])
        self.assertEqual(self.load(date(2026, 12, 19)), 0)
        self.assertEqual(self.load(date(2026, 12, 20)), 1)
        self.assertEqual(self.l0(), [ORIGINAL, CORRECTION])
        self.assertEqual(self.load(date(2026, 12, 20)), 0)

    def test_several_days(self):
        self.assertEqual(self.load(date(2026, 12, 13), days=7), 1)
        self.assertEqual(self.load(date(2026, 12, 13), days=8), 1)
        self.assertEqual(self.l0(), [ORIGINAL, CORRECTION])

    def compare(self):
        return [tuple(r) for r in compare_day(self.session, DAY, "L0_T", "L1_T").collect()]

    def test_compare_uses_the_latest_row(self):
        self.save([ORIGINAL], "L0_T")
        add_keys(self.session.table("L0_T")).write.mode("overwrite").save_as_table("L1_T")
        self.assertEqual(self.compare(), [])
        self.save([ORIGINAL, CORRECTION], "L0_T")
        self.assertEqual(self.compare(), [("AKDENIZ&&ANTALYA", Decimal("13500.00"), Decimal("12000.00"), "CHANGED")])
        add_keys(self.session.table("L0_T")).write.mode("overwrite").save_as_table("L1_T")
        self.assertEqual(self.session.table("L1_T").count(), 2)
        self.assertEqual(self.compare(), [])


if __name__ == "__main__":
    unittest.main()
