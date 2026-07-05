from __future__ import annotations

import csv
import io
import json
import os
from pathlib import Path
from typing import Any

from flask import (
    Flask,
    Response,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from src.config_loader import load_rules
from src.metrics import calculate_metrics
from src.repository import DatasetRepository
from src.service import TransactionProcessingService


BASE_DIR = Path(__file__).resolve().parent
RULES_PATH = BASE_DIR / "config" / "rules.json"
DEFAULT_DATA_PATH = BASE_DIR / "data" / "transactions.json"


def _filter_valid_transactions(
    transactions: list[Any], query: dict[str, str]
) -> tuple[list[Any], list[str]]:
    filtered = list(transactions)
    errors: list[str] = []

    status = query.get("status", "").strip()
    currency = query.get("currency", "").strip()
    source = query.get("source", "").strip()
    search = query.get("q", "").strip().lower()

    if status:
        filtered = [item for item in filtered if item.status == status]
    if currency:
        filtered = [item for item in filtered if item.currency == currency]
    if source:
        filtered = [item for item in filtered if item.source == source]
    if search:
        filtered = [
            item
            for item in filtered
            if search in item.id.lower() or search in item.source.lower()
        ]

    min_amount_raw = query.get("min_amount", "").strip()
    max_amount_raw = query.get("max_amount", "").strip()

    if min_amount_raw:
        try:
            min_amount = float(min_amount_raw)
            filtered = [item for item in filtered if item.amount >= min_amount]
        except ValueError:
            errors.append("El monto mínimo debe ser numérico.")

    if max_amount_raw:
        try:
            max_amount = float(max_amount_raw)
            filtered = [item for item in filtered if item.amount <= max_amount]
        except ValueError:
            errors.append("El monto máximo debe ser numérico.")

    start_date = query.get("start_date", "").strip()
    end_date = query.get("end_date", "").strip()

    if start_date:
        start_iso = start_date + "T00:00:00Z"
        filtered = [item for item in filtered if item.timestamp >= start_iso]
    if end_date:
        end_iso = end_date + "T23:59:59Z"
        filtered = [item for item in filtered if item.timestamp <= end_iso]

    return filtered, errors


def create_app(testing: bool = False) -> Flask:
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY="normalizacion-multifuente-demo",
        MAX_CONTENT_LENGTH=2 * 1024 * 1024,
        TESTING=testing,
    )

    rules = load_rules(RULES_PATH)
    service = TransactionProcessingService(rules)
    repository = DatasetRepository()
    repository.set(service.process_path(DEFAULT_DATA_PATH))

    app.extensions["transaction_rules"] = rules
    app.extensions["transaction_service"] = service
    app.extensions["transaction_repository"] = repository

    @app.errorhandler(413)
    def file_too_large(_error: Exception) -> tuple[str, int]:
        return render_template(
            "error.html",
            title="Archivo demasiado grande",
            message="El archivo supera el límite de 2 MB.",
        ), 413

    @app.route("/")
    def dashboard() -> str:
        result = repository.get()
        metrics = calculate_metrics(result)
        return render_template(
            "dashboard.html",
            title="Panel general",
            result=result,
            metrics=metrics,
            recent_valid=result.valid[:5],
            recent_invalid=result.invalid[:4],
            source_labels={
                name: config["label"] for name, config in rules["sources"].items()
            },
        )

    @app.route("/transactions")
    def transactions() -> str:
        result = repository.get()
        filtered, filter_errors = _filter_valid_transactions(
            result.valid, request.args.to_dict()
        )
        return render_template(
            "transactions.html",
            title="Transacciones válidas",
            transactions=filtered,
            total_valid=len(result.valid),
            filter_errors=filter_errors,
            statuses=rules["status_mapping"].keys(),
            currencies=rules["supported_currencies"],
            sources=rules["sources"],
        )

    @app.route("/invalid")
    def invalid_transactions() -> str:
        result = repository.get()
        source = request.args.get("source", "").strip()
        search = request.args.get("q", "").strip().lower()
        invalid = list(result.invalid)

        if source:
            invalid = [item for item in invalid if (item.source or "") == source]
        if search:
            invalid = [
                item
                for item in invalid
                if search in " ".join(item.errors).lower()
                or search in json.dumps(item.raw_data, ensure_ascii=False).lower()
            ]

        return render_template(
            "invalid.html",
            title="Registros inválidos",
            invalid=invalid,
            total_invalid=len(result.invalid),
            sources=rules["sources"],
        )

    @app.route("/rules")
    def show_rules() -> str:
        return render_template(
            "rules.html",
            title="Reglas y modelo",
            rules=rules,
        )

    @app.post("/upload")
    def upload() -> Response:
        uploaded = request.files.get("json_file")
        if uploaded is None or not uploaded.filename:
            flash("Seleccioná un archivo JSON antes de procesar.", "error")
            return redirect(url_for("dashboard"))

        if not uploaded.filename.lower().endswith(".json"):
            flash("Solo se aceptan archivos con extensión .json.", "error")
            return redirect(url_for("dashboard"))

        try:
            new_result = service.process_json_bytes(
                uploaded.read(), uploaded.filename
            )
        except ValueError as exc:
            flash(str(exc), "error")
            return redirect(url_for("dashboard"))

        repository.set(new_result)
        flash(
            f"Archivo procesado: {new_result.valid_count} válidas y "
            f"{new_result.invalid_count} inválidas.",
            "success",
        )
        return redirect(url_for("dashboard"))

    @app.post("/reset")
    def reset_data() -> Response:
        repository.set(service.process_path(DEFAULT_DATA_PATH))
        flash("Se restauraron los datos de demostración.", "success")
        return redirect(url_for("dashboard"))

    @app.route("/export/valid.csv")
    def export_valid_csv() -> Response:
        result = repository.get()
        buffer = io.StringIO()
        writer = csv.DictWriter(
            buffer,
            fieldnames=["id", "amount", "currency", "timestamp", "status", "source"],
        )
        writer.writeheader()
        writer.writerows(item.to_dict() for item in result.valid)

        return Response(
            buffer.getvalue(),
            mimetype="text/csv",
            headers={
                "Content-Disposition": "attachment; filename=transacciones_validas.csv"
            },
        )

    @app.route("/export/invalid.json")
    def export_invalid_json() -> Response:
        result = repository.get()
        payload = json.dumps(
            [item.to_dict() for item in result.invalid],
            ensure_ascii=False,
            indent=2,
        )
        return Response(
            payload,
            mimetype="application/json",
            headers={
                "Content-Disposition": "attachment; filename=transacciones_invalidas.json"
            },
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=os.getenv("FLASK_DEBUG") == "1",
    )
