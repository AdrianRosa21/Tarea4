from pathlib import Path

from src.config_loader import load_rules
from src.service import TransactionProcessingService


BASE_DIR = Path(__file__).resolve().parents[1]


def build_service() -> TransactionProcessingService:
    return TransactionProcessingService(
        load_rules(BASE_DIR / "config" / "rules.json")
    )


def test_three_sources_are_normalized_to_common_schema():
    records = [
        {
            "id": "tx_1",
            "amount": "100.50",
            "currency": "USD",
            "timestamp": "2025-03-10 14:22:00",
            "status": "completed",
        },
        {
            "transaction_id": 204,
            "total": 10050,
            "currency_code": "usd",
            "created_at": "10/03/2025 14:22",
            "state": "OK",
        },
        {
            "ref": "A-77",
            "amount": "€99,99",
            "date": "2025-03-10T14:22:00Z",
            "result": "success",
        },
    ]

    result = build_service().process_records(records, "test.json")

    assert result.valid_count == 3
    assert result.invalid_count == 0
    assert result.valid[0].to_dict() == {
        "id": "tx_1",
        "amount": 100.50,
        "currency": "USD",
        "timestamp": "2025-03-10T14:22:00Z",
        "status": "SUCCESS",
        "source": "source_a",
    }
    assert result.valid[1].amount == 100.50
    assert result.valid[2].currency == "EUR"
    assert result.valid[2].amount == 99.99


def test_localized_thousands_and_decimal_separators():
    records = [
        {
            "ref": "G-1",
            "amount": "£1.250,50",
            "date": "2025-03-10T14:22:00Z",
            "result": "pending",
        }
    ]
    result = build_service().process_records(records, "test.json")
    assert result.valid[0].amount == 1250.50
    assert result.valid[0].currency == "GBP"


def test_timezone_is_converted_to_utc():
    records = [
        {
            "id": "tz-1",
            "amount": 1,
            "currency": "USD",
            "timestamp": "2025-03-11T09:15:00+01:00",
            "status": "completed",
        }
    ]
    result = build_service().process_records(records, "test.json")
    assert result.valid[0].timestamp == "2025-03-11T08:15:00Z"
