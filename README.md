# 🧪 Framework de Automatización Web

Framework de automatización de pruebas web construido con **Selenium + Python + pytest**, aplicando los patrones **Page Object Model (POM)** y **Page Factory**.
Elegí este stack tecnológico ya que en mis últimos proyectos estuve trabando con Python.

---

## Sistema de Reportería

El framework incluye un sistema de reportería completo que se genera automáticamente al ejecutar los tests:

### Reporte HTML (`reports/test_report.html`)
- **Dashboard** con métricas clave: total, pasaron, fallaron, omitidos, duración
- **Gráfico donut SVG** con porcentaje de éxito
- **Tabla interactiva** con filtros por estado (Todos / Pasaron / Fallaron / Omitidos)
- **Screenshots embebidos en base64** que se expanden al hacer clic (sin archivos externos)
- **Tracebacks colapsables** para los tests que fallaron
- **Marcadores (tags)** visibles por cada test (smoke, regression, login)
- **Información del entorno**: SO, Python, Selenium, navegador, URL base
- **100% autocontenido**: un solo archivo HTML sin dependencias externas

### Screenshots automáticos
- Se capturan automáticamente cuando un test **falla**
- Se guardan en `reports/screenshots/` como archivos PNG
- Se embeben como base64 dentro del reporte HTML
- Configurable en `config.py`: `SCREENSHOT_ON_FAILURE` / `SCREENSHOT_ON_PASS`

### Logs (`reports/logs/`)
- Cada ejecución genera un archivo de log con timestamp
- Salida dual: consola (INFO) + archivo (DEBUG)
- Registra inicio/fin de sesión, resultado de cada test, errores y screenshots

---

## Instalación y ejecución

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Ejecutar todos los tests
pytest

# 3. Ejecutar solo smoke test
pytest -m smoke

# 4. Ejecutar un test específico
pytest tests/test_login.py::TestLoginExitoso::test_login_credenciales_validas

# 5. Abrir el reporte generado
open reports/test_report.html       # macOS
xdg-open reports/test_report.html   # Linux
start reports/test_report.html      # Windows
```

---

## Tests incluidos

| Clase                | Test                                   | Tipo       |
|----------------------|----------------------------------------|------------|
| `TestLoginExitoso`   | Login con credenciales válidas         | 🔥 smoke   |
| `TestLoginExitoso`   | Mensaje de éxito tras login            | 🔥 smoke   |
| `TestLoginExitoso`   | Título de la página segura             | regression |
| `TestLoginExitoso`   | Botón Logout visible tras login        | regression |
| `TestLoginFallido`   | Usuario incorrecto                     | 🔥 smoke   |
| `TestLoginFallido`   | Contraseña incorrecta                  | 🔥 smoke   |
| `TestLoginFallido`   | Campos vacíos                          | regression |
| `TestLoginFallido`   | Solo usuario (sin contraseña)          | regression |
| `TestLoginFallido`   | Solo contraseña (sin usuario)          | regression |
| `TestLoginFallido`   | Permanece en /login tras fallo         | regression |
| `TestLogout`         | Logout redirige a /login               | 🔥 smoke   |
| `TestLogout`         | Mensaje de confirmación de logout      | regression |
| `TestLoginUI`        | Encabezado h2 correcto                 | regression |
| `TestLoginUI`        | Campo username habilitado              | regression |
| `TestLoginUI`        | Campo password es type=password        | regression |
| `TestLoginUI`        | Botón Login visible y habilitado       | regression |
