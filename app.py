
import streamlit as st
from copy import deepcopy
from datetime import datetime
from io import BytesIO
import textwrap
import csv
import os
import re

st.set_page_config(
    page_title="TechMedia IA",
    page_icon="🧠",
    layout="wide"
)

# -----------------------------
# ESTILO VISUAL
# -----------------------------
st.markdown("""
<style>
    .main-title {
        font-size: 46px;
        font-weight: 800;
        margin-bottom: 0px;
    }
    .subtitle {
        font-size: 20px;
        color: #666;
        margin-top: 0px;
    }
    .card {
        padding: 18px;
        border-radius: 15px;
        border: 1px solid #ddd;
        background-color: #fafafa;
        margin-bottom: 15px;
    }
    .small-card {
        padding: 12px;
        border-radius: 12px;
        border: 1px solid #e5e5e5;
        background-color: #ffffff;
        margin-bottom: 10px;
    }
    .risk-high {
        padding: 12px;
        border-radius: 10px;
        background-color: #ffdddd;
        border-left: 6px solid #cc0000;
        font-weight: bold;
    }
    .risk-medium {
        padding: 12px;
        border-radius: 10px;
        background-color: #fff3cd;
        border-left: 6px solid #d39e00;
        font-weight: bold;
    }
    .risk-low {
        padding: 12px;
        border-radius: 10px;
        background-color: #ddffdd;
        border-left: 6px solid #198754;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------
# BASE DE CONOCIMIENTO
# -----------------------------

CATEGORIAS = {
    "Lentitud del sistema": [
        "lenta", "lento", "pegada", "pegado", "tarda", "congelada",
        "congelado", "se traba", "muy lenta", "va lento", "disco al 100",
        "demora", "trabada", "trabado"
    ],
    "Problema de arranque o sistema operativo": [
        "no entra", "windows", "arranque", "boot", "no inicia",
        "pantalla azul", "pantallazo", "se queda cargando", "reparación automática",
        "reparacion automatica", "no carga", "sistema operativo", "so"
    ],
    "No enciende": [
        "no prende", "no enciende", "muerta", "no hace nada",
        "no responde", "sin corriente", "no da señales", "botón de encendido"
    ],
    "Pantalla negra o sin imagen": [
        "pantalla negra", "pantalla está negra", "pantalla se pone negra",
        "pantalla se puso negra", "pantalla en negro", "no da imagen", "sin imagen",
        "monitor negro", "no se ve", "pantalla no enciende", "hdmi", "vga", "displayport"
    ],
    "Sobrecalentamiento o apagado repentino": [
        "se apaga", "caliente", "temperatura", "ventilador fuerte",
        "se reinicia", "se apaga sola", "cuando juego", "calor", "sobrecalienta"
    ],
    "Posible problema de disco": [
        "disco", "ssd", "hdd", "ruido raro", "clic", "archivos perdidos",
        "no detecta disco", "crystaldisk", "crystal", "sectores", "datos dañados"
    ],
    "Problema eléctrico o protección eléctrica": [
        "apagón", "apagon", "bajonazo", "rayo", "electricidad", "voltaje",
        "corriente", "ups", "regleta", "pico", "sobretensión", "sobretension"
    ],
    "Posible malware o virus": [
        "virus", "malware", "publicidad", "ventanas raras",
        "programas raros", "antivirus", "se abren cosas", "spyware",
        "ransomware", "anuncios"
    ],
    "Posible problema de memoria RAM": [
        "ram", "memoria", "pitidos", "beep", "beeps", "pantallazo azul",
        "se congela", "reinicios", "módulo", "modulo"
    ]
}

DIAGNOSTICOS = {
    "Lentitud del sistema": {
        "riesgo": "Medio",
        "usuario": "La computadora puede estar lenta por falta de espacio, muchos programas al inicio, virus o un disco desgastado.",
        "tecnico": "Posibles causas: saturación de almacenamiento, procesos de inicio excesivos, malware, disco HDD/SSD degradado o poca memoria RAM.",
        "pasos": [
            "Revisar espacio disponible en el disco.",
            "Eliminar archivos temporales.",
            "Revisar programas que inician con Windows.",
            "Ejecutar un análisis antivirus.",
            "Revisar salud del disco con CrystalDiskInfo."
        ],
        "herramientas": ["Administrador de tareas", "Liberador de espacio", "Microsoft Defender", "CrystalDiskInfo"],
        "advertencia": "No formatear sin antes respaldar archivos importantes."
    },
    "Problema de arranque o sistema operativo": {
        "riesgo": "Alto",
        "usuario": "La computadora enciende, pero parece tener problemas para cargar Windows o el sistema operativo.",
        "tecnico": "Posibles causas: sistema operativo dañado, gestor de arranque dañado, disco no detectado o errores en la unidad de almacenamiento.",
        "pasos": [
            "Verificar si el disco aparece en BIOS/UEFI.",
            "Intentar reparación de inicio de Windows.",
            "Usar una USB booteable para diagnóstico.",
            "Respaldar datos antes de reinstalar.",
            "Revisar estado del disco."
        ],
        "herramientas": ["BIOS/UEFI", "USB booteable", "Ventoy", "CrystalDiskInfo", "Reparación de inicio de Windows"],
        "advertencia": "No reinstalar Windows sin revisar si hay archivos importantes."
    },
    "No enciende": {
        "riesgo": "Alto",
        "usuario": "El equipo podría tener un problema de corriente, fuente de poder, cargador, batería o placa madre.",
        "tecnico": "Posibles causas: falla en fuente de poder, cable de alimentación, batería, botón de encendido, motherboard o corto eléctrico.",
        "pasos": [
            "Revisar cable de corriente o cargador.",
            "Probar otro tomacorriente.",
            "Verificar si hay luces o sonidos.",
            "Probar fuente de poder si es PC de escritorio.",
            "No abrir la fuente de poder si no se tiene experiencia."
        ],
        "herramientas": ["Probador de fuente", "Multímetro", "Otro cargador", "Otro tomacorriente"],
        "advertencia": "La fuente de poder puede ser peligrosa. No debe abrirse sin conocimiento técnico."
    },
    "Pantalla negra o sin imagen": {
        "riesgo": "Medio",
        "usuario": "Puede que la computadora sí encienda, pero no esté enviando imagen al monitor.",
        "tecnico": "Posibles causas: cable de video, monitor, RAM mal colocada, GPU, puerto HDMI/VGA/DisplayPort o configuración de pantalla.",
        "pasos": [
            "Revisar que el monitor esté encendido.",
            "Probar otro cable de video.",
            "Probar otro puerto de video.",
            "Revisar memoria RAM.",
            "Si hay tarjeta gráfica, verificar conexión."
        ],
        "herramientas": ["Cable HDMI/VGA/DisplayPort", "Monitor alternativo", "Revisión de RAM", "Revisión de GPU"],
        "advertencia": "Apagar el equipo antes de manipular memoria RAM o tarjeta gráfica."
    },
    "Sobrecalentamiento o apagado repentino": {
        "riesgo": "Alto",
        "usuario": "La computadora podría estar apagándose para protegerse del calor o por falta de energía estable.",
        "tecnico": "Posibles causas: exceso de temperatura, polvo, pasta térmica seca, ventiladores dañados o fuente de poder insuficiente.",
        "pasos": [
            "Revisar temperatura del procesador.",
            "Limpiar polvo del gabinete.",
            "Verificar funcionamiento de ventiladores.",
            "Cambiar pasta térmica si es necesario.",
            "Revisar capacidad de la fuente de poder."
        ],
        "herramientas": ["HWMonitor", "Administrador de tareas", "Limpieza física", "Revisión de ventiladores"],
        "advertencia": "Si el equipo se apaga repetidamente, no seguir forzándolo."
    },
    "Posible problema de disco": {
        "riesgo": "Alto",
        "usuario": "El disco donde se guardan los archivos podría estar fallando.",
        "tecnico": "Posibles causas: sectores defectuosos en HDD, desgaste de SSD, errores SMART, cable SATA dañado o corrupción de archivos.",
        "pasos": [
            "Respaldar datos inmediatamente.",
            "Revisar salud con CrystalDiskInfo.",
            "Revisar cables SATA si es PC de escritorio.",
            "Ejecutar prueba de lectura/escritura.",
            "Cambiar el disco si hay errores graves."
        ],
        "herramientas": ["CrystalDiskInfo", "HD Sentinel", "CrystalDiskMark", "Disco externo para respaldo"],
        "advertencia": "Si hay ruidos tipo clic en un HDD, apagar y respaldar cuanto antes."
    },
    "Problema eléctrico o protección eléctrica": {
        "riesgo": "Alto",
        "usuario": "El problema puede venir de apagones, picos de voltaje o falta de protección eléctrica.",
        "tecnico": "Posibles causas: sobretensión, baja tensión, ausencia de tierra física, fuente dañada o corrupción del sistema por apagado brusco.",
        "pasos": [
            "Revisar si el problema empezó después de un apagón.",
            "Usar supresor de picos o UPS.",
            "Verificar tomacorriente.",
            "Revisar fuente de poder.",
            "Comprobar sistema operativo y disco."
        ],
        "herramientas": ["UPS", "Supresor de picos", "Multímetro", "Probador de tomacorriente"],
        "advertencia": "No conectar el equipo a regletas sobrecargadas."
    },
    "Posible malware o virus": {
        "riesgo": "Medio",
        "usuario": "Puede haber programas maliciosos afectando el rendimiento o seguridad.",
        "tecnico": "Posibles causas: malware, spyware, adware, ransomware o programas no deseados ejecutándose en segundo plano.",
        "pasos": [
            "Ejecutar análisis con antivirus.",
            "Revisar programas instalados recientemente.",
            "No abrir archivos sospechosos.",
            "Actualizar Windows.",
            "Respaldar archivos importantes."
        ],
        "herramientas": ["Microsoft Defender", "Malwarebytes", "Administrador de tareas", "Configuración de inicio"],
        "advertencia": "Si los archivos están cifrados o bloqueados, podría ser ransomware."
    },
    "Posible problema de memoria RAM": {
        "riesgo": "Medio",
        "usuario": "El equipo podría tener problemas relacionados con la memoria RAM, especialmente si se congela, reinicia o muestra pantallazos.",
        "tecnico": "Posibles causas: módulos RAM mal instalados, incompatibilidad, daño físico, suciedad en contactos o errores de memoria.",
        "pasos": [
            "Apagar y desconectar el equipo antes de manipular hardware.",
            "Revisar si los módulos RAM están bien colocados.",
            "Probar un módulo a la vez si hay varios.",
            "Ejecutar una prueba de memoria.",
            "Revisar compatibilidad con la tarjeta madre."
        ],
        "herramientas": ["Diagnóstico de memoria de Windows", "MemTest86", "Revisión física de módulos RAM"],
        "advertencia": "No tocar los módulos RAM con el equipo conectado a corriente."
    },
    "Problema no identificado claramente": {
        "riesgo": "Desconocido",
        "usuario": "La descripción no tiene suficiente información para detectar una falla clara.",
        "tecnico": "Se requiere más información sobre encendido, pantalla, sonidos, errores, temperatura y cambios recientes.",
        "pasos": [
            "Preguntar si el equipo enciende.",
            "Preguntar si aparece imagen.",
            "Preguntar si carga Windows.",
            "Preguntar si hubo apagón, golpe o actualización.",
            "Solicitar mensaje de error si aparece."
        ],
        "herramientas": ["Entrevista técnica", "Revisión visual", "Pruebas básicas"],
        "advertencia": "No realizar cambios drásticos sin identificar mejor el problema."
    }
}

CASOS_PRUEBA = [
    ("Mi computadora está muy lenta y tarda mucho en iniciar", "Lentitud del sistema"),
    ("Mi computadora prende pero no entra a Windows", "Problema de arranque o sistema operativo"),
    ("La pantalla está negra pero la torre sí prende", "Pantalla negra o sin imagen"),
    ("Después de un apagón mi computadora no inicia bien", "Problema eléctrico o protección eléctrica"),
    ("Mi disco hace clics y perdí archivos", "Posible problema de disco"),
    ("Me salen ventanas raras y publicidad", "Posible malware o virus"),
    ("La computadora se apaga cuando juego y está caliente", "Sobrecalentamiento o apagado repentino"),
    ("Mi PC no enciende ni hace nada", "No enciende"),
    ("Tengo pantallazos azules y sospecho de la RAM", "Posible problema de memoria RAM"),
    ("No sé qué pasa, la computadora está rara", "Problema no identificado claramente")
]

# -----------------------------
# FUNCIONES DE DIAGNÓSTICO
# -----------------------------

# Cuando dos o más categorías quedan empatadas en puntaje, se prioriza la que
# representa una causa concreta y urgente (eléctrica, encendido, disco, calor)
# por encima de categorías que describen síntomas más genéricos (lentitud,
# arranque, pantalla), porque esa causa concreta es lo que un técnico debe
# revisar primero. Es una decisión de diseño explícita, no un orden arbitrario.
PRIORIDAD_EMPATE = [
    "Problema eléctrico o protección eléctrica",
    "No enciende",
    "Posible problema de disco",
    "Sobrecalentamiento o apagado repentino",
    "Posible problema de memoria RAM",
    "Problema de arranque o sistema operativo",
    "Pantalla negra o sin imagen",
    "Posible malware o virus",
    "Lentitud del sistema",
]

_PATRONES_PALABRA = {}


def _patron_palabra(palabra):
    # Usa \b (límite de palabra) en vez de una simple búsqueda de subcadena.
    # Esto evita falsos positivos como "ram" detectado dentro de "programa",
    # o "so" detectado dentro de "curso", "uso" o "sospecho".
    if palabra not in _PATRONES_PALABRA:
        _PATRONES_PALABRA[palabra] = re.compile(r"\b" + re.escape(palabra) + r"\b")
    return _PATRONES_PALABRA[palabra]


def detectar_categoria(texto):
    texto_normalizado = texto.lower()
    puntajes = {}
    coincidencias = {}

    for categoria, palabras in CATEGORIAS.items():
        encontrados = [palabra for palabra in palabras if _patron_palabra(palabra).search(texto_normalizado)]
        puntajes[categoria] = len(encontrados)
        coincidencias[categoria] = encontrados

    mejor_puntaje = max(puntajes.values())

    if mejor_puntaje == 0:
        return "Problema no identificado claramente", puntajes, coincidencias

    candidatas = [categoria for categoria, puntaje in puntajes.items() if puntaje == mejor_puntaje]
    if len(candidatas) == 1:
        return candidatas[0], puntajes, coincidencias

    for categoria in PRIORIDAD_EMPATE:
        if categoria in candidatas:
            return categoria, puntajes, coincidencias

    return candidatas[0], puntajes, coincidencias


def obtener_preguntas(categoria):
    preguntas_generales = [
        ("enciende", "¿La computadora enciende?", ["Sí", "No", "No sé"]),
        ("imagen", "¿Se ve algo en la pantalla?", ["Sí", "No", "No sé"]),
        ("windows", "¿Logra entrar a Windows?", ["Sí", "No", "A veces", "No sé"]),
        ("archivos", "¿Tiene archivos importantes que no quiere perder?", ["Sí", "No", "No sé"]),
        ("apagon", "¿El problema empezó después de un apagón, bajonazo o rayo?", ["Sí", "No", "No sé"])
    ]

    preguntas_especificas = {
        "Lentitud del sistema": [
            ("disco_lleno", "¿El disco está casi lleno?", ["Sí", "No", "No sé"]),
            ("muchos_programas", "¿Tiene muchos programas abriéndose al inicio?", ["Sí", "No", "No sé"]),
            ("virus_sospecha", "¿Salen ventanas raras o publicidad extraña?", ["Sí", "No", "No sé"])
        ],
        "Problema de arranque o sistema operativo": [
            ("mensaje_error", "¿Aparece algún mensaje de error al iniciar?", ["Sí", "No", "No sé"]),
            ("bios", "¿El disco aparece detectado en BIOS/UEFI?", ["Sí", "No", "No sé"]),
            ("usb", "¿Tiene una USB booteable o de recuperación?", ["Sí", "No", "No sé"])
        ],
        "No enciende": [
            ("luces", "¿Enciende alguna luz o se escucha algún ventilador?", ["Sí", "No", "No sé"]),
            ("otro_tomacorriente", "¿Ya probó otro tomacorriente o cargador?", ["Sí", "No", "No sé"])
        ],
        "Pantalla negra o sin imagen": [
            ("monitor", "¿Probó otro monitor o pantalla?", ["Sí", "No", "No sé"]),
            ("cable_video", "¿Probó otro cable HDMI/VGA/DisplayPort?", ["Sí", "No", "No sé"])
        ],
        "Sobrecalentamiento o apagado repentino": [
            ("calor", "¿El equipo se siente muy caliente?", ["Sí", "No", "No sé"]),
            ("ventiladores", "¿Los ventiladores suenan muy fuerte o no giran?", ["Sí", "No", "No sé"]),
            ("exigencia", "¿Se apaga cuando juega o usa programas pesados?", ["Sí", "No", "No sé"])
        ],
        "Posible problema de disco": [
            ("ruido_click", "¿El disco hace ruidos tipo clic o golpeteo?", ["Sí", "No", "No sé"]),
            ("archivos_perdidos", "¿Ha perdido archivos o aparecen archivos dañados?", ["Sí", "No", "No sé"])
        ],
        "Problema eléctrico o protección eléctrica": [
            ("ups", "¿Usa UPS o supresor de picos?", ["Sí", "No", "No sé"]),
            ("regleta", "¿Tiene muchas cosas conectadas a la misma regleta?", ["Sí", "No", "No sé"])
        ],
        "Posible malware o virus": [
            ("programas_raros", "¿Aparecieron programas que no recuerda haber instalado?", ["Sí", "No", "No sé"]),
            ("antivirus", "¿Tiene antivirus actualizado?", ["Sí", "No", "No sé"])
        ],
        "Posible problema de memoria RAM": [
            ("pitidos", "¿La computadora hace pitidos al encender?", ["Sí", "No", "No sé"]),
            ("pantallazos", "¿Aparecen pantallazos azules o reinicios inesperados?", ["Sí", "No", "No sé"])
        ],
        "Problema no identificado claramente": [
            ("mensaje", "¿Puede ver algún mensaje de error?", ["Sí", "No", "No sé"]),
            ("cambio_reciente", "¿El problema empezó después de instalar algo o actualizar?", ["Sí", "No", "No sé"])
        ]
    }

    return preguntas_generales + preguntas_especificas.get(categoria, [])


def calcular_puntaje_riesgo(categoria, respuestas):
    puntaje = 20
    riesgo_base = DIAGNOSTICOS[categoria]["riesgo"]
    if riesgo_base == "Medio":
        puntaje = 50
    elif riesgo_base == "Alto":
        puntaje = 75
    elif riesgo_base == "Desconocido":
        puntaje = 35

    factores = {
        "archivos": ("Sí", 10),
        "apagon": ("Sí", 10),
        "enciende": ("No", 15),
        "imagen": ("No", 10),
        "windows": ("No", 10),
        "bios": ("No", 15),
        "ruido_click": ("Sí", 20),
        "calor": ("Sí", 10),
        "regleta": ("Sí", 5),
        "ups": ("No", 5),
        "archivos_perdidos": ("Sí", 15),
        "pitidos": ("Sí", 10),
        "pantallazos": ("Sí", 10)
    }

    for clave, (respuesta_riesgosa, aumento) in factores.items():
        if respuestas.get(clave) == respuesta_riesgosa:
            puntaje += aumento

    return min(puntaje, 100)


def nivel_riesgo_texto(puntaje):
    if puntaje >= 70:
        return "Alto"
    if puntaje >= 40:
        return "Medio"
    return "Bajo"


def ajustar_diagnostico(categoria, diagnostico, respuestas):
    diagnostico = deepcopy(diagnostico)
    observaciones = []

    if respuestas.get("archivos") == "Sí":
        observaciones.append("El usuario tiene archivos importantes; se debe priorizar respaldo antes de formatear, reparar o reinstalar.")
        diagnostico["pasos"].insert(0, "Respaldar archivos importantes antes de hacer cambios fuertes.")

    if respuestas.get("apagon") == "Sí":
        observaciones.append("El problema empezó después de una variación eléctrica; aumenta la sospecha de daño en fuente, disco o sistema operativo.")
        diagnostico["pasos"].append("Revisar protección eléctrica: UPS, supresor de picos y sobrecarga en regletas.")

    if respuestas.get("enciende") == "No":
        observaciones.append("Como el equipo no enciende, se debe priorizar corriente, cargador, fuente de poder o placa madre.")

    if respuestas.get("imagen") == "No" and respuestas.get("enciende") == "Sí":
        observaciones.append("El equipo parece encender, pero no muestra imagen. Revisar monitor, cable, RAM o tarjeta gráfica.")

    if respuestas.get("windows") in ["No", "A veces"]:
        observaciones.append("El sistema operativo no carga correctamente; puede existir daño de arranque, corrupción de Windows o fallo de disco.")

    reglas_directas = {
        "disco_lleno": "El disco lleno puede explicar lentitud, errores de actualización y bajo rendimiento.",
        "muchos_programas": "Muchos programas al inicio pueden hacer que Windows tarde mucho en cargar.",
        "virus_sospecha": "Las ventanas raras o publicidad extraña aumentan la sospecha de malware o adware.",
        "bios": "Si el disco no aparece en BIOS/UEFI, puede existir fallo físico del disco, cable o puerto.",
        "ruido_click": "Los ruidos tipo clic en un HDD son señal de posible daño mecánico.",
        "calor": "La temperatura alta puede causar apagados automáticos para proteger el equipo.",
        "ups": "No usar UPS o supresor aumenta el riesgo de daños por apagones o picos de voltaje.",
        "regleta": "Una regleta sobrecargada puede causar problemas eléctricos y representar riesgo.",
        "pitidos": "Los pitidos al encender pueden relacionarse con memoria RAM, tarjeta madre o errores POST.",
        "pantallazos": "Los pantallazos o reinicios inesperados pueden relacionarse con RAM, controladores o disco."
    }

    for clave, texto in reglas_directas.items():
        if respuestas.get(clave) in ["Sí", "No"]:
            if clave in ["bios", "ups"] and respuestas.get(clave) == "No":
                observaciones.append(texto)
            elif clave not in ["bios", "ups"] and respuestas.get(clave) == "Sí":
                observaciones.append(texto)

    if not observaciones:
        observaciones.append("No se detectaron señales adicionales fuertes. Se recomienda continuar con diagnóstico técnico básico.")

    puntaje = calcular_puntaje_riesgo(categoria, respuestas)
    diagnostico["riesgo"] = nivel_riesgo_texto(puntaje)
    return diagnostico, observaciones, puntaje


def generar_evidencia_tecnica(problema, categoria, coincidencias, puntajes, respuestas, observaciones):
    evidencia = []
    evidencia.append(f"Categoría seleccionada por el sistema: {categoria}.")
    coincidencias_categoria = coincidencias.get(categoria, [])
    if coincidencias_categoria:
        evidencia.append("Palabras o señales detectadas en la descripción: " + ", ".join(coincidencias_categoria) + ".")
    else:
        evidencia.append("No se detectaron palabras clave claras; por eso el sistema solicitó más información.")

    puntajes_ordenados = sorted(puntajes.items(), key=lambda x: x[1], reverse=True)
    evidencia.append("Puntajes por categoría: " + "; ".join([f"{cat}: {score}" for cat, score in puntajes_ordenados if score > 0]) + ".")

    respuestas_relevantes = []
    for clave, valor in respuestas.items():
        if valor in ["Sí", "No", "A veces"]:
            respuestas_relevantes.append(f"{clave} = {valor}")
    if respuestas_relevantes:
        evidencia.append("Respuestas relevantes del usuario: " + ", ".join(respuestas_relevantes) + ".")

    for obs in observaciones:
        evidencia.append("Regla aplicada: " + obs)
    return evidencia


def generar_guia_usuario(categoria, respuestas):
    guia = ["Mantén la calma y no hagas cambios fuertes todavía."]
    if respuestas.get("archivos") == "Sí":
        guia.append("Como hay archivos importantes, primero se debe intentar respaldar la información.")
    else:
        guia.append("Si existe información importante, conviene confirmar si se puede respaldar antes de continuar.")

    if categoria == "Problema de arranque o sistema operativo":
        guia += ["No formatees de inmediato.", "Revisa si el disco aparece en BIOS/UEFI o usa una USB de recuperación."]
    elif categoria == "Lentitud del sistema":
        guia += ["Revisa espacio disponible y programas de inicio.", "Ejecuta un antivirus y revisa el estado del disco."]
    elif categoria == "No enciende":
        guia += ["Prueba otro tomacorriente o cargador.", "No abras la fuente de poder."]
    elif categoria == "Pantalla negra o sin imagen":
        guia += ["Revisa cable de video y monitor.", "Si la torre enciende pero no hay imagen, puede ser RAM, cable, monitor o tarjeta gráfica."]
    elif categoria == "Sobrecalentamiento o apagado repentino":
        guia += ["No sigas forzando el equipo si se apaga solo.", "Revisa ventiladores, polvo y temperatura."]
    elif categoria == "Posible problema de disco":
        guia += ["Si escuchas clics o se pierden archivos, respalda cuanto antes.", "Evita instalar programas o mover muchos archivos en un disco sospechoso."]
    elif categoria == "Problema eléctrico o protección eléctrica":
        guia += ["Usa supresor de picos o UPS.", "Si el problema empezó después de un apagón, revisa sistema, disco y fuente."]
    elif categoria == "Posible malware o virus":
        guia += ["No abras archivos raros ni ingreses contraseñas importantes hasta revisar el equipo.", "Ejecuta un análisis con antivirus actualizado."]
    elif categoria == "Posible problema de memoria RAM":
        guia += ["Apaga y desconecta el equipo antes de tocar hardware.", "Si no tienes experiencia, lleva el equipo a revisión técnica."]
    else:
        guia += ["Reúne más información: encendido, imagen, Windows, sonidos y mensajes de error.", "Usa el reporte para explicar el problema a un técnico."]
    return guia


def generar_no_hacer(categoria, respuestas):
    no_hacer = [
        "No formatear sin respaldo si hay archivos importantes.",
        "No abrir la fuente de poder si no se tiene experiencia.",
        "No ignorar ruidos raros del disco.",
        "No seguir forzando el equipo si se apaga solo."
    ]
    if categoria == "Problema eléctrico o protección eléctrica":
        no_hacer.append("No conectar muchos equipos en una sola regleta.")
    if categoria == "Posible malware o virus":
        no_hacer.append("No descargar programas desconocidos para intentar arreglar el problema.")
    if categoria == "Problema de arranque o sistema operativo":
        no_hacer.append("No reinstalar Windows sin confirmar si hay datos importantes.")
    if respuestas.get("ruido_click") == "Sí":
        no_hacer.append("No encender y apagar repetidamente un disco que hace clics.")
    return no_hacer


def generar_resumen_profesor(categoria, puntaje):
    return f"""
Este prototipo funciona como un sistema experto de soporte técnico. Primero interpreta palabras clave escritas por el usuario,
luego clasifica el caso en una categoría técnica, realiza preguntas guiadas y calcula un puntaje de riesgo.

Categoría detectada: {categoria}
Puntaje de riesgo calculado: {puntaje}/100

La aplicación no reemplaza al técnico, pero ayuda a una persona sin conocimientos a explicar mejor el problema,
evitar acciones peligrosas y generar un reporte inicial para soporte.
""".strip()


def generar_reporte(problema, categoria, diagnostico, respuestas, observaciones, evidencia, guia, no_hacer, puntaje):
    fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
    reporte = f"""
REPORTE TÉCNICO GENERADO POR TECHMEDIA IA
Fecha: {fecha}

DESCRIPCIÓN DEL USUARIO
{problema}

CATEGORÍA DETECTADA
{categoria}

NIVEL DE RIESGO
{diagnostico['riesgo']} ({puntaje}/100)

DIAGNÓSTICO TÉCNICO PROBABLE
{diagnostico['tecnico']}

RESPUESTAS DEL USUARIO
"""
    for clave, respuesta in respuestas.items():
        reporte += f"- {clave}: {respuesta}\n"

    reporte += "\nEVIDENCIA TÉCNICA\n"
    for item in evidencia:
        reporte += f"- {item}\n"

    reporte += "\nOBSERVACIONES DEL SISTEMA\n"
    for obs in observaciones:
        reporte += f"- {obs}\n"

    reporte += "\nHERRAMIENTAS SUGERIDAS\n"
    for herramienta in diagnostico.get("herramientas", []):
        reporte += f"- {herramienta}\n"

    reporte += "\nPASOS RECOMENDADOS\n"
    for i, paso in enumerate(diagnostico["pasos"], start=1):
        reporte += f"{i}. {paso}\n"

    reporte += "\nGUÍA PARA USUARIO SIN CONOCIMIENTOS\n"
    for paso in guia:
        reporte += f"- {paso}\n"

    reporte += "\nQUÉ NO HACER\n"
    for accion in no_hacer:
        reporte += f"- {accion}\n"

    reporte += f"""
ADVERTENCIA
{diagnostico['advertencia']}

NOTA
Este diagnóstico es una orientación inicial. La falla debe ser confirmada por un técnico mediante pruebas físicas o herramientas de diagnóstico.
"""
    return reporte.strip()


def crear_pdf_reportlab(titulo, texto):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import inch

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=0.65*inch, leftMargin=0.65*inch, topMargin=0.65*inch, bottomMargin=0.65*inch)
    styles = getSampleStyleSheet()
    story = [Paragraph(titulo, styles["Title"]), Spacer(1, 12)]
    for line in texto.split("\n"):
        safe_line = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if line.strip() == "":
            story.append(Spacer(1, 6))
        elif line.isupper() and len(line) < 60:
            story.append(Paragraph(f"<b>{safe_line}</b>", styles["Heading3"]))
        else:
            story.append(Paragraph(safe_line, styles["BodyText"]))
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()


def crear_csv_historial(historial):
    output = BytesIO()
    texto = "id,fecha,categoria,riesgo,puntaje,problema\n"
    for item in historial:
        problema = item['problema'].replace('"', '""')
        texto += f"{item['id']},{item['fecha']},{item['categoria']},{item['riesgo']},{item['puntaje']},\"{problema}\"\n"
    output.write(texto.encode('utf-8'))
    output.seek(0)
    return output.getvalue()


def mejorar_reporte_con_ia_generativa(reporte_base, proveedor, modelo, api_key_manual):
    instrucciones = """
Eres un asistente de soporte técnico educativo. Debes mejorar un reporte generado por un sistema experto.
Reglas:
- No inventes pruebas que no aparecen en el reporte.
- No digas que el diagnóstico es definitivo.
- Mantén advertencias de seguridad.
- Separa la respuesta en: resumen para usuario, diagnóstico técnico probable, pasos seguros, qué no hacer y reporte breve para un técnico.
- Usa español claro.
"""
    if proveedor == "Demo local sin API":
        return f"""
REPORTE MEJORADO EN MODO DEMO LOCAL

Resumen para usuario:
El sistema analizó el problema descrito y lo organizó en un diagnóstico inicial. La prioridad es evitar acciones peligrosas, respaldar información importante y seguir pasos seguros.

Diagnóstico técnico probable:
{reporte_base}

Recomendación:
Este reporte fue mejorado en modo local sin API. Para usar IA generativa real se puede seleccionar ChatGPT / OpenAI o Claude / Anthropic con una llave activa.
""".strip(), None

    try:
        if proveedor == "ChatGPT / OpenAI":
            from openai import OpenAI
            api_key = api_key_manual or os.getenv("OPENAI_API_KEY")
            if not api_key:
                return None, "No se encontró API key de OpenAI. Pégala en el panel lateral o usa Demo local sin API."
            client = OpenAI(api_key=api_key)
            respuesta = client.responses.create(model=modelo, instructions=instrucciones, input=reporte_base)
            return respuesta.output_text, None

        if proveedor == "Claude / Anthropic":
            import anthropic
            api_key = api_key_manual or os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                return None, "No se encontró API key de Anthropic. Pégala en el panel lateral o usa Demo local sin API."
            client = anthropic.Anthropic(api_key=api_key)
            respuesta = client.messages.create(
                model=modelo,
                max_tokens=1400,
                system=instrucciones,
                messages=[{"role": "user", "content": reporte_base}]
            )
            return respuesta.content[0].text, None

        return None, "Proveedor no reconocido."

    except Exception as error:
        return None, str(error)


def mostrar_riesgo(puntaje, nivel):
    if nivel == "Alto":
        st.markdown(f'<div class="risk-high">Riesgo: {nivel} — {puntaje}/100</div>', unsafe_allow_html=True)
    elif nivel == "Medio":
        st.markdown(f'<div class="risk-medium">Riesgo: {nivel} — {puntaje}/100</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="risk-low">Riesgo: {nivel} — {puntaje}/100</div>', unsafe_allow_html=True)

# -----------------------------
# ESTADO DE LA APP
# -----------------------------

valores_iniciales = {
    "categoria": None,
    "problema": "",
    "problema_input": "",
    "puntajes_detectados": {},
    "coincidencias_detectadas": {},
    "historial": [],
    "reporte_completo": "",
    "reporte_ia_resultado": "",
    "reporte_ia_error": "",
    "proveedor_ia_global": "Demo local sin API",
    "modelo_ia_global": "demo-local",
    "api_key_ia_global": ""
}
for clave, valor in valores_iniciales.items():
    if clave not in st.session_state:
        st.session_state[clave] = valor


def reiniciar_diagnostico():
    for clave in ["categoria", "problema", "problema_input", "puntajes_detectados", "coincidencias_detectadas", "reporte_completo", "reporte_ia_resultado", "reporte_ia_error"]:
        if clave == "categoria":
            st.session_state[clave] = None
        elif clave in ["puntajes_detectados", "coincidencias_detectadas"]:
            st.session_state[clave] = {}
        else:
            st.session_state[clave] = ""


def cargar_ejemplo(texto):
    st.session_state.problema_input = texto
    st.session_state.problema = texto
    categoria_detectada, puntajes_detectados, coincidencias = detectar_categoria(texto)
    st.session_state.categoria = categoria_detectada
    st.session_state.puntajes_detectados = puntajes_detectados
    st.session_state.coincidencias_detectadas = coincidencias
    st.session_state.reporte_completo = ""
    st.session_state.reporte_ia_resultado = ""
    st.session_state.reporte_ia_error = ""

# -----------------------------
# SIDEBAR
# -----------------------------

with st.sidebar:
    st.title("📌 TechMedia IA")
    st.write("Sistema experto para soporte técnico con mejora opcional por IA generativa.")
    st.divider()

    st.write("## 🤖 Configuración de IA")
    proveedor_sidebar = st.selectbox(
        "Proveedor:",
        ["Demo local sin API", "ChatGPT / OpenAI", "Claude / Anthropic"],
        key="proveedor_ia_global"
    )

    if proveedor_sidebar == "ChatGPT / OpenAI":
        modelo_actual = st.session_state.get("modelo_ia_global", "")
        if not modelo_actual or modelo_actual == "demo-local" or modelo_actual.startswith("claude"):
            modelo_actual = "gpt-4.1-mini"
        st.session_state.modelo_ia_global = st.text_input("Modelo de OpenAI:", value=modelo_actual, key="modelo_openai_global")
        st.session_state.api_key_ia_global = st.text_input("Pegar API key de OpenAI:", type="password", placeholder="sk-...", key="api_key_openai_global")
    elif proveedor_sidebar == "Claude / Anthropic":
        modelo_actual = st.session_state.get("modelo_ia_global", "")
        if not modelo_actual or modelo_actual == "demo-local" or modelo_actual.startswith("gpt"):
            modelo_actual = "claude-sonnet-4-5"
        st.session_state.modelo_ia_global = st.text_input("Modelo de Claude:", value=modelo_actual, key="modelo_claude_global")
        st.session_state.api_key_ia_global = st.text_input("Pegar API key de Anthropic:", type="password", placeholder="sk-ant-...", key="api_key_claude_global")
    else:
        st.session_state.modelo_ia_global = "demo-local"
        st.session_state.api_key_ia_global = ""
        st.success("Modo seguro: no usa API key.")

    st.divider()
    if st.button("🧹 Limpiar diagnóstico actual", use_container_width=True):
        reiniciar_diagnostico()
        st.rerun()

    st.write("### Módulos")
    st.write("• Diagnóstico por reglas")
    st.write("• Evidencia técnica")
    st.write("• Historial de casos")
    st.write("• Exportación TXT/PDF")
    st.write("• Pruebas automáticas")
    st.write("• ChatGPT / Claude opcional")

# -----------------------------
# INTERFAZ PRINCIPAL
# -----------------------------

st.markdown('<p class="main-title">🧠 TechMedia IA</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Asistente inteligente para diagnóstico inicial de computadoras</p>', unsafe_allow_html=True)

st.markdown("""
<div class="card">
<b>Objetivo:</b> ayudar a una persona sin conocimientos técnicos a describir un problema de computadora,
responder preguntas simples y obtener una orientación inicial para soporte técnico. El sistema experto genera el diagnóstico base y la IA generativa solo mejora la redacción del reporte.
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])
with col1:
    st.text_area(
        "Describe el problema con tus propias palabras:",
        placeholder="Ejemplo: mi compu prende pero no entra a Windows después de un apagón...",
        height=130,
        key="problema_input"
    )
with col2:
    nivel = st.selectbox("Nivel del usuario:", ["No sé casi nada", "Usuario normal", "Técnico básico"])
    st.write("Ejemplos rápidos:")
    st.button("PC lenta", on_click=cargar_ejemplo, args=("Mi computadora está muy lenta y tarda mucho en iniciar.",), use_container_width=True)
    st.button("No entra a Windows", on_click=cargar_ejemplo, args=("Mi computadora prende pero no entra a Windows.",), use_container_width=True)
    st.button("Pantalla negra", on_click=cargar_ejemplo, args=("La pantalla está negra pero la torre sí prende.",), use_container_width=True)
    st.button("Después de apagón", on_click=cargar_ejemplo, args=("Después de un apagón mi computadora quedó rara y no inicia bien.",), use_container_width=True)

if st.button("🔍 Analizar problema", use_container_width=True):
    problema_actual = st.session_state.problema_input
    if problema_actual.strip() == "":
        st.warning("Primero escribe qué le pasa a la computadora o usa uno de los ejemplos rápidos.")
    else:
        st.session_state.problema = problema_actual
        categoria_detectada, puntajes_detectados, coincidencias = detectar_categoria(problema_actual)
        st.session_state.categoria = categoria_detectada
        st.session_state.puntajes_detectados = puntajes_detectados
        st.session_state.coincidencias_detectadas = coincidencias
        st.session_state.reporte_completo = ""
        st.session_state.reporte_ia_resultado = ""
        st.session_state.reporte_ia_error = ""

if st.session_state.categoria:
    categoria = st.session_state.categoria
    diagnostico_base = DIAGNOSTICOS[categoria]

    st.write("## 1. Resultado inicial")
    c1, c2, c3 = st.columns(3)
    c1.metric("Categoría", categoria)
    c2.metric("Riesgo inicial", diagnostico_base["riesgo"])
    c3.metric("Modo", nivel)

    if nivel == "Técnico básico":
        st.info(diagnostico_base["tecnico"])
    else:
        st.info(diagnostico_base["usuario"])

    with st.expander("Ver evidencia inicial de clasificación"):
        st.write("Puntajes detectados:")
        st.write(st.session_state.puntajes_detectados)
        st.write("Coincidencias por categoría:")
        st.write(st.session_state.coincidencias_detectadas)

    st.write("## 2. Preguntas guiadas")
    st.write("Responde estas preguntas para ajustar mejor el diagnóstico.")

    preguntas = obtener_preguntas(categoria)
    respuestas = {}
    with st.form("formulario_diagnostico"):
        for clave, pregunta, opciones in preguntas:
            respuestas[clave] = st.radio(pregunta, opciones, key=f"pregunta_{clave}", horizontal=True)
        generar = st.form_submit_button("✅ Generar diagnóstico final", use_container_width=True)

    if generar:
        diagnostico_final, observaciones, puntaje = ajustar_diagnostico(categoria, diagnostico_base, respuestas)
        evidencia = generar_evidencia_tecnica(
            st.session_state.problema,
            categoria,
            st.session_state.coincidencias_detectadas,
            st.session_state.puntajes_detectados,
            respuestas,
            observaciones
        )
        guia = generar_guia_usuario(categoria, respuestas)
        no_hacer = generar_no_hacer(categoria, respuestas)
        resumen_profesor = generar_resumen_profesor(categoria, puntaje)
        reporte = generar_reporte(st.session_state.problema, categoria, diagnostico_final, respuestas, observaciones, evidencia, guia, no_hacer, puntaje)
        st.session_state.reporte_completo = reporte
        st.session_state.reporte_ia_resultado = ""
        st.session_state.reporte_ia_error = ""

        caso = {
            "id": len(st.session_state.historial) + 1,
            "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
            "problema": st.session_state.problema,
            "categoria": categoria,
            "riesgo": diagnostico_final["riesgo"],
            "puntaje": puntaje
        }
        st.session_state.historial.append(caso)

    if st.session_state.reporte_completo:
        # Reconstrucción visual desde el reporte actual guardado
        st.write("## 3. Diagnóstico final")
        # Extraer info básica para mostrar puntaje visual desde historial
        ultimo = st.session_state.historial[-1] if st.session_state.historial else None
        if ultimo:
            mostrar_riesgo(ultimo["puntaje"], ultimo["riesgo"])
            st.progress(ultimo["puntaje"])

        st.write("### Reporte técnico generado")
        st.text_area("Reporte completo:", st.session_state.reporte_completo, height=430)

        pdf_bytes = crear_pdf_reportlab("Reporte TechMedia IA", st.session_state.reporte_completo)
        col_d1, col_d2 = st.columns(2)
        col_d1.download_button("⬇️ Descargar reporte TXT", data=st.session_state.reporte_completo, file_name="reporte_techmedia_ia.txt", mime="text/plain", use_container_width=True)
        col_d2.download_button("⬇️ Descargar reporte PDF", data=pdf_bytes, file_name="reporte_techmedia_ia.pdf", mime="application/pdf", use_container_width=True)

# -----------------------------
# IA GENERATIVA PERSISTENTE
# -----------------------------

if st.session_state.reporte_completo:
    st.divider()
    st.write("## 4. Mejora opcional con IA generativa")
    proveedor = st.session_state.get("proveedor_ia_global", "Demo local sin API")
    modelo = st.session_state.get("modelo_ia_global", "demo-local")
    api_key = st.session_state.get("api_key_ia_global", "")
    col_ia1, col_ia2 = st.columns(2)
    col_ia1.metric("Proveedor seleccionado", proveedor)
    col_ia2.metric("Modelo seleccionado", modelo)

    if proveedor == "Demo local sin API":
        st.success("Modo local activo. No ocupa API key.")
    elif api_key:
        st.success("API key detectada en el panel lateral.")
    else:
        st.warning("No hay API key. Pégala en el panel lateral o usa Demo local sin API.")

    if st.button("✨ Generar versión mejorada del reporte", use_container_width=True, key="boton_ia"):
        with st.spinner("Generando versión mejorada..."):
            reporte_ia, error_ia = mejorar_reporte_con_ia_generativa(st.session_state.reporte_completo, proveedor, modelo, api_key)
        st.session_state.reporte_ia_resultado = reporte_ia or ""
        st.session_state.reporte_ia_error = error_ia or ""

    if st.session_state.reporte_ia_error:
        st.error("No se pudo usar la IA generativa seleccionada.")
        st.code(st.session_state.reporte_ia_error)
        st.info("Puedes cambiar a Demo local sin API para presentar sin depender de cuota externa.")

    if st.session_state.reporte_ia_resultado:
        st.success(f"Reporte mejorado usando: {proveedor}")
        st.text_area("Reporte mejorado:", st.session_state.reporte_ia_resultado, height=430)
        pdf_ia = crear_pdf_reportlab("Reporte mejorado TechMedia IA", st.session_state.reporte_ia_resultado)
        col_i1, col_i2 = st.columns(2)
        col_i1.download_button("⬇️ Descargar reporte mejorado TXT", data=st.session_state.reporte_ia_resultado, file_name="reporte_mejorado_techmedia_ia.txt", mime="text/plain", use_container_width=True)
        col_i2.download_button("⬇️ Descargar reporte mejorado PDF", data=pdf_ia, file_name="reporte_mejorado_techmedia_ia.pdf", mime="application/pdf", use_container_width=True)

# -----------------------------
# HISTORIAL DE CASOS
# -----------------------------

st.divider()
st.write("## 5. Historial de casos")
if st.session_state.historial:
    st.dataframe(st.session_state.historial, use_container_width=True)
    st.download_button("⬇️ Descargar historial CSV", data=crear_csv_historial(st.session_state.historial), file_name="historial_techmedia_ia.csv", mime="text/csv", use_container_width=True)
else:
    st.info("Todavía no hay casos guardados. Genera un diagnóstico final para agregarlo al historial.")

# -----------------------------
# PRUEBAS AUTOMÁTICAS
# -----------------------------

st.divider()
st.write("## 6. Pruebas automáticas del sistema experto")
st.write("Estas pruebas validan si las frases de ejemplo caen en la categoría esperada.")
if st.button("🧪 Ejecutar pruebas automáticas", use_container_width=True):
    resultados = []
    correctos = 0
    for entrada, esperado in CASOS_PRUEBA:
        obtenido, _, _ = detectar_categoria(entrada)
        ok = obtenido == esperado
        correctos += 1 if ok else 0
        resultados.append({"Entrada": entrada, "Esperado": esperado, "Obtenido": obtenido, "Resultado": "Correcto" if ok else "Revisar"})
    st.dataframe(resultados, use_container_width=True)
    porcentaje = (correctos / len(CASOS_PRUEBA)) * 100
    st.metric("Precisión en pruebas internas", f"{porcentaje:.0f}%")

# -----------------------------
# CALCULADORA DE FUENTE DE PODER
# -----------------------------

st.divider()
st.write("## 7. Herramienta extra: calculadora rápida de fuente de poder")
st.write("Estimación educativa del consumo básico para orientar la selección de una fuente de poder.")
with st.expander("Abrir calculadora de fuente de poder"):
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        hdd = st.number_input("Cantidad de HDD", min_value=0, max_value=10, value=1)
        ssd = st.number_input("Cantidad de SSD", min_value=0, max_value=10, value=1)
        modulos_ram = st.number_input("Módulos de RAM", min_value=0, max_value=8, value=2)
    with col_b:
        ventiladores = st.number_input("Ventiladores", min_value=0, max_value=12, value=3)
        enfriamiento_liquido = st.selectbox("¿Tiene enfriamiento líquido?", ["No", "Sí"])
        consumo_gpu = st.number_input("Consumo estimado de tarjeta gráfica en watts", min_value=0, max_value=600, value=150)
    with col_c:
        consumo_cpu = st.slider("Consumo estimado del procesador en watts", min_value=35, max_value=300, value=125)
        consumo_motherboard = st.slider("Consumo estimado de tarjeta madre en watts", min_value=25, max_value=100, value=60)

    total = (hdd * 4) + (ssd * 5.3) + (modulos_ram * 3) + (ventiladores * 8) + (10 if enfriamiento_liquido == "Sí" else 0) + consumo_gpu + consumo_cpu + consumo_motherboard
    recomendado = total * 1.30
    st.metric("Consumo estimado", f"{total:.1f} W")
    st.metric("Fuente recomendada con margen de 30%", f"{recomendado:.0f} W")
    if recomendado <= 450:
        st.success("Una fuente de 450 W podría ser suficiente para este cálculo básico.")
    elif recomendado <= 650:
        st.warning("Conviene considerar una fuente entre 550 W y 650 W.")
    else:
        st.error("Conviene considerar una fuente de 750 W o más, según tarjeta gráfica y componentes.")
    st.caption("Nota: es una estimación educativa. Para compras reales se debe revisar el consumo exacto de cada componente.")
