# Geo Sleuth SV · Web móvil y Android

[Abrir un entorno privado en GitHub Codespaces](https://codespaces.new/zunosv/geo-sleuth-android) · [Volver a un entorno existente](https://github.com/codespaces)

## Usar desde el teléfono

1. Creá el Codespace en main. Esperá el inicio de la web. Si Chrome bloquea la pestaña automática, abrí **Puertos → 8765 → Abrir en el navegador**. Mantené el puerto privado. Al volver, usá el mismo entorno.
2. Para usar el agente, pulsá **Conectar Codex**. Autorizá tu propio entorno en OpenAI y regresá. Si hace falta, habilitá el acceso mediante código de dispositivo en Seguridad de ChatGPT. No envíes ese código a nadie. Sin sesión, la lectura de GPS y texto funciona en el Codespace.
3. Seleccioná la foto en JPEG o PNG, con un máximo de 24 MB. El modo completo se activa al conectar Codex. La búsqueda inversa es opcional y permite enviar copias a Yandex y Baidu.
4. Tocá **Investigar ubicación**. El proceso puede durar varios minutos. Se puede cancelar. Verás el informe y, si existen coordenadas, un botón para mostrar el mapa. Podés descargar el informe o borrar el resultado.
5. Para cerrar sesión, usá **Desconectar** en la pantalla de inicio. Detené el Codespace cuando termines. Eliminarlo borra su copia de trabajo. Pueden aplicar límites y cargos de GitHub y Codex.

### Alcance y privacidad

La web corre en el servidor privado de GitHub. No hace falta descargar el ZIP ni usar una terminal. El servidor ejecuta intake.py y entrega los resultados, la imagen y las herramientas originales a Codex en modo workspace-write con red. El agente escoge qué comprobaciones hacer según las pistas. La falta de cobertura, recursos, permisos o acceso a proveedores externos puede impedir algunas búsquedas. La foto puede contener GPS y datos personales. Usá imágenes propias o autorizadas y un entorno exclusivo, sin secretos ni otros proyectos. Con el análisis completo se comparte la imagen con OpenAI y se consultan fuentes externas. Abrir el mapa comparte las coordenadas con el proveedor elegido.

Hay una investigación a la vez. El servidor intenta borrar la carpeta de la foto tras procesarla y limpia carpetas interrumpidas al reiniciar. El resultado queda en memoria hasta borrarlo o reiniciar. La sesión de Codex está fuera del repositorio. Las políticas de retención de terceros son independientes. El modo básico no identifica lugares a partir de píxeles. Los resultados son hipótesis y el GPS puede estar alterado.

### Arquitectura

El inicio automático usa .devcontainer/devcontainer.json, iniciar.sh y web/server.py. instalar.sh prepara las dependencias y prepare.py comprueba el SHA-256 de [Oldcircle/geo-sleuth](https://github.com/Oldcircle/geo-sleuth/tree/4f62919e0df45241148ccdd681bf51521a644534). La carpeta de la herramienta contiene 27 scripts, tablas, regiones y referencias. Las dependencias de visión se instalan cuando se necesitan y pueden ocupar varios GB. El código de análisis y sus pruebas son los originales. El flujo de GitHub Actions prueba el arranque y el procesamiento inicial sin una cuenta personal.

## APK independiente

La versión Android 1.0 conserva el lector local de GPS y prefijos, una estimación con una clave de la API de OpenAI y la exportación de casos. Para el flujo completo usá la web. Para compilar la APK usá el artefacto GeoSleuthSV de Actions o ejecutá `bash build.sh` con Android SDK 35, build-tools 35.0.0, Java 21 y ANDROID_HOME. Cada ejecución limpia genera una firma de prueba distinta salvo que se definan KEYSTORE y PASSWORD_FILE para una firma existente.

Licencia de la herramienta original MIT, Oldcircle (2026). Tablas derivadas de Wikipedia bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Créditos en el paquete original.
