# Huella de carbono y costo computacional de SafeSite

## Propósito y estado

La sostenibilidad y eficiencia son criterios de calidad dentro de CRISP-ML(Q): se definen en comprensión del negocio, se miden durante modelado y evaluación y se revisan durante operación. Complementan, no sustituyen, las métricas de seguridad del agente: recall de las clases `no_*`, falsas alarmas y tiempo de alerta.

**Estado al 27-11-2026:** integración disponible y serie ampliada de 10 mediciones locales del benchmark del agente; huella del entrenamiento histórico **no medida**. No se debe trasladar la prueba técnica con factor ficticio a las diapositivas como resultado ambiental. No se necesita reentrenar el modelo para medir inferencia.

### Serie ampliada: 10 corridas

El 27-11-2026 se completaron 10 procesos independientes consecutivos, cada uno con 5.000 frames válidos y 50 de calentamiento; 50.000 frames en total, sin fallos. Con la misma semilla 42, las 143 imágenes de validación se repitieron cíclicamente. No se mezclan con las tres corridas preliminares:

| Indicador | Media | Desviación estándar muestral | Rango |
|---|---:|---:|---:|
| FPS | 57,78 | 1,86 | 53,82–59,08 |
| Energía (kWh/1.000 frames) | 0,000291695 | 0,000004173 | 0,000287274–0,000300059 |
| Emisiones (gCO₂e/1.000 frames) | 0,054491 | 0,000780 | 0,053666–0,056054 |

El intervalo t del 95 % para la media de emisiones es 0,053934–0,055049 gCO₂e/1.000 frames. Es orientativo: las ejecuciones fueron consecutivas en el mismo equipo, no necesariamente independientes en sentido estadístico, y el intervalo no captura errores sistemáticos. Cada bucle duró 84,63–92,90 s, abarcando varios intervalos de medición de 15 s.

**Advertencia:** en algunas corridas CodeCarbon registró al inicio potencias GPU de 682–825 W, con energías iniciales aproximadas de 0,000002–0,000004 kWh. La causa no está determinada; se conservaron los datos sin corregir y debe revisarse la instrumentación antes de atribuirles alta exactitud. La medición es en modo máquina, no aislada del resto de procesos; no incluye webcam, panel ni WhatsApp. Sin tarifa no se calculó costo monetario. Rutas, versiones y comando en `Documentation/BITACORA.md`.

### Primera medición local

El usuario ejecutó tres veces el benchmark del checkpoint `tuned_v2_s`, procesando 1.000 frames válidos por corrida:

| Corrida | Duración (s) | FPS | Energía (kWh) | Emisiones (gCO₂e) |
|---|---:|---:|---:|---:|
| 1 | 21,67 | 46,14 | 0,000423933 | 0,079195 |
| 2 | 17,80 | 56,17 | 0,000305718 | 0,057111 |
| 3 | 17,79 | 56,20 | 0,000309315 | 0,057783 |
| Media | 19,09 | 52,84 | 0,000346322 | 0,064696 |

Se usaron 143 imágenes de validación repetidas, semilla 42 y no se emitieron alertas; no incluye webcam, panel ni WhatsApp. Es una aproximación para esa carga, no una medición de operación continua. La primera corrida fue más lenta por causa no determinada. Con solo tres ejecuciones cortas, el rango observado de emisiones es 0,057111–0,079195 gCO₂e por 1.000 frames; no es un intervalo de confianza. CPU por Windows EMI, GPU por NVML y RAM modelada. Factor nacional de Colombia 2025: 186,81 gCO₂e/kWh, [Ember/Our World in Data vía CodeCarbon](https://raw.githubusercontent.com/mlco2/codecarbon/master/codecarbon/data/private_infra/global_energy_mix.json).

También se midió por separado una **prueba de entrenamiento YOLOv8n de una época**, no el modelo de despliegue: 65,42 s, 0,000926876 kWh y 0,173150 gCO₂e. Sus evaluaciones posteriores se midieron aparte. No usar esta prueba como huella del entrenamiento histórico ni como modelo de producción. Detalles y comandos en `Documentation/BITACORA.md`.

## Qué se mide

| Etapa | Alcance | Salidas |
|---|---|---|
| Entrenamiento | `model.train`, incluida su validación por época; no incluye la carga inicial del modelo | CSV y JSON propios |
| Evaluación | Cada llamada posterior `val` o `test`, por separado | CSV y JSON por split |
| Benchmark | Ciclo percepción → razonamiento → actuador nulo, con imágenes cargadas en memoria; sin carga inicial ni calentamiento | CSV y JSON, latencia, FPS y valores por 1.000 frames |

Las etapas son optativas y no modifican el comportamiento sin `--medir-huella`. El benchmark usa el perfil de evaluación, sin dibujar ni guardar evidencia, sin webcam, WhatsApp ni panel. No representa una sesión real completa; para ella falta una medición específica de cámara, anotación, interfaz y envío. La memoria de estado y confirmación del agente sí funcionan normalmente.

## Metodología y unidades

CodeCarbon 3.3.3 integra potencia estimada o medida de CPU, GPU y RAM en kWh. El factor de emisiones se fija explícitamente:

```text
gCO₂e = kWh × factor eléctrico (gCO₂e/kWh)
costo eléctrico estimado = kWh × tarifa por kWh
por 1.000 frames = valor total × 1.000 / frames procesados
```

El factor debe corresponder al **país y año**, ser comprobable y usar unidades compatibles; anotar URL, organización y año en `--huella-fuente`. Es un dato de entrada, no inventarlo. La tarifa y moneda son opcionales y se refieren solo a electricidad, no al precio de entrenamiento, equipo, personal o nube. El factor se fija dentro de CodeCarbon y el CSV es la evidencia original. PUE=1 significa que no se añade infraestructura; no implica que esa infraestructura no consuma energía.

La medición se realiza en modo **máquina**: incluye actividad simultánea de otros procesos, incluso en GPU. El muestreo adicional toma aproximadamente cada segundo CPU de toda la máquina, memoria RSS del proceso principal, utilización y VRAM de la GPU física 0; son muestras aproximadas, no picos garantizados, y la RAM de procesos hijos no está incluida. CodeCarbon puede medir todas las GPU visibles, no necesariamente solo la GPU física 0. Las métricas no disponibles o sin muestras son `null`, no cero. El tiempo del bucle y el tiempo medido por CodeCarbon tienen límites ligeramente distintos. Se guardan versiones, semilla, configuración, hashes de imágenes y checkpoint, y fecha UTC; CSV de CodeCarbon contiene información de hardware.

La prueba técnica local detectó CPU mediante Windows EMI, GPU NVIDIA mediante NVML y RAM modelada. **Hay que revisar los logs de cada equipo**: si NVML falla, CodeCarbon puede omitir energía de GPU; CPU y RAM pueden ser estimaciones. No mide por separado pantalla, disco, red, cámara, fabricación de hardware, WhatsApp, ni proveedores externos. No es un análisis completo de ciclo de vida. En CPU-only también puede incluir una GPU visible y otros procesos. Para minimizar interferencias, cerrar cargas ajenas y documentar el entorno. Las ejecuciones muy cortas no son fiables.

## Instalación

Desde la raíz del repositorio:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-huella.txt
```

La dependencia es independiente de `requirements.txt` para no imponerla en la demo o entornos donde no se mida. No se envían resultados a CodeCarbon API; la salida queda local en `runs/huella/`, que está ignorado por Git. Revisar los CSV antes de compartirlos, pues contienen información de máquina y ubicación.

## Benchmark reproducible

Primero conseguir un factor válido y una carpeta de imágenes autorizadas; completar los siguientes marcadores sin los signos `< >`. El modelo y las imágenes deben existir localmente. No se altera el dataset.

```powershell
.venv\Scripts\python.exe -m src.safesite.benchmark_huella --imagenes dataset_v2/images/val --modelo runs/safesite/tuned_v2_s/weights/best.pt --device 0 --frames 1000 --calentamiento 10 --semilla 42 --medir-huella --huella-pais <ISO3> --huella-factor <gCO2e_por_kWh> --huella-fuente "<institucion URL y año>"
```

Opcional: añadir `--huella-tarifa <valor> --huella-moneda <moneda>`. Las imágenes se ordenan, mezclan con semilla 42 y repiten cíclicamente. La carga de imágenes, modelo y calentamiento queda fuera de la medición; el ciclo funciona a máxima velocidad, no a FPS de cámara. Se recomienda al menos tres corridas independientes de duración suficiente, bajo iguales condiciones, y reportar dispersión y resultados por ejecución. Si hay frames fallidos, el proceso termina con error y no calcula métricas normalizadas. Conservar tanto JSON como CSV y registrar comandos y resultados en la bitácora.

**Serie ampliada completada el 27-11-2026:** 10 procesos independientes con 5.000 frames y 50 de calentamiento cada uno, manteniendo semilla 42 y el mismo factor. La duración mayor abarcó varios intervalos de 15 s de CodeCarbon. Las tres corridas iniciales de 1.000 frames son exploratorias y se informan por separado. Se presentan media, desviación estándar, rango e intervalo orientativo de confianza; no se descartó ninguna corrida. Repetir reduce la incertidumbre por variabilidad entre corridas, no los sesgos del instrumento, del factor eléctrico ni de usar siempre las mismas imágenes. La precisión alcanzada depende de la dispersión observada, por lo que 10 no garantiza un margen de error específico.

Para comparar modelos, repetir con el mismo conjunto, número de frames, configuración, hardware y factor, cambiando solo `--modelo`; comparar además calidad previamente evaluada y aclarar las diferencias. No reservar el split test para optimización repetida.

## Próximo entrenamiento

En un run nuevo, añadir los mismos parámetros:

```powershell
.venv\Scripts\python.exe src\entrenamiento\entrenar_baseline.py --name <run_nuevo> --medir-huella --huella-pais <ISO3> --huella-factor <gCO2e_por_kWh> --huella-fuente "<institucion URL y año>"
```

No se sobrescribe un run de entrenamiento existente. Se crean carpetas únicas en `runs/huella/` y, por etapa, archivos `entrenamiento`, `evaluacion_val` y `evaluacion_test`. Ante una excepción del trabajo se intenta cerrar el tracker y guardar estado `interrumpido_o_error`; un corte abrupto del proceso o fallo del tracker puede impedirlo. Una evaluación histórica no medida **no se convierte retrospectivamente en una medición**. Si se reconstruye una estimación histórica, describirla como tal y conservar sus supuestos por separado.

## Fuera del alcance local

Cloud Run necesita sus propias métricas de consumo/uso y tarifas; no extrapolar automáticamente desde el portátil. Las llamadas a Meta, red y posibles modelos externos quedan fuera. El costo de nube se informa separado del costo eléctrico local. [EcoLogits](https://ecologits.ai/latest/) ofrece estimaciones para algunas API de IA generativa, no mediciones directas de sus servidores.

## Guion para las slides

1. **Método y límites:** “Se registraron energía y recursos con CodeCarbon; emisiones estimadas = kWh × factor eléctrico documentado. Se incluyen CPU, GPU y RAM dentro del alcance indicado; no es una huella de ciclo de vida”.
2. **Resultados y decisión:** insertar, solo después de medir, tabla con modelo, equipo, duración, frames, FPS, kWh/1.000 frames, gCO₂e/1.000 frames, factor y fecha; acompañar con recall y falsas alarmas. Presentar dispersión de repeticiones y distinguir entrenamiento de operación.
3. **Calidad CRISP-ML(Q):** justificar la relación calidad/tiempo/energía y definir el seguimiento futuro; no afirmar que el modelo más pequeño es necesariamente la mejor elección de seguridad.

## Fuentes

- [CodeCarbon: metodología](https://docs.codecarbon.io/latest/explanation/methodology/) y [API](https://docs.codecarbon.io/latest/reference/api/).
- [Green Algorithms](https://green-algorithms.org/): herramienta alternativa para estimaciones con supuestos.
