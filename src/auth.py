"""Módulo de autenticação no Quantum-Axis."""

import logging
import os

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

logger = logging.getLogger(__name__)

# Estratégias de seletores para o campo de usuário (tentar na ordem)
USER_SELECTORS = [
    (By.ID, "usuario"),
    (By.ID, "user"),
    (By.ID, "login"),
    (By.NAME, "usuario"),
    (By.NAME, "user"),
    (By.NAME, "login"),
    (By.CSS_SELECTOR, "input[type='text'][placeholder*='usu']"),
    (By.CSS_SELECTOR, "input[type='text'][placeholder*='login']"),
    (By.CSS_SELECTOR, "input[type='text']"),
]

# Estratégias de seletores para o campo de senha
PASSWORD_SELECTORS = [
    (By.ID, "senha"),
    (By.ID, "password"),
    (By.ID, "pass"),
    (By.NAME, "senha"),
    (By.NAME, "password"),
    (By.CSS_SELECTOR, "input[type='password']"),
]

# Estratégias de seletores para o botão de login
LOGIN_BUTTON_SELECTORS = [
    (By.ID, "btnLogin"),
    (By.ID, "btnEntrar"),
    (By.CSS_SELECTOR, "button[type='submit']"),
    (By.CSS_SELECTOR, "input[type='submit']"),
    (By.XPATH, "//button[contains(text(), 'Entrar')]"),
    (By.XPATH, "//button[contains(text(), 'Login')]"),
    (By.XPATH, "//input[@value='Entrar']"),
    (By.XPATH, "//a[contains(text(), 'Entrar')]"),
]


def _find_element(driver: WebDriver, selectors: list, description: str):
    """Tenta encontrar um elemento usando múltiplas estratégias de seletor."""
    for by, value in selectors:
        try:
            element = driver.find_element(by, value)
            if element.is_displayed():
                logger.info("Encontrado %s com seletor: (%s, %s)", description, by, value)
                return element
        except Exception:
            continue
    return None


def login(driver: WebDriver) -> bool:
    """Realiza login no Quantum-Axis.

    Returns:
        True se o login foi bem-sucedido, False caso contrário.
    """
    url = os.getenv("QUANTUM_AXIS_URL", "https://www.quantumaxis.com.br/webaxis/login.jsp")
    user = os.getenv("QUANTUM_AXIS_USER")
    password = os.getenv("QUANTUM_AXIS_PASSWORD")

    if not user or not password:
        logger.error("Credenciais não configuradas. Verifique o arquivo .env")
        return False

    logger.info("Acessando página de login: %s", url)
    driver.get(url)

    try:
        wait = WebDriverWait(driver, 30)

        # Aguardar o JavaScript carregar o formulário (espera qualquer input de password aparecer)
        wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='password']"))
        )
        logger.info("Formulário de login carregado.")

        # Encontrar campos
        campo_usuario = _find_element(driver, USER_SELECTORS, "campo de usuário")
        if not campo_usuario:
            logger.error("Campo de usuário não encontrado!")
            driver.save_screenshot("logs/login_campo_usuario_nao_encontrado.png")
            return False

        campo_senha = _find_element(driver, PASSWORD_SELECTORS, "campo de senha")
        if not campo_senha:
            logger.error("Campo de senha não encontrado!")
            driver.save_screenshot("logs/login_campo_senha_nao_encontrado.png")
            return False

        # Preencher credenciais
        campo_usuario.clear()
        campo_usuario.send_keys(user)

        campo_senha.clear()
        campo_senha.send_keys(password)

        # Encontrar e clicar no botão de login
        botao_login = _find_element(driver, LOGIN_BUTTON_SELECTORS, "botão de login")
        if not botao_login:
            logger.error("Botão de login não encontrado!")
            driver.save_screenshot("logs/login_botao_nao_encontrado.png")
            return False

        botao_login.click()

        # Aguardar redirecionamento pós-login
        wait.until(EC.url_changes(url))

        logger.info("Login realizado com sucesso! URL atual: %s", driver.current_url)
        return True

    except Exception as e:
        logger.error("Falha no login: %s", e)
        os.makedirs("logs", exist_ok=True)
        driver.save_screenshot("logs/login_error.png")
        return False
