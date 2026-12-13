"""Testes unitários do contrato do Page Object, sem navegador real."""

from unittest.mock import Mock, call

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    StaleElementReferenceException,
)
from selenium.webdriver.common.keys import Keys

from core.test_case import EvidenceTestCase
from pages.register_page import RegisterPage


class TestRegisterPage(EvidenceTestCase):
    def setUp(self):
        self.browser = Mock()
        self.page = RegisterPage(self.browser, timeout=0.01)

    def test_abertura_mantem_url_padrao_e_aceita_servidor_local(self):
        nome = self.browser.find_element.return_value
        nome.is_displayed.return_value = True
        url_local = "http://127.0.0.1:9000/Register.html"

        self.assertIs(self.page.abrir(), self.page)
        self.assertIs(self.page.abrir(url_local), self.page)

        self.assertEqual(
            self.browser.get.call_args_list,
            [call(RegisterPage.URL), call(url_local)],
        )

    def test_campo_desconhecido(self):
        with self.assertRaises(ValueError):
            self.page.campo("inexistente")

    def test_dados_invalidos_nao_preenchem_parcialmente(self):
        with self.assertRaises(ValueError):
            self.page.preencher(nome="Teste", inexistente="x")
        self.browser.find_element.assert_not_called()

    def test_valor_none_nao_preenche_formulario_parcialmente(self):
        with self.assertRaisesRegex(ValueError, "Campos com valor None"):
            self.page.preencher(nome="Teste", email=None)
        self.browser.find_element.assert_not_called()

    def test_preenchimento_limpa_campo_e_dispara_blur_com_tab(self):
        nome, email = Mock(), Mock()
        nome.is_displayed.return_value = email.is_displayed.return_value = True
        self.browser.find_element.side_effect = [nome, email]

        retorno = self.page.preencher(nome="Pessoa", email="qa@example.com")

        self.assertIs(retorno, self.page)
        self.assertEqual(
            self.browser.find_element.call_args_list,
            [call(*self.page.CAMPOS["nome"]), call(*self.page.CAMPOS["email"])],
        )
        nome.assert_has_calls([call.clear(), call.send_keys("Pessoa"), call.send_keys(Keys.TAB)])
        email.assert_has_calls(
            [call.clear(), call.send_keys("qa@example.com"), call.send_keys(Keys.TAB)]
        )

    def test_refresh_espera_campo_substituido_e_vazio_sem_espera_aninhada(self):
        botao, campo_antigo, campo_novo = Mock(), Mock(), Mock()
        botao.is_displayed.return_value = botao.is_enabled.return_value = True
        campo_antigo.is_displayed.return_value = campo_novo.is_displayed.return_value = True
        campo_antigo.get_property.side_effect = StaleElementReferenceException()
        campo_novo.get_property.side_effect = ["Pessoa", ""]
        self.browser.find_element.side_effect = [botao, campo_antigo, campo_novo, campo_novo]
        self.page = RegisterPage(self.browser, timeout=3)
        self.page.wait.until = Mock(wraps=self.page.wait.until)

        retorno = self.page.atualizar()

        self.assertIs(retorno, self.page)
        botao.click.assert_called_once()
        self.assertEqual(
            self.browser.find_element.call_args_list,
            [call(*self.page.BOTAO_REFRESH), *[call(*self.page.CAMPOS["nome"])] * 3],
        )
        self.assertEqual(self.page.wait.until.call_count, 2)
        campo_novo.get_property.assert_has_calls([call("value"), call("value")])

    def test_genero_desconhecido(self):
        with self.assertRaises(ValueError):
            self.page.selecionar_genero("inexistente")

    def test_hobby_desconhecido(self):
        with self.assertRaises(ValueError):
            self.page.definir_hobby("inexistente")

    def test_marca_hobby_desmarcado(self):
        campo = self.browser.find_element.return_value
        campo.is_selected.return_value = False
        self.page.definir_hobby("filmes")
        campo.click.assert_called_once()

    def test_rola_ate_hobby_antes_de_clicar(self):
        campo = self.browser.find_element.return_value
        campo.is_selected.return_value = False

        self.page.definir_hobby("filmes")

        self.browser.execute_script.assert_called_once()
        self.assertIn("scrollIntoView", self.browser.execute_script.call_args.args[0])
        self.assertIs(self.browser.execute_script.call_args.args[1], campo)
        campo.click.assert_called_once()

    def test_clique_interceptado_por_anuncio_usa_javascript(self):
        campo = Mock()
        campo.is_selected.return_value = False
        campo.click.side_effect = ElementClickInterceptedException("anúncio por cima")
        self.browser.find_element.return_value = campo
        self.page.definir_hobby("filmes")
        ultima_chamada = self.browser.execute_script.call_args
        self.assertEqual(ultima_chamada.args, ("arguments[0].click();", campo))

    def test_nao_desmarca_hobby_ja_marcado(self):
        campo = self.browser.find_element.return_value
        campo.is_selected.return_value = True
        self.page.definir_hobby("filmes")
        campo.click.assert_not_called()

    def test_desmarca_hobby_marcado(self):
        campo = self.browser.find_element.return_value
        campo.is_selected.return_value = True
        self.page.definir_hobby("filmes", False)
        campo.click.assert_called_once()

    def test_nao_clica_em_hobby_ja_desmarcado(self):
        campo = self.browser.find_element.return_value
        campo.is_selected.return_value = False
        self.page.definir_hobby("filmes", False)
        campo.click.assert_not_called()
