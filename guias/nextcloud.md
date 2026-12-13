# Conectar Snotes con Nextcloud

Nextcloud es un programa para guardar archivos en un servidor, parecido a Google Drive o Dropbox, pero que puede ser
tuyo. Puedes tenerlo montado en tu casa o contratarlo a un proveedor que te lo gestiona. Snotes se conecta a
Nextcloud con WebDAV, el idioma estándar que Nextcloud ya habla, así que no hay que instalar nada en el servidor.

Esta guía sirve igual para un Nextcloud propio que para uno de un proveedor. También vale para ownCloud, que funciona
de forma muy parecida.

Si no sabes qué es sincronizar o el cifrado de extremo a extremo, mira primero [el índice de las guías](README.md).

## Antes de empezar

Necesitas:

- la dirección de tu Nextcloud, la que escribes en el navegador para entrar, por ejemplo `https://nube.ejemplo.es`;
- tu usuario y tu contraseña de Nextcloud;
- espacio libre suficiente para tus notas y sus archivos adjuntos.

Lo que no tendrás con Nextcloud: «Compartir en directo» (escribir en una nota a la vez con otras personas) solo
funciona con el servidor Snotes. Sincronizar y respaldar funciona igual de bien.

Si todavía no tienes Nextcloud y lo quieres solo para Snotes, el [servidor Snotes](raspberry-pi.md) es mucho más
sencillo de montar.

## 1. Encontrar la dirección WebDAV exacta

Snotes no usa la dirección con la que entras en el navegador, sino la dirección WebDAV de tus archivos. Tiene esta
forma:

```text
https://nube.ejemplo.es/remote.php/dav/files/USUARIO/
```

- `https://nube.ejemplo.es` es la dirección de tu Nextcloud.
- `/remote.php/dav/files/` se escribe tal cual.
- `USUARIO` es tu identificador de usuario en Nextcloud. Ojo: no siempre es el nombre con el que entras. Si entras con
  tu correo, o tu proveedor usa otro sistema de acceso, el identificador puede ser distinto.
- La barra `/` del final también va.

La forma más segura de obtenerla es copiarla del propio Nextcloud:

1. Entra en tu Nextcloud desde el navegador.
2. Abre la aplicación «Archivos».
3. Abajo a la izquierda, abre los ajustes de Archivos (suele ser un engranaje o un enlace con la palabra «Ajustes» o
   «Configuración»).
4. Busca el apartado «WebDAV». Ahí aparece tu dirección WebDAV completa, con un botón para copiarla.
5. Cópiala y guárdala a mano: la pegarás en Snotes.

Si tu proveedor te dio otra dirección WebDAV distinta, usa la suya. En Nextcloud también funciona la dirección
antigua, que termina en `/remote.php/webdav/`; la recomendada es la de `/remote.php/dav/files/USUARIO/`.

## 2. Crear una contraseña de aplicación

Una **contraseña de aplicación** es una contraseña extra, solo para Snotes. Ventajas:

- no escribes tu contraseña principal de Nextcloud en ningún dispositivo;
- si pierdes el móvil, borras solo esa contraseña y el resto de tu cuenta sigue segura;
- es **obligatoria si tienes activada la doble verificación** (un código del móvil además de la contraseña). Con la
  doble verificación, tu contraseña normal no funciona en Snotes y verás un error de acceso denegado.

Para crearla:

1. En tu Nextcloud, desde el navegador, pulsa tu foto o tu inicial, arriba a la derecha.
2. Entra en la configuración personal.
3. En el menú de la izquierda, entra en «Seguridad».
4. Baja hasta el apartado de dispositivos y sesiones.
5. En el campo del nombre de la aplicación, escribe `Snotes` (y, si quieres, el dispositivo: `Snotes móvil`).
6. Pulsa el botón para crear una contraseña de aplicación nueva.
7. Nextcloud te mostrará un **nombre de usuario** y una **contraseña**. Cópialos los dos. La contraseña solo se
   muestra esta vez: si cierras sin copiarla, tendrás que crear otra.

Te recomendamos crear una contraseña de aplicación distinta para cada dispositivo. Así puedes quitarle el acceso a uno
sin tocar los demás.

Si tu proveedor no ofrece contraseñas de aplicación y no tienes la doble verificación, puedes usar tu contraseña normal,
aunque es menos seguro.

## 3. Conectar Snotes

1. Abre Snotes.
2. Entra en «Ajustes». En el móvil está en la barra de abajo; en el ordenador, en el engranaje de la barra lateral.
3. Entra en «Sincronización».
4. En el grupo «Conexiones», en la fila «Servidor», pulsa «Configurar» (o «Editar», si ya tenía datos).
5. Se abre el grupo «Servidor». No uses «Buscar»: sirve solo para el servidor Snotes de tu casa.
6. En «Dirección», pega la dirección WebDAV del paso 1, por ejemplo:

   ```text
   https://nube.ejemplo.es/remote.php/dav/files/ana/
   ```

7. En «Usuario», escribe el nombre de usuario que te mostró Nextcloud al crear la contraseña de aplicación.
8. En «Contraseña», pega la contraseña de aplicación. Se guarda solo en este dispositivo.
9. Baja hasta «Cifrado de extremo a extremo». En el campo de «Frase de cifrado», escribe una frase larga que recuerdes
   y pulsa «Guardar». Verás «Frase guardada en este dispositivo». Apúntala en un lugar seguro.
10. Sube hasta «Dónde se sincroniza» y activa el interruptor de «Servidor».
11. Comprueba que «Cifrar antes de enviar» está activado.
12. En el grupo «Estado», pulsa «Sincronizar ahora».
13. Cuando termine, verás «Última sincronización:» con la fecha y la hora.

En tu Nextcloud, en «Archivos», aparecerá una carpeta nueva llamada `Snotes`. Snotes la crea solo, dentro de la
dirección que escribiste. Con el cifrado activado, lo que hay dentro no se puede leer.

En el resto de tus dispositivos, repite el paso 3 con la misma dirección y la misma frase de cifrado (y, si quieres,
con su propia contraseña de aplicación).

## 4. Respaldos en Nextcloud

1. En Snotes, entra en «Ajustes › Respaldos».
2. Activa «Hacer respaldos».
3. En «Destino», elige «WebDAV, Nextcloud o Raspberry Pi».
4. Activa «Cifrar los respaldos».
5. Pulsa «Hacer un respaldo».

Los respaldos quedan en tu Nextcloud, dentro de `Snotes/backups`.

## Cuidado con la carpeta Snotes

- **No muevas, renombres ni edites** nada dentro de la carpeta `Snotes` desde Nextcloud. Snotes lo interpretaría como
  cambios y podría borrar notas en tus dispositivos.
- **No la compartas** con otras personas desde Nextcloud. Si quieres compartir notas, usa las opciones de compartir de
  Snotes.
- **No la metas en una carpeta con el cifrado de extremo a extremo de Nextcloud.** Esas carpetas no se pueden usar por
  WebDAV. Usa el cifrado de Snotes, que protege lo mismo.
- **La papelera y las versiones de Nextcloud** guardan copias de lo que se borra o se cambia durante un tiempo. Si
  activas el cifrado de Snotes cuando ya tenías notas sincronizadas sin cifrar, esas copias antiguas sin cifrar pueden
  seguir en la papelera o en las versiones. Vacíalas desde Nextcloud si te preocupa.

## Privacidad

- **Sin cifrado de extremo a extremo**: quien administra el Nextcloud (tu proveedor, o quien gestione el servidor)
  puede leer tus notas y tus archivos. El «cifrado en el servidor» de Nextcloud, si tu proveedor lo tiene, no lo
  impide: el propio servidor tiene la clave.
- **Con el cifrado de Snotes**: el proveedor solo ve datos ilegibles. Sigue viendo cuántos elementos hay, cuánto ocupan
  y cuándo cambian, y la dirección IP desde la que te conectas.
- **Usa siempre `https://`**. Snotes no acepta `http://` fuera de tu red de casa: la contraseña y tus notas viajarían
  sin proteger.
- **Snotes no sigue redirecciones.** Si tu Nextcloud manda a otra dirección, Snotes no envía tu contraseña allí: te
  avisa y te dice la dirección nueva para que la escribas tú, si es la tuya.

## Si algo falla

| Lo que ves | Qué hacer |
| --- | --- |
| «…acceso denegado. Revisa el usuario, la contraseña o vuelve a conectar.» | Revisa el usuario y la contraseña. Si tienes doble verificación, usa una contraseña de aplicación. Comprueba que el `USUARIO` de la dirección es tu identificador real (cópialo de los ajustes de Archivos). |
| «…el servidor redirige a otra dirección (…)…» | La dirección no es exacta. Suele faltar la barra final, o escribiste `http://` en lugar de `https://`. Escribe la dirección que aparece entre paréntesis si es la de tu Nextcloud. |
| «…no existe.» | Hay un error en la dirección: revisa `/remote.php/dav/files/USUARIO/` letra a letra. |
| «…respuesta inesperada del servidor (…).» | Probablemente has escrito la dirección del navegador. Usa la dirección WebDAV del paso 1. |
| «…no queda espacio en el almacenamiento remoto.» | Tu cuota de Nextcloud está llena. Libera espacio, vacía la papelera de Nextcloud o amplía tu plan. |
| «El servidor no responde. Prueba de nuevo más tarde.» | Tu Nextcloud va lento o está caído. Si te equivocaste varias veces con la contraseña, Nextcloud frena los intentos durante un rato como protección: espera y vuelve a probar. |
| «No se pudo establecer una conexión segura (certificado no válido).» | El certificado HTTPS de tu Nextcloud ha caducado o no es válido. Avisa a quien lo gestiona. |

Más soluciones en [Problemas frecuentes](problemas.md).

---

Desarrollado por MrSecret · © 2026 Secret Studios
