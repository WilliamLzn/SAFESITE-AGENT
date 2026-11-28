# Verificación local antes de publicar

Ejecuta los comandos desde la raíz del repositorio en PowerShell.

## Recibir una notificación en el teléfono

```powershell
.venv\Scripts\python.exe -m src.safesite.diagnostico_whatsapp
```

Comprueba el acceso al teléfono emisor en Meta y, si están configurados `WHATSAPP_APP_ID` y `WHATSAPP_WABA_ID`, consulta la suscripción de la app. No envía mensajes.

Desde el celular configurado en `WHATSAPP_DESTINATARIO`, escribe `Hola` al número emisor de prueba para abrir la ventana de 24 horas. Luego ejecuta:

```powershell
.venv\Scripts\python.exe -m src.safesite.diagnostico_whatsapp --enviar
```

Se envía un solo texto de prueba, sin cámara ni modelo. Comprueba que llegue al teléfono: «Meta aceptó el envío» no significa «entregado». Si Meta devuelve el código **190**, revisa el token en **WhatsApp → Configuración de la API** de Meta Developers. Si usas un número emisor de prueba, comprueba que el destinatario esté añadido y verificado. Si el webhook registra **131047**, vuelve a escribir al número emisor antes de reintentar.

Para verificar una alerta del panel, arráncalo con `--con-whatsapp` y usa **Dashboard → Enviar alerta ahora** con una escena de prueba. El laboratorio nunca envía mensajes reales.

Para probar la asociación con una credencial, muestra un único badge activo y una sola persona detectada. Mantén el QR legible y la falta de EPP dentro de la caja de la persona en el fotograma. La alerta solo incluye el nombre si existe en la columna `nombre` de `data/nomina/empleados.csv`; si no, muestra el ID de empleado y el badge. El QR identifica la credencial observada, no verifica la identidad del portador. Sin evidencia suficiente, la alerta sale sin asociar un nombre. `INFO` informa sobre el último incidente confirmado registrado, no sobre una revisión manual.

## Verificar el bot `INFO` y los estados de entrega

1. Revisa que `.env` tenga `WHATSAPP_APP_SECRET` y agrega un `WEBHOOK_VERIFY_TOKEN` aleatorio si falta. No compartas ninguno de esos valores.
2. Arranca el webhook local y déjalo abierto:

   ```powershell
   .venv\Scripts\python.exe -m src.safesite.webhook_whatsapp
   ```

3. Si no tienes una URL HTTPS estable que apunte al puerto 8000, abre otra terminal y ejecuta:

   ```powershell
   cloudflared tunnel --url http://127.0.0.1:8000
   ```

4. En **Meta Developers → tu app → WhatsApp → Configuración → Webhook**, guarda la URL HTTPS del túnel seguida de `/webhook`, introduce el mismo token de verificación y confirma que el campo `messages` esté suscrito. Si el callback ya apunta al webhook activo, no hace falta editarlo. Un túnel temporal nuevo cambia la URL. No apuntes el túnel al panel de cámara (puerto 5000).
5. Envía `INFO` desde el celular configurado. Debe llegar el último incidente o una respuesta indicando que no hay historial. Vuelve a ejecutar la prueba de envío y comprueba en la consola del webhook `delivered` o `read`, o `failed` con su código.

## Grabar las fallas del laboratorio

```powershell
.venv\Scripts\python.exe -m src.safesite.panel --device 0
```

En [localhost:5000](http://localhost:5000), abre **Laboratorio → Reproducir S9–S13**. El monitor reproduce la entrada y los pasos registrados después de ejecutar cada caso; no es la webcam. También puedes avanzar de a un caso o repetir uno concreto. Deja visible el resumen final. S9 pasa el fotograma negro por YOLO; las demás pruebas inyectan la falla en una instancia separada. En S12 el incidente se escribe y se lee de un historial temporal, no del log operativo. En S13 solo se rechaza el arranque aislado. La grabación de esta secuencia muestra una ejecución por escenario. El número de fotogramas seguidos que confirma una falta (K) y el cooldown S6/S7 se pueden probar por separado.

En **Cámara → Descargar 2 badges QR (PDF)**, imprime al 100 %. La hoja A4 contiene las tarjetas originales `BDG-007` (activa) y `BDG-008` (bloqueada), sin el marco oscuro.
