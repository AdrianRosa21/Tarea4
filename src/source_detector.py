from __future__ import annotations

from typing import Any


def detect_source(record: dict[str, Any], sources_config: dict[str, Any]) -> str | None:
    """
    Detecta la fuente por coincidencia de firmas.

    Primero busca una firma completa. Si el registro está incompleto, usa la
    mayor coincidencia siempre que existan al menos dos campos y no haya empate.
    Así un registro incompleto todavía puede clasificarse y auditarse.
    """
    keys = set(record.keys())

    for source_name, config in sources_config.items():
        signature = set(config["signature_fields"])
        if signature.issubset(keys):
            return source_name

    scores: list[tuple[int, str]] = []
    for source_name, config in sources_config.items():
        signature = set(config["signature_fields"])
        scores.append((len(keys & signature), source_name))

    scores.sort(reverse=True)
    best_score, best_source = scores[0]
    tied = [source for score, source in scores if score == best_score]

    if best_score < 2 or len(tied) > 1:
        return None

    return best_source
