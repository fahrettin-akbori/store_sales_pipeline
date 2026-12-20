-- Creates the STORES_DW database and its three schemas.
-- Safe to re-run: existing objects are kept. Run before the L0 and L1 scripts.

USE WAREHOUSE COMPUTE_WH;

CREATE DATABASE IF NOT EXISTS STORES_DW
    COMMENT = 'Store sales data warehouse';

CREATE SCHEMA IF NOT EXISTS STORES_DW.SALES_RAW
    COMMENT = 'Raw source data, loaded as is';

CREATE SCHEMA IF NOT EXISTS STORES_DW.SALES_L1
    COMMENT = 'Cleaned data with surrogate and hash keys';

CREATE SCHEMA IF NOT EXISTS STORES_DW.SALES_L2
    COMMENT = 'Aggregated, report-ready data';

-- Check the result
SHOW SCHEMAS IN DATABASE STORES_DW;
