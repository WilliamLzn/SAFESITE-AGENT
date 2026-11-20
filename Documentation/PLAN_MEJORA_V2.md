# Plan de mejora — SafeSite V2

## Objetivo y condiciones

Preparar una demostración clara y defendible de asistencia por QR y detección de EPP, preservando el funcionamiento y la evidencia existentes. El alcance definitivo depende de la ruta académica acordada con el equipo y el docente.

**Regla de trabajo:** antes de modificar comportamientos importantes, datos, arquitectura, métricas o alcance, presentar la propuesta, su impacto y alternativas, y pedir aprobación. Trabajar en cambios pequeños y verificables; no modificar los datos crudos ni sobrescribir experimentos. Registrar en la bitácora las ejecuciones relevantes.

## Fase 1 — Alinear la entrega

- [ ] Confirmar con el equipo la ruta principal: E (agente LLM con herramientas) o F (visión por computador), y si el docente acepta un cambio respecto a la propuesta.
- [ ] Identificar la línea base, las métricas y la comparación exigidas para la ruta elegida. No presentar resultados históricos como evidencia de la integración V2 sin validarla.
- [ ] Actualizar el alcance y la documentación solo después de acordar la ruta; distinguir implementación, simulación y trabajo futuro.

**Requiere aprobación:** cambiar de ruta o incorporar un LLM, dependencias, costos o servicios externos.

## Fase 2 — Confiabilidad de reglas

Primero reproducir cada situación con pruebas aisladas y datos sintéticos; después proponer el cambio y sus consecuencias:

1. **Marcación QR:** evitar alternancias involuntarias de entrada/salida cuando el código permanece visible. Decidir entre retirar y volver a presentar el QR o seleccionar la acción explícitamente.
2. **Salida forzada:** revisar el bloqueo por adquisición anidada del lock y la recuperación del estado después de reiniciar. No alterar registros existentes durante las pruebas.
3. **Validación de badge:** verificar que las acciones manuales y automáticas rechacen identificadores inexistentes o inactivos de manera consistente.
4. **Jornadas y cálculo:** contrastar los nombres de campos del turno, emparejar sesiones sin incluir intervalos fuera y verificar medianoche, duplicados y marcaciones incompletas. Separar claramente el tiempo simulado del real.
5. **Revisión humana:** proponer que una salida faltante quede pendiente de revisión en vez de asociarla automáticamente a cancelación de nómina o sanción.

**Requiere aprobación:** toda modificación de las reglas de entrada/salida, cálculo de horas o pago, salida forzada, sanciones o tratamiento de registros históricos.

## Fase 3 — EPP e identidad

- [ ] Hacer explícito que el estado EPP actual proviene del fotograma y no garantiza asociación individual con varias personas.
- [ ] Proponer una demostración controlada con una persona por inspección y estados «no observado», «detectado» e «incumplimiento confirmado».
- [ ] Evaluar por separado cualquier asociación persona–badge o seguimiento; no atribuir al perfil vivo las métricas históricas del perfil de evaluación.
- [ ] Mantener visibles las limitaciones por clase, especialmente gafas y botas, y que el modelo no tiene clase explícita `no_vest`.

**Requiere aprobación:** cambiar umbrales, confirmación temporal, perfiles, lógica de asociación, reentrenar o cambiar el modelo. Cualquier cambio se compara con la línea base correspondiente.

## Fase 4 — Panel para sustentación

Conservar Flask como primera opción. Diseñar una propuesta visual antes de implementarla:

- **Acceso en vivo:** cámara, estado de identificación, marcación y revisión EPP.
- **Personal:** búsqueda y estados de asistencia; detalle de horas y marcaciones.
- **Evidencias:** incidentes, estado del canal y acceso a resultados de pruebas existentes.
- **Simulación visible:** indicar la escala de tiempo, sin presentar el pago estimado como liquidación real.
- **Estados claros:** cámara desconectada, WhatsApp desactivado, error y ausencia de datos.

Separar gradualmente la presentación del código Python y evitar rediseños que interrumpan el flujo actual. La organización definitiva y cualquier cambio visual significativo se acuerdan antes de implementarlos.

## Fase 5 — Evidencia y entrega

- [ ] Añadir pruebas de regresión de los cambios aprobados: QR persistente, badge inválido, marcaciones duplicadas, jornada incompleta, salida forzada y reinicio; incluir casos de EPP sin asociación inequívoca.
- [ ] Preparar comparación experimental acorde a la ruta elegida y un análisis de al menos 10 errores, con trazabilidad y limitaciones.
- [ ] Actualizar README, informe, bitácora de IA y guion de sustentación con el estado realmente verificado.
- [ ] Ensayar un caso no preparado y una modificación pequeña en vivo; verificar el funcionamiento desde un entorno reproducible.

## Orden recomendado

1. Acordar ruta y alcance.
2. Reproducir y priorizar fallos sin alterar registros.
3. Consultar y corregir una regla importante a la vez, con pruebas.
4. Acordar y aplicar mejoras del panel.
5. Completar experimentos, documentación y ensayo.

La publicación, migración de base de datos, cambios en WhatsApp y cualquier operación sobre datos reales quedan fuera hasta recibir autorización específica.
