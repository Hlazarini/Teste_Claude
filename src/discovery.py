"""Modo de descoberta - Explora o site e salva informações para debug."""

import logging
import os
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

logger = logging.getLogger(__name__)


def discover_login_page(driver: WebDriver) -> dict:
    """Acessa a página de login e mapeia todos os elementos do formulário.

    Salva screenshots e HTML renderizado para análise.
    """
    url = os.getenv("QUANTUM_AXIS_URL", "https://www.quantumaxis.com.br/webaxis/login.jsp")
    os.makedirs("logs", exist_ok=True)

    logger.info("=== MODO DESCOBERTA: Analisando página de login ===")
    driver.get(url)

    # Esperar o JS carregar
    time.sleep(5)

    # Screenshot da página
    driver.save_screenshot("logs/discovery_login_page.png")
    logger.info("Screenshot salvo em logs/discovery_login_page.png")

    # Salvar HTML renderizado
    html = driver.page_source
    with open("logs/discovery_login_page.html", "w", encoding="utf-8") as f:
        f.write(html)
    logger.info("HTML salvo em logs/discovery_login_page.html")

    # Mapear todos os inputs
    inputs = driver.find_elements(By.TAG_NAME, "input")
    info = {"inputs": [], "buttons": [], "links": [], "forms": []}

    for inp in inputs:
        info["inputs"].append({
            "id": inp.get_attribute("id"),
            "name": inp.get_attribute("name"),
            "type": inp.get_attribute("type"),
            "placeholder": inp.get_attribute("placeholder"),
            "class": inp.get_attribute("class"),
            "visible": inp.is_displayed(),
        })

    # Mapear botões
    buttons = driver.find_elements(By.TAG_NAME, "button")
    for btn in buttons:
        info["buttons"].append({
            "id": btn.get_attribute("id"),
            "text": btn.text,
            "class": btn.get_attribute("class"),
            "type": btn.get_attribute("type"),
            "visible": btn.is_displayed(),
        })

    # Mapear links
    links = driver.find_elements(By.TAG_NAME, "a")
    for link in links:
        info["links"].append({
            "href": link.get_attribute("href"),
            "text": link.text,
            "visible": link.is_displayed(),
        })

    logger.info("=== Inputs encontrados ===")
    for inp in info["inputs"]:
        if inp["visible"]:
            logger.info("  INPUT: id=%s, name=%s, type=%s, placeholder=%s",
                        inp["id"], inp["name"], inp["type"], inp["placeholder"])

    logger.info("=== Botões encontrados ===")
    for btn in info["buttons"]:
        if btn["visible"]:
            logger.info("  BUTTON: id=%s, text=%s, type=%s", btn["id"], btn["text"], btn["type"])

    return info


def discover_post_login(driver: WebDriver) -> dict:
    """Após o login, mapeia menus, links e elementos da página principal.

    Salva screenshots e HTML para análise do fluxo de navegação.
    """
    os.makedirs("logs", exist_ok=True)

    logger.info("=== MODO DESCOBERTA: Analisando página pós-login ===")
    logger.info("URL atual: %s", driver.current_url)

    time.sleep(3)

    # Screenshot
    driver.save_screenshot("logs/discovery_post_login.png")
    logger.info("Screenshot salvo em logs/discovery_post_login.png")

    # Salvar HTML
    html = driver.page_source
    with open("logs/discovery_post_login.html", "w", encoding="utf-8") as f:
        f.write(html)
    logger.info("HTML salvo em logs/discovery_post_login.html")

    info = {"menus": [], "links": [], "buttons": []}

    # Mapear todos os links/menus
    links = driver.find_elements(By.TAG_NAME, "a")
    for link in links:
        if link.is_displayed() and link.text.strip():
            info["links"].append({
                "href": link.get_attribute("href"),
                "text": link.text.strip(),
                "class": link.get_attribute("class"),
            })

    # Mapear itens de menu (padrões comuns de menu)
    menu_selectors = [
        "nav a", "ul.menu a", ".menu-item a", ".nav-item a",
        "[role='menuitem']", ".sidebar a", "#menu a",
    ]
    for selector in menu_selectors:
        try:
            items = driver.find_elements(By.CSS_SELECTOR, selector)
            for item in items:
                if item.is_displayed() and item.text.strip():
                    info["menus"].append({
                        "text": item.text.strip(),
                        "href": item.get_attribute("href"),
                        "selector": selector,
                    })
        except Exception:
            continue

    logger.info("=== Links visíveis ===")
    for link in info["links"]:
        logger.info("  LINK: text='%s', href=%s", link["text"], link["href"])

    logger.info("=== Menus encontrados ===")
    for menu in info["menus"]:
        logger.info("  MENU: text='%s', href=%s", menu["text"], menu["href"])

    return info
