# Geo Sleuth SV para Android

Adaptación independiente de [Oldcircle/geo-sleuth](https://github.com/Oldcircle/geo-sleuth/tree/4f62919e0df45241148ccdd681bf51521a644534). Android 10 o superior.

## Desde el teléfono

1. Instalá GeoSleuthSV.apk. Elegí una foto o compartila desde Galería. Si hay GPS accesible, podés abrirlo en Maps. Android y algunas apps pueden ocultar o eliminar estos datos.
2. Para el análisis completo, seleccioná **Guardar caso con scripts**. El ZIP contiene el JPEG reducido a 1920 px como máximo, sin EXIF, y la carpeta completa de la herramienta. También podés entregarlo a un agente con terminal y pedirle que lea CASO.txt.
3. Tocá **Abrir GitHub Codespaces** y creá un entorno privado. En Chrome puede ayudar la vista de escritorio. Esperá la instalación inicial. En la terminal ejecutá `bash iniciar.sh`. Si la preparación falló, ejecutá primero `bash instalar.sh`. Iniciá sesión en Codex cuando te lo pida. Si el acceso por dispositivo está deshabilitado, usá `codex login` con el reenvío de puerto de VS Code.
4. Abrí el enlace del puerto privado 8765 de la terminal, elegí el ZIP y enviá. También admite un JPEG original con sus metadatos. El servidor toma únicamente foto.jpg del ZIP y usa los scripts de la revisión verificada. Regresá a la terminal, revisá los permisos de Codex y consultá el informe en out/consulta.*/informe.md. Para otra foto, repetí el comando de inicio. Detené y eliminá el Codespace para borrar la copia de trabajo cuando termines.
5. Codespaces, Codex y las APIs pueden tener límites o costos. Mantené privado el puerto. Se procesa la imagen en GitHub y Codex. La búsqueda inversa en servicios de terceros requiere autorización. No compartas fotos sensibles. Las herramientas de mapas, OCR y modelos pueden necesitar red, varios GB de espacio, memoria y permisos. La cobertura y precisión varían.

## Alternativas

El modo **Analizar con IA** usa una clave propia de OpenAI solo en memoria y envía un JPEG sin EXIF a la API Responses con gpt-4.1-mini. Es una estimación visual con clasificación local de hipótesis, sin comprobación satelital. La opción de compartir envía la imagen original a la app elegida. El GPS y la búsqueda de prefijos funcionan localmente.

## Compilación

En Actions, seleccioná Compilar Geo Sleuth SV y descargá el artefacto GeoSleuthSV. Cada ejecución limpia crea una firma de prueba diferente. Para instalar sobre otra firma hay que desinstalar la versión anterior. Localmente usá Linux con Android SDK 35, build-tools 35.0.0, Java 21, Python 3, curl y zip. Ejecutá `bash build.sh` con ANDROID_HOME definido. KEYSTORE y PASSWORD_FILE admiten rutas a una firma existente y su archivo de contraseña fuera del repositorio.

## Procedencia

prepare.py comprueba SHA-256 y empaqueta la carpeta skills completa, incluidas referencias, regiones y pruebas. Los 27 scripts Python se ejecutan en el entorno externo. Board.java adapta la puntuación logarítmica con un solo nivel y pesos limitados de board.py. La app incluye la licencia MIT de Oldcircle (2026) y los créditos de las tablas derivadas de Wikipedia bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), incluidos los [prefijos telefónicos](https://en.wikipedia.org/wiki/List_of_telephone_country_codes). Las hipótesis deben comprobarse antes de tomar decisiones.
