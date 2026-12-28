# Geo Sleuth SV · Web móvil

[Abrir la versión actual en un Codespace privado](https://codespaces.new/zunosv/geo-sleuth-android) · [Volver a un entorno existente](https://github.com/codespaces)

## Desde el teléfono

1. Creá un entorno en la rama main. Si ya tenías uno con una versión anterior, usá uno nuevo o actualizá su copia y reinicialo. Mantené privado el puerto 8765. Si la web no se abre sola, entrá a Puertos y abrí el 8765 en el navegador.
2. Elegí una foto JPEG o PNG de hasta 24 MB. Si sabés la zona, agregala para filtrar resultados.
3. Seleccioná las comprobaciones que quieras y pulsá **Analizar con Geo Sleuth**. El informe puede tardar varios minutos. Para conservarlo, descargalo antes de borrar el resultado.
4. Detené el Codespace cuando termines. GitHub proporciona el servidor y puede aplicar cuotas o cargos. También se puede ejecutar en Linux con Python 3.11+, venv, curl, unzip y bash mediante `bash iniciar.sh`. El servicio escucha en http://127.0.0.1:8765.

## Análisis directo

El servidor ejecuta las herramientas de [Oldcircle/geo-sleuth](https://github.com/Oldcircle/geo-sleuth/tree/4f62919e0df45241148ccdd681bf51521a644534) con reglas en web/engine.py. No pide una cuenta de IA ni claves. La carpeta original incluye 27 scripts. La interfaz automatiza una parte del flujo.

- intake.py y sus dependencias extraen EXIF, recortes y texto con OCR. La búsqueda inversa solo se solicita con la casilla correspondiente.
- clues.py interpreta prefijos telefónicos. poi.py consulta nombres de lugares en OpenStreetMap. geo.py agrupa coincidencias cercanas y board.py clasifica candidatos. La zona ingresada por sí sola no confirma un lugar.
- Si hay candidatos y se activa la comparación, gsv.py busca panoramas, match.py ordena las vistas disponibles con DINOv2 y SIFT, tiles.py obtiene una referencia satelital y terrain.py consulta la elevación. La descarga inicial de modelos en el servidor puede ocupar varios GB. La imagen satelital sirve para revisión manual.
- La confianza es orientativa. Una escena sin GPS, nombres, resultados de búsqueda ni zona conocida puede quedar sin localizar. Las coordenadas de un sitio buscado no identifican necesariamente el punto de la cámara. El método no reproduce todo el razonamiento abierto del agente del proyecto original.

## Datos

La foto llega al entorno de GitHub. Con las consultas activas, los nombres leídos y la zona se pueden enviar a OpenStreetMap. Las comparaciones usan coordenadas en Google y AWS. La búsqueda inversa permite compartir copias con Baidu y Yandex. Abrir mapas comparte coordenadas con el proveedor elegido. Usá imágenes autorizadas. El servidor borra la carpeta temporal al terminar y conserva el resultado en memoria hasta borrarlo o reiniciar. Los proveedores externos tienen sus propias políticas.

## Android y pruebas

La APK 1.1 lee GPS y prefijos localmente y permite abrir la web en el navegador. Seleccioná la foto dentro de la web para investigar. Cada compilación limpia usa una firma de prueba nueva salvo que se definan KEYSTORE y PASSWORD_FILE. Para instalar una APK de otra firma puede hacer falta desinstalar la anterior. GitHub Actions compila y verifica la APK, prueba el procesamiento inicial con una foto del repositorio y ejecuta pruebas de clasificación y manejo de errores.

prepare.py verifica el SHA-256 del paquete original. Licencia MIT de Oldcircle (2026) y tablas de Wikipedia bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Los créditos están en el paquete.
