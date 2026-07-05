from pathlib import Path

from src.config_loader import load_rules
from src.service import TransactionProcessingService


BASE_DIR = Path(__file__).resolve().parents[1]
RULES = load_rules(BASE_DIR / "config" / "rules.json")


def test_invalid_records_are_separated_and_explained():
    service = TransactionProcessingService(RULES)
    records = [
        {
            "id": "bad-1",
            "amount": -5,
            "currency": "JPY",
            "timestamp": "not-a-date",
            "status": "unknown",
        }
    ]

    result = service.process_records(records, "bad.json")

    assert result.valid_count == 0
    assert result.invalid_count == 1
    errors = " ".join(result.invalid[0].errors).lower()
    assert "monto" in errors
    assert "moneda" in errors
    assert "fecha" in errors
    assert "estado" in errors


def test_duplicate_is_invalid_only_within_same_source():
    service = TransactionProcessingService(RULES)
    records = [
        {
            "id": "same",
            "amount": 10,
            "currency": "USD",
            "timestamp": "2025-01-01T00:00:00Z",
            "status": "success",
        },
        {
            "id": "same",
            "amount": 20,
            "currency": "USD",
            "timestamp": "2025-01-02T00:00:00Z",
            "status": "success",
        },
    ]

    result = service.process_records(records, "dup.json")

    assert result.valid_count == 1
    assert result.invalid_count == 1
    assert "duplicada" in result.invalid[0].errors[0].lower()


def test_non_list_json_root_raises_clear_error():
    service = TransactionProcessingService(RULES)
    try:
        service.process_json_text('{"id": 1}', "root.json")
    except ValueError as exc:
        assert "lista" in str(exc).lower()
    else:
        raise AssertionError("Se esperaba ValueError")
