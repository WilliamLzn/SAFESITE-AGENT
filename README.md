![Estado](https://img.shields.io/badge/Estado-Fases_0_a_4_completadas-brightgreen?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.14-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)
![Ultralytics](https://img.shields.io/badge/Ultralytics-YOLOv8s-DD0031?style=for-the-badge&logo=ultralytics&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-5.0-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask&logoColor=white)
![WhatsApp](https://img.shields.io/badge/WhatsApp-Business_Cloud_API-25D366?style=for-the-badge&logo=whatsapp&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)

<h1 align="center">SAFESITE-AGENT</h1>

<p align="center">
  <strong>Agente inteligente de monitoreo de EPP (equipo de protección personal) en obra</strong><br/>
  Detección de incumplimientos con YOLOv8s, razonamiento temporal y alertas automáticas por WhatsApp<br/>
  <em>Proyecto de Inteligencia Artificial, Universidad Tecnológica de Bolivar</em>
</p>

---

## Índice

- [Que es SafeSite-Agent](#que-es-safesite-agent)
- [El problema](#el-problema)
- [Como funciona el agente](#como-funciona-el-agente)
- [Resultados medidos](#resultados-medidos)
- [El dataset y su analisis](#el-dataset-y-su-analisis)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Requisitos e instalacion](#requisitos-e-instalacion)
- [Como ejecutar el proyecto](#como-ejecutar-el-proyecto)
- [Pruebas y CI](#pruebas-y-ci)
- [Demo web y despliegue](#demo-web-y-despliegue)
- [Documentacion](#documentacion)
- [Referencias](#referencias)
- [Nota de transparencia](#nota-de-transparencia)

---

## Que es SafeSite-Agent

SafeSite-Agent es un agente que percibe continuamente el video de una obra de construccion (webcam o camara IP), razona sobre lo observado con confirmacion temporal y memoria anti-spam, y actua de forma autonoma avisando al supervisor de seguridad (HSE) por WhatsApp Business cuando detecta a un trabajador sin su equipo de proteccion personal: casco, gafas, guantes o botas.

Desde la teoria de agentes inteligentes se clasifica como un agente reactivo basado en modelos (model-based reflex agent) con componente de utilidad para priorizar alertas: su decision no depende solo del fotograma actual, sino de un estado interno (rachas por zona y clase, mas un cooldown) que distingue un evento aislado de un patron recurrente.

El ciclo completo del agente:

1. Percibir: YOLOv8s detecta personas, EPP presentes y faltas explicitas (clases `no_*`) en cada fotograma.
2. Razonar: una falta solo se confirma si aparece en 3 fotogramas seguidos (K=3). Las decisiones usan exclusivamente las clases de incumplimiento explicitas del detector.
3. Recordar: cada par (zona, clase) confirmado entra en un cooldown de 30 segundos para no repetir alertas; el canal de WhatsApp tiene ademas un tope global (minimo 60 segundos entre mensajes, maximo 20 por hora).
4. Actuar: un unico mensaje de WhatsApp con todas las faltas del momento y la foto anotada del incidente. El supervisor puede responder INFO y el agente le devuelve el detalle tecnico por el mismo chat.

---

## El problema

El incumplimiento en el uso de EPP es una de las principales causas de accidentalidad en construccion. La supervision manual tiene un limite claro: un supervisor no puede observar de forma simultanea y continua todos los puntos críticos de una obra.

| Limitacion de la supervision humana | Como lo aborda SafeSite-Agent |
|-------------------------------------|-------------------------------|
| Monitoreo discontinuo y limitado | Observacion continua del flujo de video |
| Tiempo de reaccion variable | Alerta automatica por WhatsApp en segundos |
| Criterio subjetivo y fatiga | Criterio estandarizado (confirmacion temporal K=3) |
| Dificultad para atender eventos simultaneos | Memoria por zona y clase, sin notificaciones duplicadas |

Entorno de operacion: obra de construccion (area piloto). Ambiente parcialmente observable, estocastico, secuencial, dinamico y continuo, gestionado por un agente unico.

---

## Como funciona el agente

### Percepcion

- Modelo: YOLOv8s entrenado por el proyecto (checkpoint de despliegue: `runs/safesite/tuned_v2_s/weights/best.pt`).
- Umbrales por clase: menos exigencia para las clases debiles. En el perfil de evaluacion, las faltas `no_*` se aceptan con confianza de 0.15 o mas, y el resto de clases con 0.35 o mas.
- Perfiles de operacion: el perfil `evaluacion` (umbral global 0.15) es el de las metricas validadas; el perfil `vivo` (por clase: no_helmet 0.18, no_goggle 0.18, no_gloves 0.25, no_boots 0.15, mas una regla de coherencia por persona) es el usado en sesiones reales con webcam para reducir falsas alarmas.

### Razonamiento temporal

- Una clase `no_*` vista en un fotograma inicia una racha. La racha se rompe si la clase desaparece.
- La falta se confirma al tercer fotograma consecutivo (K=3): es el momento exacto en que se dispara la alerta.
- Una racha ya confirmada no vuelve a alertar hasta que el cooldown lo permita.

### Memoria y anti-spam

- Cooldown por (zona, clase): 30 segundos minimo entre alertas del mismo tipo en la misma zona.
- Limites del canal de WhatsApp: minimo 60 segundos entre cualquier par de mensajes y tope de 20 mensajes por hora rodante.
- Historial persistente: todos los incidentes confirmados quedan en `runs/agente/historial_incidentes.jsonl`.

### Actuadores

- WhatsApp Business Cloud API (Meta): un mensaje consolidado con la lista de faltas y una foto anotada.
- Webhook conversacional: el supervisor responde INFO y recibe la metrica tecnica del incidente. El circuito completo (webhook, tunel HTTPS y auto-registro en Meta) arranca con un solo comando (`piloto.py`).
- Panel web en vivo (Flask + MJPEG): video anotado en tiempo real, tarjetas de EPP por clase, log de incidentes y botones para pausar WhatsApp o forzar una alerta.

Los dos flujos completos, mensaje por mensaje, estan en los diagramas de secuencia UML del repositorio: operacion normal y fallas del sensor y degradacion del canal.

---

## Resultados medidos

Todas las medidas de desempeño se pre-registraron antes de construir el agente. Corrida oficial (GPU local, 5 repeticiones, 14 de octubre de 2026):

| Medida | Que mide | Objetivo | Resultado |
|--------|----------|----------|-----------|
| M1 Recall de incidente | de las escenas con falta, en cuantas el agente alerta | 0.70 o mas | 0.964 val / 0.962 test |
| M2 Falsas alarmas | de las escenas sin falta, en cuantas alerta igual | 0.10 o menos | 0.035 val / 0.026 test |
| M3 Tiempo de notificacion | cuanto tarda en llegar el aviso | menos de 10 s | 2.99 s |
| M4 Cooldown anti-spam | que no repita la misma alerta en la ventana | 0 duplicados | S6 = 1 alerta, S7 = 2 |

Metricas historicas del agente a nivel de escena (perfil de evaluacion):

| Split | Escenas con falta | Escenas control | TP | FN | FP | TN | Accuracy | Precision | Recall (M1) | F1 |
|-------|-------------------|-----------------|----|----|----|----|----------|-----------|-------------|----|
| val | 28 | 115 | 27 | 1 | 4 | 111 | 0.965 | 0.871 | 0.964 | 0.915 |
| test | 26 | 114 | 25 | 1 | 3 | 111 | 0.971 | 0.893 | 0.962 | 0.926 |

Recuperacion de incumplimientos por clase de riesgo (simulacion de video con K=3):

| Clase de riesgo | Recall val | Recall test |
|-----------------|------------|-------------|
| no_helmet (sin casco) | 96.3 % | 83.3 % |
| no_goggle (sin gafas) | 44.0 % | 54.2 % |
| no_gloves (sin guantes) | 78.3 % | 65.2 % |
| no_boots (sin botas) | 0.0 % | 33.3 % |
| Cualquier falta en escena | 96.4 % | 96.2 % |

La idea central del proyecto: el detector falla mucho caja por caja en las clases debiles (`no_boots` y `no_goggle` tienen F1 casi nulo por el desbalance del dataset), pero el agente las confirma viendolas 3 frames seguidos y llega a un F1 de escena de 0.92. La metrica de escena no exige acertar la clase de la falta, por lo que no demuestra que la confirmacion temporal corrija las clases debiles.

Rendimiento: cerca de 31.5 ms por fotograma en GPU (RTX 4050), sobrado para el objetivo de alerta en menos de 10 segundos. En CPU el mismo pipeline tarda entre 0.5 y 0.9 s por fotograma.

---

## El dataset y su analisis

Dataset oficial Construction PPE de Ultralytics: 1,416 imágenes de obra con 11,521 cajas en 11 clases (persona, 5 EPP, 4 faltas `no_*` y una clase de ruido).

| Clase | Cajas | Clase | Cajas |
|-------|-------|-------|-------|
| Person | 2,245 | no_gloves | 556 |
| helmet | 1,734 | no_helmet | 485 |
| vest | 1,618 | no_goggle | 411 |
| boots | 1,597 | goggles | 518 |
| gloves | 1,445 | none | 797 |
| | | no_boots | 115 |

El analisis exploratorio (EDA) se hizo antes de construir el agente, con hallazgos que definieron el diseno:

- Integridad: etiquetas YOLO verificadas una por una contra los metadatos oficiales, sin una sola discrepancia (F1).
- Contaminacion de splits: el split original tenia 112 imagenes del test oficial dentro de train y no existia validacion. Se rehizo el split completo (`dataset_v2/`: train 1,130, val 143, test 140, todo etiquetado) antes de entrenar (F2, F3, F4).
- Desbalance severo: solo el 20.3 % de las imagenes de train muestra alguna falta `no_*`; `no_boots` tiene 115 cajas de 11,521 (1 %), por ser la clase mas dificil de detectar. De ahi salieron los umbrales por clase y la medicion por escena (F5).
- Regla de anidamiento descartada: buscar el casco dentro de la caja de la persona falla el 38.2 % de las veces, asi que las decisiones usan solo las clases `no_*` explicitas (F6).
- Objetos pequeños: la caja mediana ocupa el 1.85 % de la imagen, por lo que la resolucion de inferencia se mantiene en 640 px o mas (F7).

Los detalles completos estan en `Documentation/EDA_SAFESITE_DATASET.md` y las 6 figuras del analisis en `eda/figuras/`.

---

## Estructura del repositorio

```
SAFESITE-AGENT/
├── README.md
├── AGENTS.md
├── construction-ppe.ndjson
├── image_downloader.py
├── .env.example
├── requirements.txt
├── .github/
│   └── workflows/
│       └── tests.yml
├── dataset_v2/
│   ├── dataset.yaml
│   ├── images/
│   └── labels/
├── eda/
│   ├── 01_inspeccion_ndjson.py
│   ├── 02_analisis_etiquetas.py
│   ├── 03_analisis_imagenes.py
│   ├── 04_figuras.py
│   ├── 05_complementos.py
│   ├── 06_resplit_oficial.py
│   ├── 07_oversampling_dataset_v3.py
│   ├── figuras/
│   └── salidas/
├── safesite_dataset/
├── src/
│   ├── entrenamiento/
│   │   └── entrenar_baseline.py
│   └── safesite/
│       ├── agente.py
│       ├── percepccion.py
│       ├── razonamiento.py
│       ├── memoria.py
│       ├── actuarios.py
│       ├── config.py
│       ├── demo.py
│       ├── pruebas_medidas.py
│       ├── panel.py
│       ├── panel_nube.py
│       ├── piloto.py
│       ├── servidor_webhook.py
│       ├── prueba_whatsapp.py
│       ├── diagnostico_whatsapp.py
│       ├── webhook_whatsapp.py
│       ├── whatsapp_nube.py
│       ├── capturingo_banco.py
│       ├── banco_vivo.py
│       ├── attributo.py
│       ├── badge_reader.py
│       ├── asistencia.py
│       ├── huella.py
│       ├── benchmark_huella.py
│       ├── modelo_datos.sql
│       └── __init__.py
├── deploy/
│   ├── app.py
│   ├── Dockerfile
│   ├── Dockerfile.panel
│   ├── Dockerfile.whatsapp
│   ├── cloudrun_publicar.py
│   ├── cloudrun_panel.py
│   ├── cloudrun_whatsapp.py
│   ├── demo_publica.py
│   ├── sincronizar_space.py
│   ├── requirements.txt
│   ├── requirements-panel.txt
│   └── requirements-whatsapp.txt
├── tests/
│   └── *.py
├── badges/
│   └── badge_BDG-001.png ... badge_BDG-030.png
├── Documentation/
│   ├── BITACORA.md
│   ├── BITACORA_USO_IA.md
│   ├── VERIFICACION_LOCAL.md
│   ├── PLAN_DESPLIEGUE_CLOUD_RUN.md
│   ├── EDA_SAFESITE_DATASET.md
│   └── DIAGRAMAS_UML/
├── runs/
└── .venv/
```

---

## Requisitos e instalacion

Requisitos previos:

- Python 3.11 o superior (probado en 3.12 y 3.14).
- Git.
- Opcional: GPU NVIDIA para entrenamiento e inferencia acelerada (todo funciona en CPU, mas lento).
- Opcional: cuenta de WhatsApp Business Cloud API (Meta Developers) para alertas reales; sin credenciales el actuador funciona en modo DRY-RUN (construye y registra el mensaje, no lo envia).

Pasos de instalacion (PowerShell, Windows):

```powershell
# 1. clonar
git clone https://github.com/WilliamLzn/SAFESITE-AGENT.git
cd SAFESITE-AGENT

# 2. entorno virtual
python -m venv .venv
.venv\Scripts\activate

# 3. dependencias
pip install -r requirements.txt

# 4. credenciales de WhatsApp (opcional; sin esto corre en DRY-RUN)
Copy-Item .env.example .env
# editar .env con el token, phone_id, destinatario y credenciales de la app

# 5. verificar la instalacion (pruebas del nucleo, no necesita GPU)
python -m pytest tests -q
```

---

## Como ejecutar el proyecto

Todos los comandos se corren desde la raiz del repositorio. Con el entorno activado (`.venv\Scripts\activate`) basta `python -m ...`; aqui se muestra la forma completa con la ruta del venv.

**1. Demo del agente sobre el dataset** (simulacion de video con metricas de incidente; no necesita credenciales)

```powershell
.venv\Scripts\python.exe -m src.safesite.demo
```

**2. Suite de pruebas de la entrega** (medidas M1 a M4, 13 escenarios, logs descargables)

```powershell
.venv\Scripts\python.exe -m src.safesite.pruebas_medidas --device 0
```

**3. Panel web en vivo por webcam** (video anotado en http://localhost:5000)

```powershell
.venv\Scripts\python.exe -m src.safesite.panel --device 0
```

En Laboratorio puedes grabar la secuencia S9-S13, comparar K y probar la pausa entre alertas. En Camara puedes descargar dos badges de demostracion en una hoja A4.

**4. Bot de WhatsApp** (requiere webhook HTTPS configurado en Meta para recibir INFO)

```powershell
.venv\Scripts\python.exe -m src.safesite.webhook_whatsapp
```

**5. Diagnostico y prueba de WhatsApp** (solo `--enviar` envia un texto real)

```powershell
.venv\Scripts\python.exe -m src.safesite.diagnostico_whatsapp
.venv\Scripts\python.exe -m src.safesite.diagnostico_whatsapp --enviar
```

Consulta la guia de verificacion local (`Documentation/VERIFICACION_LOCAL.md`) para probar el telefono, configurar el webhook y grabar la secuencia.

**6. Entrenar un nuevo modelo** (el script no sobrescribe runs existentes: use un nombre nuevo)

```powershell
.venv\Scripts\python.exe src\entrenamiento\entrenar_baseline.py --name mi_run
# variante mas grande (la que produjo el modelo de despliegue):
.venv\Scripts\python.exe src\entrenamiento\entrenar_baseline.py --model yolov8s.pt --name mi_run_s
```

**7. Reproducir el EDA** (scripts de analisis y figuras)

```powershell
python eda\01_inspeccion_ndjson.py
python eda\02_analisis_etiquetas.py
python eda\03_analisis_imagenes.py
python eda\04_figuras.py
python eda\05_complementos.py
```

**8. Pruebas automaticas del nucleo**

```powershell
.venv\Scripts\python.exe -m pytest tests -q
```

Notas operativas:

- En Windows, el DataLoader de entrenamiento debe usar `workers=0` (riesgo de WinError 1455).
- Una sola sesion de agente a la vez sobre el repositorio.
- Para WhatsApp, si pasan mas de 24 horas sin actividad el supervisor debe escribir primero al numero de prueba (ventana de 24 horas de la API).

---

## Pruebas y CI

- Suite de desempeño (`src/safesite/pruebas_medidas.py`): las 4 medidas pre-registradas M1 a M4, con 13 escenarios (normales, límite y de falla) por 5 repeticiones, mas M1 y M2 sobre las 283 escenas de validación y test. Los logs de la corrida oficial quedan versionados en el repositorio en `runs/agente/pruebas/` y en `eda/salidas/pruebas_fase3/` (JSONL por fotograma, CSV, JSON y tabla Markdown de la corrida 20261014_170459).
- Pruebas del nucleo (`tests/`): pruebas que validan la logica del agente sin modelo ni dataset (confirmación K=3, rachas, umbrales por clase, coherencia, cooldown, contencion, re-anclaje de gafas, frames invalidos).
- Integracion continua (`.github/workflows/tests.yml`): GitHub Actions corre pytest en cada push y pull request.
- Ultima ejecución local de pruebas: 76 pruebas aprobadas, sin muestreo ni entrenamiento, sin semilla requerida.

---

## Demo web y despliegue

### Probar asistencia y nómina sin imprimir badges

Abre el [panel de demostración](https://safesite-panel-pruebas-428834791978.us-central1.run.app) y elige **Simular**, junto a **Cámara**.

1. Pulsa **Simular reconocimiento**. Se registra la entrada con una credencial activa elegida al azar. YOLO dibuja las detecciones de EPP sobre una de 12 fotos del conjunto oficial de test. La credencial es una asignación ficticia para el ejercicio.
2. Pulsa **Ver en el dashboard**. La tarjeta seleccionada muestra el estado **ADENTRO**, las horas de hoy y su valor estimado. **10 segundos reales = 1 hora simulada**, a **$15.000 COP/h**.
3. Vuelve a **Simular** y pulsa **Simular reconocimiento de salida**. Se conserva la misma foto y credencial. Consulta la tarjeta otra vez: ahora dice **AFUERA** y conserva el total de la jornada. Puedes repetir el ejercicio.

En la demo pública, las marcaciones pertenecen a la sesión de tu navegador. El panel local también ofrece el recorrido y usa su propio registro de asistencia de prueba.

La demo anterior de EPP en Google Cloud Run esta en: https://safesite-ui-428834791978.us-central1.run.app. Actualmente el enlace no está accesible, segun el estado comunicado por el equipo. Su reactivacion y la comprobacion de que incluya V2 están pendientes; no debe usarse como evidencia de disponibilidad actual. La ejecución local descrita arriba es la alternativa de demostracion.

El despliegue de la nueva versión del panel de pruebas esta documentado en `Documentation/PLAN_DESPLIEGUE_CLOUD_RUN.md`. La verificacion local de WhatsApp, laboratorio y badges esta en `Documentation/VERIFICACION_LOCAL.md`.

---

## Documentacion

- `Documentation/BITACORA.md`: registro de ejecuciones y resultados (mantener al dia).
- `Documentation/BITACORA_USO_IA.md`: registro del uso de herramientas de IA durante el desarrollo.
- `Documentation/EDA_SAFESITE_DATASET.md`: informe EDA (hallazgos F1-F10).
- `Documentation/VERIFICACION_LOCAL.md`: guia para probar el telefono, configurar el webhook y grabar la secuencia de pruebas.
- `Documentation/PLAN_DESPLIEGUE_CLOUD_RUN.md`: plan y pasos de despliegue en Google Cloud Run.
- `Documentation/DIAGRAMA_SECUENCIA_OPERACION_NORMAL.md`: UML de sesion de monitoreo con alerta confirmada.
- `Documentation/DIAGRAMA_SECUENCIA_FALLOS_Y_ALERTAS.md`: UML de fallas del sensor y degradación del canal.
- `Documentation/DESARROLLO_AGENTE.md`: seccion 9 completa con UML Mermaid.
- `Documentation/MATRIZ_DECISION.md`: comparacion de opciones de despliegue.
- `Documentation/TABLA_CAMBIOS.md`: registro de cambios del proyecto.
- `Documentation/ROADMAP_AGENTE.md`: plan de ejecución del agente (Fases 0-5).

---

## Referencias

- Resultados oficiales de la corrida de prueba: `eda/salidas/metricas_tuned_v2_s.json`, `eda/salidas/metricas_baseline_v1.json`, `eda/salidas/metricas_prueba_huella_1.json`.
- Logs y resumen de la suite de pruebas: `eda/salidas/pruebas_fase3/log_ejecucion_20261014_170459.jsonl`, `resultados_20261014_170459.csv`, `resultados_20261014_170459.json`.
- Banco de pruebas en vivo: `eda/salidas/banco_vivo_20261016_190345.json`, `eda/salidas/banco_vivo_20261016_191319.json`.
- Figuras del analisis exploratorio: `eda/figuras/fig1_clases.png` a `fig6_brillo.png`.
- Checkpoint de despliegue (P8): `runs/safesite/tuned_v2_s/weights/best.pt`.

---

## Nota de transparencia

El codigo fue supervisado y revisado por el equipo antes de incorporarse al repositorio. El uso de herramientas de IA queda registrado en `Documentation/BITACORA_USO_IA.md`. Los datos crudos en `safesite_dataset/` y `.ndjson` no se modificaron ni regeneraron sin confirmacion explicita. El archivo `.env` esta en `.gitignore` y nunca se sube al repositorio.
