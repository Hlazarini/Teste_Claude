"""Agente Quantum-Axis Scraper - Script principal.

Uso:
    # Modo descoberta (mapeia o site e salva screenshots/HTML para análise):
    python main.py --discover

    # Modo execução (faz login, navega e baixa o relatório):
    python main.py

    # Com filtros de data:
    python main.py --data-inicio 01/01/2026 --data-fim 31/03/2026
"""

import argparse
import logging
import os
import sys
from datetime import datetime

from dotenv import load_dotenv

from src.auth import login
from src.browser import create_browser
from src.discovery import discover_login_page, discover_post_login
from src.report_navigator import ReportNavigator


def setup_logging():
    """Configura o sistema de logging."""
    os.makedirs("logs", exist_ok=True)
    log_filename = f"logs/agent_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_filename, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )
    return logging.getLogger(__name__)


def run_discovery():
    """Executa o modo de descoberta para mapear o site."""
    logger = setup_logging()
    load_dotenv()

    logger.info("=" * 60)
    logger.info("MODO DESCOBERTA - Mapeando o site Quantum-Axis")
    logger.info("=" * 60)

    driver = create_browser()
    try:
        # 1. Descobrir página de login
        login_info = discover_login_page(driver)

        # 2. Tentar fazer login
        if login(driver):
            # 3. Descobrir página pós-login
            post_login_info = discover_post_login(driver)

            logger.info("=" * 60)
            logger.info("DESCOBERTA CONCLUÍDA!")
            logger.info("Verifique os arquivos em logs/:")
            logger.info("  - discovery_login_page.png (screenshot do login)")
            logger.info("  - discovery_login_page.html (HTML do login)")
            logger.info("  - discovery_post_login.png (screenshot pós-login)")
            logger.info("  - discovery_post_login.html (HTML pós-login)")
            logger.info("=" * 60)
        else:
            logger.error("Não foi possível fazer login. Verifique as credenciais e os seletores.")
            logger.info("Verifique os screenshots em logs/ para debug.")

    finally:
        driver.quit()


def run_agent(data_inicio: str | None = None, data_fim: str | None = None):
    """Executa o agente para solicitar e baixar o relatório."""
    logger = setup_logging()
    load_dotenv()

    logger.info("=" * 60)
    logger.info("AGENTE QUANTUM-AXIS - Iniciando execução")
    logger.info("=" * 60)

    driver = create_browser()
    try:
        # 1. Login
        if not login(driver):
            logger.error("Falha no login. Abortando.")
            sys.exit(1)

        # 2. Navegar até relatórios
        navigator = ReportNavigator(driver)

        if not navigator.navigate_to_report():
            logger.error("Falha ao navegar para relatórios. Abortando.")
            sys.exit(1)

        # 3. Configurar filtros (se fornecidos)
        filters = {}
        if data_inicio:
            filters["data_inicio"] = data_inicio
        if data_fim:
            filters["data_fim"] = data_fim

        if filters:
            if not navigator.configure_report(**filters):
                logger.error("Falha ao configurar filtros. Abortando.")
                sys.exit(1)

        # 4. Solicitar relatório
        if not navigator.request_report():
            logger.error("Falha ao solicitar relatório. Abortando.")
            sys.exit(1)

        # 5. Download
        filepath = navigator.download_report()
        if filepath:
            logger.info("=" * 60)
            logger.info("SUCESSO! Relatório salvo em: %s", filepath)
            logger.info("=" * 60)
        else:
            logger.error("Falha no download do relatório.")
            sys.exit(1)

    finally:
        driver.quit()


def main():
    parser = argparse.ArgumentParser(description="Agente Quantum-Axis Scraper")
    parser.add_argument(
        "--discover",
        action="store_true",
        help="Modo descoberta: mapeia o site e salva screenshots para análise",
    )
    parser.add_argument("--data-inicio", help="Data início do relatório (ex: 01/01/2026)")
    parser.add_argument("--data-fim", help="Data fim do relatório (ex: 31/03/2026)")

    args = parser.parse_args()

    if args.discover:
        run_discovery()
    else:
        run_agent(data_inicio=args.data_inicio, data_fim=args.data_fim)


if __name__ == "__main__":
    main()
