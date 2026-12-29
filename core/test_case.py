"""Base unittest que registra o resultado de cada cenário."""

import json
import unittest
from datetime import datetime, timezone

from core.evidencias import criar_pasta


def _resultado_do_teste(result: unittest.TestResult, test: unittest.TestCase) -> str:
    """Determina o resultado, incluindo falhas de subtestes."""
    def pertence(entry):
        caso = entry[0]
        return caso is test or getattr(caso, "test_case", None) is test

    for entries, status in (
        (result.errors, "error"),
        (result.failures, "failed"),
        (result.skipped, "skipped"),
    ):
        if any(pertence(entry) for entry in entries):
            return status
    return "passed"


class EvidenceTestCase(unittest.TestCase):
    def run(self, result=None):
        self.pasta_evidencias = criar_pasta(self.id())
        started = datetime.now(timezone.utc)
        result = result if result is not None else self.defaultTestResult()
        try:
            return super().run(result)
        finally:

            status = _resultado_do_teste(result, self)
            data = {
                "cenario": self.id(),
                "resultado": status,
                "inicio_utc": started.isoformat(),
                "fim_utc": datetime.now(timezone.utc).isoformat(),
            }
            (self.pasta_evidencias / "resultado.json").write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
