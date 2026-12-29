"""Garante a prioridade correta de resultados e falhas em subtestes."""

import unittest

from core.test_case import _resultado_do_teste


class TestEvidenceSubtests(unittest.TestCase):
    def test_failure_in_subtest_is_not_reported_as_passed(self):
        class Scenario(unittest.TestCase):
            def runTest(self):
                with self.subTest(step="validar"):
                    self.fail("Falha intencional")

        scenario = Scenario()
        result = scenario.run(unittest.TestResult())
        self.assertEqual(_resultado_do_teste(result, scenario), "failed")

    def test_unrelated_failure_does_not_affect_successful_scenario(self):
        class FailingScenario(unittest.TestCase):
            def runTest(self):
                self.fail("Falha intencional")

        class PassingScenario(unittest.TestCase):
            def runTest(self):
                pass

        result = unittest.TestResult()
        FailingScenario().run(result)
        passing = PassingScenario()
        passing.run(result)
        self.assertEqual(_resultado_do_teste(result, passing), "passed")
