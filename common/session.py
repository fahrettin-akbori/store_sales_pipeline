import os

from snowflake.snowpark import Session

DEFAULT_CONNECTION = "stores_dw"


def create_snowpark_session():
    # Picks a section of ~/.snowflake/connections.toml.
    # Set SNOWFLAKE_CONNECTION to use another account; the default is stores_dw.
    name = os.getenv("SNOWFLAKE_CONNECTION", DEFAULT_CONNECTION)
    return Session.builder.config("connection_name", name).create()
