# Objetivo: publicar el panel completo de SafeSite en Cloud Run

El entorno publicado debe conservar lo que ya se validó en local: cámara del visitante, QR, asistencia, detección de EPP, descarga de badges, laboratorio S9–S13, historial, alertas reales de WhatsApp e `INFO`. Se probará primero en `safesite-panel-pruebas`, con acceso restringido, sin reemplazar la demo Gradio `safesite-ui`.

| Área | Archivos previstos | Cambio |
|---|---|---|
| Cámara y panel | `src/safesite/panel.py` | Separar el origen del fotograma del procesamiento EPP/QR. Mantener OpenCV para el modo local y añadir cámara desde el navegador mediante `getUserMedia` y envío de fotogramas acotado. Aislar el estado de cada cámara para no mezclar QR, rachas ni incidentes. |
| Asistencia e historial | `src/safesite/asistencia.py`, `src/safesite/memoria.py` | Mantener CSV/JSONL en local y añadir almacenamiento persistente en nube para nómina, marcaciones e incidentes. Identificar las operaciones repetidas para que un reintento no duplique una marcación. |
| WhatsApp | `src/safesite/panel.py`, `src/safesite/actuarios.py`, `src/safesite/webhook_whatsapp.py` | Usar una cola persistente para no depender del hilo y la memoria del contenedor. Publicar el webhook por separado, mantener la validación de firma de Meta y leer el historial compartido para `INFO`. Cargar credenciales desde Secret Manager, no desde el contexto de build. |
| Empaquetado | Contenedor y publicador nuevos en `deploy/` | Incluir el checkpoint, los dos badges y el código del panel. Escuchar en `0.0.0.0:$PORT`, excluir `.env`, datos reales y archivos locales. Mantener separado el publicador de Gradio. |
| Verificación | `tests/` | Añadir pruebas de aislamiento, persistencia, reintentos y webhook, además de una prueba desde otro equipo con cámara y teléfono. |

## Orden de publicación

1. **Primera revisión privada:** cámara del navegador, EPP en el panel, QR, descarga y laboratorio. Validar con los badges de demostración, todavía sin notificaciones reales en la nube.
2. **Segunda revisión:** asistencia e historial persistentes. Validar entrada y salida del badge activo, rechazo del bloqueado y recuperación de datos tras reiniciar.
3. **Tercera revisión:** WhatsApp real y webhook con URL estable. Validar pausa/reanudación, alerta con foto entregada, asociación conservadora de credencial e `INFO` desde el teléfono. El panel queda privado; solo el webhook de Meta es público.

El criterio de cierre es completar el flujo desde otro equipo sin depender del PC local ni del túnel temporal. Este documento no cambia ni publica servicios.

## Abrir y verificar la primera revisión

La revisión de demostración está disponible sin inicio de sesión en <https://safesite-panel-pruebas-428834791978.us-central1.run.app>. Este permiso se aplica solo a la demo sin WhatsApp real, nómina real ni persistencia. El panel operativo se mantendrá privado.

La demo pública sirve `safesite-panel-pruebas-00003-chw`: mantiene la vista directa de la webcam y no reserva cupos de cámara para quienes solo consultan el panel.

Si se vuelve a restringir la demo, con Google Cloud CLI y una cuenta con permiso de invocar `safesite-panel-pruebas`, ejecuta desde **el equipo que usará la cámara**:

```powershell
gcloud auth login
gcloud run services proxy safesite-panel-pruebas --project=safesite-512105 --region=us-central1 --port=8081
```

Deja abierta la terminal y entra en <http://localhost:8081>. Aunque la dirección sea local, el proxy conecta el navegador con Cloud Run; el PC de desarrollo no participa.

1. En **Cámara**, activa la captura y concede el permiso. El video se muestra directamente desde el navegador; Cloud Run recibe fotogramas para analizarlos y devuelve solo las marcas. Las marcas pueden actualizarse más despacio que el video y desaparecen si dejan de corresponder a un fotograma reciente.
2. Descarga el PDF y presenta `BDG-007` y `BDG-008` por separado. El primero permite registrar una entrada de demostración; el otro no.
3. Abre **Laboratorio → Reproducir S9–S13**. Confirma que los cinco casos pasen.

En esta revisión el historial y las marcaciones son temporales por navegador; se pierden cuando vence la sesión o al reiniciar el contenedor. WhatsApp real está desactivado. No se copia la nómina local.

Para validar el contexto de construcción sin hacer cambios en Google Cloud:

```powershell
.venv\Scripts\python.exe deploy\cloudrun_panel.py --project safesite-512105
```

El publicador requiere `--publicar` y una cuenta de ejecución dedicada para construir o actualizar el servicio. Para conservar el acceso público de esta demo, añade `--demo-publica`; sin ese indicador, el servicio se despliega privado. No modifica `safesite-ui`.

Para ensayar el origen de cámara del navegador antes de usar la nube:

```powershell
.venv\Scripts\python.exe -m flask --app src.safesite.panel_nube:crear_app_nube run --port 8081
```

Abre <http://localhost:8081>. Este comando tampoco abre la cámara desde Python ni usa el registro de asistencia local para las sesiones web.

## WhatsApp en Cloud Run: piloto operativo

El publicador `deploy/cloudrun_whatsapp.py` valida un contexto sin credenciales si se ejecuta sin argumentos. Con `--publicar` prepara Secret Manager, Firestore y Cloud Tasks, y despliega **`safesite-operativo`** (privado) y **`safesite-webhook`** (público para los callbacks de Meta, con verificación de firma). No modifica `safesite-panel-pruebas` ni `safesite-ui`.

El panel operativo conserva solo nómina de demostración y la asistencia sigue siendo temporal. Firestore guarda los incidentes confirmados para `INFO` incluso si se pausa el envío. La cola aplica los límites globales, evita reenvíos ambiguos y no conserva la foto después de que el trabajador reclama el envío. El botón manual muestra **En cola**; eso no significa «entregado».

Cuando ambos servicios estén listos:

1. Consulta la URL del webhook con `gcloud run services describe safesite-webhook --project=safesite-512105 --region=us-central1 --format="value(status.url)"` y añade `/webhook`.
2. En una terminal privada, lee **solo el token de verificación de esta instancia** con `gcloud secrets versions access latest --secret=safesite-nube-webhook-verify-token --project=safesite-512105`. No lo pegues en chats ni capturas. En Meta Developers reemplaza el callback temporal por la nueva URL, usa este valor como token y comprueba la suscripción a `messages`. No hace falta cambiar el número ni el secreto de la app.
3. Para abrir el panel desde un navegador autorizado, ejecuta `gcloud run services proxy safesite-operativo --project=safesite-512105 --region=us-central1 --port=8082` y abre <http://localhost:8082>.
4. Desde el teléfono autorizado escribe `Hola` para abrir la ventana de 24 horas. Activa la cámara y usa **Dashboard → Enviar alerta ahora**, o activa el ícono de WhatsApp para avisos automáticos. Si quieres foto, prueba con un incumplimiento visible. Verifica la recepción en el teléfono; para las alertas automáticas, escribe `INFO` y comprueba el historial. Después de validar ambos recorridos en la nube puedes detener el túnel anterior.
