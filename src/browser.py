"""Configuração e gerenciamento do navegador Selenium."""

import os
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


def create_browser() -> webdriver.Chrome:
    """Cria e configura uma instância do Chrome WebDriver."""
    download_dir = str(Path(os.getenv("DOWNLOAD_DIR", "./reports")).resolve())
    os.makedirs(download_dir, exist_ok=True)

    options = Options()

    if os.getenv("HEADLESS", "true").lower() == "true":
        options.add_argument("--headless=new")

    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    # Configurar diretório de download
    prefs = {
        "download.default_directory": download_dir,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True,
    }
    options.add_experimental_option("prefs", prefs)

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.implicitly_wait(10)

    return driver
