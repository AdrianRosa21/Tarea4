from __future__ import annotations

from collections import Counter, defaultdict
from decimal import Decimal
from typing import Any

from .models import ProcessingResult


def calculate_metrics(result: ProcessingResult) -> dict[str, Any]:
    status_counts = Counter(transaction.status for transaction in result.valid)
    source_counts = Counter(transaction.source for transaction in result.valid)
    currency_counts = Counter(transaction.currency for transaction in result.valid)

    totals_by_currency: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))
    for transaction in result.valid:
        totals_by_currency[transaction.currency] += Decimal(str(transaction.amount))

    return {
        "total_processed": result.total_processed,
        "valid_count": result.valid_count,
        "invalid_count": result.invalid_count,
        "valid_percentage": (
            round((result.valid_count / result.total_processed) * 100, 1)
            if result.total_processed
            else 0.0
        ),
        "invalid_percentage": (
            round((result.invalid_count / result.total_processed) * 100, 1)
            if result.total_processed
            else 0.0
        ),
        "status_counts": dict(sorted(status_counts.items())),
        "source_counts": dict(sorted(source_counts.items())),
        "currency_counts": dict(sorted(currency_counts.items())),
        "totals_by_currency": {
            currency: float(total.quantize(Decimal("0.01")))
            for currency, total in sorted(totals_by_currency.items())
        },
    }
