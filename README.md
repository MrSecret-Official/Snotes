# Snotes

Notas privadas de **Secret Studios** para Windows y Android. Aquí se publican las versiones firmadas; el código fuente
es privado.

Snotes guarda y entiende recetas, instrucciones, recibos, notas de voz y cualquier archivo: PDF, Word, hojas de
cálculo, presentaciones, Markdown, imágenes y audio. Todo vive en tu dispositivo: sin cuenta, sin anuncios y sin
telemetría.

## Qué hace

- **Encuentra lo que guardas.** Busca dentro del texto de las notas, de los documentos y de las fotos (el texto de las
  imágenes se lee en el propio dispositivo).
- **Ordena por ti.** Sugiere carpeta y datos útiles (fechas, importes, teléfonos, enlaces) y aprende de lo que
  aceptas o descartas, sin salir del dispositivo.
- **Recibe de otras apps.** En Android, «Compartir › Snotes»; en Windows, «Abrir con › Snotes» o «Enviar a ›
  Snotes».
- **Importa tus notas** de Google Keep, ColorNote, Evernote, Simplenote, Notas rápidas de Windows y carpetas de
  Markdown.
- **Bloqueo** con huella, cara, Windows Hello o PIN.
- **Compartir**: como texto o archivo con cualquier app, o en directo para escribir a la vez en una nota, cifrado de
  extremo a extremo.
- **Sincronización y respaldos**, solo si los activas: Google Drive, WebDAV o Nextcloud, tu propio servidor Snotes en
  una Raspberry Pi o una carpeta. Pueden ir cifrados de extremo a extremo.

## Instalar en Android

1. Abre la última versión en [Releases](https://github.com/MrSecret-Official/Snotes/releases/latest).
2. Descarga el `.apk` de tu teléfono:
   - `arm64-v8a`: casi todos los teléfonos actuales. Si dudas, este.
   - `armeabi-v7a`: teléfonos muy antiguos.
   - `x86_64`: emuladores y algunos Chromebook.
3. Ábrelo y, si Android lo pide, permite instalar apps desde esa fuente.

Todas las versiones van firmadas con la misma clave, así que se actualizan encima sin perder nada.

Huella SHA-256 del certificado de firma:

```text
5A:A9:6B:92:05:57:BC:43:58:5C:2D:A3:AA:73:C8:3B:5F:B0:29:ED:6E:7B:CE:5C:CA:9D:D0:6C:A3:5B:4C:FF
```

## Instalar en Windows

1. Descarga `Snotes-<versión>-windows-x64.zip` de la última versión.
2. Descomprímelo en una carpeta tuya (por ejemplo, `Documentos\Snotes`) y abre `Snotes.exe`.

Funciona en Windows 10 y 11 de 64 bits. El ejecutable aún no lleva firma de código: la primera vez, Windows puede
avisar con SmartScreen («Más información» › «Ejecutar de todas formas»). Antes, si quieres, comprueba el archivo con
el SHA-256 de `SHA256SUMS.txt`:

```powershell
Get-FileHash .\Snotes-1.0.0-windows-x64.zip -Algorithm SHA256
```

Para actualizar, descomprime la versión nueva encima de la anterior. Tus notas no están en esa carpeta, así que no se
tocan.

## Actualizaciones

Snotes puede avisarte cuando hay una versión nueva: Ajustes › Acerca de › «Buscar versiones nuevas», apagado de serie.
Solo pregunta a `api.github.com`, sin cuenta ni datos tuyos, y nunca descarga ni instala nada por su cuenta.

## Privacidad

Sin configurar nada, Snotes no se conecta a ningún sitio. Cada conexión posible (sincronizar, respaldar, compartir en
directo, buscar tu servidor en la red de casa o buscar versiones nuevas) empieza cuando tú la activas. Las fuentes y
los iconos van dentro de la app.

---

Desarrollado por MrSecret · © 2026 Secret Studios
