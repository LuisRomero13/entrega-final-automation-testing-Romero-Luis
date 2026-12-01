import os
import pathlib
import re
from datetime import datetime

from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

from utils.logger import logger

CAPTURAS_DIR = pathlib.Path(__file__).resolve().parent.parent / "reports" / "screens"

_BINARIOS_CHROME = (
    "/usr/bin/chromium-browser",
    "/usr/bin/chromium",
    "/snap/bin/chromium",
)


def _headless_activo() -> bool:
    valor = os.getenv("HEADLESS", "").strip().lower()
    return valor in {"1", "true", "yes", "si"} or os.getenv("CI", "").lower() == "true"


def opciones_chrome():
    """Devuelve las opciones y el servicio de Chrome para Selenium."""
    opciones = Options()

    if _headless_activo():
        opciones.add_argument("--headless=new")
        opciones.add_argument("--window-size=1920,1080")
        opciones.add_argument("--no-sandbox")
        opciones.add_argument("--disable-dev-shm-usage")
        opciones.add_argument("--disable-gpu")

    binario = os.getenv("CHROME_BINARY")
    if not binario and not os.getenv("CI"):
        for candidato in _BINARIOS_CHROME:
            if pathlib.Path(candidato).exists():
                binario = candidato
                break
    if binario:
        opciones.binary_location = binario

    driver_path = os.getenv("CHROMEDRIVER")
    servicio = Service(executable_path=driver_path) if driver_path else Service()
    return opciones, servicio


def tomar_captura_fallo(driver, nombre_test):
    """Guarda una captura del test fallido y devuelve su ruta (o None)."""
    try:
        CAPTURAS_DIR.mkdir(parents=True, exist_ok=True)
        nombre_seguro = re.sub(r"[^\w\-]", "_", nombre_test)
        fecha_hora = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        ruta = CAPTURAS_DIR / f"FALLO_{nombre_seguro}_{fecha_hora}.png"
        if driver.save_screenshot(str(ruta)):
            logger.info("Captura de fallo guardada: %s", ruta)
            return ruta
    except Exception:
        logger.exception("Error al guardar la captura del test %s", nombre_test)
    return None
