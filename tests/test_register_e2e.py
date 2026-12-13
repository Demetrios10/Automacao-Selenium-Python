"""Cenários em Chrome: formulário local por padrão, demo externa sob opção."""

import os
import unittest
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from core.browser import sessao_chrome
from core.evidencias import capturar, registrar_erro
from core.test_case import EvidenceTestCase
from pages.register_page import RegisterPage


FIXTURES = Path(__file__).resolve().parent / "fixtures"


class _HandlerFormulario(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        # As requisições locais não poluem o resultado dos cenários.
        pass


@contextmanager
def _servir_formulario():
    handler = partial(_HandlerFormulario, directory=str(FIXTURES))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as servidor:
        thread = Thread(target=servidor.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{servidor.server_port}/Register.html"
        finally:
            servidor.shutdown()
            thread.join()


@unittest.skipUnless(os.getenv("RUN_E2E") == "1", "Requer RUN_E2E=1 e Chrome")
class TestRegisterE2E(EvidenceTestCase):
    @classmethod
    def setUpClass(cls):
        destino = os.getenv("REGISTER_E2E_TARGET", "local")
        if destino == "local":
            servidor = _servir_formulario()
            cls.url = servidor.__enter__()
            cls.addClassCleanup(servidor.__exit__, None, None, None)
        elif destino == "external":
            cls.url = RegisterPage.URL
        else:
            raise ValueError("REGISTER_E2E_TARGET deve ser 'local' ou 'external'.")

    def setUp(self):
        self.session = sessao_chrome(headless=os.getenv("HEADLESS") == "1")
        try:
            self.browser = self.session.__enter__()
        except Exception:
            registrar_erro(self.pasta_evidencias)
            raise
        self.addCleanup(self.session.__exit__, None, None, None)
        self.addCleanup(capturar, self.browser, self.pasta_evidencias)
        try:
            self.page = RegisterPage(self.browser).abrir(self.url)
        except Exception:
            registrar_erro(self.pasta_evidencias)
            raise

    def test_nome_e_sobrenome(self):
        self.page.preencher(nome="Pessoa", sobrenome="Teste")
        self.assertEqual(self.page.valor("nome"), "Pessoa")
        self.assertEqual(self.page.valor("sobrenome"), "Teste")

    def test_nome_obrigatorio(self):
        self.assertTrue(self.page.validade("nome")["valueMissing"])

    def test_email_invalido(self):
        self.page.preencher(email="email-invalido")
        self.assertTrue(self.page.validade("email")["typeMismatch"])

    def test_email_valido(self):
        self.page.preencher(email="qa@example.com")
        self.assertTrue(self.page.validade("email")["valid"])

    def test_telefone_nove_digitos(self):
        self.page.preencher(telefone="123456789")
        self.assertTrue(self.page.validade("telefone")["patternMismatch"])

    def test_telefone_dez_digitos(self):
        self.page.preencher(telefone="1198765432")
        self.assertTrue(self.page.validade("telefone")["valid"])

    def test_generos_mutuamente_exclusivos(self):
        self.page.selecionar_genero("masculino").selecionar_genero("feminino")
        self.assertTrue(self.page.genero("feminino").is_selected())
        self.assertFalse(self.page.genero("masculino").is_selected())

    def test_multiplos_hobbies(self):
        self.page.definir_hobby("filmes").definir_hobby("hockey")
        self.assertTrue(self.page.hobby("filmes").is_selected())
        self.assertTrue(self.page.hobby("hockey").is_selected())

    def test_senhas_diferentes(self):
        self.page.preencher(senha="Teste123", confirmacao="Outra123")
        self.assertTrue(self.page.validade("confirmacao")["customError"])

    def test_senhas_iguais(self):
        self.page.preencher(senha="Teste123", confirmacao="Teste123")
        self.assertFalse(self.page.validade("confirmacao")["customError"])

    def test_refresh_limpa_nome(self):
        self.page.preencher(nome="Pessoa").atualizar()
        self.assertEqual(self.page.valor("nome"), "")
