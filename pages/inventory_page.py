import time

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from utils.logger import logger

TIEMPO_ESPERA = 20


class InventoryPage:
    _TITLE = (By.CLASS_NAME, "title")
    _PRODUCTS = (By.CLASS_NAME, "inventory_item")
    _PRODUCT_NAME = (By.CLASS_NAME, "inventory_item_name")
    _PRODUCT_PRICE = (By.CLASS_NAME, "inventory_item_price")
    _ADD_BUTTONS = (By.CSS_SELECTOR, "button[data-test*='add-to-cart']")
    _CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    _CART_LINK = (By.CLASS_NAME, "shopping_cart_link")
    _MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    _SORT_CONTAINER = (By.CLASS_NAME, "product_sort_container")
    _LOGOUT_LINK = (By.ID, "logout_sidebar_link")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, TIEMPO_ESPERA)
        # Verificar que estamos en la página correcta
        self.wait.until(EC.url_contains("/inventory.html"))

    def obtener_titulo(self):
        """Obtiene el título de la página de inventario."""
        return self.driver.find_element(*self._TITLE).text

    def obtener_productos(self):
        """Obtiene la lista de productos disponibles."""
        productos = self.driver.find_elements(*self._PRODUCTS)
        logger.info("Productos visibles en el catálogo: %s", len(productos))
        return productos

    def obtener_primer_producto(self):
        """Obtiene (nombre, precio) del primer producto del catálogo."""
        producto = self.driver.find_element(*self._PRODUCTS)
        nombre = producto.find_element(*self._PRODUCT_NAME).text
        precio = producto.find_element(*self._PRODUCT_PRICE).text
        return nombre, precio

    def _click_y_esperar(self, localizador, condicion, descripcion, intentos=3):
        for intento in range(1, intentos + 1):
            elemento = self.wait.until(EC.element_to_be_clickable(localizador))
            if intento == intentos:
                self.driver.execute_script("arguments[0].click();", elemento)
            else:
                elemento.click()
            try:
                WebDriverWait(self.driver, 5).until(condicion)
                return
            except TimeoutException:
                logger.warning(
                    "El clic en %s no tuvo efecto (intento %s/%s)",
                    descripcion,
                    intento,
                    intentos,
                )
                time.sleep(0.5)
        WebDriverWait(self.driver, TIEMPO_ESPERA).until(condicion)

    def _agregar(self, localizador, nombre_producto):
        objetivo = self.obtener_contador_carrito() + 1
        logger.info("Agregando producto al carrito: %s", nombre_producto)
        self._click_y_esperar(
            localizador,
            lambda driver: self.obtener_contador_carrito() == objetivo,
            f"agregar {nombre_producto}",
        )
        return self

    def agregar_primer_producto(self):
        """Añade el primer producto disponible al carrito."""
        return self._agregar(self._ADD_BUTTONS, "primer producto")

    def agregar_producto(self, nombre_producto):
        """Añade al carrito el producto cuyo nombre coincide con nombre_producto."""
        slug = nombre_producto.lower().replace(" ", "-")
        localizador = (By.CSS_SELECTOR, f"button[data-test='add-to-cart-{slug}']")
        return self._agregar(localizador, nombre_producto)

    def obtener_contador_carrito(self):
        """Obtiene el número de productos en el carrito."""
        try:
            badge = self.driver.find_element(*self._CART_BADGE)
            return int(badge.text)
        except Exception:
            return 0

    def elemento_interfaz_visible(self, elemento: str) -> bool:
        """Comprueba si un elemento clave de la interfaz está visible (menu | filtro | carrito)."""
        locators = {
            "menu": self._MENU_BUTTON,
            "filtro": self._SORT_CONTAINER,
            "carrito": self._CART_LINK,
        }
        return self.driver.find_element(*locators[elemento]).is_displayed()

    def ir_al_carrito(self):
        """Navega a la página del carrito."""
        logger.info("Navegando al carrito de compras")
        self._click_y_esperar(
            self._CART_LINK,
            EC.url_contains("cart.html"),
            "enlace del carrito",
        )
        from pages.cart_page import CartPage
        return CartPage(self.driver)

    def hacer_logout(self):
        """Cierra la sesión del usuario."""
        logger.info("Cerrando sesión del usuario")
        self._click_y_esperar(
            self._MENU_BUTTON,
            EC.visibility_of_element_located(self._LOGOUT_LINK),
            "menú lateral",
        )
        self._click_y_esperar(
            self._LOGOUT_LINK,
            EC.visibility_of_element_located((By.ID, "user-name")),
            "logout",
        )
        from pages.login_page import LoginPage
        return LoginPage(self.driver)
