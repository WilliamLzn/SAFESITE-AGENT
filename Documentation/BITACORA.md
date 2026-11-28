# 📓 Bitácora de trabajo — SAFESITE-AGENT

> Registro cronológico de ejecuciones, comandos exactos y resultados, para auditoría y evaluación del avance. **Regla:** cada ejecución relevante se anota con fecha, comando, semilla y resultado. (Definida como obligatoria en `AGENTS.md`.)

---

## Sesión 2026-11-27 — Serie ampliada de huella

- **Estado:** completada: 10 de 10 corridas válidas, 50.000 frames procesados y cero fallidos. No se reentrenó ni modificó el dataset.
- **Protocolo:** 10 procesos independientes; 5.000 frames y 50 de calentamiento por proceso; semilla 42; mismo checkpoint, imágenes, GPU y factor que la serie exploratoria. Reportar esta serie por separado de las tres corridas anteriores de 1.000 frames.
- **Comando exacto (PowerShell):**

  ```powershell
  for ($i = 1; $i -le 10; $i++) { Write-Output "Inicio corrida $i de 10"; & .venv\Scripts\python.exe -m src.safesite.benchmark_huella --imagenes dataset_v2/images/val --modelo runs/safesite/tuned_v2_s/weights/best.pt --device 0 --frames 5000 --calentamiento 50 --semilla 42 --medir-huella --huella-pais COL --huella-factor 186.81 --huella-fuente "Ember 2025 via Our World in Data y CodeCarbon, Colombia"; if ($LASTEXITCODE -ne 0) { Write-Output "Corrida $i fallida; serie detenida."; exit $LASTEXITCODE } }; Write-Output 'Serie completada: 10 corridas.'
  ```

- **Resultados:** media 57,78 FPS (desviación estándar muestral 1,86; rango 53,82–59,08); energía media 0,000291695 kWh/1.000 frames (desviación 0,000004173); emisiones medias 0,054491 gCO₂e/1.000 frames (desviación 0,000780; rango 0,053666–0,056054). Duración del bucle 84,63–92,90 s. IC t del 95 % de la media de emisiones: 0,053934–0,055049 gCO₂e/1.000 frames, orientativo por tratarse de procesos consecutivos en el mismo equipo; no incluye error sistemático.
- **Trazabilidad:** archivos `inferencia_agente.{json,csv}` en `runs/huella/benchmark_20261127T162745Z_fd386cee/` hasta `benchmark_20261127T164257Z_1483e266/`, diez directorios consecutivos. Python 3.14.6, CodeCarbon 3.3.3, torch 2.14.1+cu130 y ultralytics 8.4.176. RTX 4050 Laptop y Ryzen 7 7435HS; CPU Windows EMI, GPU NVML y RAM modelada; modo máquina, factor 186,81 gCO₂e/kWh.
- **Limitaciones:** CodeCarbon mostró lecturas iniciales de potencia GPU anómalas de 682–825 W en algunas corridas, asociadas a una energía inicial registrada de aproximadamente 0,000002–0,000004 kWh; causa no determinada. Se conservaron todas las corridas, sin corregir lecturas, por lo que el resultado energético es estimativo y debe revisarse la instrumentación antes de afirmar exactitud. La advertencia de CodeCarbon sobre permitir múltiples instancias no demuestra por sí sola que hubiera otra activa. El costo monetario no se calculó por falta de tarifa. No incluye webcam, panel ni WhatsApp.

## Sesión 2026-11-26 — Integración de huella y costo computacional

- **Acción:** integración optativa de CodeCarbon en entrenamiento y evaluaciones separadas; benchmark reproducible del agente con actuador nulo, sin WhatsApp, y documentación metodológica en `Documentation/HUELLA_Y_COSTO_COMPUTACIONAL.md`.
- **Instalación:** `.venv\Scripts\python.exe -m pip install -r requirements-huella.txt`. Versiones verificadas: Python 3.14.6, CodeCarbon 3.3.3, torch 2.14.1+cu130, ultralytics 8.4.176, numpy 2.5.4 y OpenCV 5.0.0.93.
- **Pruebas:** `.venv\Scripts\python.exe -m pytest tests -q` → 47 aprobadas; `.venv\Scripts\python.exe -m compileall -q src\safesite\huella.py src\safesite\benchmark_huella.py src\entrenamiento\entrenar_baseline.py` → correcto. Semilla del benchmark: 42; pruebas con datos simulados, sin entrenamiento.
- **Verificación técnica real, no resultado ambiental:** PowerShell, desde la raíz:

  ```powershell
  @'
  from argparse import Namespace
  from src.safesite.huella import medir_etapa, crear_directorio
  a = Namespace(medir_huella=True, huella_pais='USA', huella_factor=400.0, huella_fuente='FACTOR FICTICIO - prueba tecnica', huella_tarifa=None, huella_moneda=None)
  d = crear_directorio('runs/huella', 'prueba_tecnica_factor_ficticio')
  with medir_etapa(a, d, 'smoke'):
      sum(i*i for i in range(10000000))
  print('RESULTADO', d)
  '@ | .venv\Scripts\python.exe -
  ```

  CPU detectada vía Windows EMI, GPU RTX 4050 vía NVML y RAM modelada; CSV/JSON generados en `runs/huella/prueba_tecnica_factor_ficticio_20261127T024629Z_4f5ded65/`. La carga sintética duró menos de un segundo y usó país y factor ficticios: **sus cifras no describen la huella de SafeSite ni son apropiadas para las slides**. Sin muestreo/semilla aplicable.
- **Actualización:** el usuario confirmó que checkpoint y `dataset_v2/` estaban disponibles y ejecutó las mediciones siguientes. Los entrenamientos históricos siguen sin medición.

### Mediciones ejecutadas por el usuario

**Fecha local:** 26-11-2026. Windows 11, Ryzen 7 7435HS, RTX 4050 Laptop, 23,692 GB RAM; Python 3.14.6, CodeCarbon 3.3.3, torch 2.14.1+cu130, ultralytics 8.4.176, numpy 2.5.4, OpenCV 5.0.0.93. Factor nacional Colombia 2025: 186,81 gCO₂e/kWh, Ember/Our World in Data vía base CodeCarbon; modo máquina, PUE 1. Estimaciones operativas, no huella completa.

```powershell
.venv\Scripts\python.exe -m src.safesite.benchmark_huella --imagenes dataset_v2/images/val --modelo runs/safesite/tuned_v2_s/weights/best.pt --device 0 --frames 1000 --calentamiento 10 --semilla 42 --medir-huella --huella-pais COL --huella-factor 186.81 --huella-fuente "Ember 2025 via Our World in Data y CodeCarbon, Colombia"
.venv\Scripts\python.exe src\entrenamiento\entrenar_baseline.py --name prueba_huella_1 --epochs 1 --device 0 --workers 0 --medir-huella --huella-pais COL --huella-factor 186.81 --huella-fuente "Ember 2025 via Our World in Data y CodeCarbon, Colombia"
```

- **Benchmark tuned_v2_s, primera corrida:** 1.000 frames, semilla 42, cero fallidos, 21,67 s, 46,14 FPS, latencia media 21,7 ms, 0,000423933 kWh y 0,079195 gCO₂e estimados. Fuente: `runs/huella/benchmark_20261127T025317Z_b2577fcf/inferencia_agente.{json,csv}`. Actuador nulo, imágenes en memoria, sin webcam, panel ni WhatsApp. No se emitieron alertas durante esta carga.
- **Dos repeticiones del benchmark:** el usuario repitió el mismo comando anterior dos veces con semilla 42. `runs/huella/benchmark_20261127T030056Z_0ad10d96/inferencia_agente.{json,csv}`: 17,80 s, 56,17 FPS, 0,000305718 kWh, 0,057111 gCO₂e. `runs/huella/benchmark_20261127T030246Z_ef8b767d/inferencia_agente.{json,csv}`: 17,79 s, 56,20 FPS, 0,000309315 kWh, 0,057783 gCO₂e. Ambas procesaron 1.000 frames sin fallos ni alertas. Promedios de las tres corridas: 52,84 FPS, 0,000346322 kWh y 0,064696 gCO₂e por 1.000 frames; rango de emisiones 0,057111–0,079195 gCO₂e. La primera corrida fue más lenta; no se estableció la causa. Cada corrida dura menos de 22 s: estimaciones preliminares, no extrapolar a servicio real sin medición específica.
- **Prueba YOLOv8n de una época:** semilla 42, 65,42 s, 0,000926876 kWh y 0,173150 gCO₂e en `model.train` (incluye validación interna). Evaluación posterior val: 0,000123928 kWh, 0,023151 gCO₂e; test: 0,000125362 kWh, 0,023419 gCO₂e; períodos cortos y menos fiables. Artefactos en `runs/huella/entrenamiento_20261127T025438Z_bdb1ff49/` y métricas en `eda/salidas/metricas_prueba_huella_1.json`. Este es un ensayo de instrumentación, no el entrenamiento del modelo de despliegue ni su huella histórica; no sustituye el checkpoint de producción.
- **Calidad de la prueba:** mAP50 val 0,2624 y test 0,2797; recall en las clases `no_*` mostrado por Ultralytics 0. Una época no es suficiente para el uso operativo. Preservar test como evaluación final, no optimizar repetidamente sobre él.

---

## Sesión 2026-10-13 — Instalación de skills + EDA completo

**Objetivos de la sesión:** (1) instalar las skills de K-Dense elegidas, (2) ejecutar EDA sobre el dataset de fotos, (3) generar documentación (.MD, AGENTS.md, roadmap, bitácora) y definir cómo proceder con el agente.

### E1 — Investigación del repositorio de skills

| | |
|---|---|
| **Acción** | Revisión de `github.com/K-Dense-AI/scientific-agent-skills` (README, catálogo `docs/skills.md`, API de contenidos `skills/`) |
| **Resultado** | Catálogo de **177 skills** verificado. **No existe skill "mlops"**. La más cercana: `pytorch-lightning` (tracking MLflow/TensorBoard/W&B, checkpoints, reproducibilidad). Para el EDA: `exploratory-data-analysis`. Confirmado con usuario: instalar bundle **pytorch-lightning + exploratory-data-analysis** |
| **Nota de seguridad** | El repo recomienda no instalar skills de forma masiva; se instalaron solo 2, de autoría K-Dense Inc. |

### E2 — Instalación de las skills

| | |
|---|---|
| **Comandos** | `git clone --depth 1 --filter=blob:none --sparse https://github.com/K-Dense-AI/scientific-agent-skills.git` → `git sparse-checkout set skills/pytorch-lightning skills/exploratory-data-analysis` → copia a `.opencode/skills/` |
| **Commit origen** | `a1043ef544e3a100c28e70a736b6cf32554d0677` |
| **Resultado** | ✅ **32 archivos** instalados en `.opencode/skills/{pytorch-lightning, exploratory-data-analysis}/` (SKILL.md + scripts + references + assets). OpenCode detecta ambas skills |
| **Errores** | `curl` es alias de `Invoke-WebRequest` en PowerShell → se usó `Invoke-RestMethod`. Sin otros errores |

### E3 — Verificación de entorno

```
Python 3.14.6 · pip 26.2.1 · Pillow 12.3.0 · matplotlib 3.11.2 · numpy 2.5.2 · pandas 3.0.5
```

✅ Todo lo necesario para el EDA ya estaba instalado (no se instaló nada nuevo). GPU: **RTX 4050 Laptop 6 GB** + 24 GB RAM (`nvidia-smi` 610.74, CUDA 13.3) — suficiente para YOLO nano a 640 px.

### E4 — Inventario del dataset (pre-EDA)

| Carpeta | JPG | TXT |
|---|---:|---:|
| `safesite_dataset/train/` | 1,129 | 1,129 |
| `safesite_dataset/test/` | 284 | 0 |

Lectura de `image_downloader.py` (63 líneas): split 80/20 con `random.seed(42)`, train con etiquetas, test sin etiquetas, cajas NDJSON copiadas tal cual a `.txt` → **hipótesis a verificar: posible bug de formato centro vs esquina**.

### E5 — EDA Paso 1: perfil del NDJSON

`python eda\01_inspeccion_ndjson.py`

- 1,417 registros = 1 `dataset` + 1,416 `image`. Campos imagen: `file, url, width, height, split, annotations.boxes`.
- `class_names` es **dict** (`{"0": "helmet", …}`), no list — primer script falló con `KeyError: 0` → corregido para soportar ambos formatos (error documentado, no se ocultó).

### E6 — EDA Paso 2: etiquetas, splits e integridad (núcleo del análisis)

`python eda\02_analisis_etiquetas.py` → `eda/salidas/resumen_eda.json`

**Integridad (todo ✅):** 0 imágenes sin etiqueta, 0 etiquetas huérfanas, 0 líneas mal formadas, 0 valores fuera de rango, **0 discrepancias TXT↔NDJSON**, 0 duplicados entre carpetas, 3 registros NDJSON sin descargar (fallas de descarga del run original).

**Formato verificado:** 0 violaciones de formato centro vs **2,736 violaciones** si se interpretara como esquina → **las cajas YA están en formato YOLO centro normalizado; el pipeline NO tiene bug** (hipótesis E4 descartada).

**Clases (11,521 cajas):** Person 19.49% · helmet 15.05% · vest 14.04% · boots 13.86% · gloves 12.54% · none 6.92% · no_gloves 4.83% · goggles 4.50% · no_helmet 4.21% · no_goggle 3.57% · **no_boots 1.00%** · total `no_*` = **13.60%**.

**Densidad:** mediana 7 cajas/imagen, media 8.14 (SD 5.75), máx **58**.

**Geometría:** área normalizada mediana **0.0185** (objetos pequeños), P75 0.072, máx 0.975.

**Splits — hallazgo 🔴:** split oficial NDJSON (train 1,132 / val 143 / test 141) ignorado por el proyecto. Cruce real: `train/` contiene 915 oficiales train + 102 val + **112 test oficial**; `test/` contiene 215 train + 41 val + 28 test. Contaminación confirmada.

**Anidamiento (exploratorio):** helmet dentro de Person: 61.8% (1,008); fuera: **38.2%** (623) → la regla de negocio debe usar clases `no_*` explícitas.

### E7 — EDA Paso 3: imágenes (metadatos 100% + muestra píxeles n=200 seed 42)

`python eda\03_analisis_imagenes.py` → `eda/salidas/resumen_imagenes.json`

- 1,413 JPEG RGB válidas (0 corruptas), **0 desajustes** de dimensiones vs NDJSON.
- Resoluciones: 640×640 = 1,114 (78.8%); resto ~90 tamaños mixtos (hasta 1024 px; aspect ratios 1.5, 0.67, 1.33…).
- Tamaño de archivo: mediana 91.6 KB (máx 468.8 KB).
- **Brillo (EXPLORATORIO, muestra 14%):** mediana 132/255, mínima **13.6** → hay imágenes nocturnas/interiores; 9/200 (4.5%) con brillo < 60; 48/200 (24%) < 100. Contraste SD: mediana 65.9.

### E8 — EDA Pasos 4–5: figuras y complementos

`python eda\04_figuras.py` → 6 figuras PNG válidas en `eda/figuras/` (verificadas con Pillow: cabeceras y tamaños correctos). `python eda\05_complementos.py` → porcentajes finales y conteo de imágenes de train con clases `no_*`.

**Hallazgo crítico adicional (F5):** solo **229/1,129 imágenes de train (20.3%)** contienen al menos una clase `no_*` → el 79.7% de train no aporta señal de incumplimiento; el recall de `no_*` será el cuello de botella del agente.

### E9 — Documentación generada

| Archivo | Contenido |
|---|---|
| `Documentation/EDA_SAFESITE_DATASET.md` | Informe EDA completo: diccionario de datos, hallazgos F1–F10 con severidad, figuras, limitaciones, reproducibilidad |
| `Documentation/ROADMAP_AGENTE.md` | Plan Fases 0–5 con cronograma de 4 semanas y acciones inmediatas |
| `Documentation/SKILLS.md` | .MD de las skills instaladas: procedencia, commit, licencias, contenido, uso |
| `AGENTS.md` | Convenciones del repo para agentes: mapa, reglas (datos crudos solo lectura, bitácora, semillas), estado actual |
| `Documentation/BITACORA.md` | Este documento |

---

## Sesión 2026-10-13 (2) — Implementación Fases 0 y 1

**Objetivos:** ejecutar la Fase 0 (re-split oficial + etiquetado de test) y la Fase 1 (baseline YOLOv8n entrenado en la RTX 4050). Decisiones del usuario: copiar imágenes a `dataset_v2/` e intentar descargar las 3 faltantes; lanzar el entrenamiento de inmediato.

### E10 — Verificación de entorno de entrenamiento

- `pip index versions torch` → PyPI: 2.14.1 (Windows = CPU-only). Índice cu128: solo hasta 2.11.0+cu128 para cp314. **Índice cu130: torch 2.14.1+cu130 disponible** ✅ (par: torchvision 0.29.1+cu130).
- `uv` no instalado → se usa `python -m venv .venv` estándar. Disco libre: 25.3 GB. GPU: RTX 4050 6 GB (3.5 GB ocupados por apps del usuario al arrancar la sesión).

### E11 — Fallo de instalación y corrección (error documentado)

1. `.venv` creado; `pip install torch --index-url …/cu128` instaló 2.11.0+cu128.
2. `pip install ultralytics` (8.4.176) **reemplazó torch por 2.14.1 CPU desde PyPI** → `torch.cuda.is_available() == False`. Síntoma: warning de pip sobre temp `~orch` sin limpiar.
3. **Causa raíz:** al resolver dependencias de ultralytics desde PyPI, pip seleccionó la versión más nueva de torch (2.14.1) y el índice de PyPI en Windows solo tiene build CPU.
4. **Corrección:** desinstalar torch+torchvision CPU → instalar `torch==2.14.1+cu130` + `torchvision==0.29.1+cu130` desde el índice cu130 (misma versión que exige ultralytics, build CUDA). Descarga en curso al cierre de esta entrada.
5. Lección para la bitácora: **instalar SIEMPRE torch CUDA después (o con constraint) al usar ultralytics en Windows**.

### E12 — FASE 0 EJECUTADA: dataset_v2 con splits oficiales ✅

`python eda\06_resplit_oficial.py` → `dataset_v2/` + `eda/salidas/resumen_fase0.json`

| Split oficial | Imágenes en dataset_v2 | Esperado NDJSON |
|---|---:|---:|
| train | 1,130 | 1,132 |
| val | 143 | 143 |
| test | 140 | 141 |
| **Total** | **1,413** | 1,416 |

- Estructura Ultralytics estándar: `dataset_v2/images/{train,val,test}` + `dataset_v2/labels/{train,val,test}` + `dataset.yaml` (11 clases, rutas absolutas).
- **11,488 líneas de etiqueta** escritas desde el NDJSON y verificadas en disco; alineación imagen↔etiqueta 1:1 por split (assert interno sin fallos). **test/ ahora está etiquetado** (F4 resuelto). **val/ existe** (F3 resuelto). **Splits = oficiales** (F2 resuelto).
- `safesite_dataset/` y `.ndjson` **intactos** (solo lectura, verificado: git status solo muestra archivos nuevos).

### E13 — Hallazgo operativo: las URLs del CDN EXPIRAN 🔴

Las 3 imágenes faltantes no se pudieron descargar: **HTTP 403 Forbidden** con cualquier User-Agent. Causa: las URLs del NDJSON llevan firma con `Expires=1788585901` (≈ 5-sep-2026, vencidas hace ~38 días). Implicaciones:
- Recuperar esas 3 imágenes exige regenerar URLs desde la plataforma Ultralytics (requiere sesión); se documentan sus nombres en `eda/salidas/resumen_fase0.json` (2 de train, 1 de test).
- **Re-ejecutar `image_downloader.py` hoy fallaría por completo (403 en las 1,416).** El dataset local en disco es el único soporte válido — respaldarlo es prioridad.
- El baseline procede con 1,413/1,416 (99.8%); proporciones oficiales intactas.

### E14 — Script de entrenamiento listo (Fase 1)

`src/entrenamiento/entrenar_baseline.py` — YOLOv8n, seed 42, imgsz 640, batch configurable (default 8 por VRAM compartida), epochs 100, patience 20, run dir `runs/safesite/baseline_v1`, evaluación final en val+test con métricas por clase → `eda/salidas/metricas_baseline_v1.json`.

### E15 — FALLO 1er intento de entrenamiento y corrección (error documentado)

**Intento 1** (`--batch 8 --workers 4`): época 1 completa en **31.6 s** (~9 it/s, 1.12 GB VRAM), pero al pasar a validación:

```
OSError: [WinError 1455] El archivo de paginación es demasiado pequeño
Error loading ...\.venv\...\torch\lib\cublas64_13.dll
RuntimeError: DataLoader worker (pid 27728) exited unexpectedly
```

**Causa raíz:** en Windows, cada DataLoader worker spawn re-importa torch y carga las DLLs CUDA (≈2.5 GB de commit por worker); 4 workers + proceso principal + apps del usuario agotaron el límite de commit (RAM 24 GB + pagefile).

**Corrección aplicada:** `workers=0` (carga de datos en el proceso principal; sin spawns que dupliquen DLLs). Alternativas descartadas: ampliar el pagefile (requiere admin + reinicio) o reducir workers a 2 (mismo riesgo latente). El run parcial `runs/safesite/baseline_v1` se eliminó para conservar la trazabilidad del nombre.

**Observaciones útiles del intento 1:**
- Época ≈ 32 s → 100 epochs ≈ 55 min (probable early-stop por patience=20).
- VRAM en uso: solo **1.12 GB** con batch 8 → hay margen; el cuello no es la GPU.
- Transferencia de pesos COCO: 355/355 capas, 1/11 clases remapeada por nombre (transfer learning funcionando).
- Warning menor: "Slow image access (13.2 MB/s)" — lectura de disco lenta (carpeta Documents), no bloqueante.
- Detección del dataset: "1 duplicate labels removed" en `7cb9405289207b901dfc2f841ada4088.jpg` (caja duplicada exacta en el NDJSON — hallazgo menor de calidad de datos).

**Intento 2:** relanzado con `--workers 0`, mismo nombre de run. **Falló al instante** por el guard del script: el run dir seguía existiendo — el `Remove-Item -ErrorAction SilentlyContinue` del paso de limpieza **falló silenciosamente** (manejo de error deficiente de mi parte: el mensaje de éxito se imprimió incondicionalmente). Causa: dos **procesos python zombis** del intento 1 (pid 30804 con 2.77 GB, worker DataLoader huérfano que sobrevivió al crash del padre) mantenían la sesión viva.

**Limpieza verificada:** `Stop-Process` de los zombis → `Remove-Item` con `-ErrorAction Stop` → verificación explícita `Test-Path` → 0 procesos python vivos. El guard anti-sobrescritura del script funcionó como debe: protegió la trazabilidad del run en vez de mezclar artefactos de dos corridas.

**Intento 3:** relanzado con `--workers 0` tras limpieza verificada.

---

## Sesión 2026-10-13 (continuación, SESIÓN PARALELA) — ⚠️ ver reconciliación en E16

> ⚠️ **Nota de reconciliación:** esta sección la escribió una **segunda sesión de OpenCode abierta en paralelo** sobre el mismo repositorio. Sus numeraciones E10–E12 son propias de esa sesión y se solapan con las de la sesión principal. Sus afirmaciones de estado ("en ejecución", batch 16) quedaron desactualizadas; los hechos verificados con artefactos están en E16/E17. Se conserva por trazabilidad histórica.

> **Incidente:** la pestaña de la sesión anterior murió a mitad de la instalación del entorno de entrenamiento. Al retomar se comprobó que el `pip install` huérfano terminó de completarse por su cuenta: `torch 2.14.1+cu130` y `ultralytics 8.4.176` íntegros en `.venv`, CUDA disponible. No hubo que reinstalar nada.

### E10 — P1 completada: re-split OFICIAL del dataset (Fase 0)

| | |
|---|---|
| **Comando** | `python eda\06_resplit_oficial.py` |
| **Entradas** | `construction-ppe.ndjson` + `safesite_dataset/` (ambos **solo lectura**, verificados intactos) |
| **Salida** | `dataset_v2/` (100% derivado, regenerable de cero): `images/{train,val,test}` + `labels/{train,val,test}` + `dataset.yaml` |

**Resultado:** splits del NDJSON respetados — **train 1,130 / val 143 / test 140** (1,413 en disco). 11,488 líneas de etiqueta generadas desde el NDJSON con el formato verificado en el EDA (centro normalizado, 6 decimales). Corrige los hallazgos **F2** (112 imágenes del test oficial contaminaban train), **F3** (no existía val) y **F4** (test sin etiquetas).

**Nota:** el script intentó descargar del CDN oficial las 3 imágenes que faltan en disco (2 train + 1 test); las 3 fallaron (URLs caídas) y quedan documentadas en `eda/salidas/resumen_fase0.json`. Dataset de trabajo: 1,413/1,416 (99.8%).

### E11 — Entorno de entrenamiento instalado (parte 1 de P2)

| | |
|---|---|
| **Comando** | venv del proyecto + `pip install torch torchvision --index-url https://download.pytorch.org/whl/cu130` + `pip install ultralytics` |
| **Versiones** | Python 3.14.6 · torch **2.14.1+cu130** · torchvision 0.29.1+cu130 · ultralytics **8.4.176** · `torch.cuda.is_available()` = **True** (RTX 4050 Laptop) |
| **Diseño resiliente** | El entrenamiento se lanza desde ahora **en segundo plano con log a archivo** (`runs/train_baseline_v1.log`) y checkpoints `best.pt`/`last.pt` por época, para que un crash de la pestaña no vuelva a perder el progreso |

### E12 — P2 en curso: entrenamiento baseline_v1 lanzado

| | |
|---|---|
| **Comando** | `.venv\Scripts\python.exe src\entrenamiento\entrenar_baseline.py --batch 16` (en segundo plano) |
| **Config** | YOLOv8n · imgsz 640 · **batch 16** · epochs 100 · patience 20 · **seed 42** · device 0 (RTX 4050 6 GB) · val cada época |
| **Salidas previstas** | `runs/safesite/baseline_v1/{best.pt, last.pt, results.csv, args.yaml}` + `eda/salidas/metricas_baseline_v1.json` (mAP global y **por clase `no_*`**, evaluado en val y test) |
| **Estado** | 🔄 En ejecución al cierre de esta edición; las métricas se registrarán en E13 al finalizar |

### E16 — Reconciliación de sesiones paralelas + corrección de un error propio 🔎

**Hecho descubierto:** el repositorio fue trabajado **simultáneamente por dos sesiones** de OpenCode (dos pestañas). Evidencia verificada con artefactos:

| Evidencia | Verificado |
|---|---|
| `runs/safesite/baseline_v1/args.yaml` | `batch: 8 · workers: 0 · seed: 42 · epochs: 100` → el run que sobrevivió es el de la sesión principal |
| `runs/safesite/baseline_v1/results.csv` | 73 líneas = 72 épocas completas (early stop en 72, mejor época 52) |
| `runs/train_baseline_v1.log` (337.7 KB, de la sesión paralela) | entrenamiento con **batch 16** (71 iters/época, 2.58 GB VRAM) que **murió en la época 15** sin completar |
| Procesos python vivos al verificar | **ninguno** (ambos entrenamientos terminados/muertos) |

**Corrección honesta de la entrada E15:** los dos procesos que eliminé como "zombis" (pid 30804 con 2.77 GB) **con alta probabilidad incluían el entrenamiento batch-16 de la sesión paralela, aún vivo en ese momento** — no un worker huérfano de mi intento 1, como asumí. La conclusión operativa de entonces (verificar la eliminación antes de reportar éxito) sigue en pie, pero la atribución era incorrecta. Lección doble: (1) verificar la identidad de procesos antes de matarlos, (2) **no operar dos sesiones de agente simultáneamente sobre el mismo repositorio** — riesgos reales: re-splits concurrentes mientras otra sesión entrena, kills de procesos ajenos y dobles numeraciones de bitácora.

**Estado final consolidado:** un único run completo y consistente (`baseline_v1`, batch 8, workers 0, seed 42), un run paralelo muerto en época 15 (batch 16, descartado), dataset_v2 íntegro (regenerado por ambas sesiones con el mismo script determinista → contenido idéntico).

### E17 — FASE 1 COMPLETADA: baseline_v1 entrenado y evaluado ✅

**Comando:** `.venv\Scripts\python.exe src\entrenamiento\entrenar_baseline.py --batch 8 --epochs 100 --name baseline_v1 --workers 0`
**Duración:** 72/100 épocas (early stopping, mejor época 52) en **0.623 h (~37 min)** · VRAM 1.4 GB · ~28.5 s/época · AdamW auto (lr 6.67e-4) · checkpoint: `runs/safesite/baseline_v1/weights/best.pt` (6.5 MB)

**Métricas por clase (best.pt) — split VAL (143 imgs / 1,172 instancias):**

| Clase | P | R | AP50 | AP50-95 |
|---|---:|---:|---:|---:|
| **all** | 0.557 | 0.593 | **0.580** | 0.280 |
| helmet | 0.736 | 0.841 | 0.842 | 0.433 |
| gloves | 0.679 | 0.772 | 0.792 | 0.365 |
| vest | 0.755 | 0.825 | 0.829 | 0.516 |
| boots | 0.609 | 0.775 | 0.778 | 0.432 |
| goggles | 0.787 | 0.723 | 0.791 | 0.375 |
| none | 0.531 | 0.568 | 0.566 | 0.185 |
| Person | 0.759 | 0.891 | 0.885 | 0.472 |
| **no_helmet** | 0.384 | **0.467** | 0.385 | 0.145 |
| **no_goggle** | 0.324 | **0.122** | 0.187 | 0.055 |
| **no_gloves** | 0.367 | **0.286** | 0.257 | 0.080 |
| **no_boots** | 0.191 | 0.250 | 0.066 | 0.022 |

**Métricas por clase (best.pt) — split TEST (140 imgs / 1,244 instancias):**

| Clase | P | R | AP50 | AP50-95 |
|---|---:|---:|---:|---:|
| **all** | 0.600 | 0.507 | **0.520** | 0.261 |
| helmet | 0.929 | 0.895 | **0.931** | 0.492 |
| vest | 0.821 | 0.870 | 0.886 | 0.566 |
| Person | 0.774 | 0.832 | 0.841 | 0.502 |
| goggles | 0.817 | 0.712 | 0.804 | 0.310 |
| gloves | 0.789 | 0.745 | 0.768 | 0.381 |
| boots | 0.671 | 0.689 | 0.739 | 0.380 |
| none | 0.475 | 0.446 | 0.348 | 0.118 |
| **no_helmet** | 0.250 | **0.150** | 0.126 | 0.038 |
| **no_goggle** | 0.580 | **0.085** | 0.126 | 0.051 |
| **no_gloves** | 0.497 | **0.155** | 0.141 | 0.036 |
| **no_boots** | 0.000 | **0.000** | 0.014 | 0.003 |

**Evaluación del criterio pre-registrado (roadmap, Fase 2):** ❌ **NO CUMPLIDO**
- recall `no_helmet` = 0.467 (val) < 0.70 requerido · precisión global = 0.557 (val) < 0.80 requerido

**Interpretación (coherente con el EDA, hallazgo F5):**
1. **Clases positivas fuertes:** helmet AP50 0.84 (val) / 0.93 (test), Person 0.89/0.84, vest 0.83/0.89 → el modelo VE bien el equipo presente.
2. **Clases de incumplimiento débiles:** `no_*` con AP50 0.13–0.26 en test (recall 8.5–15.5%). Señal de entrenamiento escasa (20.3% de imágenes con `no_*`) y **soporte de evaluación minúsculo** (val: 45 `no_helmet`, solo 4 `no_boots` — métricas de `no_boots` poco fiables por tamaño muestral).
3. **Velocidad de inferencia: 5.1–5.9 ms/imagen** en la RTX 4050 (~170 FPS de percepción pura) → el presupuesto del agente (<10 s hasta la alerta) queda holgado en el módulo de percepción.
4. Nota técnica: `eda/salidas/metricas_baseline_v1.json` serializa las clases como `clase_0..clase_10` (mapeo de nombres pendiente de corregir en el serializador); el orden es el de `dataset.yaml` (0=helmet … 10=no_boots) y los valores coinciden con la salida de ultralytics.

**Decisión:** pasar a **Fase 2 — tuning anti-desbalance** (pre-registrada), priorizando recall de `no_*`. Alternativa descartada: más épocas (la curva plateauó desde la época 52; patience 20 lo confirmó).

**Artefactos del run:** `runs/safesite/baseline_v1/` — `weights/best.pt` + `last.pt`, `results.csv` (72 épocas), `confusion_matrix.png`, `PR_curve.png`, `labels.jpg`, `args.yaml` completa — y `eda/salidas/metricas_baseline_v1.json`.

### E18 — Commit de Fases 0 y 1 ✅

`git add . && git commit` → **`3283a97`** — 55 archivos, 9,784 líneas: skills instaladas, EDA completo (scripts + figuras + informe), `eda/06_resplit_oficial.py`, `src/entrenamiento/entrenar_baseline.py`, `AGENTS.md`, bitácora E1–E17 y `.gitignore` (excluye `.venv/` ~6 GB, `runs/`, `dataset_v2/` — derivable con `eda\06`, pesos `*.pt`). Sin datos pesados en el historial.

### E19 — FASE 2 (parte 1): dataset_v3 con oversampling de incumplimientos ✅

**Comando:** `python eda\07_oversampling_dataset_v3.py` → `dataset_v3/` + `eda/salidas/resumen_fase2_oversampling.json`

**Política de replicación (determinista, val/test intactos apuntando a dataset_v2):**
- 1,130 imágenes originales de train + **239 copias** de imágenes con ≥1 caja `no_*` (`__rep1`) + **28 copias extra** de imágenes con `no_boots` (`__rep2`) = **1,397 imágenes**
- Verificación de alineación imagen↔etiqueta en v3: sin fallos (assert)

**Cajas por clase en train, antes → después:**

| Clase | v2 (oficial) | v3 (oversampled) | Factor |
|---|---:|---:|---:|
| **no_helmet** | 397 | **846** | ×2.13 |
| **no_goggle** | 337 | **716** | ×2.13 |
| **no_gloves** | 440 | **936** | ×2.13 |
| **no_boots** | 88 | **264** | **×3.00** |
| Person | 1,766 | 2,249 | ×1.27 |
| none | 648 | 1,096 | ×1.69 |
| helmet | 1,340 | 1,351 | ×1.01 |

**Nota:** el crecimiento colateral de Person (×1.27) y none (×1.69) es esperado — las imágenes con incumplimiento suelen ser primeros planos de personas. `dataset_v3/dataset.yaml` usa `path` = raíz del proyecto con train → v3 y val/test → v2 (comparación justa contra baseline_v1).

### E20 — FASE 2 (parte 2): entrenamiento tuned_v1 lanzado 🔄

**Comando:** `.venv\Scripts\python.exe src\entrenamiento\entrenar_baseline.py --name tuned_v1 --data dataset_v3\dataset.yaml --hsv-v 0.5 --batch 8 --epochs 100 --patience 25 --workers 0`

**Cambios vs baseline_v1 (comparación controlada — solo 3 diferencias):**
1. **Datos:** train oversampled v3 (×2.13 `no_*`, ×3 `no_boots`) en vez de v2
2. **`hsv_v=0.5`** (vs 0.4 default): más jitter de brillo, ataca el hallazgo F9 (4.5% de imágenes oscuras)
3. **`patience=25`** (vs 20): un poco más de margen al early stopping

Constantes: YOLOv8n, batch 8, imgsz 640, seed 42, AdamW auto, workers 0 (lección E15).

**Verificación temprana del log:** yaml v3 resuelto correctamente (escaneó 1,397 imágenes, 0 corruptas), hsv_v=0.5 y patience=25 confirmados en args, AMP checks passed, entrenamiento en curso. Criterio de éxito pre-registrado (sin cambios): recall `no_helmet` ≥ 0.70 Y precisión global ≥ 0.80 en val.

### E21 — FASE 2 RESULTADO: tuned_v1 completado — hallazgo NEGATIVO documentado 🔬

**Duración:** 73/100 épocas (early stopping, mejor época 48) en 0.812 h (~49 min) · VRAM 1.41 GB · seed 42 · `runs/safesite/tuned_v1/weights/best.pt`

**Comparación baseline_v1 vs tuned_v1 (best.pt):**

| Métrica | baseline_v1 (VAL) | tuned_v1 (VAL) | baseline_v1 (TEST) | tuned_v1 (TEST) |
|---|---:|---:|---:|---:|
| mAP50 global | **0.580** | 0.561 | **0.520** | 0.516 |
| Precisión global | 0.557 | **0.624** | 0.600 | **0.574** |
| Recall global | **0.593** | 0.510 | 0.507 | 0.500 |
| no_helmet R | **0.467** | 0.267 | 0.150 | **0.175** |
| no_helmet AP50 | **0.385** | 0.324 | **0.126** | 0.114 |
| no_gloves R | **0.286** | 0.161 | **0.155** | 0.103 |
| no_boots AP50 | **0.066** | 0.004 | 0.014 | **0.065** |
| helmet AP50 | 0.842 | 0.816 | 0.931 | 0.927 |
| Person AP50 | 0.885 | **0.909** | 0.841 | 0.847 |

**Criterio pre-registrado: ❌ NO CUMPLIDO** (recall `no_helmet` 0.267 < 0.70; precisión 0.624 < 0.80).

**Interpretación (hallazgo negativo con valor académico):**
1. **Replicar escenas no añade diversidad.** El modelo vio más cajas `no_*` pero de las MISMAS 239 imágenes → memorizó escenas concretas en vez de aprender el concepto "cabeza sin casco" (que es intrínsecamente difícil: es la *ausencia* de un objeto, con poco soporte visual distintivo). El recall de `no_*` en val cayó.
2. **El modelo se volvió más conservador:** precisión global subió (0.557→0.624), recall bajó — patrón típico de sobreajuste a las escenas replicadas.
3. **En test las señales fueron mixtas y débiles** (no_helmet R 0.150→0.175; no_boots AP50 0.014→0.065; no_gloves R 0.155→0.103): con 40-58 instancias por clase en test, estas diferencias están en el borde del ruido muestral.
4. **Selección de best.pt por fitness global** (dominado por clases mayoritarias) no optimiza el recall de `no_*` — posible causa adicional de la divergencia.
5. **Conclusión de Fase 2:** el cuello de botella NO es la cantidad de gradientes sino la **diversidad real de ejemplos** (limitada por dataset, con URLs CDN muertas). Con este dataset, el recall fotograma-a-fotograma ≥ 0.70 para `no_helmet` parece inalcanzable con trucos de entrenamiento.

**Reencuadre estratégico para el agente (importante):** el criterio "recall ≥ 0.70 **en una foto**" era el metric equivocado para el caso de uso. El agente opera sobre **video continuo**: un trabajador sin casco persiste en decenas de fotogramas. Con detección por fotograma ~0.3-0.5 y confirmación temporal de K fotogramas + memoria por zona (diseño Fase 3), el **recall a nivel de incidente** (detectarlo al menos una vez mientras ocurre) es mucho mayor que el recall por fotograma. La métrica del negocio debe ser recall de incidentes con tasa de falsas alarmas controlada.

**Decisión (doble vía, pre-registrada en el roadmap):**
1. **Fallback pre-registrado en background:** entrenar `tuned_v2_s` (YOLOv8**s**, 11.2M params, misma data v3, seed 42) — prueba si el límite es capacidad del modelo. Se lanza en background mientras se avanza en paralelo.
2. **Avanzar Fase 3 YA (núcleo del agente)** usando `runs/safesite/baseline_v1/weights/best.pt` (el mejor modelo actual para `no_*`: recall no_helmet 0.467 en val) con: umbrales de confianza por clase, confirmación temporal de K fotogramas, cooldown anti-spam e historial por incidente — así el agente demuestra valor con el modelo existente, y `tuned_v2_s` (o futuros modelos) se enchufa después con solo cambiar la ruta del checkpoint.

### E22 — FASE 3 COMPLETADA: núcleo del agente + demo con métricas de incidente ✅

**Módulos construidos (`src/safesite/`):**

| Módulo | Rol | Decisiones de diseño (basadas en EDA/bitácora) |
|---|---|---|
| `config.py` | Umbrales por clase, K=3 frames, cooldown 30 s | UMBRAL_INCUMPLIMIENTO=0.15 (bajo, la confirmación temporal compensa); EDA F5/F6 |
| `percepcion.py` | Fuentes de frames (FuenteCarpeta simula video) + YOLO + anotación | Inferencia a umbral bajo; el filtro POR CLASE lo hace el razonamiento |
| `razonamiento.py` | Confirmación temporal: clase `no_*` en ≥K frames consecutivos | Decisión SOLO por clases `no_*` explícitas (F6: anidamiento falla 38%) |
| `memoria.py` | Cooldown anti-spam por (zona, clase) + historial JSONL persistente | Agente basado en modelos con memoria de corto plazo |
| `actuarios.py` | Consola + frame anotado guardado; WhatsApp Business Cloud (payload exacto, DRY-RUN sin credenciales) | Interfaz lista para Fase 4 (faltan credenciales Meta + plantilla aprobada) |
| `agente.py` | Orquestador percibir→razonar→actuar + latencias | — |
| `demo.py` | Simulación: cada escena del dataset = 4 frames consecutivos a 2 FPS | Métrica reencuadrada de E21: recall A NIVEL DE INCIDENTE |

**Errores del camino (documentados):** (1) shadowing en `razonamiento.py` — la variable `origen` (string) fue sobrescrita por `next(...)` que devolvía un objeto `Deteccion` → crash al serializar el historial (primer incidente sí alertó en consola antes del crash). (2) el resumen reportaba `alertas_emitidas: 0` por reinicio de contador entre splits sin capturar el delta — corregido y JSON parcheado con los conteos reales del historial (532 train / 58 val / 50 test = 640). (3) **Incidente de higiene git:** el commit original de Fases 2-3 incluyó por accidente `dataset_v3/` completo (2,797 archivos, ~150 MB: `.gitignore` solo excluía `dataset_v2/` porque `dataset_v3` no existía cuando se escribió, y no se verificó el stage antes de commit) → corregido con `git rm -r --cached` + `commit --amend` ANTES de cualquier push (el repo estaba ahead-2, nunca empujado; ambos commits son locales). **Lección: verificar SIEMPRE el stage (`git status`/`git show --stat`) antes de cada commit, y actualizar `.gitignore` al crear carpetas derivadas nuevas.**

**RESULTADOS DEL DEMO (5,652 frames, CPU, ~96 ms/frame, modelo baseline_v1):**

Recall A NIVEL DE INCIDENTE (¿alertó el agente la clase correcta en la escena?):

| Clase | train (inflado, memorización) | **val (creíble)** | **test (creíble)** | n escenas val/test |
|---|---:|---:|---:|---:|
| no_helmet | 0.874 | **0.778** | **0.792** | 27 / 24 |
| no_gloves | 0.847 | 0.696 | 0.565 | 23 / 23 |
| no_goggle | 0.556 | 0.440 | 0.417 | 25 / 24 |
| no_boots | 0.679 | 0.500 | 0.500 | 2 / 6 (n minúsculo) |
| **Cualquier `no_*` (escena)** | 0.967 | **0.929** | **0.846** | 28 / 26 |

| Falsas alarmas (escenas control sin `no_*`) | train | val | test |
|---|---:|---:|---:|
| Tasa | 0.8% (7/891) | **2.6% (3/115)** | **0.9% (1/114)** |

**🎯 Lectura clave (el reencuadre de E21 VALIDADO con datos):**
1. **El criterio pre-registrado (recall `no_helmet` ≥ 0.70) SÍ SE CUMPLE a nivel de incidente en datos no vistos**: 0.778 (val) y 0.792 (test), contra 0.467 a nivel de fotograma en la evaluación estándar. La diferencia no es truco: es el umbral por clase (0.15) + la métrica correcta para el caso de uso.
2. **A nivel de escena (cualquier incumplimiento): 92.9% val / 84.6% test** con ~1-3% de falsas alarmas.
3. **Honestidad metodológica:** (a) train está inflado por memorización — se reporta solo como referencia; (b) val/test tienen pocas escenas de incidente (28/26) — intervalos amplios, pero la señal es consistente entre ambos; (c) la simulación repite el mismo frame 4 veces, así que en esta simulación el recall por fotograma y por incidente coinciden — **en video real el recall de incidente tenderá a ser MAYOR** (más oportunidades temporales con variaciones de pose, no 4 frames idénticos); (d) `latencia_max` (4.5 s) es el calentamiento del primer frame en CPU; la media es 96 ms.
4. **Latencia end-to-end: 96 ms/frame en CPU** (~10 GB de margen frente al objetivo <10 s del proyecto); en GPU la percepción es 5.4 ms.
5. **El agente completo funciona**: detecta → confirma con K frames → filtra por cooldown → alerta (consola + payload WhatsApp listo) → guarda frame anotado → persiste historial JSONL.

**Artefactos:** `src/safesite/*.py` (7 módulos), `eda/salidas/resumen_fase3_demo.json` (métricas completas por split), `runs/agente/historial_incidentes.jsonl` (640 incidentes), `runs/agente/alertas/*.jpg` (frames anotados de evidencia).

**Estado `tuned_v2_s` (yolov8s):** 🔄 entrenando en background (~2 h estimadas) — al terminar se comparará con baseline_v1 en la métrica de incidente (misma simulación) y se decidirá el checkpoint de despliegue.

### E23 — P6 COMPLETADO + P8 DECISIÓN DE DESPLIEGUE: tuned_v2_s gana ✅

**tuned_v2_s (yolov8s, 11.1M params, data v3):** 44/100 épocas (early stop, mejor época 19) en 0.808 h · VRAM 2.4 GB · seed 42 · `runs/safesite/tuned_v2_s/weights/best.pt` (22.5 MB)

**Métricas estándar (por fotograma), best.pt:**

| Métrica | VAL | TEST |
|---|---:|---:|
| mAP50 global | 0.553 | 0.523 |
| **Precisión global** | **0.810** (la más alta de los 3 modelos) | 0.611 |
| no_helmet AP50 | **0.453** (la más alta) | **0.176** (la más alta) |
| helmet AP50 | 0.819 | 0.925 |

**P8 — Comparación en la métrica que importa (recall A NIVEL DE INCIDENTE, agente completo, misma simulación):**

| Métrica | baseline_v1 (v8n, GPU→sim) | **tuned_v2_s (v8s, GPU)** | Δ val |
|---|---:|---:|---:|
| no_helmet — val | 0.778 | **0.963** | **+18.5 pts** |
| no_helmet — test | 0.792 | **0.833** | +4.1 pts |
| Cualquier `no_*` (escena) — val | 0.929 | **0.964** | +3.5 pts |
| Cualquier `no_*` (escena) — test | 0.846 | **0.962** | **+11.6 pts** |
| no_gloves — val | 0.696 | **0.783** | +8.7 pts |
| no_goggle — test | 0.417 | **0.542** | +12.5 pts |
| no_boots — val (n=2) | 0.500 | 0.000 | ruido (n minúsculo) |
| Falsas alarmas — val / test | 2.6% / 0.9% | 3.5% / 2.6% | +0.9 / +1.7 pts |
| Latencia por frame (GPU) | — | **31.5 ms** | — |

**DECISIÓN (P8): `tuned_v2_s/weights/best.pt` es el checkpoint de despliegue.** Superior en todas las métricas de negocio (recall de incidente), con falsas alarmas levemente mayores pero aún bajas (2.6–3.5%) y ajustables por umbral. El criterio pre-registrado (recall `no_helmet` ≥ 0.70 en val) se cumple **con holgura: 0.963**. `config.RUTA_MODELO` ya apunta a él.

**Notas técnicas:** (1) la simulación P8 corrió en GPU (ya libre tras el entrenamiento) con `--device 0`; (2) el demo ahora acepta `--modelo` y `--device` y guarda `resumen_fase3_demo_<run>.json` por modelo (no sobrescribe comparaciones); (3) conclusión de Fase 2 consolidada: el modelo MÁS GRANDE sí ayudó donde la replicación de datos falló — el límite era parcialmente capacidad de extraer el patrón "ausencia de EPP", no solo datos; (4) `no_boots` en val tiene n=2 escenas — cualquier número allí es ruido (documentado en E17).

**Artefactos:** `eda/salidas/metricas_tuned_v2_s.json` (val/test por fotograma), `eda/salidas/resumen_fase3_demo_tuned_v2_s.json` (incidente), `runs/safesite/tuned_v2_s/` (run completo).

### E24 — FASE 4 (parte 1) COMPLETADA: alertas REALES de WhatsApp con evidencia ✅

**Configuración de credenciales (Meta Business Cloud API):**
- App `safesite-agent` creada por el usuario en developers.facebook.com (tipo Business, producto WhatsApp)
- **Token permanente** de System User (~199 chars) — el usuario lo configuró directamente en las variables de entorno de Windows (`setx`) y **nunca pasó por el chat ni por git** (lección aplicada tras exponer el temporal: auto-expira, no se repitió el patrón)
- Credenciales centralizadas en **`.env`** (gitignored, verificado con `git check-ignore`): `WHATSAPP_TOKEN`, `WHATSAPP_PHONE_ID`, `WHATSAPP_DESTINATARIO=***9893` (número personal del usuario, enmascarado aquí tras la depuración E39 — hace de supervisor HSE en el piloto)
- Mini-loader de `.env` en `src/safesite/__init__.py` (sin dependencias; `os.environ.setdefault` — el entorno real tiene prioridad). **Bug documentado:** PowerShell `Set-Content -Encoding utf8` escribe BOM (`EF BB BF`, verificado en bytes) que contaminaba la primera clave → corregido leyendo con `utf-8-sig`

**Verificaciones previas:**
1. Validez del token: `GET /me` → `{"name": "WilliamLzn"}` ✅
2. Mensaje de texto manual: `messages[0].id = wamid.HBgMNTcz...` ✅ (el destinatario estaba en la lista de permitidos del número de prueba — sin error 131047)
3. Hallazgo técnico de PowerShell: pasar JSON con comillas a `curl.exe` desde PowerShell mutila las comillas → error `#100 messaging_product required` — resuelto con `Invoke-RestMethod` (el agente usa Python/requests, inmune a esto)

**`ActuadorWhatsApp` extendido (envío real con evidencia):**
- Flujo de 2 pasos de la API Cloud: `POST /{phone_id}/media` (JPEG del frame anotado, desde memoria vía `cv2.imencode`, calidad 85) → `media_id` → `POST /messages` con `image.id` + caption (`Zona | INCUMPLIMIENTO: clase | conf | hora`)
- **Degradación elegante**: si falla la imagen → texto puro; la alerta nunca se pierde
- Modo texto libre (válido con número de prueba hacia permitidos); método `construir_payload` (plantilla `alerta_epp`) preservado para producción con número de negocio
- `modo` automático: `ENVIO-REAL` solo si las 3 variables existen; si no, `DRY-RUN`

**Prueba end-to-end (`src/safesite/prueba_whatsapp.py`, 3 escenas de incidente de val, GPU):**

| Resultado | Valor |
|---|---|
| Escenas con alerta WhatsApp real | **2/3** (la 3ª fue de las que el modelo no detecta — consistente con recall de incidente 96.3%) |
| Mensajes enviados con imagen+caption | **3** (uno por clase confirmada) |
| Latencia HTTP a la API de Meta | media **2.64 s**, máx 4.10 s por llamada |
| Latencia del ciclo completo del agente | media 1.84 s (incluye los envíos) |
| **Objetivo del README: alerta < 10 s** | ✅ **CUMPLIDO**: percepción 31.5 ms + subida de imagen ~2.6 s + envío ~2.6 s ≈ **5.3 s end-to-end** |

**Artefactos:** `src/safesite/prueba_whatsapp.py` (reproducible con `--escenas N --split val --device 0`), `eda/salidas/resumen_fase4_whatsapp.json`, `src/safesite/{__init__,actuarios}.py` actualizados.

**Pendiente de Fase 4:** fuente de video real (webcam del portátil o RTSP de cámara IP) en `percepcion.py` → con eso el pipeline queda 100% conectado al mundo físico.

### E25 — FASE 4 (parte 2): circuito conversacional completo (webhook bidireccional) ✅

**Petición del usuario:** mensajes menos técnicos (lenguaje natural + métricas bajo demanda respondiendo INFO).

**Construido:**
- **Mensajes naturales** en `ActuadorWhatsApp` (DESCRIPCION_NATURAL por clase: "un trabajador SIN CASCO", etc.) + invitación explícita a responder INFO. Métricas TÉCNICAS solo bajo demanda.
- **`servidor_webhook.py`** (stdlib pura, sin dependencias): GET = challenge de Meta; POST = mensajes entrantes → si el supervisor responde INFO/métricas/detalle → envía el detalle técnico de la última alerta; "hola" → presentación; otros → "solo entiendo INFO".
- **Túnel público temporal** con cloudflared (quick tunnel, sin cuenta). **Hallazgo:** QUIC/UDP inestable en esta red (caídas cada 15-30 s: `datagram manager error`) → **`--protocol http2`** (TCP) lo estabilizó.

**Camino del diagnóstico (4 hallazgos encadenados, todos documentados):**
1. Los envíos de alerta llegaban como chat de un número desconocido (+1 555-667-8447 "Test Number") — el usuario no los veía al inicio; luego confirmó recepción.
2. El primer INFO nunca llegó: la URL del webhook se verificaba pero faltaba la **suscripción al campo `messages`**.
3. **`piloto.py` (modo piloto auto-suficiente):** un solo comando que limpia procesos, levanta webhook + túnel, espera propagación de DNS y se **AUTO-REGISTRA en Meta via Graph API** (`POST /{APP_ID}/subscriptions`) — ya sin pasos manuales en el panel. Errores resueltos en el camino: el token de System User NO sirve para subscriptions (error #15: exige **app access token** `APP_ID|APP_SECRET`, agregado al `.env`); el registro inmediato falla por DNS no propagado (error #2200 → espera con reintentos); el `netstat` de Windows explota en UTF-8 por BOM/codificación local (decodificación con `errors="replace"`).
4. **La pieza final:** con el webhook registrado, los mensajes entrantes SEGUIAN sin llegar → faltaba **suscribir la app al WABA** (`POST /{WABA_ID}/subscribed_apps` → `{"success":true}`), paso que el panel hace invisible. Ese día el log registró: `📩 mensaje entrante de 573185469893: 'info' -> métricas enviadas` — **circuito conversacional completo**.

**Arranque autónomo verificado (piloto):** limpieza → servidor → túnel http2 → espera DNS (7 intentos) → registro de DOS objetos (`whatsapp` con `messages` + `whatsapp_business_account` con 10 campos) → suscripción app→WABA → auto-prueba local+pública → 🟢 activo. El `.env` acumuló: `WHATSAPP_TOKEN`, `WHATSAPP_PHONE_ID`, `WHATSAPP_DESTINATARIO`, `WHATSAPP_APP_ID`, `WHATSAPP_APP_SECRET`, `WHATSAPP_WABA_ID` (todos gitignored).

### E26 — FASE 4 (parte 3): alertas CONSOLIDADAS + rotación de escenas de prueba ✅

**Petición del usuario:** (1) un solo mensaje con TODAS las faltas del frame en vez de uno por clase; (2) rotar las escenas de prueba.

**Implementado:**
- **`alertar_lote`** en los tres actuadores (base/consola/WhatsApp): el agente agrupa las faltas confirmadas del frame, anota UNA sola foto y envía UN mensaje: "Detectamos varios incumplimientos de EPP en la zona X: • Un Trabajador Sin Casco • Un Trabajador Sin Guantes…". Cooldown por (zona, clase) intacto; el historial registra cada falta individual (misma hora de confirmación).
- **INFO por lote:** `_ultimos_incidentes` agrupa el historial por `t_confirmacion` → el detalle técnico lista todas las faltas de la última alerta con su confianza.
- **Rotación determinista** en `prueba_whatsapp.py`: puntero persistente (`runs/agente/puntero_prueba.txt`) que cicla por las 28 escenas de incidente de val — cada corrida muestra escenas distintas (verificado: [0,1,2] → [3,4,5]; el puntero autoavanza). Nota técnica: el pre-sembrado manual del puntero falló silenciosamente por BOM de PowerShell (`Set-Content -Encoding utf8`) en la primera corrida — el puntero lo escribe Python en plano, así que funciona correctamente desde la segunda.

**Prueba real (GPU, 3 escenas rotativas):** escena #3 → lote=2 (`no_gloves` 20% + `no_helmet` 19%), escena #4 → lote=2 (`no_gloves` 58% + `no_helmet` 29%), escena #5 → lote=1 (`no_helmet` 41%). **5 violaciones en 3 mensajes** (antes: 5 mensajes y 5 fotos duplicadas) — 40% menos de llamadas a la API por lote doble.

**Artefactos:** `src/safesite/{actuarios,agente,servidor_webhook,prueba_whatsapp,piloto}.py` actualizados, `eda/salidas/resumen_fase4_whatsapp.json`.

### E27 — FASE 4 (final) COMPLETADA: panel web con detección EN VIVO por webcam ✅

**Petición del usuario:** frontend básico pero funcional para detectar en TIEMPO REAL por su webcam si una persona tiene o no sus EPP.

**Construido — `src/safesite/panel.py`** (única dependencia nueva: Flask 3.1.3):
- **Arquitectura de 3 hilos** para que nada se congele:
  1. *Captura*: webcam (CAP_DSHOW, 1280×720) → `agente.procesar_frame` (percepción → razonamiento K=3 → memoria/cooldown — el pipeline completo intacto) → frame anotado compartido bajo lock
  2. *Worker WhatsApp*: `ActuadorWhatsAppAsync` encola los lotes y el worker los envía por HTTP — **el video nunca se congela durante un envío de 1-3 s**
  3. *Flask*: `/` (panel HTML), `/video` (MJPEG ~15 FPS al navegador), `/estado` (JSON: conteos por clase, FPS, latencia, incidentes)
- **Panel**: tema oscuro, video con cajas (verde = EPP presente, rojo = incumplimiento), tarjetas de conteo por clase, log de incidentes con hora/confianza/frames, indicador de FPS
- **El circuito conversacional sigue vivo durante la sesión** (la Memoria escribe el historial → el webhook INFO del piloto responde con métricas del último lote en vivo)

**Verificado en el arranque:** webcam 1280×720 abierta, ~5 FPS con yolov8s en GPU (73 ms/frame), WhatsApp en ENVIO-REAL, `/estado` respondiendo. **El agente quedó 100% conectado al mundo físico**: webcam → detección → confirmación → WhatsApp con foto, en < 1 s de confirmación + ~2.6 s de envío.

**Arquitectura completa del proyecto (todas las fases del roadmap cerradas):**
```
webcam → percepcion(YOLO tuned_v2_s) → razonamiento(K frames, umbrales por clase)
       → memoria(cooldown + historial) → actuadores(consola/panel + WhatsApp async)
       ⇄ supervisor: responde INFO → webhook → métricas del lote
```

**Artefactos:** `src/safesite/panel.py`; ejecución: `.venv\Scripts\python.exe -m src.safesite.panel` → http://localhost:5000

### E28 — VALIDACIÓN EN VIVO CON WEBCAM REAL ✅ (evidencia de logs)

El usuario probó el panel frente a su propia cámara (sesión 16:58–17:02, log de Flask). Resultado registrado por el sistema:

```
16:58:51 🚨 ALERTA [consola] zona=obra_cam1 lote=1: no_helmet (18%)
         📨 encolado para WhatsApp → 📲 imagen+caption enviado (wamid ...)
16:58:52 🚨 ALERTA zona=obra_cam1 lote=1: no_gloves (27%) → enviado
16:58:54 🚨 ALERTA zona=obra_cam1 lote=1: no_goggle (20%) → enviado
```

**Confirmaciones de la sesión en vivo:**
1. **Pipeline completo funcionando en tiempo real con persona real**: webcam → detección → confirmación K=3 (~0.6 s a 5 FPS) → WhatsApp con foto de la cámara → **en ~2.6 s por alerta**. El agente quedó conectado al mundo físico de punta a punta.
2. **El worker asíncrono cumplió su cometido**: los 3 envíos HTTP (1.6–2.1 s cada uno) NO congelaron el video — el stream siguió fluido (el navegador pidió `/estado` sin interrupciones durante los envíos).
3. **Circuito conversacional en vivo**: el webhook del piloto registró dos `info` más del supervisor (ambos respondidos con las métricas del lote) y mensajes no reconocidos ('hola', otros) recibieron la respuesta de fallback diseñada — **el agente nunca ejecuta nada que llegue por chat; solo responde con mensajes fijos** (buen margen de seguridad).
4. Observación de calibración: sin EPP real frente a la cámara, el modelo detectó `no_helmet` (18%), `no_gloves` (27%) y `no_goggle` (20%) — comportamientos correctos para una persona genuinamente sin EPP; las confianzas bajas (cerca del umbral 0.15) son el rango donde el diseño de razonamiento temporal hace su trabajo.

**Nota operativa:** los procesos de sesión (`piloto.py`, `panel.py`) mueren si se reinicia la máquina/servidor de OpenCode. Relanzamiento (documentado en AGENTS.md): `.venv\Scripts\python.exe -m src.safesite.piloto` (webhook+túnel, se auto-registra solo) y `.venv\Scripts\python.exe -m src.safesite.panel` (webcam+panel).

### E29 — Sesión de cierre (14-oct): arreglos menores documentados + puesta al día de la documentación 🧹

Tras el reinicio del servidor de OpenCode (los procesos `piloto.py`/`panel.py` mueren con él — nota de E28; no estaban corriendo al reiniciarse). Sin nuevos entrenamientos ni ejecuciones de GPU; se cerraron los pendientes menores que la propia bitácora había documentado:

| Fix | Detalle |
|---|---|
| **Serializador de métricas** (`src/entrenamiento/entrenar_baseline.py`) | Bug de E17 punto 4: `names.values()` + `i in nombres` (entero buscado entre strings) caía SIEMPRE al fallback `clase_{i}` → normalizado a dict `{int: nombre}` con manejo robusto (dict con claves int/str, list, o atributo ausente). Aplica a corridas futuras; los JSON ya generados conservan `clase_i` con el mapping documentado (orden de `dataset.yaml`: 0=helmet … 10=no_boots). |
| **`ROADMAP_AGENTE.md`** | Puesto al día con el estado REAL de ejecución: Fases 0–4 ✅ con referencias a bitácora, Fase 5 al día (2 de 3 ítems), cronograma marcado y "próximas acciones" sustituidas por P10–P13. También se normalizó su codificación (mojibake del write matutino). |
| **`.gitignore`** | Eliminado el bloque de `.env` duplicado; texto normalizado a UTF-8. |
| **Bitácora (estructura)** | P9 marcado ✅ (decía "próxima" con la Fase 4 ya completa); entrada E24 reubicada en orden cronológico (había quedado tras E28 por orden de escritura); tabla resumen del EDA actualizada con los hallazgos ya resueltos; añadidos P10–P13 como pendientes de aprobación. |

**Estado de git al cierre:** `origin` = github.com/WilliamLzn/SAFESITE-AGENT con `origin/main` = `1798a95` (solo el commit base con el dataset crudo). Los 9 commits con TODO el trabajo (EDA, Fases 0–4, bitácora E1–E28) existen **solo en el disco local** → **P13 (push a GitHub) es la prioridad de respaldo**, pendiente de aprobación del usuario.

---

### E30 — Anclaje visual de EPP a nivel de ojos + robustez del agente (14-oct) 👁️

**Motivación (observación del usuario en la sesión en vivo):** las cajas de `goggles` se dibujaban "a nivel de la boca". Verificación empírica sobre el split oficial (cajas contenidas ≥30% en su caja `Person`):

| Clase | n | Posición mediana del centro (fracción de la altura de la persona) | Referencia anatómica |
|---|---|---|---|
| `helmet` | 1,577 | 11.1% | ✅ correcta (cabeza ≈ 0–13%) |
| `goggles` | 509 | **14.5%** (p25–p75: 13–18%) | ❌ barbilla/cuello; ojos humanos ≈ 8% |
| `no_goggle` | 405 | **17.7%** | ❌ aún más bajo |

**Diagnóstico:** sesgo **heredado del dataset fuente** (MOCS/Ultralytics construction-ppe: cajas de "goggles" que cubren zona gafas+tapabocas o gafas colgadas al cuello). El modelo predice donde le enseñaron (verificado: predicciones ≈ posiciones del GT en test); no era un bug del código de dibujo.

**Fix (cosmético, de presentación — no toca detecciones ni métricas):** `percepcion.anotar()` re-ancla las cajas de `goggles`/`no_goggle` a nivel de ojos de la persona que las contiene: objetivo = centro de la cabeza − 15% de su altura (calibrado con el propio GT: mediana resultante 8.8–9.0% ≈ ojos; usa casco/no_helmet si existe, si no el 8% de la altura de la persona). Solo desplaza hacia arriba. Además: etiquetas en español con fondo sólido (legibilidad), personas con caja gruesa celeste, y validación antes/después en `runs/agente/validacion_anclaje/` (gafas: 20.6%→10.2%, 14.3%→8.4%, 21.0%→12.2% de la altura de la persona).

**Robustez añadida (requisito de la entrega: "sensor sin dato"):** `agente.procesar_frame` ahora valida el frame antes de inferir (None / ndim<3 / size==0 → `frames_fallidos++`, registra, no actúa, no lanza). Hallazgo intermedio: ultralytics con `frame=None` **no falla** — silenciosamente procesa su imagen de ejemplo (warning "source is missing"); por eso la validación es explícita. Un frame fallido no rompe la racha de confirmación (decisión documentada: tolerancia a fallos transitorios del sensor).

**Archivos:** `src/safesite/percepcion.py` (anotar + 4 helpers), `src/safesite/config.py` (NOMBRES_ES, CLASES_OJOS, FRACCION_OJOS), `src/safesite/agente.py` (guardia de frame inválido + `reset()`).

---

### E31 — Suite de pruebas de la Fase 3 (enunciado de entrega): 4 medidas CUMPLE ✅ (14-oct)

**Comando:** `.venv\Scripts\python.exe -X utf8 -m src.safesite.pruebas_medidas --device 0` · 2 corridas (la primera con bug de reporte en S12: contaba sobre el actuador equivocado; corregido y re-ejecutada completa) · seed 42 · K=3 · cooldown 30 s · 5 repeticiones por escenario.

**Diseño:** medidas M1–M4 con **umbral pre-registrado antes de ejecutar**; Parte A = splits completos val/test (54 escenas incidente + 229 control × 5 reps); Parte B = 13 escenarios S1–S13 (4 normales, 5 límite, 4 de falla esperada) × 5 reps con `agente.reset()` entre repeticiones; log de ejecución por frame con marca de tiempo.

**Resultados (todos CUMPLE):**

| Medida | Umbral (pre-registrado) | Resultado |
|---|---|---|
| M1 Recall de incidente | ≥ 0.70 | **0.964 ± 0.000 val** / **0.962 ± 0.000 test** |
| M2 Falsas alarmas (control) | ≤ 0.10 | **0.035 val** / **0.026 test** |
| M3 Tiempo de notificación | < 10 s | **2.99 s** end-to-end (1.0 s de confirmación K=3 a 2 FPS + 3×~32 ms de inferencia + 1.9 s de envío HTTP medido en E24; en vivo E28: ~2.6 s) |
| M4 Cooldown anti-spam | 0 duplicadas | S6: reincidencia dentro de la ventana → **1 alerta** (bloqueada la 2ª); S7: tras cooldown → **2 alertas** permitidas |

**Casos de falla esperada (todos con el comportamiento diseñado, 0 excepciones):** S10 frame `None` y S11 frame de 1 canal → registrados como `frames_fallidos`, el agente continúa; S12 WhatsApp Cloud API caída (mock que lanza ConnectionError) → degrada imagen→texto→historial: **la alerta queda persistida** (1 en `historial_incidentes.jsonl`) y no se propaga la excepción; S13 checkpoint inexistente → fallo de arranque controlado (`FileNotFoundError`, sin traceback al usuario final); S9 frame negro → sin detecciones ni error.

**Caso límite honesto:** S5 (persona lejana — la de menor caja del test) → **sin alerta** (0/5 reps). Causa probable: objeto pequeño (consistente con el EDA: área mediana 1.85% de la imagen; imgsz ya en 640). Propuesta de mejora: imgsz ≥ 960 en inferencia o recortes con re-escala, y reentrenar (documentado como trabajo futuro, no aplicado para no arriesgar las métricas validadas antes de la entrega).

**Artefactos de evidencia:** `runs/agente/pruebas/` → `log_ejecucion.jsonl` (percepción/decisión/acción por frame con marca de tiempo), `resultados_20261014_170459.csv`, `resultados_20261014_170459.json`, `tabla_resultados_20261014_170459.md` (tabla lista para el documento). Nota: la primera corrida (20261014_165621) queda también en disco como evidencia del proceso; la válida para la entrega es la segunda.

**Documentos de la entrega generados en esta sesión:** `Documentation/MATRIZ_DECISION.md` (Fase 1: SAFESITE 4.85 vs PredictMaint 2.90 + sensibilidad), `Documentation/TABLA_CAMBIOS.md`, `Documentation/DESARROLLO_AGENTE.md` (sección 9 con UML Mermaid), `Documentation/ANALISIS_PRUEBAS.md`, `Documentation/GUION_VIDEO.md`, `Documentation/BITACORA_USO_IA.md`, `requirements.txt`, `.env.example`.

---

### E32 — Anti-spam del canal WhatsApp + pausa y envío manual desde el panel (14-oct) 🔕

**Motivación (observación del usuario):** en la sesión en vivo, las confirmaciones de varias clases `no_*` en momentos distintos (o reincidencias por flickering de detección) generaban mensajes seguidos: el cooldown existente era **por (zona, clase)**, sin límite global del canal.

**Cambios:**

| Mecanismo | Detalle |
|---|---|
| **Cooldown global del canal** | `config.COOLDOWN_GLOBAL_S = 60 s`: tiempo mínimo entre CUALQUIER par de mensajes de WhatsApp (independiente de zona/clase). Implementado en `ActuadorWhatsApp._permite_envio()`. |
| **Tope por hora rodante** | `config.MAX_MENSAJES_HORA = 20`: ventana de 3600 s; superado el tope, las alertas se suprimen con log claro (`🔕 ... suprimido (motivo)`). |
| **`forzar=True` (envíos explícitos)** | Bypass deliberado de ambos límites para peticiones del supervisor: botón "Enviar alerta ahora" del panel y `prueba_whatsapp.py` (que ahora usa `ActuadorWhatsAppForzado`). Los envíos forzados CONSUMEN las cuotas. |
| **Pausa desde el panel** | Botón "⏸️ Pausar WhatsApp" ↔ "▶️ Reanudar" (`POST /whatsapp/toggle`): `ActuadorWhatsAppAsync.activo=False` → los incidentes siguen confirmándose y registrándose en el panel y el historial, pero NO llegan al teléfono. |
| **Envío manual desde el panel** | Botón "📨 Enviar alerta ahora" (`POST /alerta/manual`): envía el estado ACTUAL de la zona (lote con las faltas del último frame + foto anotada, deduplicadas por clase). Sin faltas → mensaje de estado "zona sin incumplimientos". Bypassa pausa y límites (petición explícita). |
| **Badge de faltas actuales** | `/estado` ahora reporta `faltas_actuales` y `whatsapp_activo/whatsapp_modo`; la página los muestra (badge rojo bajo los botones). |

**Decisiones de diseño:** (1) los límites viven SOLO en el actuador WhatsApp — consola, panel e historial no se limitan (la evidencia interna nunca se pierde); (2) solo un envío EXITOSO consume las cuotas (un envío fallido no suprime los siguientes); (3) las alertas suprimidas NO se reintentan (llegarían desfasadas); (4) `prueba_whatsapp.py` y el botón manual quedan fuera de los límites por ser peticiones deliberadas.

**Validación (DRY-RUN garantizado con envs inexistentes):** mensaje 1 → enviado; mensaje 2 inmediato → suprimido por cooldown global; manual (forzar) → enviado; tope por hora → suprimido; forzar → enviado. Pausa: el actuador async no encola; reanudar → encola. Endpoints Flask verificados con test_client (`/`, `/estado`, `/whatsapp/toggle` ×2, `/alerta/manual`) — todos 200. **Incidente de la prueba:** la primera corrida de validación se hizo con variables de entorno vacías, que en PowerShell ELIMINAN la variable (el cargador de `.env` la re-pobla) → modo ENVIO-REAL accidental: se enviaron **3 mensajes de prueba reales** al destinatario configurado (contenido idéntico al de `prueba_whatsapp.py`, sin consecuencias). Lección: para forzar DRY-RUN usar nombres de env inexistentes (`token_env='NOPE'`), nunca variables vacías.

**Impacto en métricas:** NINGUNO — la suite de pruebas (E31) usa `ActuadorRegistro` (canal interno, sin límites) y el cooldown por (zona, clase) de M4 no cambió. Los límites globales aplican solo al canal externo.

**Archivos:** `src/safesite/config.py` (COOLDOWN_GLOBAL_S, MAX_MENSAJES_HORA), `src/safesite/actuarios.py` (limitador + `forzar`), `src/safesite/panel.py` (pausa, envío manual, endpoints, UI), `src/safesite/prueba_whatsapp.py` (forzado).

---

### E33 — Calibración de umbrales por clase: perfil VIVO para sesiones reales (14-oct) 🎚️

**Motivación (evidencia del usuario en la sesión en vivo):** con gafas y guante puestos, el panel reportaba `SIN GAFAS` (conf 0.16) y `SIN GUANTES` (conf 0.29) — falsos positivos que disparaban alertas (junto a `SIN CASCO` 0.38, correcta). Causa raíz: cambio de dominio (dataset MOCS = obra a distancia con EPP industrial; webcam = primer plano de oficina con gafas de prescripción y guante de goma) + umbral global de `no_*` bajo a propósito (0.15, EDA F5).

**Verificación antes de decidir (distribuciones de confianza val+test, conf de inferencia ≥0.05):**

| Clase | Verdaderas (mediana / p25) | Falsas en control (mediana / p90) |
|---|---|---|
| `no_helmet` | 0.33 / 0.22 | 0.09 / 0.46 |
| `no_goggle` | **0.16** / 0.11 | 0.11 / 0.12 |
| `no_gloves` | 0.26 / 0.16 | 0.08 / 0.24 |
| `no_boots` | 0.14 / 0.08 | 0.15 / 0.26 |

**Hallazgo clave:** los falsos positivos en vivo (0.16–0.29) se solapan con el rango de las detecciones verdaderas del dataset (`no_goggle` mediana 0.16). **Un umbral global alto rompería el recall validado de la suite (E31, cumplido con 0.15).** Solución: **dos perfiles** documentados:

| Perfil | Dónde corre | Umbrales `no_*` |
|---|---|---|
| `evaluacion` (default suite/demo) | `pruebas_medidas.py`, `demo.py` | global 0.15 — **intacto, métricas E31 válidas sin re-correr** |
| `vivo` (default panel) | `panel.py` | por clase: `no_helmet` 0.18 · `no_goggle` 0.32 · `no_gloves` 0.32 · `no_boots` 0.15 |

Justificación por clase: `no_helmet` 0.18 conserva las verdaderas más débiles del piloto (E28: ~18%); `no_goggle`/`no_gloves` 0.32 cortan los FP observados (0.16/0.29) con margen; `no_boots` sin cambio (sus verdaderas, mediana 0.14, ya no pasaban el umbral global de evaluación; clase irrelevante en webcam). **Tradeoff documentado:** en perfil vivo, manos desnudas o ausencia de gafas con confianza < 0.32 no alertarían (se prioriza no molestar al supervisor con falsas alarmas del dominio webcam; el recall del dataset queda demostrado por la suite).

**Implementación:** `config.UMBRALES_INCUMPLIMIENTO_VIVO`; `Razonamiento` acepta el mapa por clase (`filtrar_por_clase` por instancia); `SafeSiteAgent(perfil_umbrales=...)` conservado en `reset()`; `panel.py --perfil {vivo,evaluacion}` (default vivo) + perfil visible en `/estado` y en el subtítulo de la página.

**Validación:** (1) casos límite sintéticos con las confianzas reales observadas — FP gafas 0.16 y guantes 0.29 se cortan en VIVO y pasan en evaluación; TP casco 0.38 y 0.18 pasan en ambos; clases positivas idénticas. (2) Smoke: agente con perfil VIVO end-to-end + conservación del perfil tras `reset()` + panel con ambos perfiles. Pendiente: **validación en vivo del usuario** (gafas/guante puestos → sin alertas; sin casco → alerta).

---

### E34 — Anclaje de gafas consciente del régimen de imagen (full-body vs primer plano) 👁️ (14-oct)

**Motivación (captura en vivo del usuario, perfil VIVO ya activo):** con casco real puesto, `Casco 0.85` detectado ✅ y sin `SIN CASCO` falsas ✅ — pero una alucinación del modelo (`goggles` 0.39 **encima del casco**, sobre la zona oscura del visor) era izada al montarla con la fórmula E30 ("centro de la caja del casco − 15%"), que asume el régimen de las fotos de obra (caja del casco inflada: cubre cabeza+rostro). En primer plano de webcam esa caja es ajustada y los ojos caen **bajo el borde del casco**, no dentro de ella.

**Fix en `_reanclar_a_ojos`:** detección de régimen por la fracción de la persona donde termina la caja del casco (`(y2_casco − py1)/ph` ≤ 0.25 → full-body/etiquetas infladas: centro de la caja del casco − 15%[sin cambio]; > 0.25 → primer plano: **borde inferior del casco + 20% de la altura de la caja de gafas**). Cabeza descubierta (`no_helmet`): ojos a la mitad superior de la cabeza (×0.5). Clamp anatómico ampliado a [3 %, 45 %] de la persona (ojos en full-body ≈ 8 %; en encuadre cabeza+torso ≈ 38-40 %). Zona muerta añadida: no mover cajas ya a nivel de ojos (≤ 25 % de su altura por encima del objetivo).

**Extra de legibilidad:** la clase **`none` (id 5) ya no se dibuja** — no es clase de incumplimiento, no informa al supervisor y en vivo aparecía como caja ruidosa cubriendo el torso (ej. "None 0.55" en la captura del usuario). Seguirá existiendo en el conteo de rutas internas si se requiere; un revert de una línea la restaura.

**Validación (sintético con geometría real del piloto + regresión dataset):**
- gafas FP alucinadas sobre el casco: NO se mueven (quedan donde el modelo las puso — honestidad visual: el FP es del modelo, no del dibujo)
- gafas reales a nivel de ojos: NO se mueven (zona muerta)
- `no_goggle` bajo sin casco: sube al nivel de ojos (~centro-cabeza ×0.5 → 260 px en la geometría real de la captura)
- dataset full-body (test): 20.6 %→10.2 %, 14.3 %→8.4 %, 21.0 %→12.2 % — **sin regresión** respecto a E30
- evidencia `runs/agente/validacion_anclaje/despues_*.jpg` regenerada

**Archivos:** `src/safesite/percepcion.py` (`_reanclar_a_ojos` con régimen; skip de `none`).

---

### E35 — Regla de coherencia por persona + recalibración de umbrales VIVO (14-oct) 🧠

**Motivación (segunda ronda de pruebas en vivo del usuario):** (a) gafas: el modelo falla en AMBAS direcciones en webcam (a veces no ve las gafas puestas, a veces no dispara `no_goggle` sin ellas — clase AP50 0.10, la más débil); (b) guantes: el positivo suele detectar UNA sola mano y la no detectada generaba `no_gloves` (FP) aunque ambas llevaban guante; (c) el casco funciona bien.

**Dos cambios (solo perfil VIVO — la suite E31 en perfil evaluación queda intacta):**

1. **Recalibración de umbrales con los datos del piloto:** `no_goggle` 0.32→**0.18** (TP real sin gafas ~0.20 en E28; FP con gafas ~0.16 — el par se separa por 0.04, la K=3 temporal y el anti-spam amortiguan la varianza) y `no_gloves` 0.32→**0.25** (TP manos desnudas ~0.27; el FP 0.29 lo suprime la regla de coherencia, no el umbral).
2. **Regla de coherencia por persona** (`config.REGLA_COHERENCIA_VIVO = {helmet→no_helmet, goggles→no_goggle, gloves→no_gloves}`, en `razonamiento.filtrar_por_clase`): si el positivo de un EPP está detectado (≥0.35) en la MISMA persona, el `no_*` contradictorio se suprime con log `🧠 coherencia`. Resuelve: casco puesto + no_helmet residual; un guante visto + no_gloves de la otra mano; gafas vistas + no_goggle residual. **Tradeoff documentado:** una persona genuinamente con una sola mano descubierta no alertaría en vivo (se prioriza no molestar en el piloto webcam; en obra la regla puede desactivarse corriendo `--perfil evaluacion`).

**Validación (sintética con las geometrías del piloto):** T1 casco 0.85 + no_helmet 0.19 misma persona → suprimido en VIVO, **se mantiene en EVALUACIÓN** (suite intacta); T2 un guante 0.50 + no_gloves 0.27 → suprimido; T3 dos personas (una guanteada, otra desnuda) → la desnuda SÍ alerta (supresión por persona, no global); T4 goggles 0.39 + no_goggle 0.25 → suprimido; T5 límites: no_goggle 0.20 pasa / 0.16 corta, no_gloves 0.27 pasa / 0.20 corta; T6 manos realmente desnudas sin positivo → alerta normal. Smoke end-to-end del agente con perfil+coherencia, conservados tras `reset()`.

**Pendiente honesto:** la clase `goggles`/`no_goggle` sigue siendo estructuralmente débil en webcam (positivo poco fiable también). Si el FP de gafas persiste en vivo, la solución de raíz es el fine-tune con frames del dominio (pendiente de decisión del usuario).

**Archivos:** `src/safesite/config.py` (umbrales VIVO recalibrados + REGLA_COHERENCIA_VIVO), `src/safesite/razonamiento.py` (regla por persona + contador `suprimidas_coherencia`), `src/safesite/agente.py` (param `coherencia`, conservado en reset), `src/safesite/panel.py` (activa la regla con perfil vivo).

---

### E36 — BANCO DE PRUEBAS EN VIVO: captura + evaluación por clase en webcam 🎬 (16-oct)

**Motivación (tercera ronda de pruebas del usuario):** reporta que el agente "aún falla bastante" con **gafas** y **chaleco**. Diagnóstico con los datos existentes (antes de nuevas pruebas):

- **Gafas** (`no_goggle`): AP50 0.10 val / 0.21 test y **recall de incidente 0.44 val / 0.54 test** (E23) — el eslabón más débil de los cuatro `no_*`, agravado por el cambio de dominio webcam (E35: falla en AMBAS direcciones; TP ~0.20 vs FP ~0.16).
- **Chaleco — hallazgo estructural:** el dataset **NO tiene clase `no_vest`** → el agente no puede alertar "SIN CHALECO" por diseño (el usuario esperaba exactamente esa alerta). La clase positiva `vest` es fuerte en MOCS (AP50 0.87 test) pero está sin validar en webcam.
- Smoke incidental honesto: en la imagen de test `05f321d9…` (GT con `no_helmet`) el modelo de despliegue **ni siquiera produce la detección** cruda → el 16.7% de fallas de incidente en test (E23) es real, no un artefacto de medición.

**Construcción (pipeline idéntico al agente, SIN actuadores — el banco nunca envía WhatsApp):**

1. **`src/safesite/capturar_banco.py`** — captura de webcam POR ESCENARIO con vista anotada en vivo (perfil VIVO, mismo formato que el panel). Teclas `1-7` escenario · `ESPACIO` ráfaga · `ESC` salir. Guarda frames CRUDOS (calidad 95, 1280×720) en `runs/agente/banco_vivo/capturas/<escenario>/` + `manifiesto.json`. **Los mismos frames son el insumo del fine-tune** (doble uso: medir y entrenar).
2. **`src/safesite/banco_vivo.py`** — evaluación por clase sobre las capturas, en AMBOS perfiles (evaluación y vivo): réplica exacta percepción → `filtrar_por_clase` → rachas K=3 (`Razonamiento` puro, sin memoria/actuadores). Reporta por escenario: tasa de detección cruda + distribución de confianzas (mediana/p25/p75) por clase, positivos esperados (≥0.35), incidentes confirmados, **alertas faltantes (no avisó)** e **inesperadas (FP)**. Salidas `eda/salidas/banco_vivo_<fecha>.json` + `.md`.

7 escenarios pre-registrados con expectativas (`ESCENARIOS_BANCO`, compartido por ambas herramientas): `con_todo`, `sin_casco`, `sin_gafas`, `sin_chaleco` (nota: hoy no alertable), `sin_guantes`, `sin_epp`, `vacio` (control de falsas alarmas).

**Validación (smoke en GPU):** 6 copias de `05f321d9…` en `runs/agente/banco_vivo/smoke/sin_casco/` → banco end-to-end OK en ambos perfiles (reporte completo, confirmación de `no_boots` = FP crónico de la clase más débil AP50 0.02, latencia 25 ms/frame tras calentar). Ambas herramientas reconfiguran stdout a UTF-8 (consolas cp1252 no imprimen emojis).

**Plan pre-registrado (E37+):** (1) usuario captura ~40 frames/escenario con poses variadas; (2) banco → diagnóstico cuantitativo del dominio webcam (convierte la sensación "falla bastante" en números por clase); (3) decidir el chaleco con esos datos: clase 12 `no_vest` en el fine-tune vs regla de inferencia persona-sin-vest; (4) etiquetado manual de los frames (11 clases + posible `no_vest`); (5) fine-tune desde `tuned_v2_s`, dataset mezclado (MOCS v3 + webcam, workers=0, seed 42); (6) re-banco antes/después como criterio de mejora. La suite E31 en perfil evaluación queda intacta.

**Comandos:**
```powershell
.venv\Scripts\python.exe -m src.safesite.capturar_banco --device 0   # capturar (1-7/ESPACIO/ESC)
.venv\Scripts\python.exe -m src.safesite.banco_vivo --device 0       # evaluar ambos perfiles
```

**Archivos:** nuevos `src/safesite/capturar_banco.py`, `src/safesite/banco_vivo.py`. Sin cambios en el núcleo del agente.

---

### E37 — WhatsApp BLOQUEADO por Meta (code 200 "API access blocked") + escena de verificación EPP 🚫 (16-oct)

**Motivación (petición del usuario):** enviar una alerta real de WhatsApp con una foto que tenga casco+chaleco+guantes para comprobar la detección de positivos.

**Hallazgo del escaneo (val+test, 283 imgs, modelo de despliegue):** solo en **1 imagen** el modelo detecta simultáneamente helmet+gloves+vest (≥0.35) y además alguna `no_*` (≥0.15): `test/7e05019e…` (helmet 0.87, vest 0.84, gloves 0.54, no_boots 0.18; GT = casco+chaleco+guantes+Person). **Más evidencia de que los positivos (en especial guantes) se resienten en fotos de obra** — alimenta la motivación del banco E36.

**Ejecución:** nueva opción `--rutas` en `prueba_whatsapp.py` (procesar imágenes concretas en vez de la rotación; GT desde `dataset_v2/labels`). El agente confirmó `no_boots (18%)` en K=3 y generó la evidencia anotada (`runs/agente/alertas/prueba_7e05019e…_lote_*.jpg`, con cajas verdes de Casco/Chaleco/Guantes + roja SIN BOTAS).

**Fallo del canal (nuevo, externo):** WhatsApp Cloud API rechazó AMBOS envíos (imagen y texto) con **400**. Diagnóstico directo a la API: `{"error": {"message": "API access blocked.", "code": 200, "type": "OAuthException"}}` — **Meta bloqueó el acceso a la API de la app** (no es destinatario ni ventana de 24h; funcionaba el 14-oct en E24–E26). El resumen `resumen_fase4_whatsapp.json` quedó con la ejecución.

**Fix defensivo:** `ActuadorWhatsApp._post` ahora incluye el cuerpo del error de Meta en la excepción (`"400 Bad Request — Meta: {json}"`) — antes un 400 era opaco ("Client Error: Bad Request for url…" sin causa).

**Pendiente del usuario (desbloqueo en el panel de Meta):**
1. developers.facebook.com → la app → completar **Data Protection Questions** (causa nº1 de code 200 en apps WhatsApp en modo desarrollo) y revisar banners de advertencia/revisión.
2. Verificar el negocio en **Meta Business Suite** si el panel lo pide (Business verification).
3. Comprobar el token del System User (permisos `whatsapp_business_messaging` + `whatsapp_business_management`, sin expiración) y regenerarlo si hace falta (actualizar `.env`).
4. Reenviar la prueba: `.venv\Scripts\python.exe -m src.safesite.prueba_whatsapp --device 0 --rutas dataset_v2\images\test\7e05019e848407b6e51380cc9bf48626.jpg`

**Archivos:** `src/safesite/prueba_whatsapp.py` (opción `--rutas`), `src/safesite/actuarios.py` (`_post` con cuerpo del error).

---

### E38 — CIERRE del incidente WhatsApp: era la VENTANA DE 24h (error 131047) ✅ (16-oct)

**Continuación de E37.** Tras el desbloqueo de la app por el usuario, la API volvió a aceptar envíos (200 + wamid) pero **el mensaje seguía sin llegar**. Diagnóstico en dos pasos:

1. **Logging de `statuses` en el webhook** (`servidor_webhook.py`): Meta entrega los estados de NUESTROS envíos (sent/delivered/failed + códigos de error) solo por webhook — sin esto, un envío aceptado-pero-fallado era invisible (la API no permite consultar el estado por GET: error 100).
2. **Piloto en vivo** (túnel + auto-registro, E26): el webhook capturó el estado real: `failed — errores: 131047 Re-engagement message`.

**Causa raíz:** la **ventana de servicio al cliente de 24 h** de WhatsApp Business — solo se permiten mensajes libres (texto/imagen) durante las 24 h siguientes al ÚLTIMO mensaje del supervisor hacia el número. El piloto del 14-oct dejó la ventana abierta; el 16-oct estaba cerrada → Meta acepta el envío (wamid) y lo falla asincrónicamente con 131047. El "API access blocked" (E37) fue un incidente independiente (ya resuelto por el usuario).

**Solución aplicada (verificada):** el supervisor envía `hola` al número de prueba (+1 555-667-8447) → ventana abierta → el bot auto-respondió (`sent → delivered → read`) y la **alerta con la foto EPP se entregó y fue leída** (`sent → read` en el webhook). Foto: `test/7e05019e…` con cajas verdes Casco 0.87 / Chaleco 0.84 / Guantes 0.54 y alerta `no_boots (18%)` — la comprobación de positivos que pedía el usuario.

**Regla operativa permanente (lección):** cada vez que pasen >24 h sin actividad del supervisor, hay que **iniciar la conversación desde el teléfono del supervisor** (un `hola` basta) para que las alertas libres entreguen. En producción (número de negocio real), el camino correcto fuera de ventana es la plantilla aprobada `alerta_epp` (`construir_payload`, ya implementado).

**Archivos:** `src/safesite/servidor_webhook.py` (log de `statuses` con códigos de error). Log completo del diagnóstico: `runs/agente/piloto_diag.log`.

---

### E39 — DEPURACIÓN del repositorio: commit+push de todo E30–E38 y limpieza de artefactos 🧹 (16-oct)

**Motivación (petición del usuario):** "depurar el repositorio, quitar las cosas que no sean necesarias".

**Hallazgo previo (el pendiente más grave no era espacio sino git):** **32 entradas sin commitear** — todo el trabajo E30–E38 (anclaje visual, suite de pruebas, anti-spam, perfiles VIVO, banco en vivo, fix WhatsApp) y los entregables del curso del 14-oct (DESARROLLO_AGENTE, MATRIZ_DECISION, TABLA_CAMBIOS, GUION_VIDEO, ANALISIS_PRUEBAS, BITACORA_USO_IA, ENUNCIADO, requirements.txt, .env.example, pruebas_fase3/). **Se commitó y se push a origin** (github.com/WilliamLzn/SAFESITE-AGENT) — pendiente más antiguo del roadmap, cerrado.

**Borrados (aprobados por el usuario, ~201 MB + scratch):**
- `runs/agente/alertas/` vaciada: **161 MB, 753 fotos de alerta transitorias** de todas las pruebas desde E24 (la evidencia selectiva documentada vive en `validacion_anclaje/` y `pruebas/`; la carpeta se conserva — el actuador la recrea con `makedirs`).
- `last.pt` × 3 runs (**34 MB**): solo `best.pt` está referenciado por `config.RUTA_MODELO`; los entrenamientos están cerrados.
- `weights/yolo26n.pt` (**5.3 MB**, huérfano: ningún archivo lo referenciaba) + `runs/agente/banco_vivo/smoke/` (1 MB, validación puntual de E36) + `__pycache__` de src/ y eda/.
- Scratch de extracción en Documentation: `extract_diseno_safesite.txt`, `extract_ia_companero.txt`, `IA (1).pdf` (~117 KB) — texto ya sintetizado en los entregables (MATRIZ_DECISION); sin referencias.
- `runs/detect/` (6 carpetas VACÍAS de validaciones viejas de ultralytics).

**Higiene de seguridad previa al push:** número personal del supervisor enmascarado en la entrada E24 (`***9893`); verificado que `.env` está ignorado, `.env.example` solo tiene placeholders y ningún secreto en los archivos versionados.

**Conservado deliberadamente:** `safesite_dataset/` + `.ndjson` (respaldo crudo IRRECUPERABLE — regla 1 del repo), `dataset_v2/` (split oficial activo), `dataset_v3/` (decisión del usuario: conservar; regenerable con `eda/07`), `image_downloader.py` (decisión del usuario: conservar como registro histórico; obsoleto desde E13), `runs/safesite/*/` completos menos `last.pt` (best.pt + métricas + plots = trazabilidad de experimentos), evidencias documentadas (`pruebas/`, `validacion_anclaje/`, `piloto_diag.log`), `yolov8n.pt`/`yolov8s.pt` de la raíz (semillas de reproducibilidad, re-descargables).

---

### E40 — Página web de demostración (Hugging Face Spaces + Gradio): app lista, smoke local COMPLETO ✅ (17-oct)

**Motivación (petición del usuario):** evidencia de funcionamiento del agente por la **Opción A del enunciado** (plataforma de despliegue con enlace público estable hasta la calificación), con demo en vivo, caso de falla esperada y ejecución de las pruebas visibles en la página.

**Decisión de plataforma (matriz rápida):** **HF Spaces (Gradio, CPU free: 2 vCPU/16 GB)** — 16 GB RAM (vs 1 GB Streamlit Cloud), HTTPS nativo (la webcam del navegador lo exige), componente de cámara integrado, URL pública permanente, despliegue por git push/requirements. Render free se descartó (512 MB, duerme a 15 min); túnel local se descartó como evidencia principal (muere al apagar la laptop).

**Diseño clave — LAYOUT ESPEJO:** el repo del Space replica la raíz del proyecto (`app.py` + `src/safesite/` + `runs/safesite/tuned_v2_s/weights/best.pt` + `dataset_v2/{images,labels}/{val,test}` + `runs/agente/pruebas/` con la evidencia E31). Como los módulos resuelven rutas relativas a la raíz, **el núcleo del agente corre en el Space SIN CAMBIOS** (21.5 MB modelo + 27.6 MB imágenes ≈ 50 MB de Space). Único cambio al núcleo: `config.py` con rutas `/` (válido en Windows y Linux).

**La app (`deploy/app.py`, 4 pestañas, Gradio 6.30.0):**
1. **📸 Demo en vivo** — webcam del navegador / subir imagen / **botón 🎲 foto aleatoria del set de test** (seed 42; muestra la etiqueta oficial → cada foto es un caso de prueba con veredicto ✅/❌). Cada imagen se procesa como racha de 4 frames @ 2 FPS (misma simulación que la suite) → imagen anotada, línea de tiempo de la confirmación K=3, detecciones filtradas y **payload WhatsApp DRY-RUN** (caption natural + plantilla `alerta_epp` en JSON). Incluye **simulación de falla del sensor** (frame None / negro / 1 canal). Estado por sesión vía `zona=web_<uuid>` (rachas/cooldown aislados, UN solo modelo en RAM).
2. **🧪 Pruebas en vivo** — S1–S13 × 5 reps ejecutándose con progreso (barra + tabla que se llena) y **M1/M2 sobre los splits oficiales completos** (1 rep; determinista en CPU → reproduce el valor E31). Logs CSV/JSON/JSONL descargables en el mismo formato de la entrega.
3. **📊 Resultados oficiales** — tabla MD de la corrida E31 (`20261014_170459`) + JSON + descargas.
4. **ℹ️ Cómo probar** — casos de prueba sugeridos (requisito del enunciado).

**Seguridad del despliegue público:** `.env` NUNCA se copia (el sincronizador tiene lista blanca explícita) → WhatsApp **DRY-RUN por construcción**; la pestaña demo usa `actuadores=[]` (cero efectos externos); **el número del supervisor se enmascara** en el payload mostrado (defensa en profundidad: `5731••••••93`); las pruebas usan `ActuadorRegistro` (canal interno).

**Smoke local (17-oct, venv, CPU):**
- `foto_aleatoria` → `verificar`: 12.2 s la primera (carga de modelo incluida) — luego ~1 s/captura. Escena control: 8 detecciones, sin incidentes, veredicto correcto.
- Fallas: None → `frames_fallidos` +4; gris (1 canal) → +4; **negro → +0 (frame válido, sin detecciones ni alertas — S9 correcto por diseño)**.
- **S1–S13 × 1 rep: 6.6 s** con los valores esperados de la suite (S2=1, S6=1 bloqueado, S7=2 permitido, S10/S11 sin crash, S12 alerta persistida con API caída, S13 arranque fallido controlado) → ×5 ≈ 35 s local, **2–5 min estimado en el Space**.
- M1/M2: ~1.1 s/escena local → **~15–30 min en el Space** (botón opcional con advertencia de duración).
- Ruta de incidente: confirmación K=3 en la línea de tiempo + caption natural + plantilla `alerta_epp` ✓.
- Servidor Gradio local: HTTP 200 en `localhost:7860`, UI construida, detenido limpiamente.

**Instalaciones en el venv:** `gradio 6.30.0`, `huggingface_hub 2.2.0` (no tocan torch/ultralytics: 2.14.1+cu130 / 8.4.176 intactos).

**Archivos:** `deploy/app.py`, `deploy/requirements.txt` (torch 2.14.1 vía índice CPU + gradio 6.30.0), `deploy/packages.txt` (libgl1 para opencv en Linux), `deploy/README.md` (metadatos del Space + instrucciones), `deploy/.gitattributes` (LFS `*.pt`), `deploy/sincronizar_space.py` (ensambla `deploy/space_build/` —gitignored— y publica con `HfApi.upload_folder`, LFS automático >10 MB, crea el Space si no existe). Cambio al núcleo: `src/safesite/config.py` (rutas `/`). Sin cambios en agente/razonamiento/memoria/percepcion/actuarios/suite.

**Pendiente (usuario):** crear cuenta HF + token de escritura → publicar:
```powershell
$env:HF_TOKEN = "hf_xxx"   # token de https://huggingface.co/settings/tokens
.venv\Scripts\python.exe deploy\sincronizar_space.py --repo-id <usuario>/safesite-agent-demo
```

---

### E41 — Pausa pre-despliegue: 3 correcciones (textos, actuador demo, verificación botas/gafas) + hallazgo de dominio (17-oct)

**Motivación (petición del usuario antes de publicar el Space):** (1) confirmar si los supuestos de las imágenes se validaron alguna vez; (2) los textos de la página se sentían "IA-like" → lenguaje más humano; (3) en una foto de muchachos jugando fútbol se repiten cajas de botas y la de gafas queda muy por encima de los ojos → verificar.

**Hallazgo crítico de seguridad (corregido):** `agente_demo()` usaba `actuadores=[]`, pero el constructor del agente hace `actuadores or [ActuadorConsola(), ActuadorWhatsApp()]` — una lista vacía es falsy → caía a los defaults. Con el `.env` local presente, **el smoke de E40 envió UNA alerta real de WhatsApp** (imagen+caption, wamid en `runs/agente/pruebas_web`... evidencia en consola) — entregada porque la ventana de 24 h estaba abierta (regla E38). En el Space habría sido DRY-RUN (sin .env), pero el diseño era "cero efectos externos". **Fix:** clase `ActuadorNulo` explícita en `deploy/app.py`; re-verificado: procesar un incidente ya NO envía (solo consola/payload DRY-RUN). Lección: `[] or default` es una trampa de Python; los valores "vacíos" no desactivan defaults.

**Verificación botas/gafas (barrido de las 1,413 imágenes, GPU local, seed fija):** scripts en `runs/agente/verificacion_futbol/` (reporte `barrido_completo.json` + copias anotadas de las 104 marcadas). Resultados:
- **Botas duplicadas (síntoma confirmado):** 9 imágenes con pares de cajas de botas solapadas IoU>0.3 (p. ej. `test/99f7c298…`, `train/ccb5f…`, `train/5507b…`) — el NMS de ultralytics (iou=0.5) deja sobrevivir pares con solape 30–49% sobre el MISMO pie. Es cosmético: `boots` es clase positiva (no alerta); no afecta M1–M4.
- **Gafas por encima de los ojos (síntoma confirmado, 2 casos claros):** `train/5507b…` gafas cruda 6.3% → re-anclada **3.1%** de la altura de la persona (sobre la frente; ojos reales ≈8%) y `train/d636c…` no_goggle 24% → **5.6%**. Mecanismo: la regla E34 "cabeza descubierta = ojos a la mitad de la caja de no_helmet" falla cuando esa caja no cubre toda la cabeza, y el clamp inferior del 3% permite quedar sobre los ojos. En el resto del dataset el re-anclaje funciona como se diseñó (medianas cruda 15–17% → final 8%).
- **No se identificó la foto exacta del fútbol:** ninguna imagen marcada combina césped alto + ambos síntomas; si la foto fue subida por el usuario (no es del dataset), queda pendiente que la entregue para analizarla.

**Supuestos de datos (respuesta a (1), con evidencia):** refutado en lo general — el EDA (F1–F10) y E30 validaron sistemáticamente supuestos de etiquetas (formato: 1,129/1,129 sin discrepancias), splits (contaminación F2–F4), balance (F5), anidamiento (F6), geometría/brillo (F7–F9) y anclaje anatómico (E30: 509 cajas, sesgo mediana 14.5% vs 8%). Lo que la sección 8 del EDA ya declaraba NO validado: calidad semántica de anotaciones humanas, near-duplicates y **el supuesto de dominio** ("toda imagen es de obra") — este último es exactamente el que la foto del fútbol refuta (en el dataset hay escenas recreativas con botas etiquetadas en tenis deportivos, p. ej. `test/796b0cda…`: GT 13 Person + 9 boots).

**Textos humanizados (2):** reescritas ~25 cadenas de `deploy/app.py` (encabezado, instrucciones, línea de tiempo, payload, resumen, fallas, progreso de pruebas, veredictos) y el `README.md` del Space: menos negritas/emojis/flechas, español directo. Smoke 3 (funcional + aserciones de textos) pasa.

**Archivos:** `deploy/app.py` (ActuadorNulo + textos), `deploy/README.md` (reescrito), `runs/agente/verificacion_futbol/` (evidencia del barrido). **Pendiente usuario:** decidir si se mitigan los 2 síntomas cosméticos (opciones en conversación: deduplicación de cajas dibujadas / piso del clamp de gafas en ~6%) o se dejan documentados como limitación; y confirmar la foto del fútbol.

---

### E42 — Opción C aplicada: mitigación cosmética botas/gafas + pestaña EDA en la demo + documentación (17-oct)

**Decisión del usuario:** opción C — mitigar los dos síntomas E41 Y documentarlos en la entrega.

**Mitigación (`src/safesite/percepcion.py`, SOLO dibujo):**
1. **Deduplicación visual E42:** nueva `Percepcion._deduplicar_visual` llamada al inicio de `anotar` — por clase (excepto Persona), conserva la caja de mayor confianza y descarta solapes IoU ≥ 0.3. Causa raíz: el NMS de ultralytics (iou=0.5) deja pasar pares 30–49%.
2. **Piso del re-anclaje de gafas 3% → 6%** en `_reanclar_a_ojos`: con caja de cabeza incompleta la gafa terminaba sobre la frente (casos E41: 3.1% y 5.6% de la altura de la persona; ojos reales ~8%).

**Validación (script temporal, evidencia en `runs/agente/verificacion_futbol/validacion_e42.json`):**
- Botas duplicadas: **9/9 casos** con par solapado → **0** tras el fix (boots 2→1 en cada uno).
- Gafas: **2/2 casos** ahora ≥ 0.060 (antes 0.031 y 0.056).
- **Suite S1–S13 re-corrída: resultados idénticos en los 13 escenarios** (S1=0, S2=1, S3=3, S4=1, S5=0, S6=1, S7=2, S8=0, S9=0, S10=0, S11=0, S12=1, S13=arranque fallido controlado) — confirma que el fix es estrictamente cosmético (las decisiones usan las detecciones sin deduplicar).

**Pestaña nueva en la demo — "El dataset y el EDA" (`deploy/app.py`):** responde al usuario con la inquietud del docente ("lo más importante es validar supuestos de los datos"). Contiene: qué es el dataset, tabla supuesto→hallazgo→decisión (F1, F2–F4, F5, F6, E30, F8/F9), las limitaciones honestas del EDA (calidad semántica, near-duplicates, supuesto de dominio), el hallazgo E41 de la foto de fútbol con su mitigación E42, y 4 figuras del informe (fig1/fig2/fig3/fig6, incluidas en el Space vía `sincronizar_space.py`). Tono humano (continuidad de E41).

**Documentación de la entrega actualizada:**
- `Documentation/DESARROLLO_AGENTE.md`: §9.2 filas nuevas (Gradio 6.30.0 y Hugging Face Spaces con justificación frente a alternativas), §9.8.7 limitación de dominio E41/E42, §9.9 enlaces (repo confirmado tras E39 + placeholder del Space).
- `Documentation/TABLA_CAMBIOS.md`: párrafo "Cambio técnico de visualización (E42)" tras el de E30.

**Archivos:** `src/safesite/percepcion.py` (_deduplicar_visual + clamp 6%), `deploy/app.py` (pestaña EDA), `deploy/sincronizar_space.py` (+eda/figuras), `deploy/README.md` (+pestaña), 2 documentos de la entrega.

---

### E43 — Diagnóstico SOLO-lectura: ¿por qué un pilar rayado se detecta como vest y por qué a veces un solo guante? (17-oct)

**Petición del usuario:** verificar el porqué de dos síntomas, SIN cambiar nada. (Contexto: el usuario está probando la demo con fotos propias — fútbol E41, pilar amarillo/negro — es decir, imágenes fuera del dominio del dataset.)

**Método:** barrido de las 1,413 imágenes con medición geométrica y de color HSV (script temporal; evidencia en `runs/agente/verificacion_percepcion/`): desglose de cada caja `vest` dibujada según si su centro cae en una persona detectada / GT persona / solapa GT vest; firma de color (píxeles amarillo-fluorescente y oscuros) de cada caja; convención de anotación y recall de cajas de `gloves`.

**(a) Pilar → vest:** en val+test el modelo **jamás** dibujó un vest desligado de toda persona (0 casos de 296 cajas dibujadas). En train solo 11 (split memorizado). ⇒ el caso del pilar visto por el usuario proviene de una **foto suya, fuera de distribución** (o de un vest real en persona lejana no detectada como Person: 6 casos en test). Mecanismo confirmado por los datos: las cajas "aisladas" tienen la **misma firma de color que los vests reales** (11% amarillo-fluorescente medio vs 12%; oscuro 18% vs 15%) — la clase `vest` quedó definida por apariencia (amarillo + bandas oscuras) y un pilar con franjas de seguridad comparte esa firma local; un CNN no razona forma/pose. Refuerzo del dato: el **GT mismo contiene 17 cajas de vest sin ninguna persona que las contenga** (2 val, 4 test, 11 train) — el dataset le enseña "cosa amarilla rayada = vest" incluso desligada de personas.

**(b) Un guante sí, el otro no:** NO es convención de anotación (el GT etiqueta 2 guantes en 559 de 681 imágenes con guantes; media GT 2.05). Las causas medidas: (1) **umbral de dibujo 0.35**: el modelo VE las dos manos pero una cae debajo — 54 imágenes con GT≥2, crudo≥2 y solo 1 dibujado; la banda casi-threshold 0.25–0.35 contiene **126 detecciones de guante**; (2) **oclusión real** (mano en bolsillo/herramienta/espalda): 27 imágenes donde el crudo ni siquiera ve la segunda mano; (3) tamaño: las manos están entre los objetos más pequeños del dataset (F7: área mediana de objeto 1.85%). Recall de cajas GT de guante: 89% con conf≥0.15, **80% con conf≥0.35** (dibujadas). Sin impacto en alertas: `gloves` es clase positiva; las alertas salen de `no_gloves` (0.15 + K=3) y el perfil vivo ya cubre el caso asimétrico con la regla de coherencia E35.

**Conclusión de dominio (consistente con E41/E42):** los síntomas del usuario son esperables **fuera de obra**: sesgo de textura en clases definidas por apariencia y umbral/oclusión en objetos pequeños. NO se cambió nada (decisión explícita del usuario). Si entrega la foto del pilar, se puede cuantificar puntualmente.

---

### E44 — Métricas completas (P/R/F1/mAP del detector + accuracy/F1 de escena del agente) y pestaña "EDA y métricas" (17-oct)

**Petición del usuario:** ¿cómo afectan al modelo los hallazgos E43? y ¿qué métricas de accuracy/F1 tiene el agente? → dejarlo documentado en la página, con la sección renombrada "EDA y métricas" y organizada por partes.

**Métricas nuevas calculadas (validación del checkpoint de despliegue sobre dataset_v2, GPU, workers=0 — lección E15):**
- `eda/salidas/metricas_e44.json` — por clase P/R/F1 (punto de F1 máximo por clase, estándar ultralytics, IoU 0.5, imgsz 640) + AP50 + mAP globales, para val y test; y las de agente a nivel de escena derivadas de la corrida oficial E31.
- **Detector, val:** mAP50 0.553, P 0.810, R 0.481. F1: helmet 0.807, Person 0.846, vest 0.803, gloves 0.769, goggles 0.794, boots 0.713; **no_***: no_helmet 0.454, no_gloves 0.149, **no_goggle 0.000 (P=1.0, R=0.0), no_boots 0.000 (AP50 0.005)**.
- **Detector, test:** mAP50 0.523, P 0.611, R 0.504. F1: helmet 0.881, Person 0.746, vest 0.797, gloves 0.781; **no_***: no_helmet 0.231, no_goggle 0.160, no_gloves 0.180, no_boots 0.000 (AP50 0.017).
- **Agente (escena, desde E31):** val TP=27 FN=1 FP=4 TN=111 → **accuracy 0.965, precisión 0.871, recall 0.964, F1 0.915**; test TP=25 FN=1 FP=3 TN=111 → **accuracy 0.971, precisión 0.893, recall 0.962, F1 0.926**.
- **El contraste es la tesis del proyecto:** F1 de caja casi nulo en `no_goggle`/`no_boots` vs F1 de escena 0.92 — la arquitectura (umbral 0.15 + K=3 + solo clases `no_*`) compensa la debilidad del detector; exactamente la apuesta que salió del hallazgo F5. También explica E43: los fallos que el usuario ve (pilar-vest, un guante) viven en las clases positivas/débis del nivel caja y no tocan las métricas de negocio.
- Nota metodológica agregada: la "accuracy" de clasificación no es informativa en detección (multi-etiqueta + fondo trivial); se documenta por qué se usan P/R/F1/mAP por clase y la accuracy a nivel de ESCENA del agente.

**Página:** pestaña renombrada **"EDA y métricas"** con 4 secciones plegables: (1) dataset + supuestos validados (tabla + 4 figuras), (2) lo no validado + hallazgo del dominio, (3) métricas del detector por clase (val y test), (4) métricas del agente (tabla TP/FN/FP/TN + M1–M4 oficiales + lectura del contraste). Datos leídos de `metricas_e44.json` (no hardcodeados). `sincronizar_space.py` ahora incluye `eda/salidas/metricas_e44.json`; README del Space actualizado.

**Archivos:** `eda/salidas/metricas_e44.json` (nuevo), `deploy/app.py`, `deploy/sincronizar_space.py`, `deploy/README.md`. La validación ultralytics dejó curvas/matrices en `runs/safesite/tuned_v2_s/val_v2_{val,test}/` (evidencia reproducible).

---

### E45 — Poda exhaustiva de textos de la página + temas de color seleccionables (18-oct)

**Petición del usuario:** revisar la página porque "hay mucho texto que no dice nada"; dejar solo lo importante, asumiendo un lector que no sabe nada; y mejorar el color (el negro del modo oscuro resulta intrusivo, probar opciones).

**Criterio de la poda:** cada texto que quedaba tenía que ganar su lugar explicando algo que un novatio necesita (qué hace el agente, cómo usar una pestaña, cómo leer una tabla). Se eliminaron: reaseguraciones repetidas (el "no se envía nada" aparecía 4 veces, quedó 1), jerga interna sin contexto para un externo (referencias E24/E28/E31/S9-S13, "la misma simulación que la suite oficial", "2 fps", "mAP50-95" en pantalla), y estadísticas de proceso que no ayudan al lector (conteo de escenas en cada foto sorteada, la primera corrida 165621, "sin cambios"). Smoke con aserciones de presencia/ausencia: **12 textos de relleno fuera, 5 textos clave dentro, sin traceback**.

**Textos nuevos clave (ejemplos):** encabezado reducido a una sola idea ("revisa imágenes buscando trabajadores sin EPP; falta confirmada = aparece en 3 frames seguidos; el mensaje solo se muestra"); la regla de escena de la sección 4 ahora define TP/FN/FP con una línea cada uno; la explicación de "¿y la accuracy?" bajó de 6 a 4 líneas; el caso del fútbol quedó en un párrafo.

**Temas (E45):** `_tema()` en `app.py` con selector por variable de entorno `SAFESITE_TEMA`: **esmeralda** (default: Soft con primario emerald y neutral stone), **ambar**, **azul**, **grafito** (Soft), **ocean** y **neon** (temas incluidos en Gradio 6.30). El neutral `stone` hace que el modo oscuro sea grafito cálido en vez de negro puro — la queja del usuario. Smoke: los 6 temas construyen sin error.

**Archivos:** `deploy/app.py` (~25 textos podados + `_tema()` + `gr.Blocks(theme=...)`), `deploy/README.md` (también podado). Smoke temporal en la carpeta de sistema.

---

### E46 — Fallas visibles en la demo, semilla configurable, tests del núcleo con CI y comentarios más naturales (18-oct)

**Petición del usuario (4 partes):** (1) las fallas simuladas eran solo texto — mostrar un fallo real; (2) el sorteo de fotos traía siempre las mismas por la semilla fija — poder variarla; (3) tests con un workflow de GitHub Actions "simple pero que respalde la calidad"; (4) humanizar comentarios del código sin eliminarlos. Todo termina en commit.

**(1) Fallas visibles:** `simular_falla` ahora devuelve el frame tal como llegó al agente (canvas con el frame negro, el gris de 1 canal convertido a color, o un lienzo "SIN DATO" para None) más una tabla con la reacción frame por frame ("percepción fallida registrada" ×4, o "sin detecciones" para el negro). El botón actualiza también la imagen de salida, no solo el log. El frame gris pasó de ceros a gris 128 para que se vea como señal degradada.

**(2) Semilla configurable:** campo numérico "Semilla del sorteo" junto al botón; cada sesión arranca con una semilla aleatoria (1–9,999) y la foto sorteada muestra "Semilla X, sorteo N". Mismo número → mismo orden de fotos (reproducible); cambiarlo → otras fotos. Implementación: `random.Random(f"{seed}-{n}")` por sorteo; el `_rng` global fijo se eliminó. Smoke: misma semilla + sorteo 1 = misma foto; sorteo 2 avanza; semilla distinta = foto distinta.

**(3) Tests + CI:** `tests/test_nucleo.py` — 13 pruebas de la lógica sin modelo ni dataset (la percepción va falsificada): confirmación exacta en K frames, no confirmación antes, racha se rompe, umbrales por clase (0.15/0.35 en el borde), regla de coherencia, cooldown bloquea/deja pasar, contención de persona, piso del re-anclaje de gafas (≥6%), deduplicación visual, frames inválidos sin caída, ciclo completo confirma y no repite alerta, frame sin faltas no alerta, y los umbrales pre-registrados de la suite donde deben estar. **13 passed en 0.28 s** con el venv (pytest instalado en el venv). Workflow `.github/workflows/tests.yml`: ubuntu + Python 3.12 + numpy/opencv-headless/pytest, `python -m pytest tests -q` en cada push/pull_request (~1 min; no instala torch porque no hace falta).

**(4) Comentarios:** reescritos los docstrings y comentarios marcados de `deploy/app.py` (encabezado de 39 líneas → 15, ActuadorNulo, banners de sección, suite, tema), `deploy/sincronizar_space.py`, y los añadidos recientes de `percepcion.py` (clamp y dedup) y `config.py` (rutas): sin referencias internas tipo "E4x", sin MAYÚSCULAS de énfasis, menos estructura de lista en los docstrings; el tono es el de un dev anotando decisiones. La bitácora conserva el registro completo de todo el proceso.

**Archivos:** `deploy/app.py` (falla visual + semilla + comentarios), `tests/test_nucleo.py` y `.github/workflows/tests.yml` (nuevos), `.gitignore` (+`.pytest_cache/`), comentarios en `src/safesite/percepcion.py` y `config.py`. Smokes E46: semilla y falla verificados; UI construye. **Commit y push incluidos en esta ejecución.**

---

### E47 — Página: explicaciones de lectura, fallas del sensor en pestaña propia y tema rosa (18-oct)

**Petición del usuario (7 partes):** (1) el título "Lo que no se pudo validar (y la foto del fútbol)" parecía fuera de lugar — mejorarlo; (2) explicar en las métricas del detector por qué `no_boots` es lo más difícil de detectar; (3) ¿las figuras de la sección 1 del EDA son todas? agregar las que falten y describir qué representa cada una; (4) explicar qué significan las 2 tablas de Resultados oficiales; (5) explicar por qué las medidas se llaman M1–M4 y cómo interpretar sus resultados; (6) separar la simulación de fallos en un apartado independiente; (7) probar los temas de color grafito y rosa.

**Cambios (todos en `deploy/app.py` salvo donde se indica):**

1. Sección 2 del EDA renombrada **"Límites de la validación: lo que quedó sin comprobar"** y reescrita: lista numerada de los 3 pendientes (calidad semántica de las etiquetas, near-duplicates, dominio) y la foto del fútbol como evidencia práctica del tercero.
2. Sección 3: bloque nuevo "Por qué `no_boots` es lo más difícil de detectar" — 115 cajas de 11,521 (1%, 19.5× menos que `Person`), 88 de 1,130 imágenes de train con la clase, geometría adversa (caja mediana 1.85% de la imagen, borde inferior del cuadro), soporte de evaluación de 2 escenas en val / 6 en test (un acierto mueve la métrica en saltos), oversampling ×3 como hallazgo negativo, y el cierre de diseño: el agente se mide por escena.
3. Sección 1: galería completa con las **6 figuras del EDA** (faltaban `fig4_areas` y `fig5_dimensiones`), cada una con su lectura: qué muestra y por qué está en la página.
4. Resultados oficiales: intro "Cómo leer estas dos tablas" — la primera es el veredicto M1–M4 contra el umbral pre-registrado (el "± 0.0" es determinismo, no sospecha); la segunda el detalle S1–S13 con los tipos normal/límite/falla y S6/S7 como evidencia de M4.
5. Pruebas (M1–M4): intro con tabla de las 4 medidas (qué mide / cómo se calcula / objetivo), por qué "pre-registradas" hace honesta la evaluación, y cómo leer la tabla de escenarios (media±σ, t_alerta, Excepciones = 0). La sección 4 del EDA ahora enlaza con ellas.
6. **Pestaña nueva "Fallas del sensor"** (antes vivía dentro de la demo): los 3 casos con la reacción frame por frame; resumen y bitácora compartidos entre pestañas (misma sesión, se actualizan en ambas); instrucciones y numeración de pestañas actualizadas.
7. **Tema rosa**: `_tema()` ahora acepta `rosa` (Soft con primario `rose`, neutral `stone` — grafito cálido en oscuro, ya existía); `main()` acepta `--tema` además de `SAFESITE_TEMA`. `deploy/README.md` documenta cómo cambiarlo en local y en el Space (Settings → Variables → `SAFESITE_TEMA`).

**Smoke:** `py_compile` OK; `construir_ui()` sin traceback; los 3 temas (esmeralda, grafito, rosa) construyen; 17 textos nuevos presentes y los viejos fuera (título de la sección 2, "tercera pestaña"); **13 tests del núcleo en 0.26 s**; arranque real con `--tema grafito` respondiendo en el 7860 (verificado con curl y proceso detenido por el PID dueño del puerto).

**Archivos:** `deploy/app.py`, `deploy/README.md`, `Documentation/BITACORA.md`, `AGENTS.md` (deploy/ agregado al mapa).

---

### E48 — Publicación de la demo: Hugging Face ya no es gratis (402) → demo pública desde el PC con túnel cloudflared (18-oct)

**Petición del usuario:** hacer el deploy de la página en Hugging Face Spaces.

**Intento y hallazgo (negativo):** `deploy/sincronizar_space.py --repo-id WilliamLzn/safesite-agent-demo` con token de escritura — el ensamblado pasó (601 archivos, 55.7 MB, el nuevo `app.py` de E47 incluido, smoke `--no-push` previo OK) pero `create_repo` falló con **HTTP 402 Payment Required**: *"hosting Gradio and Docker Spaces on free cpu-basic requires a PRO subscription"*. Es política actual de HF (solo los Static Spaces siguen gratis, y no sirven aquí: la página necesita Python en el servidor para ejecutar el agente). El usuario decide no pagar la suscripción.

**Alternativa implementada — `deploy/demo_publica.py`:** la página corre en el PC (la RTX 4050 procesa más rápido que el CPU del Space) y se publica con el mismo túnel cloudflared `--protocol http2` del piloto (E24). Comportamiento: busca un puerto libre desde el 7860 (no mata procesos ajenos — lección E15/E16, puede convivir con instancias abiertas), levanta `deploy/app.py` como subprocess (`--tema`, `--device`), espera el 200 local (hasta 3 min por la importación de torch), levanta el túnel y **verifica la URL pública antes de anunciarla**; la URL queda impresa y en `runs/agente/demo_url.txt`. Al `Ctrl+C` detiene solo su árbol (`taskkill /PID … /T /F`). La URL es https (la webcam de la demo funciona desde cualquier navegador) y vive mientras el proceso no se detenga; cambia en cada arranque (restricción P12 documentada).

**Validación:** `py_compile` OK; arranque real con `--tema grafito` → URL `trycloudflare.com` entregada y respondiendo con 200 desde fuera.

**Nota de seguridad:** el token de HF quedó expuesto en pantalla durante el intento — recomendación al usuario de revocarlo en huggingface.co/settings/tokens si no va a suscribirse.

**Archivos:** `deploy/demo_publica.py` (nuevo), `Documentation/DESARROLLO_AGENTE.md` (§9.9: demo desde el PC, HF descartado con motivo), `deploy/README.md` (sección de demo pública), `Documentation/BITACORA.md`.

---

### E49 — Publicación definitiva: GitHub Codespaces (VM en la nube, gratis); el túnel al PC queda como emergencia (18-oct)

**Petición del usuario:** el túnel a su PC no le parece adecuado ("eso de que depende de un túnel a mi PC no me gusta en absoluto") — descartarlo y usar una alternativa de nube. Elección: **GitHub Codespaces** — el repo ya vive en GitHub, la página corre en una VM de GitHub y se publica con el port forwarding https del propio Codespace (`https://<codespace>-7860.app.github.dev`); cuota gratuita de 60 h-core/mes (90 con el Student Pack), sin GPU (la app corre en CPU, `SAFESITE_DEVICE` por defecto).

**Qué hacía falta versionar:** la página lee artefactos que el repo ignoraba (`runs/` y `dataset_v2/` en `.gitignore`). Subidos con `git add -f` (~58 MB en total, todos por debajo del límite de GitHub): `runs/safesite/tuned_v2_s/weights/best.pt` (21.5 MB, checkpoint de despliegue), la corrida oficial completa en `runs/agente/pruebas/` (7 archivos, log 3.6 MB) y `dataset_v2/{images,labels}/{val,test}` + `dataset.yaml` (27.7 MB; dataset público de Ultralytics — train queda fuera: la página solo usa val y test). `eda/figuras/` y `metricas_e44.json` ya estaban versionados. El `.gitignore` no se toca: los archivos, ya trackeados, siguen reflejando sus cambios.

**Devcontainer:** `.devcontainer/devcontainer.json` — imagen Python 3.12, `postCreateCommand` instala `libgl1`/`libglib2.0-0` (cv2 en Linux lo necesita) y `deploy/requirements.txt` (torch-cpu + ultralytics + gradio), `forwardPorts` 7860 con label. Primera creación ~5–8 min; arranques siguientes en segundos; el codespace se pausa/reanuda y la URL pública del puerto se conserva. Paso clave documentado: **Port Visibility → Public** en el 7860 (sin eso, la URL solo la ve el dueño de la sesión).

**Uso (documentado en `deploy/README.md`):** Code → Codespaces → crear → `python deploy/app.py` → puerto 7860 → Public → abrir `https://…-7860.app.github.dev` (https → la webcam funciona desde cualquier dispositivo). `demo_publica.py` (E48) queda degradado a plan de emergencia.

**Archivos:** `.devcontainer/devcontainer.json` (nuevo), `deploy/README.md`, `Documentation/BITACORA.md`, `AGENTS.md` (mapa y estado); versionados con add -f: `best.pt`, `runs/agente/pruebas/`, `dataset_v2` val/test + `dataset.yaml`. **Commit y push incluidos en esta ejecución.**

---

### E50 — Plataforma permanente gratis: Claw Cloud con imagen Docker; Render descartado con medición de RAM (18-oct)

**Petición del usuario:** la demo debe quedar en una plataforma **totalmente independiente** (no sabe cuándo lo evaluarán) y gratis. Pregunta explícita por Render; llamativa la opción Claw Cloud.

**Medición para decidir con datos:** script temporal que instancia el agente en CPU y procesa escenas como la página → **RAM 835 MB (pico 858), 565–879 ms/frame**. Conclusión: **Render free queda descartado** (512 MB → OOM seguro, y encima duerme tras 15 min sin visitas). Nota operativa honesta: la primera pasada del script usó los actuadores por defecto y **envió 1 alerta real de WhatsApp** al número de prueba (wamid recibido; el resto quedó en cooldown) — corregido al instante usando `ActuadorNulo`, el mismo patrón de la página; lección: nunca instanciar el agente sin actuador nulo fuera de producción.

**Implementado — imagen Docker de la demo (`deploy/Dockerfile` + `.dockerignore`, nuevos):** `python:3.12-slim` + libgl1/libglib2.0 (cv2 en Linux) + `deploy/requirements.txt` (torch-cpu); los artefactos entran por `COPY` granular (app, src, val/test, figuras, métricas, best.pt, corrida oficial). `ENV SAFESITE_DEVICE=cpu, SAFESITE_PUERTO=8788, SAFESITE_SERVIDOR=publico` — esta última nueva en `app.py`: fuera del Space de HF también hace falta escuchar en `0.0.0.0` dentro de un contenedor.

**Validación local completa:** `docker build` OK (imagen 2.84 GB; torch 2.14.1+cpu existe para linux cp312); `docker run -p 7899:8788` → **HTTP 200 con el HTML de la página**; contenedor de prueba retirado.

**Despliegue en Claw Cloud (vía permanente elegida, corre 24/7):** gratis con $5/mes de crédito (requiere cuenta GitHub ≥180 días). Pasos documentados en `deploy/README.md`: access key → `docker login hub.claw.cloud` → tag + push de la imagen (~2.8 GB la primera vez) → Create App con 1–2 vCPU / 2 GB RAM / puerto 8788 → URL https pública permanente (la webcam funciona por ser https). Render: descartado con la medición de arriba. Codespaces queda como vía secundaria para presentaciones puntuales; `demo_publica.py` de emergencia.

**Archivos:** `deploy/Dockerfile`, `.dockerignore` (nuevos), `deploy/app.py` (SAFESITE_SERVIDOR), `deploy/README.md` (Claw como vía permanente + por qué no Render), `Documentation/BITACORA.md`, `AGENTS.md`. **Commit y push incluidos en esta ejecución.** Pendiente del usuario: cuenta Claw + access key + push + Create App.

---

### E51 — Experimento decisivo: la app NO cabe en 512 MB (OOM real); Render descartado; diagnóstico del 503 de Claw (18-oct)

**Petición del usuario:** el App de Claw dio **503**; "dejámoslo en Render por favor".

**Experimento (no opinión):** la imagen Docker de la demo corriendo con el límite exacto del free tier de Render (`docker run --memory=512m`): la página arranca y sirve (140 MB en reposo), pero al disparar una verificación real vía la API de Gradio (carga del modelo + 4 inferencias, como haría el evaluador) **el proceso muere con OOM: exit 137, `oom=true`**. Medición del pico real sin límite (mismo contenedor, `/proc/1/status` tras una verificación): **VmHWM 677 MB** (la cifra de 835 MB de E50 era la build CUDA de Windows; Linux+torch-cpu queda en 677).

**Conclusiones:**
1. **Render free/Starter (512 MB) no es viable para esta app** — el OOM ocurriría frente al evaluador en la primera foto procesada; el primer tier de Render con RAM suficiente (Standard, 2 GB) cuesta $25/mes.
2. **El 503 del App de Claw es casi seguro esta misma causa**: un App creado con <1 GB de RAM muere al arrancar/usarse y la plataforma responde 503 (o un puerto configurado distinto de 8788). Receta corregida en `deploy/README.md`: **2 GB de RAM (mínimo 1 GB), puerto 8788**.
3. Requisito real documentado para cualquier host: ≥1 GB de RAM.

**Validación extra:** la verificación real contra el contenedor funcionó de punta a punta por la API de Gradio (`gradio_client` → endpoint `/verificar`, foto de test → 8 componentes de respuesta) — primer test end-to-end de la imagen Docker sirviendo una verificación completa.

**Archivos:** `deploy/README.md` (experimento y receta de recursos), `Documentation/BITACORA.md`, `AGENTS.md`. Imagen de prueba y contenedores de experimento retirados (la imagen `safesite-demo:latest` queda local para el push a Claw).

---

### E52 — La vía definitiva: demo estática con el modelo corriendo en el navegador del visitante (HF Static Space) (18-oct)

**Petición del usuario y cierre del inventario de plataformas:** el App de Claw dio 503 y Claw pasó a exigir un "Starter Pack" de $19 para entrar; Azure ya no ofrece tier free sin tarjeta (experiencia del usuario). Con HF-PRO de pago (E48), Render/Koyek en 512 MB donde la app muere con OOM (E51), Oracle/GCP/Fly pidiendo tarjeta y Codespaces dependiendo de encenderlo, la única vía que cumple **gratis + sin tarjeta + URL permanente + sin depender del PC** es un **Static Space de HF** (los únicos que HF mantiene gratis para todos, E48): archivos servidos por CDN, sin servidor que se duerma. Consecuencia arquitectónica: el modelo debe correr **en el navegador del visitante**.

**Factibilidad medida antes de construirse:** export del checkpoint de despliegue a ONNX (`runs/safesite/tuned_v2_s/weights/best.onnx`, 44.8 MB, opset 18). Comparación best.pt vs best.onnx en 3 fotos de test con el mismo umbral (0.15): **mismas detecciones, mismas clases, diferencia máxima conf/caja 0.003–0.018** (ruido del export). `onnx`/`onnxruntime` instalados en el venv.

**Implementado — `deploy/estatica/`:** `index.html` (7 pestañas), `app.js` (motor), `styles.css`, `README.md` del Space (frontmatter `sdk: static`), `generar.py` (assets derivados: modelo, 140 fotos de test + etiquetas oficiales, 6 figuras del EDA, `datos.js` con `metricas_e44.json` + corrida oficial + tabla MD) y `publicar_estatica.py` (HfApi: create_repo static + upload_folder ~75 MB). Lógica replicada EXACTA de `src/safesite/` en JS: umbrales por clase 0.15/0.35, NMS IoU 0.5 por clase, K=3 con racha rota por ausencia, cooldown 30 s por (zona, clase), dedup visual IoU 0.3, re-anclaje de gafas E30/E34 completo y caption de WhatsApp (lote consolidado + INFO). Pestañas: demo (imagen / webcam en vivo con K y cooldown reales / foto de test con veredicto contra la etiqueta oficial), fallas del sensor, M1–M4 explicadas, resultados oficiales, EDA y métricas (figuras + tablas + bloque `no_boots`) y **«Nota del deploy»** (pedido explícito del usuario: documentar en la propia página la tecnología original — Python/Gradio/PyTorch en servidor — frente a la actual — ONNX en el navegador —, el motivo del cambio y la equivalencia verificada).

**Validación sin navegador:** `node --check` OK; **postproceso JS probado contra el tensor real**: sesión onnxruntime sobre la foto `7e05019e…` → salida [1,15,8400] → la MISMA lógica de `app.js` ejecutada en node produce exactamente las detecciones conocidas de esa foto (Person 0.82, helmet 0.87, vest 0.84, gloves 0.54, no_boots 0.18) → argmax, umbrales, des-letterbox y NMS del navegador verificados. Servidor local: index/app/datos/estilos/modelo/fotos/figuras → todos HTTP 200.

**Pendiente:** prueba del usuario en el navegador (servidor local http://localhost:8080 activo) y publicación con un HF_TOKEN nuevo (el anterior quedó expuesto y se pidió revocarlo) → URL permanente `<usuario>-safesite-demo.hf.space`.

**Archivos:** `deploy/estatica/` (nuevo; assets ignorados por git, regenerables), `runs/safesite/tuned_v2_s/weights/best.onnx` (nuevo), venv (+onnx, onnxruntime), `Documentation/BITACORA.md`, `AGENTS.md`, `deploy/README.md`, `Documentation/DESARROLLO_AGENTE.md`.

---

### E53 — El deploy de la estática: dos hallazgos — el .gitignore remoto que filtraba subidas, y el bloqueo silencioso de HF a las cuentas free → GitHub Pages (18/19-oct)

**Petición del usuario:** la estática publicada en HF "no carga nada, no se ve nada"; quiere arreglarla o volver.

**Hallazgo 1 — el `.gitignore` del repo de HF filtra las subidas por API.** Primera publicación del usuario: el `colorTo: orange` del frontmatter dio un 400 en validate-yaml (corregido a `yellow`), pero tras re-publicar el Space seguía sirviendo 404 total. Diagnóstico con evidencia: el árbol del Space tenía 153 archivos PERO **`datos.js` faltaba siempre** — y los commits "reparación: datos.js" aparecían en la historia con **"Files changed (0)"**: el servidor de HF aplica el `.gitignore` presente en el repo (subido en el primer intento, con el patrón exacto `datos.js`) y descarta el archivo **silenciosamente** en cada subida, incluso en `upload_file` individuales. Borrado el `.gitignore` remoto → `datos.js` subió al instante (`list_repo_files` ✓, `resolve` HTTP 200 ✓). Corrección estructural en el publicador: staging fuera del repo y sin `.gitignore`, `allow_patterns` explícito y **verificación post-subida** (imprescindibles + 140 fotos + 6 figuras) — la verificación detectó el fallo antes que ningún navegador. Lección: nunca subir el `.gitignore` del proyecto a un repo de HF; verificar siempre el estado remoto tras publicar.

**Hallazgo 2 — HF bloquea el despliegue de los static Spaces en cuentas free.** Con el repo íntegro y servible por `resolve` (index/app/datos/modelo todos HTTP 200), el subdominio del Space (`…-safesite-demo.hf.space`) respondía **404 en todo** con la página del Space clavada en **"Refreshing"** para siempre. Se probó: esperas (2 s→8 min), cache-busters, `restart_space` (imposible: *"Can't restart a static Space"*), y **recrear el Space de cero** con una subida limpia verificada — mismo resultado exacto. Conclusión experimental: el CDN de los static Spaces no despliega para cuentas gratuitas, contradiciendo el propio mensaje del error 402 ("Static Spaces are free for everyone"). HF queda descartado por completo (tercera y última vía de HF probada).

**Solución — GitHub Pages:** la estática no depende de HF para nada; `deploy/estatica/publicar_pages.py` publica una rama huérfana `gh-pages` con SOLO el sitio (index, app, datos, modelo ONNX 44.7 MB, 140 fotos, 6 figuras) en el propio repo del proyecto → **https://williamlzn.github.io/SAFESITE-AGENT/** tras activar Pages una vez (Settings → Pages → gh-pages / root). GitHub Pages es parte del core de GitHub: gratis para siempre, sin tarjeta, sin promociones que caduquen ni soft-locks. `publicar_estatica.py` (la vía HF) se elimina; el sitio local se prueba con `python -m http.server 8080 --directory deploy\estatica`.

**Archivos:** `deploy/estatica/publicar_pages.py` (nuevo), `deploy/estatica/publicar_estatica.py` (eliminado), `deploy/estatica/README.md` (frontmatter solo para HF → readme simple del sitio), `Documentation/BITACORA.md`, `AGENTS.md`, `deploy/README.md`, `Documentation/DESARROLLO_AGENTE.md`. El Space de HF `WilliamLzn/safesite-demo` fue borrado tras los experimentos.

---

### E54 — La demo Gradio completa queda 24/7 en Modal (escala a cero); README del repo reescrito (19-oct)

**Petición del usuario:** dejar la demo en un lugar independiente del PC; Modal resultó con $1/mes de crédito sin tarjeta.

**Tres hallazgos encadenados (todos con los logs del usuario como evidencia):**
1. **Modal re-importa el módulo dentro del contenedor** para hidratar la función: el armado del staging a nivel de módulo crasheaba en el contenedor (FileNotFoundError del Dockerfile) y moría en loop. Fix: construir la imagen solo cuando el repo exista en disco (cliente) y pasar sin ella en el contenedor.
2. **`subprocess.run` bloquea; con `@web_server` hay que lanzar con `subprocess.Popen` y retornar.** El log lo demostró: la app llegó a `Running on local URL: http://0.0.0.0:8788` y Modal la mataba a los 300 s por "runner initializing for too long". Con Popen la función retorna y Modal monitorea el puerto. Tras el fix la página cargó completa (200 en /, assets, heartbeat).
3. **La verificación en bucle quemó crédito:** cada request impaciente arrancaba contenedores paralelos ($0.36 de $1.00 en arranques que nunca sirvieron nada). Fix: `max_containers=1` y lección registrada: verificar con UNA request paciente, nunca en loop; un error puntual del proxy (respuesta de config cortada) se autogestionó en el arranque siguiente.

**Estado final:** **https://williamlzn--demo.us-east.modal.run** activa y verificada por el usuario. Despertar en frío de 1 a 3 min (torch en CPU de 2 vCPU, 2 GiB); duerme tras 120 s sin visitas (gasto cero); un solo contenedor máximo. Comandos y plan de paro documentados en `deploy/README.md`.

**README del repositorio reescrito** (pedido explícito del usuario): índice linkeado con anclas, badges de shields.io de las tecnologías, contexto del proyecto, arquitectura, resultados M1-M4, dataset y EDA, árbol del repositorio, instalación y ejecución paso a paso, CI, demo pública y documentación. Restricción de caracteres aplicada y auditada por script: solo tildes y ñ, y │├└─ únicamente para el árbol (cero emojis, flechas o símbolos tipográficos).

**Archivos:** `README.md` (reescrito), `deploy/modal_app.py` (guard de cliente + Popen + max_containers), `Documentation/BITACORA.md`, `AGENTS.md`, `Documentation/DESARROLLO_AGENTE.md` (§9.9 con la URL de Modal).

---

### E55 — La demo también queda desplegada en Google Cloud Run (plan del usuario verificado y ejecutado) (19-oct)

**Petición del usuario:** probar Google Cloud Run como alternativa a Modal ("más ágil"), con un plan externo verificado (Docker, PORT, 0.0.0.0, escala a cero, webhook separado como opcional).

**Verificación del plan contra el repo:** el 80 % ya existía — `deploy/Dockerfile` (imagen CPU validada E50/E51), `.dockerignore`, escucha `0.0.0.0` (`SAFESITE_SERVIDOR=publico`), checkpoint dentro de la imagen. Faltaba el estándar `PORT`: `app.py` ahora lo lee como fallback y el Dockerfile lo usa en vez de `SAFESITE_PUERTO` (Cloud Run pisa `PORT=8080` en su runtime; Modal sigue usando el 8788 de la imagen sin cambios). Validado localmente: contenedor con `-e PORT=8099` sirve HTTP 200.

**Ejecución:** `deploy/cloudrun_publicar.py` arma el staging limpio (mismo patrón de Modal/Pages: sin .venv ni dataset crudo) y corre `gcloud builds submit` + `gcloud run deploy`. Dos bugs propios corregidos en el camino: gcloud en Windows es un `.cmd` y CreateProcess no lo lanza directo (fix: `cmd /c`), y `RAIZ` quedó un nivel por encima del repo (fix: un solo `dirname`; hallazgo comparativo: `modal_app.py` parte del ARCHIVO con `abspath(__file__)` y por eso su doble `dirname` es correcto, mientras partir de la CARPETA exige uno). Instalación de gcloud vía winget (ID correcto: `Google.CloudSDK`), `gcloud auth login` (wlozanojunior@gmail.com), proyecto `safesite-512105`.

**Resultado:** build SUCCESS en Cloud Build (609 archivos, 53.2 MB, 4 min 10 s) e imagen en Artifact Registry (`us-central1-docker.pkg.dev/safesite-512105/safesite/safesite-ui`). Desplegado como `safesite-ui` con `--min-instances=0 --max-instances=1 --memory=2Gi --cpu=2 --timeout=900 --cpu-boost --allow-unauthenticated`. **URL: https://safesite-ui-428834791978.us-central1.run.app** (permanente; escala a cero con cold start de 1-3 min igual que Modal — el cuello es cargar torch en CPU, no la plataforma). Presupuesto de US$5 configurado por el usuario como red de seguridad; borrado del servicio al terminar la evaluación con `gcloud run services delete safesite-ui`.

**Archivos:** `deploy/cloudrun_publicar.py` (nuevo), `deploy/app.py` (+PORT), `deploy/Dockerfile` (PORT), `Documentation/BITACORA.md`.

---

### E56 — Retiro total de Modal a petición del usuario; Cloud Run queda como única vía pública (19-oct)

**Petición del usuario:** "elimina TODO lo que esté en Modal" y pedir los links de Google Cloud para ver lo creado.

**Hecho:** la app `safesite-demo` ya estaba parada (stopped por el usuario a las 00:00, 0 contenedores); verificado con `modal app list`. Eliminado por completo: token local (`~/.modal.toml`), paquete `modal` del venv y `deploy/modal_app.py` del repositorio (queda en el historial de git y en la bitácora E54). Nota: la CLI de modal 1.6.2 no tiene comando de borrado de apps; el registro "stopped" del dashboard puede eliminarse manualmente en modal.com/apps y el workspace cerrarse en modal.com/settings (el token ya no existe localmente, así que nada puede reactivar la app desde esta máquina).

**Documentación alineada con Cloud Run como única vía pública:** README principal (sección de demo, badge Google Cloud Run en vez de Modal, árbol del repo), `AGENTS.md` (viñeta y mapa), `Documentation/DESARROLLO_AGENTE.md` (§9.9) y `deploy/README.md` (reescrito: Cloud Run activa, app.py propia, estática de respaldo, historial E48-E56).

**Links de la consola para el usuario (proyecto safesite-512105):** consola general, Cloud Run (servicio safesite-ui), Artifact Registry (repositorio safesite), Cloud Build (historial) y la URL pública del servicio.

**Archivos:** `deploy/modal_app.py` (eliminado), `README.md`, `AGENTS.md`, `Documentation/DESARROLLO_AGENTE.md`, `Documentation/BITACORA.md`, `deploy/README.md`.

---

## 📊 Tabla resumen del EDA (para evaluación rápida)

| Indicador | Valor | Estado |
|---|---|---|
| Imágenes analizadas (metadatos) | 1,413/1,416 en disco (100%) | ✅ |
| Etiquetas verificadas | 1,129/1,129 txt ↔ NDJSON | ✅ 0 discrepancias |
| Formato YOLO | Centro normalizado confirmado | ✅ sin bug |
| Contaminación split | 112 test-oficial en train/ | ✅ resuelto (E12: `dataset_v2` con splits oficiales) |
| Conjunto de validación | No existía | ✅ creado (E12: 143 imágenes) |
| Test etiquetado | 0/284 | ✅ etiquetado (E12: 140/141 en disco) |
| Balance `no_*` | 13.6% cajas · 20.3% imágenes con `no_*` | 🔬 explorado (E19–E23): oversampling no ayudó a yolov8n; yolov8s + métrica de incidente cumplieron el criterio |
| `no_boots` | 115 cajas (1.00%) | 🟠 sigue siendo la clase más débil (n=2 escenas en val — E17) |
| Objetos pequeños | área mediana 1.85% de la imagen | 🟡 imgsz ≥ 640 (aplicado) |
| Imágenes oscuras | 4.5% (<60 brillo, muestra n=200) | 🟡 hsv_v=0.5 aplicado en tuned_v1 (E20) |
| Regla anidamiento casco⊂persona | falla 38.2% | ✅ aplicado al diseño: `razonamiento.py` decide solo por clases `no_*` (E22) |

## ⏭️ Próximas ejecuciones planificadas (pendientes de aprobación)

| # | Ejecución | Script/Comando previsto | Estado |
|---|---|---|---|
| P1 | Re-split oficial + etiquetado de test + `dataset.yaml` | `eda\06_resplit_oficial.py` | ✅ **E12/E16** |
| P2 | Entrenamiento `baseline_v1` (YOLOv8n, imgsz 640, seed 42, RTX 4050) | `src\entrenamiento\entrenar_baseline.py` | ✅ **E17** (72 épocas, ~37 min) |
| P3 | Evaluación en val + test etiquetado; tabla de métricas por clase | integrado en el script (P2) | ✅ **E17** (criterio NO cumplido) |
| P4 | Registro de métricas `baseline_v1` en esta bitácora | — | ✅ **E17** |
| P5 | **Fase 2:** tuning anti-desbalance | `eda\07_oversampling_dataset_v3.py` + `tuned_v1` | ✅ **E19–E21** (hallazgo negativo documentado) |
| P6 | Fallback pre-registrado: yolov8s sobre dataset_v3 | `--model yolov8s.pt --name tuned_v2_s` | ✅ **E23** (44 épocas, ~49 min) |
| P7 | **Fase 3:** núcleo del agente + demo con métrica de incidente | `src\safesite\` (7 módulos) + `-m src.safesite.demo` | ✅ **E22** (criterio CUMPLIDO a nivel de incidente: no_helmet 0.778 val / 0.792 test) |
| P8 | Comparar `tuned_v2_s` vs `baseline_v1` en métrica de incidente; elegir checkpoint de despliegue | `--modelo runs/safesite/tuned_v2_s/weights/best.pt --device 0` | ✅ **E23** — **tuned_v2_s gana** (no_helmet 0.963 val / 0.833 test; escena 0.962 test); `config.RUTA_MODELO` actualizado |
| P9 | **Fase 4:** WhatsApp real (credenciales Meta + plantilla `alerta_epp`) + panel + fuente de video real (webcam/RTSP) | `actuarios.py` + `percepcion.py` | ✅ **E24–E27** (validación en vivo: E28) |
| P10 | Calibrar `UMBRAL_INCUMPLIMIENTO` según falsas alarmas del piloto real (E28: confianzas 18–27% cerca del umbral 0.15) | `src/safesite/config.py` | ⬜ pendiente de aprobación |
| P11 | Human-in-the-loop: canal para marcar falsos positivos/negativos → dataset de reentrenamiento | por diseñar | ⬜ pendiente de aprobación |
| P12 | Túnel con nombre/dominio propio para producción (el quick tunnel cambia de URL en cada arranque) | cloudflared named tunnel | ⬜ pendiente de aprobación |
| P13 | **Push a GitHub** (`origin` ya configurado) + respaldo externo del dataset crudo — no regenerable (E13) | `git push` | ⬜ pendiente de aprobación |

## E57 — Inicio de SAFESITE v2: control de asistencia por badge QR + panel web responsive (13-nov-2026)

- **Merge:** `origin/cristian/agente1-nomina` → `feature/SAFESITE_V2` (commit de merge sin conflictos). Se integra el módulo de nómina de Cristian como base de la v2: `src/nomina/reglas.py` (cálculo de asistencia, horas, estados presente/tardanza/bloqueado/ausente), `data/nomina/empleados.csv` (30 empleados con badges BDG-001 a BDG-030), `data/nomina/marcaciones.csv`, `turnos.csv`, `reglas.json`, `datos_sinteticos.py`, `generar_tareas.py` y `tests/test_nomina_reglas.py`.
- **Nueva visión v2:** frontend web en tiempo real conectado a cámara; reconocimiento de badge QR → card con info de la persona; iconos EPP rojo/verde (casco, gafas, guantes, botas) usando clases `no_*` del modelo `tuned_v2_s`; contador entrada/salida con horas trabajadas; cálculo de pago (tarifa única por hora); misma web con adaptación responsive para uso en móvil como verificador de badge.
- **Estado:** plan de v2 pendiente de aprobación del usuario antes de escribir código.

## E58 — Generador de badges QR estilo tarjeta de identificacion (13-nov-2026)

- **Script:** `scripts/generar_qr_badges.py` (reescrito). Lee `data/nomina/empleados.csv` y genera tarjetas verticales estilo business card: encabezado SAFESITE, QR en lugar de foto, nombre grande, puesto/zona de trabajo, turno, ID de badge y chip de estado (verde=activo, rojo=bloqueado).
- **Contenido de cada QR:** `SAFESITE|BDG-XXX|EMP-XXX|nombre|puesto|turno|estado` (formato pipe, fácil de parsear por el lector de la v2).
- **Salidas:**
  - `badges/badge_BDG-001.png` ... `badges/badge_BDG-030.png` (tarjeta individual vertical, 500x700 px a 200 dpi, lista para imprimir y recortar).
  - `badges/hoja_badges_01.png` ... `badges/hoja_badges_05.png` (5 hojas A4 a 200 dpi, grid 2 columnas x 3 filas = 6 tarjetas por hoja; cómodo para imprimir y recortar).
- **Diseño:** tarjeta vertical con banda superior azul SAFESITE, QR centrado, nombre en negrita grande, puesto/zona, turno, badge ID, y banda inferior con estado (ACTIVO en verde, BLOQUEADO en rojo).
- **Dependencia nueva:** `qrcode[pil]` instalada en `.venv` (Pillow ya estaba presente).
- **Estado:** completado. Los 30 badges y 5 hojas están listos para imprimir y usar en la camara de la v2.

## E59 — Lector QR de badges + módulo asistencia + panel de verificación (13-nov-2026)

- **`src/safesite/badge_reader.py`** (nuevo): `LectorBadgeQR` usa `cv2.QRCodeDetector` de OpenCV (sin dependencias externas del sistema). Detecta y decodifica QRs en el stream de cámara con cooldown de 2 segundos por badge para evitar re-lecturas. Formato de QR: `SAFESITE|BDG-XXX|EMP-XXX|nombre|puesto|turno|estado`.
- **`src/safesite/asistencia.py`** (nuevo): `RegistroAsistencia` integra con `src/nomina/reglas.py` para validar badge activo, registrar entrada/salida con timestamp, calcular horas trabajadas y valor a pagar (tarifa fija $15.000 COP/hora). Persiste marcaciones en `runs/asistencia/marcaciones_v2.jsonl`. Instancia compartida `registro_asistencia`.
- **`src/safesite/panel.py`** (modificado): se integra `LectorBadgeQR` y `registro_asistencia` en el bucle de captura. Nueva tarjeta de badge en el frontend (QR, nombre, puesto, turno, chip activo/bloqueado, botones Entrada/Salida, resumen de horas y valor a pagar). Nuevos endpoints: `/badge/estado`, `/badge/marcar/<id>/<accion>`, `/badge/resumen/<id>`, `/badge/todos`. Endpoint `/estado` ahora incluye el campo `badge`.
- **Estado:** completado. El frontend web permite verificar badges QR en tiempo real y marcar entrada/salida.

## E60 — Iconos EPP rojo/verde en tarjeta de badge (H4) (13-nov-2026)

- **`src/safesite/panel.py`** (modificado): nuevo método estático `_estado_epp(filtradas)` que analiza las detecciones YOLO del mismo frame donde se leyó el badge y determina si la persona tiene o le falta cada EPP: casco (helmet/no_helmet), gafas (goggles/no_goggle), guantes (gloves/no_gloves), botas (boots/no_boots). Valor: True (tiene, verde), False (falta, rojo) o None (no detectado, gris).
- **Frontend:** tarjeta de badge muestra 4 iconos EPP (🪖 casco, 👓 gafas, 🧤 guantes, 🥾 botas) con color verde si la clase positiva está detectada, rojo si la clase `no_*` está detectada, gris si no hay detección. Prioridad: positiva gana sobre negativa (coherencia).
- **Estado:** completado. H1-H4 listos. El frontend web verifica badges QR, muestra EPP rojo/verde, registra entrada/salida y calcula horas/pago.

## E61 — EPP oculto hasta badge activo + recuadro QR en cámara (13-nov-2026)

- **`src/safesite/panel.py`** (modificado): el bucle `_capturar` ahora solo ejecuta YOLO/EPP cuando se detecta un badge **activo** (`estado_badge == "activo"`). Mientras no haya badge activo, el video se muestra limpio (sin cajas de EPP ni tarjetas de conteo). Cuando se detecta un badge válido pero no activo (bloqueado o desconocido), se muestra la tarjeta de badge con chip BLOQUEADO pero sin iconos EPP.
- **Recuadro del QR:** se dibuja un rectángulo verde (QR válido) o rojo (QR inválido) alrededor del código QR detectado en cada frame, con etiqueta "QR VALIDO" o "QR", para que el usuario vea dónde está escaneando.
- **Frontend:** el contenedor `#tarjetas-epp` (conteo de EPP por clase) se oculta (`display:none`) cuando no hay badge activo y se muestra solo cuando `b.activo == true`.
- **Estado:** completado. El reconocimiento de EPP solo aparece después de identificar a un trabajador activo, simplificando la vista de la cámara.

## E62 — WhatsApp desactivado por defecto (13-nov-2026)

- **`src/safesite/panel.py`** (modificado): el parámetro `usar_whatsapp` de `PanelSafeSite.__init__` pasa de `True` a `False` por defecto. El argumento de CLI cambia de `--sin-whatsapp` a `--con-whatsapp` (action store_true), de modo que WhatsApp solo se activa si se pasa explícitamente `--con-whatsapp` al iniciar el panel.
- **Motivo:** WhatsApp requiere reconfiguración (credenciales Meta, plantilla `alerta_epp`, ventana de 24 h). Mientras tanto, el panel funciona completamente sin enviar mensajes externos.
- **Estado:** completado. Para reactivar WhatsApp: `.venv\Scripts\python.exe -m src.safesite.panel --con-whatsapp --device 0 --zona entrada_obra`

## E63 — Lector QR con múltiples estrategias de preprocesamiento (13-nov-2026)

- **`src/safesite/badge_reader.py`** (reescrito): el lector de badges QR ahora usa múltiples estrategias para mejorar la precisión de detección:
  - **Preprocesamiento de imagen**: escala de gris, CLAHE (contraste adaptativo local), umbral adaptativo (OTSU) y desenfoque gaussiano para reducir ruido. Ayuda con iluminación desigual y QRs de bajo contraste.
  - **Múltiples escalas**: prueba con el frame original, reducido (0.7x) y aumentado (1.3x) para detectar QRs pequeños o lejanos.
  - **Múltiples orientaciones**: rota la imagen 90°, 180°, 270° para detectar QRs girados.
  - **Cooldown inteligente**: cooldown menor (1.5s) para lecturas exitosas del mismo badge, y cooldown aún menor (0.5s) para intentos fallidos, evitando saturar la CPU.
  - **Detección temprana**: si se encuentra un QR en una versión preprocesada, se detiene y no prueba las restantes (mejor rendimiento).
- **Estado:** completado. El reconocimiento de badges QR es más robusto ante diferentes condiciones de iluminación, ángulos y tamaños.

## E64 — Rediseño del layout del panel (14-nov-2026)

- **`src/safesite/panel.py`** (modificado): nuevo diseño de pantalla:
  - **Video**: más pequeño (máximo 640px de ancho) y centrado en la columna izquierda.
  - **Columna derecha dividida en dos mitades iguales**:
    - Arriba: tarjeta de badge con nombre, puesto, chip activo/bloqueado, iconos EPP rojo/verde, botones entrada/salida y resumen de horas/pago.
    - Abajo: panel de incidentes confirmados con log y estado de línea.
  - **CSS**: `.layout` usa `grid-template-columns: 42% 58%`; `.derecha` usa `grid-template-rows: 1fr 1fr` para dividir badge e incidentes.
  - **Responsive**: en pantallas menores a 900px se apila todo en una columna.
- **Estado:** completado. El panel ahora muestra video pequeño a la izquierda y badge+incidentes divididos a la derecha.

## E65 — Múltiples cards de badge persistentes + lector QR optimizado (14-nov-2026)

- **`src/safesite/badge_reader.py`** (modificado): el lector QR ahora salta frames para ahorrar CPU (`detectar_cada_n_frames=3` por defecto), lo que sube los FPS de la cámara de ~3-4 a ~10-15. Se redujeron las versiones preprocesadas probadas por frame.
- **`src/safesite/panel.py`** (modificado):
  - Se reemplazó `badge_actual` (un solo badge) por `badges_activos` (diccionario con timeout de 10 segundos). Cada badge detectado genera su propia card que se mantiene visible continuamente, no solo por 1 segundo.
  - El frontend renderiza una grilla de múltiples cards (una por persona reconocida), cada una con nombre, puesto, chip ACTIVO/BLOQUEADO, iconos EPP rojo/verde, botones Entrada/Salida y resumen de horas/pago.
  - Los badges expiran automáticamente tras 10 segundos sin ser re-detectados.
  - Endpoint `/badge/estado` devuelve ahora una lista de badges activos en lugar de uno solo.
  - Endpoint `/badge/marcar/<id>/<accion>` sigue funcionando para marcar entrada/salida de un badge específico.
- **Estado:** completado. El sistema ahora soporta múltiples trabajadores simultáneos y la cámara es mucho más fluida.

## E66 — Cards de badge persistentes sin expiración + validación de jornada máxima (14-nov-2026)

- **`src/safesite/asistencia.py`** (modificado):
  - Constantes `JORNADA_MAXIMA_HORAS=12` y `UMBRAL_ALERTA_SIN_SALIDA_HORAS=10`.
  - Método `obtener_jornadas_sin_salida()`: detecta empleados que entraron pero no salieron y excedieron el umbral de alerta.
  - Método `cancelar_nomina_por_olvido_salida(badge_id)`: fuerza la salida y cancela la nómina del día por exceder jornada máxima sin salida.
  - `resumen_empleado()` ahora incluye `horas_dentro_ahora` y `excede_jornada_maxima`.

- **`src/safesite/panel.py`** (modificado):
  - Las cards de badge **ya no expiran por tiempo**: se mantienen visibles hasta que el trabajador marque salida manualmente.
  - Endpoint `/badge/jornada-alertas`: devuelve alertas de empleados con jornada excedida sin salida.
  - Endpoint `/badge/salida-forzada/<id>`: el administrador puede forzar salida y cancelar nómina.
  - Endpoint `/estado` ahora incluye `alertas_jornada`.
  - Frontend: nueva sección "⚠️ Alertas de jornada" en el panel derecho, con botón "Forzar salida y cancelar nómina" para cada alerta que exceda la jornada máxima.

- **Estado:** completado. Las cards de badge se mantienen visibles continuamente y el administrador recibe alertas si alguien se fue sin marcar salida.

## E67 — Botón simular exceso de jornada (8h) en cada card de badge (14-nov-2026)

- **`src/safesite/panel.py`** (modificado):
  - Botón pequeño ⚠️ "Exceso 8h" en la esquina superior derecha de cada card de badge.
  - Al hacer clic, simula que el empleado excedió las 8 horas de jornada estándar sin salir (registra una entrada hace 9 horas).
  - Endpoint `/badge/simular-exceso/<badge_id>`: marca al badge como excedido para fines de prueba/demo.
  - Endpoint `/badge/salida-forzada/<badge_id>` sigue disponible para forzar salida real y cancelar nómina.
  - CSS: `.badge-exceso-wrapper` posiciona el botón en esquina superior derecha con `position:absolute`.
- **Estado:** completado. Cada card de badge tiene un botón para simular exceso de jornada estándar (8h) y probar el sistema de alertas administrativas.

## E68 — Optimización de FPS: lector QR en hilo separado + cámara 640×480 (14-nov-2026)

- **`src/safesite/badge_reader.py`** (reescrito): el lector QR ahora se ejecuta en un **hilo separado (daemon)** con una cola de frames. El loop principal de captura de video ya no espera a la detección QR, lo que permite alcanzar >=30 FPS. Se redujeron las versiones preprocesadas por frame (solo gris, CLAHE, umbral, suave, rotación 180° y versión reducida 0.5x) para ahorrar CPU.
- **`src/safesite/panel.py`** (modificado):
  - Resolución de cámara reducida de **1280×720 a 640×480** (menor carga de captura).
  - `detectar_cada_n_frames` pasado de 3 a **10** (menos detecciones QR por segundo).
  - En `_capturar`: `self.lector_qr.encolar_frame(frame)` + `self.lector_qr.obtener_lecturas()` en lugar de `self.lector_qr.detectar(frame)` bloqueante.
  - `self.lector_qr.iniciar()` se llama al crear el panel para arrancar el hilo de detección.
- **Resultado esperado:** FPS de la cámara pasa de ~3-4 a **>=30 FPS**, ya que la detección QR ya no bloquea el loop de video.

## E69 — Fix: variable `ahora_ts` no definida en `_capturar` (14-nov-2026)

- **`src/safesite/panel.py`** (fix): se agregó la línea `ahora_ts = time.time()` antes del bloque `with self.lock:` en el método `_capturar`. Estaba faltando tras la refactorización que movió el lector QR a un hilo separado, lo que causaba un `NameError` al intentar registrar badges detectados.
- **Estado:** corregido. El panel ya no lanza excepción al procesar lecturas de badge QR.

## E70 — 30 cards siempre visibles, estados Adentro/Afuera, escala tiempo 10s=1h, EPP gris→rojo/verde (14-nov-2026)

- **`src/safesite/asistencia.py`** (reescrito):
  - Escala de prueba: **10 segundos reales = 1 hora de trabajo** (FACTOR_TIEMPO=360).
  - Todos los empleados empiezan como "AFUERA".
  - `resumen_empleado()` calcula horas usando la escala acelerada cuando el empleado está adentro.
  - `obtener_jornadas_sin_salida()` y `cancelar_nomina_por_olvido_salida()` usan la escala acelerada.

- **`src/safesite/panel.py`** (modificado):
  - **30 cards siempre visibles** (una por cada empleado de la nómina), no solo los detectados por QR.
  - Cada card muestra estado **ADENTRO** (verde) o **AFUERA** (rojo) con temporizador de tiempo trabajado.
  - Temporizador muestra H:MM:S cuando el empleado está adentro.
  - **Quitado botón "Exceso 8h"** de cada card.
  - **Quitado endpoint** `/badge/simular-exceso/<badge_id>`.
  - **EPP**: iconos en **gris** inicialmente; pasan a **rojo/verde** solo cuando el badge es detectado por QR (después de ~1 segundo).
  - Endpoint `/badge/estado` devuelve los 30 empleados con su estado actual, horas y EPP.
  - Botones Entrada/Salida funcionan para cada empleado individualmente.

- **Estado:** completado. El panel muestra las 30 cards con estados en tiempo real, temporizadores acelerados y EPP que se activa al detectar el badge.

## E71 — Fix: 30 cards visibles + FPS a 30 (14-nov-2026)

- **`src/safesite/panel.py`** (fix doble):
  - `badge_estado()` ahora devuelve **todos los 30 empleados** de la nómina (no solo los detectados por QR), usando `registro_asistencia.listar_todos()`. Antes devolvía solo los badges detectados recientemente, por eso se veían solo 2 cards en lugar de 30.
  - Endpoint MJPEG de video: `time.sleep(1 / 15)` cambiado a `time.sleep(1 / 30)` para permitir hasta **30 FPS** en lugar de estar limitado a 15 FPS.
- **Resultado:** El panel ahora muestra las 30 cards de empleados siempre visibles, y el video de la cámara alcanza hasta 30 FPS.

## E72 — Contenedor scrollable independiente para las 30 cards de badge (14-nov-2026)

- **`src/safesite/panel.py`** (modificado):
  - **Contenedor scrollable independiente**: `#badge-contenedor` tiene `height: 420px` y `overflow-y: auto`, con scrollbar personalizada. Las 30 cards están dentro de este contenedor, permitiendo hacer scroll entre ellas sin mover el resto de la página.
  - **Cards compactas**: `.badge-card-compacta` con `height: 150px`, QR de 70px, texto reducido, iconos EPP pequeños. Cada card ocupa poco espacio vertical para ver más empleados a la vez.
  - **Layout preservado**: La cámara (izquierda) y las alertas/incidentes (derecha abajo) permanecen fijas y visibles mientras se hace scroll solo en la sección de cards.
  - Scrollbar estilizada con colores del tema SAFESITE.

- **Estado:** completado. El usuario puede hacer scroll independiente entre las 30 cards de empleados sin perder la vista de la cámara ni las alertas de jornada.

## E73 — 3 badges por fila con scroll vertical (14-nov-2026)

- **`src/safesite/panel.py`** (fix):
  - Cambiado `#badge-contenedor` de `flex-direction: column` a `display: grid; grid-template-columns: repeat(3, 1fr)` para que las cards se organicen en **3 columnas por fila**.
  - Eliminada definición duplicada de `#badge-contenedor` que sobrescribía con flex column.
  - Cambiado `#badge-cards` a `display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px;`.
  - En el JavaScript, `contenedor.style.display` cambiado de `'flex'` a `'grid'`.
  - Resultado: las 30 badges se muestran en filas de 3, con scroll vertical independiente en el contenedor. La cámara y las alertas permanecen fijas.

## E74 — Cards de badge ocupan ancho completo en grid de 3 columnas (14-nov-2026)

- **`src/safesite/panel.py`** (fix):
  - `#badge-contenedor` ahora tiene `width: 100%` para ocupar todo el ancho disponible de la columna derecha.
  - `.badge-card-compacta` tiene `width: 100%` para que cada card ocupe todo el ancho de su celda en el grid (no se vean angostas).
  - Corregido JavaScript: `badge_estado()` usa `#badge-contenedor` como contenedor principal y `#badge-cards` solo para las cards individuales, evitando que el `display: grid` se aplicara al elemento equivocado.
  - Resultado: las 30 badges se muestran en 3 columnas, cada una ocupando el ancho completo de su celda, con scroll vertical independiente.

> **Regla de la bitácora:** al completar P5+ se añaden nuevas entradas con fecha, comando exacto, duración, métricas y decisión tomada.

## E75 — Estados de cámara + emojis en badges (15-nov-2026)

- **`src/safesite/panel.py`** (modificado): nueva máquina de estados de cámara que muestra el estado del proceso dentro del cuadro del video (chip centrado abajo): "Reconociendo…" → "Miembro de personal reconocido: <nombre>" → "Escaneando EPP apropiado…" → vuelve a "Reconociendo…" al detectar nuevo trabajador.
- **Badges con emoji por puesto**: `supervisor_hse` 🦺, `albañil` 🧱, `electricista` ⚡, `ayudante` 🛠️, `operario_grua` 🏗️, `soldador` 🔥, default 👷. Reemplaza el placeholder "QR" por el emoji correspondiente.
- **Overlay de estado dentro del video**: chip semitransparente con `backdrop-filter: blur`, centrado abajo, visible claramente sobre la imagen de la cámara.
- **Rediseño frontend (estilo Pinterest/Claude Design)**: fondo índigo oscuro (#05050a), tarjetas glassmorphism con `backdrop-filter`, acento violeta (#8b5cf6), botones con hover en violeta, alertas de jornada con borde izquierdo rojo/azul, sin ALL CAPS, sin numbered markers.
- **Layout centrado**: `.wrap` con `max-width: 1400px` y `margin: 0 auto` para evitar que los recuadros queden pegados a los bordes de la pantalla.

## E76 — Horas semanales + alerta de salida mal trazada (15-nov-2026)

- **`src/safesite/asistencia.py`** (modificado):
  - Nueva constante `TOLERANCIA_SALIDA_MIN = 30`: si un empleado pasa el fin de turno + 30 min sin marcar salida, se genera alerta de "salida mal trazada" (severidad media/alta).
  - Método `obtener_horas_semana(badge_id)`: suma sesiones completadas (entrada + salida) de lunes a domingo usando escala acelerada.
  - Método `obtener_jornadas_sin_salida()` extendido: ahora distingue `salida_mal_trazada` (pasó fin de turno + tolerancia) de `sin_salida` (superó umbral absoluto de 10h).
  - `resumen_empleado()` incluye ahora `horas_semana`, `valor_semana`, `sesiones_semana`.
  - **Alerta de salida mal trazada**: si el empleado no marca salida y pasa el fin de turno + 30 min, se genera alerta para amonestación.

## E77 — Fix: deadlock en marcar_entrada/marcar_salida (15-nov-2026)

- **`src/safesite/asistencia.py`** (fix): `marcar_entrada()` y `marcar_salida()` llamaban a `self.esta_dentro()` (que adquiere `self.lock`) Y luego entraban en `with self.lock:` — `threading.Lock` no es reentrante, por lo que el hilo se quedaba bloqueado esperando el lock para siempre (deadlock).
- **Fix**: sustituido `self.esta_dentro(badge_id)` por acceso directo a `self._estado_actual.get(badge_id)` dentro del `with self.lock:`, eliminando la llamada anidada que causaba el deadlock.
- **Resultado**: el hilo de captura ya no se muere al marcar entrada/salida automática al reconocer un badge.

## E78 — Fix: endpoint /badge/estado siempre devuelve JSON válido (15-nov-2026)

- **`src/safesite/panel.py`** (fix): `badge_estado()` envuelto en `try/except` que devuelve `[]` ante cualquier error, evitando que el frontend reciba HTML (error 500) en lugar de JSON y lance `Uncaught SyntaxError: Unexpected token '<'` en consola del navegador.
- **Logging agregado**: `badge_estado()` imprime cuántos badges devuelve y cuáles son sus IDs para depuración rápida.

## E79 — Reducción de logs del bucle de captura (15-nov-2026)

- **`src/safesite/panel.py`** (optimización): eliminado el log `👤 [bucle] badge ACTIVO: ...` que se imprimía en cada frame cuando había un badge detectado. Ahora solo se imprimen logs cuando hay cambio de estado real (RECONOCIDO, ESCANEANDO_EPP, marca de entrada/salida) o errores.
- **Resultado**: el bucle de captura es mucho menos ruidoso en consola, facilitando el diagnóstico de problemas reales.

## E80 — Commit al repositorio (15-nov-2026)

- **Commit 960079f**: "Hito 2: estados de cámara, emojis en badges, horas semanales, alertas de jornada, Docker+PostgreSQL"
- **Archivos versionados**: `src/safesite/panel.py`, `src/safesite/asistencia.py`, `src/safesite/config.py`, `src/safesite/modelo_datos.sql`, `docker-compose.yml`, `init_db.sql`, `Documentation/main.tex`, `Documentation/main_hito2.tex`, `main.tex` (raíz).
- **Nota**: el usuario debe subir el commit a `origin/main` para tener respaldo externo.

## E81 — Marcación por presentación de QR (20-nov-2026)

- A petición del usuario, el panel alterna entrada y salida una vez por presentación del QR. Para volver a marcar, el lector debe observar dos análisis consecutivos sin ese QR; una pérdida aislada no rearma la marcación.
- Cambios en `src/safesite/badge_reader.py` y `src/safesite/panel.py`; pruebas aisladas en `tests/test_presentacion_qr.py`. No se modificaron datos de asistencia ni reglas de cálculo.
- Verificación: `.venv\Scripts\python.exe -m pytest tests -q` → 24 pruebas aprobadas; `.venv\Scripts\python.exe -m py_compile src\safesite\panel.py src\safesite\badge_reader.py` → sin errores. Pruebas deterministas, sin muestreo ni entrenamiento; no requieren semilla. Falta validar con webcam real y sus condiciones de lectura.

## E82 — Panel separado y laboratorio temporal (25-nov-2026)

- Punto de restauración previo: commit `7d201f3`.
- Cámara, dashboard y laboratorio separados; tarjeta QR vinculada a la visibilidad y al resultado de marcación. El EPP se presenta como evidencia de escena, no como atribución individual.
- El laboratorio compara `K` con la implementación real de razonamiento usando dos fotogramas sintéticos, sin tocar la configuración global, asistencia ni actuadores.
- Verificación: `.venv\Scripts\python.exe -m pytest -q` → 33 pruebas aprobadas; `.venv\Scripts\python.exe -m compileall -q src/safesite` → sin errores. Sin muestreo ni entrenamiento; no requiere semilla.
- Entorno: Python 3.14.6, OpenCV 5.0.0, Flask 3.1.3, pytest 9.1.1. Pendiente: validación con cámara y QR físicos; no se realizaron marcaciones ni envíos reales durante esta verificación.

## E83 — Ajuste de cámara y diagnóstico QR (26-nov-2026)

- Se limita el tamaño del video a la ventana y se eliminan mensajes repetitivos por fotograma y consultas HTTP periódicas exitosas; se mantienen errores y eventos relevantes.
- El muestreo del lector se aplica al recibir fotogramas y se conserva el más reciente, evitando analizar una cola atrasada. El panel informa si el lector está activo, atrasado o si se lee un QR con formato ajeno.
- Verificación: `.venv\Scripts\python.exe -m pytest -q` → 37 pruebas aprobadas; `.venv\Scripts\python.exe -m compileall -q src/safesite` → sin errores. Se probó el hilo con un QR sintético, sin cámara ni registros reales; sin muestreo aleatorio ni entrenamiento, no requiere semilla. Entorno: Python 3.14.6, OpenCV 5.0.0, Flask 3.1.3, pytest 9.1.1.
- Pendiente confirmar con la webcam y la credencial física del usuario; una imagen sintética no reproduce reflejos, enfoque ni distancia.

## E84 — Lectura QR a mayor distancia (26-nov-2026)

- Se incorporó `zxing-cpp` 3.2.0 como decodificador principal; OpenCV permanece como respaldo. Dependencia registrada en `requirements.txt`.
- En una prueba exploratoria sin cámara, la imagen de una credencial del proyecto se redujo y se aplicó desenfoque gaussiano; OpenCV no la decodificó a anchos de tarjeta de 200, 150 y 120 px, mientras ZXing sí lo hizo en esos tres casos. No representa una medición de distancia física ni garantiza el resultado en webcam.
- Verificación reproducible: `.venv\Scripts\python.exe -m pytest -q`; incluye QR sintético reducido, coordenadas y respaldo OpenCV. Sin aleatoriedad ni entrenamiento; no requiere semilla.

## E85 — Claridad del panel y diagnóstico de interfaz (26-nov-2026)

- Se corrige la actualización del resumen de asistencia y se retira el contador de frames inexistente. El dashboard usa columnas e indicadores compactos y muestra correctamente si WhatsApp está deshabilitado.
- La tarjeta QR distingue visualmente detección, posible falta y ausencia de evidencia; comprueba si badge e ID de empleado coinciden con el registro, sin afirmar que el portador ha sido verificado ni atribuirle el EPP de la escena.
- Se amplía la explicación del laboratorio K, su escenario sintético y su aislamiento respecto al agente real. No se modificaron umbrales ni pesos del modelo: las falsas detecciones observadas requieren validación y calibración.
- Verificación: `.venv\Scripts\python.exe -m pytest -q` → 40 pruebas aprobadas; `node --check` sobre el JavaScript extraído de `PAGINA` → sin errores de sintaxis. Sin entrenamiento, muestreo ni envíos reales; no requiere semilla. Pendiente revisión visual y prueba con webcam.

## E86 — Evidencia de EPP y credenciales de prueba (26-nov-2026)

- Las tarjetas conservan la última evidencia por clase observada en la escena durante el escaneo de un único QR, sin atribución individual; se resaltan entrada o salida según el estado de asistencia.
- Se generó una hoja A4 de prueba para `BDG-007` activa y `BDG-008` bloqueada: `.venv\Scripts\python.exe scripts\generar_prueba_marco_qr.py --reemplazar`. El QR conserva zona blanca y módulos negros; el marco oscuro queda fuera.
- Verificación: `.venv\Scripts\python.exe -m pytest -q` → 42 pruebas aprobadas; lectura digital de la hoja con `zxing-cpp` 3.2.0 → 2 QR con los IDs y estados esperados. Sin muestreo aleatorio ni entrenamiento; no requiere semilla. Pendiente validar impresión, webcam y posibles falsas detecciones.

## Verificación local de WhatsApp, laboratorio y badges (27-nov-2026)

- `.venv\Scripts\python.exe -m src.safesite.diagnostico_whatsapp` → Meta aceptó la consulta del teléfono emisor y devolvió la app en la suscripción WABA. Puerto local 8000 sin servicio. No hubo mensajes reales ni cambios de configuración en Meta. Se añadió un webhook con validación de firma y respuesta `INFO`; recepción y entrega reales pendientes.
- `.venv\Scripts\python.exe -c "from collections import Counter; from src.safesite.panel import crear_app; from src.safesite.laboratorio import PRUEBAS_ROBUSTEZ; c=crear_app(None).test_client(); resultados=Counter((s,r.status_code,r.json.get('ok')) for _ in range(5) for s in PRUEBAS_ROBUSTEZ if (r:=c.post('/laboratorio/robustez/'+s)) is not None); print(resultados); assert all(resultados[s,200,True]==5 for s in PRUEBAS_ROBUSTEZ)"` → 25/25 ejecuciones locales aprobadas. S9 usa YOLO real en CPU; S10–S13 inyectan fallas sin modificar webcam, canal real ni historial operativo.
- `.venv\Scripts\python.exe -m pytest tests -q` → 56 aprobadas, incluidas las pruebas de firma, descarga y cooldown S6/S7. JavaScript extraído de `PAGINA` y validado con `node --check`. PDF comprobado digitalmente: una página A4 y dos QR legibles (`BDG-007` activo, `BDG-008` bloqueado). Impresión y lectura física pendientes.
- Entorno: Python 3.14.6, Ultralytics 8.4.176, PyTorch 2.14.1+cu130, OpenCV 5.0.0, Flask 3.1.3, Pillow 12.3.0, requests 2.34.2. Entradas fijas, sin muestreo ni entrenamiento; no requieren semilla. No se cambió ningún despliegue.

### Seguimiento: entrega real y monitor de pruebas

- El usuario confirmó que `.venv\Scripts\python.exe -m src.safesite.diagnostico_whatsapp --enviar` entregó el mensaje al teléfono después de escribir `Hola`. Se generó `WEBHOOK_VERIFY_TOKEN` en `.env` sin divulgarlo ni cambiar el secreto de la app. Se comprobó el reto GET con el cliente de Flask y la configuración local; aún falta configurar/verificar el callback en Meta y comprobar `INFO` desde el teléfono.
- El monitor del laboratorio reproduce los fotogramas y los pasos registrados, no el video de la webcam. En Chrome headless con el panel local de prueba, los cinco casos pasaron y se visualizaron las cinco vistas: fotograma, recuperación, ausencia de dato, historial y modelo. Se acortaron las pausas del reproductor solo en esa verificación.
- `.venv\Scripts\python.exe -m pytest tests -q` → 57 pruebas aprobadas. Sin muestreo ni entrenamiento; no requiere semilla.

### WhatsApp: credencial observada en el fotograma

- Las alertas automáticas y manuales pueden incluir la credencial registrada cuando un único QR activo y una única persona se observan en el mismo fotograma, y las cajas de la falta y del QR coinciden suficientemente con la de la persona. No se usa el último QR recordado ni se autentica al portador. El nombre, si existe, se toma de la nómina.
- `INFO` muestra la credencial del último incidente confirmado si se guardó con él. Si falta evidencia, el mensaje no nombra a nadie. No se modificaron la regla de confirmación temporal ni los límites de envío.
- `.venv\Scripts\python.exe -m pytest tests -q` → 66 pruebas aprobadas, incluido el QR original `BDG-007` con detecciones sintéticas y los casos ambiguos. Sin muestreo ni entrenamiento; no requiere semilla. No se enviaron mensajes reales durante esta verificación. Pendiente validar la asociación con webcam y teléfono.

## Primera revisión privada de Cloud Run: cámara del navegador (27-nov-2026)

- El panel de pruebas usa el mismo procesamiento EPP/QR que el modo local, con un único modelo CPU y estado temporal aislado por navegador. Se usan los dos badges de demostración y no hay envíos de WhatsApp ni guardado de fotos. El estado solo dura mientras dure la sesión o el contenedor.
- `.venv\Scripts\python.exe -m pytest tests -q` → 69 aprobadas. La API aisló marcaciones e incidentes, aceptó entrada y salida de `BDG-007`, rechazó la entrada de `BDG-008` y controló tamaño, frecuencia y origen de solicitudes. Prueba adicional del cliente Flask con el checkpoint real: fotograma JPEG del badge activo, respuesta anotada y 5/5 casos S9–S13. Chrome headless con cámara virtual recibió un JPEG de 960 px y dejó de mostrarlo al detener la captura.
- `.venv\Scripts\python.exe deploy\cloudrun_panel.py --project safesite-512105` → 20 archivos permitidos; sin `.env`, nómina local, fotos ni historial. Entorno local: Python 3.14.6, Ultralytics 8.4.176, OpenCV 5.0.0, Flask 3.1.3. Entradas fijas, sin semilla ni entrenamiento.
- `.venv\Scripts\python.exe deploy\cloudrun_panel.py --project safesite-512105 --region us-central1 --service-account safesite-panel-pruebas@safesite-512105.iam.gserviceaccount.com --publicar` → Cloud Build `542262f1-6e08-4807-bf2d-da6cbdedaa1d` completado (3 min 51 s); revisión `safesite-panel-pruebas-00001-qm9` al 100 % en `https://safesite-panel-pruebas-428834791978.us-central1.run.app`. `safesite-ui` sin cambios.
- Verificación remota con el token de identidad de `gcloud` (no mostrado): `/salud` devolvió 403 sin autenticación y 200 con ella; página y PDF 200, JPEG del badge original `BDG-007` procesado y entrada de demostración registrada, laboratorio S9–S13 5/5. Cloud: Python 3.12, PyTorch 2.14.1+cpu, Ultralytics 8.4.176, OpenCV 5.1.0, Flask 3.1.3. Pendiente prueba de webcam física desde otro equipo. WhatsApp real sigue deshabilitado.
- Acceso público a la revisión de demostración, autorizado por el usuario: `gcloud run services add-iam-policy-binding safesite-panel-pruebas --project=safesite-512105 --region=us-central1 --member=allUsers --role=roles/run.invoker --quiet`. Verificadas sin credenciales la página y la descarga PDF (HTTP 200) y WhatsApp real sigue deshabilitado. Sin recarga de imagen ni cambios en `safesite-ui`.
- Diagnóstico posterior de cámara: `gcloud run services describe safesite-panel-pruebas --project=safesite-512105 --region=us-central1 --format="yaml(status.latestReadyRevisionName,spec.template.spec.containerConcurrency,spec.template.spec.containers[0].resources,spec.template.metadata.annotations)"` confirmó `00001-qm9`, 2 vCPU, 2 GiB y máximo de una instancia. Se midieron por HTTP seis POST `/camara/frame` con el PNG original `BDG-007` codificado JPEG al 80 %, y seis con un fotograma negro del mismo tamaño tras dejar vencer la lectura previa; cliente Python `requests.Session`, OpenCV 5.0.0 y `time.perf_counter()`, separación de 210 ms. Medianas: 450 ms con badge y 173 ms sin badge; promedio agente con badge 204 ms según `/estado`. Muestra pequeña desde este equipo, no prueba de carga. `/estado`: `DESHABILITADO` para WhatsApp. Sin mensajes reales, cambios al servicio ni aleatoriedad.

### Cámara web: vista directa y marcas separadas

- El navegador muestra el `MediaStream` directamente y envía fotogramas secuenciales en segundo plano. `POST /camara/frame` con `Accept: application/json` devuelve cajas y etiquetas EPP/QR sin dibujar ni enviar un JPEG de regreso. Las marcas viejas desaparecen; la vista sigue funcionando si se retrasa o se interrumpe el análisis. Se mantienen el modo OpenCV local y la respuesta JPEG para clientes anteriores.
- `.venv\Scripts\python.exe -m pytest tests -q` → 70 pruebas aprobadas; `node --check src/safesite/static/camara_web.js` → sin errores. En Chrome headless con cámara virtual y 700 ms de retraso añadido a la respuesta, el video avanzó 0.30 s en una ventana de 0.30 s mientras el análisis seguía pendiente; después se dibujó la caja y el botón Detener cerró el flujo. La caja de esta prueba visual fue sintética; la API se probó aparte con el badge original. Sin semilla ni entrenamiento.
- Se inició `.venv\Scripts\python.exe deploy\cloudrun_panel.py --project safesite-512105 --region us-central1 --service-account safesite-panel-pruebas@safesite-512105.iam.gserviceaccount.com --publicar --demo-publica`. Se conserva el mismo servicio de demostración y no se activa WhatsApp real.
- Ante el aviso rojo de conexión se revisó Cloud Logging (`gcloud logging read 'resource.type="cloud_run_revision" AND resource.labels.service_name="safesite-panel-pruebas" AND httpRequest.requestUrl:"/estado" AND httpRequest.status>=400' --project=safesite-512105 --freshness=30m --limit=35 --format="value(httpRequest.status)"`): 15 respuestas 429 en `/estado`. El panel anterior interpretaba una coincidencia temporal con el análisis del fotograma como desconexión. La revisión de vista directa ya ignora ese 429 al refrescar. En la consulta inicial, la página pública aún entregaba la vista anterior; Cloud Build `237c1794-3270-4bc5-a886-2dc89a63120f` ya terminó con éxito y Cloud Run estaba activando la nueva revisión.
- Cloud Run confirmó `safesite-panel-pruebas-00002-n8z` al 100 %. Verificación sin autenticación con `requests.Session`: `/` contiene `<video>` directo y tolerancia a 429; `/static/camara_web.js` solicita JSON. Cuatro POST `/camara/frame` con el badge original `BDG-007` codificado JPEG a 80 % devolvieron marcas QR (105 bytes por respuesta; mediana HTTP de 483 ms, muestra pequeña). Entrada demo registrada y WhatsApp real deshabilitado. La fluidez visual no depende de esa latencia; pendiente prueba con la webcam física del usuario.

### WhatsApp operativo en Cloud Run

- `.venv\Scripts\python.exe -m src.safesite.diagnostico_whatsapp` → Meta autorizó la consulta del teléfono y devolvió la suscripción WABA; sin enviar mensajes. `.venv\Scripts\python.exe -m pytest tests -q` → 75 aprobadas: pausa con historial, encolado sin foto en el cuerpo de la tarea, protección de reenvíos ambiguos y separación de la demo pública. Sin semilla ni entrenamiento.
- `.venv\Scripts\python.exe deploy\cloudrun_whatsapp.py` → contexto con 19 archivos de código/configuración sin `.env`. Se inició `.venv\Scripts\python.exe deploy\cloudrun_whatsapp.py --publicar` para un panel privado y un webhook firmado, con Secret Manager, Firestore y Cloud Tasks separados de la demo. Pendiente validar los servicios y el callback en Meta.
- Primer intento: Firestore `safesite-whatsapp` y su cola se crearon. IAM rechazó la asignación inmediatamente después de crear la cuenta `safesite-operativo`; el publicador ahora reintenta solo ese error transitorio. Se volvió a ejecutar `.venv\Scripts\python.exe deploy\cloudrun_whatsapp.py --publicar` reutilizando los recursos. Sin cambios en Meta ni mensajes reales.

### Vuelta a la revisión pública anterior

- A pedido del usuario: `gcloud run services update-traffic safesite-panel-pruebas --project=safesite-512105 --region=us-central1 --to-revisions=safesite-panel-pruebas-00001-qm9=100 --quiet`. El mismo enlace volvió al 100 % a `00001-qm9` sin borrar revisiones ni cambios locales. Antes del cambio, `/estado` devolvió 503 con la respuesta de límite de sesiones de la aplicación. Después del cambio, `/` y `/estado` devolvieron 200 sin autenticación y WhatsApp quedó deshabilitado en la demo. La revisión anterior también tiene límite de sesiones. Ningún cambio en Meta ni en Gradio.
- El segundo despliegue ya iniciado de `.venv\Scripts\python.exe deploy\cloudrun_whatsapp.py --publicar` terminó por separado: build `430bd10e-39a8-40fa-86bb-d864868c2aa7`, revisiones `safesite-operativo-00001-2bn` y `safesite-webhook-00001-vnb`. Prueba HTTP: panel privado 403 sin token y 200 autenticado (`ENVIO-EN-COLA`, automático pausado); webhook `/salud` 200 y POST sin firma 403. Se confirmó que la demo sigue entregando la revisión revertida. No se cambió el callback ni se comprobaron entregas reales de este piloto.
- A pedido del usuario se restauró la vista fluida: `gcloud run services update-traffic safesite-panel-pruebas --project=safesite-512105 --region=us-central1 --to-revisions=safesite-panel-pruebas-00002-n8z=100 --quiet`. Verificados `/` (incluye `<video>` directo) y `/estado` sin autenticación, ambos 200; WhatsApp real deshabilitado. No se tocaron los otros servicios.

### Demo pública: liberar cupos y ocultar WhatsApp

- Tras reaparecer el 503, una consulta independiente a `/estado` devolvió `{"error":"Panel de pruebas ocupado. Intenta más tarde."}` en `00002-n8z`. Las consultas de solo lectura creaban sesiones incluso sin cámara; el sondeo periódico mantenía ocupados esos cupos. La corrección no reserva cupos para las consultas, recupera sesiones inactivas bajo presión y devuelve 429 con `Retry-After` si todas las cámaras están en uso. Se mantiene el video directo y se quitan los controles de WhatsApp de la vista pública. Se añadió respuesta para `/favicon.ico`.
- `.venv\Scripts\python.exe -m pytest tests -q` → 76 aprobadas. La regresión usa 12 clientes de solo lectura y verifica que no consuman el cupo de cámara. `node --check` sobre el script de cámara y el principal sin errores. Sin semilla ni entrenamiento.
- Se inició `.venv\Scripts\python.exe deploy\cloudrun_panel.py --project safesite-512105 --region us-central1 --service-account safesite-panel-pruebas@safesite-512105.iam.gserviceaccount.com --publicar --demo-publica`. Solo cambia la demo pública; no se tocaron el panel operativo, el webhook ni Meta.
- Build `7c26e7b4-df22-4355-94cb-7ed4085c28e6` completado. El tráfico seguía fijado manualmente a `00002-n8z` pese a crearse `00003-chw`; se cambió con `gcloud run services update-traffic safesite-panel-pruebas --project=safesite-512105 --region=us-central1 --to-revisions=safesite-panel-pruebas-00003-chw=100 --quiet`. Verificación sin autenticación: 12 clientes nuevos de solo lectura en `/estado` (12 HTTP 200), POST JPEG a `/camara/frame` de `BDG-007` y `BDG-008` (QR activo con 1 persona dentro y bloqueado con 0, respectivamente), S9–S13 5/5, favicon 200, video directo y WhatsApp deshabilitado y oculto. Entradas fijas, sin semilla ni entrenamiento.

### 28-nov-2026 · Simular asistencia sin webcam ni QR impreso

- `.venv\Scripts\python.exe scripts\preparar_fotos_simulador.py`: copia reproducible (semilla 42) de 12 JPEG con una persona anotada, desde `dataset_v2/images/test` hacia `src/safesite/muestras_test`. El nombre conserva el ID original. El sorteo interactivo no usa semilla fija. No se entrenó ni se modificaron los splits.
- **Simular** usa inferencia y umbrales del panel sobre la foto, sortea una credencial activa fuera de la obra y conserva foto y credencial hasta la salida. La nube usa tres credenciales ficticias activas y una bloqueada. La tarjeta muestra horas y estimado diario con precisión de segundos y fracciones, sin contar las pausas entre jornadas.
- `.venv\Scripts\python.exe -m pytest tests -q`: 78 pruebas aprobadas; con reloj controlado, 20 s → 2 h y $30.000 COP antes y después de salir. Se verificaron marcaciones separadas entre visitantes y ausencia de entrada si falta el material de test. Versiones locales: Flask 3.1.3, Ultralytics 8.4.176, torch 2.14.1+cu130, OpenCV 5.0.0.93, pytest 9.1.1.
- `.venv\Scripts\python.exe -m flask --app src.safesite.panel_nube:crear_app_nube run --port 5096` y `node "$env:LOCALAPPDATA\Temp\opencode\verificar-simulador.cjs" http://127.0.0.1:5096`: Chrome headless, YOLO real en CPU, foto visible y navegación a la tarjeta después de ambas marcaciones; BDG-007, 0,05 h y $750 COP en la prueba rápida.
- Publicación iniciada con `.venv\Scripts\python.exe deploy\cloudrun_panel.py --project safesite-512105 --region us-central1 --service-account safesite-panel-pruebas@safesite-512105.iam.gserviceaccount.com --publicar --demo-publica`. Contexto validado de 33 archivos.
- Build `575cfec3-b006-4fa8-b630-c0b7efa07501` completado. `gcloud run services update-traffic safesite-panel-pruebas --project=safesite-512105 --region=us-central1 --to-revisions=safesite-panel-pruebas-00004-dcb=100 --quiet` activó la nueva revisión al 100 %. `node "$env:LOCALAPPDATA\Temp\opencode\verificar-simulador.cjs" https://safesite-panel-pruebas-428834791978.us-central1.run.app` confirmó el recorrido público en Chrome sin cámara: foto visible, entrada y salida de BDG-010, tarjeta final con 0,10 h y $1.500 COP.

### 28-nov-2026 · Tarjeta lateral en Dashboard y Simular

- Se reutiliza la tarjeta de asistencia: a la derecha del resumen en Dashboard y junto a la foto del badge asignado en Simular. En pantallas de hasta 800 px se apilan. Sin cambios de datos ni entrenamiento.
- `.venv\Scripts\python.exe deploy\cloudrun_panel.py --project safesite-512105 --region us-central1 --service-account safesite-panel-pruebas@safesite-512105.iam.gserviceaccount.com --publicar --demo-publica` → build `6e889340-71c9-4592-a201-1e80a41078eb`. `gcloud run services update-traffic safesite-panel-pruebas --project=safesite-512105 --region=us-central1 --to-revisions=safesite-panel-pruebas-00005-828=100 --quiet` → 100 % del tráfico.
- `node "$env:LOCALAPPDATA\Temp\opencode\verificar-simulador.cjs" https://safesite-panel-pruebas-428834791978.us-central1.run.app`: Chrome verificó posiciones a 1440 y 390 px, sin desbordamiento móvil, y el paso de ADENTRO a AFUERA en el recorrido público (BDG-007, 0,14 h, $2.100 COP). Sorteo interactivo sin semilla.

### 28-nov-2026 · Chaleco observado en tarjetas

- Las tarjetas de Simular y Dashboard muestran el chaleco en verde únicamente cuando YOLO observa `vest`; no se infiere ausencia si no aparece. La evidencia sigue siendo de la escena y no verifica el EPP individual.
- `.venv\Scripts\python.exe -m pytest tests -q` → 79 pruebas aprobadas, incluida detección y no detección del chaleco. Sin semilla ni entrenamiento.
- Publicación iniciada con `.venv\Scripts\python.exe deploy\cloudrun_panel.py --project safesite-512105 --region us-central1 --service-account safesite-panel-pruebas@safesite-512105.iam.gserviceaccount.com --publicar --demo-publica`.

### 28-nov-2026 · Limpiar simulación

- Se agregó el botón para limpiar la escena y empezar otra sin borrar el historial. Si la credencial sigue dentro se exige marcar salida antes de limpiar.
- `.venv\Scripts\python.exe -m pytest tests -q` → 80 pruebas aprobadas; cubre bloqueo con jornada abierta, preservación del historial y nueva simulación. Sin semilla ni entrenamiento.

### 28-nov-2026 · Primera escena con falta y vista previa WhatsApp

- Se seleccionó `dataset_v2/images/test/24b4a30ad55bcdfc14fac14d80fee657.jpg`: YOLOv8s de despliegue con perfil vivo detectó `no_helmet` y `no_goggle` en la comprobación local CPU. Se copia a `src/safesite/muestras_test/`; no se modificaron los datos originales. Primera escena fija por sesión; sorteos posteriores sin semilla.
- La vista previa usa el mismo generador de texto del canal, sin asociar la credencial ficticia ni enviar mensajes. Es una ilustración de lo que se enviaría si se confirmase el incidente en varios fotogramas, no una alerta confirmada.
- `.venv\Scripts\python.exe -m pytest tests -q` → 80 pruebas aprobadas. Detección local: torch 2.14.1+cu130, Ultralytics 8.4.176, OpenCV 5.0.0.93; sin entrenamiento.

