import os
import re
from datetime import datetime

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

URL_SAUCEDEMO = "https://www.saucedemo.com/" 

# Abre la página principal de SauceDemo.
def abrir_saucedemo(driver): 
        driver.get('https://www.saucedemo.com') 

def opciones_chrome():
    opciones = Options()
    opciones.add_argument("--headless")  # Ejecutar en modo headless (sin interfaz gráfica)
    opciones.add_argument("--disable-dev-shm-usage")  # Evitar problemas de memoria compartida
    opciones.binary_location = "/snap/chromium/current/usr/lib/chromium-browser/chrome"  # Ruta del binario de Chrome
    servicio = Service(executable_path="/usr/bin/chromedriver")  # Ruta del controlador de Chrome
    return opciones, servicio

# Completa el formulario de login con las credenciales recibidas.
def realizar_login(driver, usuario, contraseña): 
    campo_usuario = driver.find_element(By.ID, 'user-name')
    campo_usuario.send_keys(usuario) 
    campo_contraseña = driver.find_element(By.ID, "password") 
    campo_contraseña.send_keys(contraseña) 
    print('Usuario y contraseña ingresados →', usuario, contraseña)
    boton_login = driver.find_element(By.CSS_SELECTOR, 'input[type="submit"]')
    boton_login.click() 

# Espera hasta que la página de inventario esté cargada.
def esperar_inventario(driver): 
    WebDriverWait(driver, 10).until( EC.url_contains("/inventory.html") )
    WebDriverWait(driver, 10).until( EC.visibility_of_element_located((By.CLASS_NAME, "inventory_item")) )


# Toma una captura de pantalla y la guarda: filename: Nombre del archivo donde guardar la captura
def take_screenshot(driver, filename):
    try:
        driver.save_screenshot(f"screenshots/{filename}")
        print(f"Captura de pantalla guardada como {filename}")
    except Exception as e:
        print(f"Error al guardar la captura de pantalla: {e}")

# Captura un screenshot automáticamente cuando un test falla.
# Guarda el archivo en screenshots/fallos/ con nombre descriptivo que
# incluye el nombre del test y la fecha/hora.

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


#  Obtiene el nombre y precio del primer producto visible en el catálogo.
def obtener_primer_producto(driver): 
    producto =driver.find_element(By.CLASS_NAME, "inventory_item")
    
    nombre = producto.find_element( By.CLASS_NAME, "inventory_item_name" ).text 
    precio = producto.find_element( By.CLASS_NAME, "inventory_item_price" ).text 
    return nombre, precio