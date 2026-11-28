"""SafeSite-Agent — configuración central del núcleo del agente.

Valores por defecto derivados de la evidencia:
- EDA F5: las clases de incumplimiento (`no_*`) son débiles -> umbral de
  confianza MENOR para ellas + confirmación temporal de K frames (la
  responsabilidad de la decisión se desplaza al razonamiento temporal).
- EDA F6: no usar anidamiento casco/persona -> las decisiones se basan
  SOLO en las clases `no_*` explicitas.
- Reencuadre de E21: la métrica del negocio es el recall A NIVEL DE
  INCIDENTE en video continuo, no el recall por fotograma.
"""

RUTA_MODELO = "runs/safesite/tuned_v2_s/weights/best.pt"
DEVICE_DEFECTO = "cpu"  # el demo corre en CPU para no competir con entrenamientos en GPU

NOMBRES_CLASES = {
    0: "helmet", 1: "gloves", 2: "vest", 3: "boots", 4: "goggles",
    5: "none", 6: "Person", 7: "no_helmet", 8: "no_goggle",
    9: "no_gloves", 10: "no_boots",
}
CLASES_INCUMPLIMIENTO = {7, 8, 9, 10}

NOMBRES_ES = {
    0: "Casco", 1: "Guantes", 2: "Chaleco", 3: "Botas", 4: "Gafas",
    5: "None", 6: "Persona", 7: "SIN CASCO", 8: "SIN GAFAS",
    9: "SIN GUANTES", 10: "SIN BOTAS",
}
CLASES_OJOS = {4, 8}        # se dibujan re-ancladas a nivel de ojos
FRACCION_OJOS = 0.08         # ojos ~8% de la altura de la caja Persona

UMBRAL_DEFECTO = 0.35          # clases positivas (anotacion/estado)
UMBRAL_INCUMPLIMIENTO = 0.15   # clases no_*: umbral bajo, el razonamiento temporal confirma

UMBRALES_INCUMPLIMIENTO_VIVO = {
    7: 0.18,    # no_helmet
    8: 0.18,    # no_goggle
    9: 0.25,    # no_gloves
    10: 0.15,   # no_boots
}
REGLA_COHERENCIA_VIVO = {
    0: 7,    # helmet  -> suprime no_helmet en la misma persona
    4: 8,    # goggles -> suprime no_goggle
    1: 9,    # gloves  -> suprime no_gloves
}

K_FRAMES_CONFIRMACION = 3   # frames consecutivos con deteccion para confirmar incidente
COOLDOWN_S = 30.0           # anti-spam: segundos minimo entre alertas del mismo (zona, clase)

COOLDOWN_GLOBAL_S = 60.0    # tiempo minimo entre CUALQUIER par de mensajes
MAX_MENSAJES_HORA = 20      # techo de mensajes en una hora rodante

DIR_SALIDAS_AGENTE = "runs/agente"
DIR_ALERTAS = "runs/agente/alertas"          # frames anotados de incidentes confirmados
ARCHIVO_HISTORIAL = "runs/agente/historial_incidentes.jsonl"

ESTADO_RECONOCIENDO = "reconociendo"      # buscando badge QR frente a la camara
ESTADO_RECONOCIDO = "reconocido"          # badge valido detectado
ESTADO_ESCANEANDO_EPP = "escanEando_epp"  # analizando EPP con YOLO (K frames)
ESTADO_COMPLETADO = "completado"          # EPP procesado, listo para volver al inicio


EMOJI_POR_PUESTO = {
    "supervisor_hse": "🦺",      # supervisor de seguridad
    "albañil": "🧱",             # albañil / construccion
    "electricista": "⚡",         # electricista
    "ayudante": "🛠️",            # ayudante general
    "operario_grua": "🏗️",       # operario de grua
    "soldador": "🔥",            # soldador
    "": "👷",                    # por defecto (trabajador generico)
    None: "👷",
}
