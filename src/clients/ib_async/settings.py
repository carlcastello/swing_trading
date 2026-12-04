
import os


def get_or_raise_env_variable(var_name: str) -> str:
    value = os.getenv(var_name)
    if value is None:
        raise EnvironmentError(
            f"Environment variable '{var_name}' is not set.")
    return value


TWS_HOST = get_or_raise_env_variable("TWS_HOST")
TWS_PORT = int(get_or_raise_env_variable("TWS_PORT"))

TWS_MARKET_DATA_CLIENT_ID = int(
    os.getenv(
        "TWS_MARKET_DATA_CLIENT_ID",
        "1",
    )
)
TWS_ORDER_STATUS_CLIENT_ID = int(
    os.getenv(
        "TWS_ORDER_STATUS_CLIENT_ID",
        str(TWS_MARKET_DATA_CLIENT_ID + 1),
    )
)
TWS_ORDER_EXECUTION_CLIENT_ID = int(
    os.getenv(
        "TWS_ORDER_EXECUTION_CLIENT_ID",
        str(TWS_ORDER_STATUS_CLIENT_ID + 1),
    )
)
TWS_HISTORICAL_DATA_CLIENT_ID = int(
    os.getenv(
        "TWS_HISTORICAL_DATA_CLIENT_ID",
        str(TWS_ORDER_EXECUTION_CLIENT_ID + 1),
    )
)
TWS_HISTORICAL_DATA_TIMEOUT = float(
    os.getenv("TWS_HISTORICAL_DATA_TIMEOUT", "120")
)
