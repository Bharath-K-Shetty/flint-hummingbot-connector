from decimal import Decimal

from pydantic import ConfigDict, Field, SecretStr

from hummingbot.client.config.config_data_types import BaseConnectorConfigMap
from hummingbot.core.data_type.trade_fee import TradeFeeSchema

CENTRALIZED = False
EXAMPLE_PAIR = "USDT-USDC"

# Maker fee is not documented by Flint (assumed 0). Taker fees are per pair and
# are read from ListPairs at runtime, so this is only the fallback.
DEFAULT_FEES = TradeFeeSchema(
    maker_percent_fee_decimal=Decimal("0"),
    taker_percent_fee_decimal=Decimal("0.0001"),
    buy_percent_fee_deducted_from_returns=False,
)


def _keypair_field(domain_label: str):
    return Field(
        default=...,
        json_schema_extra={
            "prompt": f"Enter the path to your Flint {domain_label} quoting keypair JSON file "
                      "(the hot quoter key, never the admin key)",
            "is_secure": True,
            "is_connect_key": True,
            "prompt_on_new": True,
        },
    )


def _maker_id_field(domain_label: str):
    return Field(
        default=...,
        json_schema_extra={
            "prompt": f"Enter your Flint {domain_label} maker_id (issued by the Flint team)",
            "is_secure": False,
            "is_connect_key": True,
            "prompt_on_new": True,
        },
    )


def _program_id_field(domain_label: str):
    return Field(
        default=...,
        json_schema_extra={
            "prompt": f"Enter the trusted Flint {domain_label} program id to pin "
                      "(Flint recommends pinning it instead of trusting the API's value)",
            "is_secure": False,
            "is_connect_key": True,
            "prompt_on_new": True,
        },
    )


class FlintConfigMap(BaseConnectorConfigMap):
    connector: str = "flint"
    flint_quoter_keypair_path: SecretStr = _keypair_field("mainnet")
    flint_maker_id: str = _maker_id_field("mainnet")
    flint_program_id: str = _program_id_field("mainnet")
    model_config = ConfigDict(title="flint")


KEYS = FlintConfigMap.model_construct()

OTHER_DOMAINS = ["flint_devnet"]
OTHER_DOMAINS_PARAMETER = {"flint_devnet": "flint_devnet"}
OTHER_DOMAINS_EXAMPLE_PAIR = {"flint_devnet": EXAMPLE_PAIR}
OTHER_DOMAINS_DEFAULT_FEES = {"flint_devnet": DEFAULT_FEES}


class FlintDevnetConfigMap(BaseConnectorConfigMap):
    connector: str = "flint_devnet"
    flint_devnet_quoter_keypair_path: SecretStr = _keypair_field("devnet")
    flint_devnet_maker_id: str = _maker_id_field("devnet")
    flint_devnet_program_id: str = _program_id_field("devnet")
    model_config = ConfigDict(title="flint_devnet")


OTHER_DOMAINS_KEYS = {"flint_devnet": FlintDevnetConfigMap.model_construct()}
