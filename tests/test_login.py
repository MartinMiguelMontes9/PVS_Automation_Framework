import pytest
from config.config import Config
from pages.login_page import LoginPage
from pages.secure_page import SecurePage



#  LOGIN EXITOSO


class TestLoginExitoso:
    """Pruebas del flujo de login con credenciales válidas."""

    @pytest.mark.smoke
    @pytest.mark.login
    def test_login_credenciales_validas(self, login_page: LoginPage, secure_page: SecurePage):
        """Verifica que el login con usuario y contraseña correctos redirige a la página de inicio."""
        login_page.login(Config.VALID_USERNAME, Config.VALID_PASSWORD)

        assert secure_page.is_on_secure_page(), \
            "No se redirigió a la página inicio tras el login exitoso"

    @pytest.mark.smoke
    @pytest.mark.login
    def test_mensaje_exito_tras_login(self, login_page: LoginPage, secure_page: SecurePage):
        """Verifica que aparece un mensaje de éxito tras loguearse correctamente."""
        login_page.login(Config.VALID_USERNAME, Config.VALID_PASSWORD)

        assert secure_page.is_login_success(), \
            "El mensaje de inicio no es de tipo 'success'"
        assert "logged in" in secure_page.get_successful_login_message_text().lower(), \
            "El mensaje no contiene la confirmación de login"

    @pytest.mark.login
    def test_titulo_pagina_segura(self, login_page: LoginPage, secure_page: SecurePage):
        """Verifica el encabezado de la página de inicio tras login."""
        login_page.login(Config.VALID_USERNAME, Config.VALID_PASSWORD)

        heading = secure_page.get_page_heading()
        assert heading == "Secure Area", \
            f"Se esperaba 'Secure Area', se obtuvo '{heading}'"

    @pytest.mark.login
    def test_boton_logout_visible_tras_login(self, login_page: LoginPage, secure_page: SecurePage):
        """Verifica que el botón de Logout aparece en la página segura."""
        login_page.login(Config.VALID_USERNAME, Config.VALID_PASSWORD)

        assert secure_page.is_logout_button_displayed(), \
            "El botón de Logout no está visible tras el login"


#  LOGIN FALLIDO

class TestLoginFallido:
    """Pruebas de login con credenciales inválidas o vacías."""

    @pytest.mark.smoke
    @pytest.mark.login
    def test_login_usuario_incorrecto(self, login_page: LoginPage):
        """Verifica mensaje de error al ingresar un usuario inexistente."""
        login_page.login("usuario_invalido", Config.VALID_PASSWORD)

        assert login_page.is_successful_login_error(), \
            "No se mostró un mensaje de error"
        assert "username is invalid" in login_page.get_successful_login_message_text().lower(), \
            "El mensaje no indica que el usuario es inválido"

    @pytest.mark.smoke
    @pytest.mark.login
    def test_login_password_incorrecta(self, login_page: LoginPage):
        """Verifica mensaje de error al ingresar una contraseña errónea."""
        login_page.login(Config.VALID_USERNAME, "ContraseñaMala123")

        assert login_page.is_successful_login_error(), \
            "No se mostró un mensaje de error"
        assert "password is invalid" in login_page.get_successful_login_message_text().lower(), \
            "El mensaje no indica que la contraseña es inválida"

    @pytest.mark.login
    def test_login_campos_vacios(self, login_page: LoginPage):
        """Verifica que no se puede hacer login con campos vacíos."""
        login_page.click_login()

        assert login_page.is_successful_login_error(), \
            "No se mostró un mensaje de error con campos vacíos"

    @pytest.mark.login
    def test_login_solo_usuario(self, login_page: LoginPage):
        """Verifica error al enviar solo el usuario sin contraseña."""
        login_page.enter_username(Config.VALID_USERNAME)
        login_page.click_login()

        assert login_page.is_successful_login_error(), \
            "No se mostró error al omitir la contraseña"

    @pytest.mark.login
    def test_login_solo_password(self, login_page: LoginPage):
        """Verifica error al enviar solo la contraseña sin usuario."""
        login_page.enter_password(Config.VALID_PASSWORD)
        login_page.click_login()

        assert login_page.is_successful_login_error(), \
            "No se mostró error al omitir el usuario"

    @pytest.mark.login
    def test_permanece_en_login_tras_fallo(self, login_page: LoginPage):
        """Verifica que tras un login fallido la URL sigue siendo /login."""
        login_page.login("bad_user", "bad_pass")

        assert "/login" in login_page.get_current_url(), \
            "El usuario fue redirigido fuera de /login tras un intento fallido"


#  LOGOUT

class TestLogout:
    """Pruebas del flujo de cierre de sesión."""

    @pytest.mark.smoke
    @pytest.mark.login
    def test_logout_exitoso(self, login_page: LoginPage, secure_page: SecurePage):
        """Verifica que el logout redirige de vuelta a /login."""
        login_page.login(Config.VALID_USERNAME, Config.VALID_PASSWORD)
        secure_page.click_logout()

        assert "/login" in login_page.get_current_url(), \
            "No se redirigió a /login tras el logout"

    @pytest.mark.login
    def test_mensaje_logout(self, login_page: LoginPage, secure_page: SecurePage):
        """Verifica que aparece un mensaje de confirmación tras el logout."""
        login_page.login(Config.VALID_USERNAME, Config.VALID_PASSWORD)
        secure_page.click_logout()

        assert login_page.is_successful_login_message_displayed(), \
            "No se mostró mensaje tras el logout"
        assert "logged out" in login_page.get_successful_login_message_text().lower(), \
            "El mensaje no confirma el cierre de sesión"


# ═══════════════════════════════════════════════════════════════
#  UI Y ELEMENTOS DE PÁGINA
# ═══════════════════════════════════════════════════════════════

class TestLoginUI:
    """Pruebas de verificación de la interfaz de usuario."""

    @pytest.mark.login
    def test_titulo_pagina_login(self, login_page: LoginPage):
        """Verifica el encabezado h2 de la página de login."""
        heading = login_page.get_page_heading()
        assert heading == "Login Page", \
            f"Se esperaba 'Login Page', se obtuvo '{heading}'"

    @pytest.mark.login
    def test_placeholder_username(self, login_page: LoginPage):
        """Verifica que el campo username tiene el placeholder correcto (si existe)."""
        # El campo de The Internet no usa placeholder, pero verificamos
        # que el input existe y es interactivo
        assert login_page.username_input.is_enabled(), \
            "El campo de usuario no está habilitado"

    @pytest.mark.login
    def test_placeholder_password(self, login_page: LoginPage):
        """Verifica que el campo password es de tipo password."""
        input_type = login_page.password_input.get_attribute("type")
        assert input_type == "password", \
            f"El campo de contraseña tiene tipo '{input_type}' en vez de 'password'"

    @pytest.mark.login
    def test_boton_login_habilitado(self, login_page: LoginPage):
        """Verifica que el botón de Login está habilitado y visible."""
        assert login_page.login_button.is_displayed(), \
            "El botón de Login no está visible"
        assert login_page.login_button.is_enabled(), \
            "El botón de Login no está habilitado"
