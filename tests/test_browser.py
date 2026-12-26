"""Contrato da sessão Chrome: navegação limitada e encerramento garantido."""

import unittest
from unittest.mock import patch

from core.browser import sessao_chrome


class TestSessaoChrome(unittest.TestCase):
    @patch("core.browser.webdriver.Chrome")
    def test_aguarda_dom_com_timeout_e_fecha_navegador(self, chrome):
        with sessao_chrome(headless=True, timeout=20) as browser:
            options = chrome.call_args.kwargs["options"]
            self.assertEqual(options.page_load_strategy, "eager")
            self.assertIn("--headless=new", options.arguments)
            browser.set_page_load_timeout.assert_called_once_with(20)
            browser.quit.assert_not_called()

        browser.quit.assert_called_once()

    @patch("core.browser.webdriver.Chrome")
    def test_fecha_navegador_mesmo_com_erro(self, chrome):
        with self.assertRaisesRegex(RuntimeError, "falha do cenário"):
            with sessao_chrome():
                raise RuntimeError("falha do cenário")

        chrome.return_value.quit.assert_called_once()
