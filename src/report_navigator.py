"""Módulo de navegação e solicitação de relatório no Quantum-Axis."""

import logging
import os
import time
from pathlib import Path

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

logger = logging.getLogger(__name__)


class ReportNavigator:
    """Navega pelo Quantum-Axis e solicita relatórios."""

    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 30)
        self.download_dir = str(Path(os.getenv("DOWNLOAD_DIR", "./reports")).resolve())

    def navigate_to_report(self) -> bool:
        """Navega até a página de solicitação de relatório.

        TODO: Ajustar conforme o fluxo real do site.
        Após rodar o modo de descoberta, atualize os seletores abaixo.
        """
        try:
            logger.info("Navegando até a página de relatórios...")

            # ============================================================
            # PASSO 1: Clicar no menu de relatórios
            # TODO: Ajustar o seletor conforme o menu real do site.
            # Exemplos de seletores comuns:
            #   (By.LINK_TEXT, "Relatórios")
            #   (By.XPATH, "//a[contains(text(), 'Relatório')]")
            #   (By.CSS_SELECTOR, "#menuRelatorios")
            #   (By.CSS_SELECTOR, "a[href*='relatorio']")
            # ============================================================
            menu_relatorios = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Relat')]"))
            )
            menu_relatorios.click()
            time.sleep(2)

            logger.info("Menu de relatórios acessado. URL: %s", self.driver.current_url)
            self.driver.save_screenshot("logs/nav_menu_relatorios.png")
            return True

        except Exception as e:
            logger.error("Erro ao navegar para relatórios: %s", e)
            self.driver.save_screenshot("logs/nav_error.png")
            return False

    def configure_report(self, **filters) -> bool:
        """Configura os filtros do relatório antes de solicitar.

        Args:
            **filters: Filtros a serem aplicados (ex: data_inicio, data_fim, tipo).

        TODO: Ajustar conforme os filtros disponíveis no site.
        """
        try:
            logger.info("Configurando filtros do relatório: %s", filters)

            # ============================================================
            # EXEMPLO: Preencher filtros de data
            # TODO: Ajustar conforme os campos reais do site.
            # ============================================================
            if "data_inicio" in filters:
                campo_data_inicio = self.driver.find_element(
                    By.CSS_SELECTOR, "input[name*='dataInicio'], input[id*='dataInicio']"
                )
                campo_data_inicio.clear()
                campo_data_inicio.send_keys(filters["data_inicio"])

            if "data_fim" in filters:
                campo_data_fim = self.driver.find_element(
                    By.CSS_SELECTOR, "input[name*='dataFim'], input[id*='dataFim']"
                )
                campo_data_fim.clear()
                campo_data_fim.send_keys(filters["data_fim"])

            logger.info("Filtros configurados.")
            self.driver.save_screenshot("logs/nav_filtros_configurados.png")
            return True

        except Exception as e:
            logger.error("Erro ao configurar filtros: %s", e)
            self.driver.save_screenshot("logs/nav_filtros_error.png")
            return False

    def request_report(self) -> bool:
        """Clica no botão para gerar/solicitar o relatório.

        TODO: Ajustar seletor do botão conforme o site.
        """
        try:
            logger.info("Solicitando geração do relatório...")

            # ============================================================
            # TODO: Ajustar o seletor do botão de gerar relatório.
            # Exemplos:
            #   (By.XPATH, "//button[contains(text(), 'Gerar')]")
            #   (By.ID, "btnGerarRelatorio")
            #   (By.CSS_SELECTOR, "button.btn-gerar")
            # ============================================================
            botao_gerar = self.wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(text(), 'Gerar')] | //input[@value='Gerar'] | //a[contains(text(), 'Gerar')]")
                )
            )
            botao_gerar.click()

            logger.info("Relatório solicitado. Aguardando processamento...")
            time.sleep(5)

            self.driver.save_screenshot("logs/nav_relatorio_solicitado.png")
            return True

        except Exception as e:
            logger.error("Erro ao solicitar relatório: %s", e)
            self.driver.save_screenshot("logs/nav_request_error.png")
            return False

    def download_report(self) -> str | None:
        """Aguarda e faz o download do relatório gerado.

        Returns:
            Caminho do arquivo baixado ou None se falhou.
        """
        try:
            logger.info("Aguardando link de download...")

            # ============================================================
            # TODO: Ajustar conforme o mecanismo de download do site.
            # Opção 1: Clicar em link/botão de download
            # Opção 2: O download inicia automaticamente
            # ============================================================
            botao_download = self.wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH,
                     "//a[contains(text(), 'Download')] | "
                     "//a[contains(text(), 'Exportar')] | "
                     "//button[contains(text(), 'Download')] | "
                     "//button[contains(text(), 'Exportar')] | "
                     "//a[contains(text(), 'CSV')] | "
                     "//a[contains(text(), 'Excel')]")
                )
            )
            botao_download.click()

            # Aguardar o download completar
            downloaded_file = self._wait_for_download(timeout=60)
            if downloaded_file:
                logger.info("Relatório baixado: %s", downloaded_file)
            return downloaded_file

        except Exception as e:
            logger.error("Erro no download: %s", e)
            self.driver.save_screenshot("logs/nav_download_error.png")
            return None

    def _wait_for_download(self, timeout: int = 60) -> str | None:
        """Aguarda um arquivo aparecer no diretório de download."""
        os.makedirs(self.download_dir, exist_ok=True)
        end_time = time.time() + timeout
        existing_files = set(os.listdir(self.download_dir))

        while time.time() < end_time:
            current_files = set(os.listdir(self.download_dir))
            new_files = current_files - existing_files

            # Ignorar arquivos temporários do Chrome (.crdownload)
            completed = [f for f in new_files if not f.endswith(".crdownload")]

            if completed:
                return os.path.join(self.download_dir, completed[0])

            time.sleep(1)

        logger.error("Timeout aguardando download.")
        return None
