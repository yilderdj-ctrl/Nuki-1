"""
nuki_datos.py
=============
Datos ficticios y reglas de negocio del portal Nuki.

Este archivo es la "capa de datos": aquí viven las variables y las funciones
puras de calculo. No depende de Streamlit, por lo que se puede probar con:

    python nuki_datos.py

Todos los precios son EJEMPLOS (aproximados). Verificalos antes de publicar.
"""

# =========================================================
# 1. VARIABLES GENERALES
# =========================================================
NOMBRE_APP = "Nuki"
SLOGAN = "Nuki encuentra lo que se te olvido"
MONEDA = "COP"

# Tasa de cambio (ajustala a la TRM del dia o conectala a una API despues).
TRM_COP_USD = 4000

# Impuestos que suelen sumarse a cobros en dolares con tarjeta (0 = ninguno).
RECARGO_COBRO_INTERNACIONAL = 0.0   # 0.05 = 5 %

# Umbrales de decision (costo por uso, en COP).
UMBRAL_CANCELAR = 20_000   # mas caro que esto por uso -> cancelar
UMBRAL_REVISAR = 8_000     # entre ambos umbrales -> revisar

# =========================================================
# 2. FRECUENCIAS DE USO (cuantas veces al mes se usa el servicio)
# =========================================================
# La clave es la etiqueta que ve el usuario; el valor es el numero de usos/mes.
FRECUENCIAS_USO = {
    "diario": 30,
    "varias_veces_semana": 12,
    "semanal": 4,
    "mensual": 1,
    "casi_nunca": 0.3,
}

# Etiquetas legibles para mostrar en los formularios (clave interna -> texto).
ETIQUETAS_FRECUENCIA = {
    "diario": "Diario (30 usos/mes)",
    "varias_veces_semana": "Varias veces por semana (12 usos/mes)",
    "semanal": "Semanal (4 usos/mes)",
    "mensual": "Mensual (1 uso/mes)",
    "casi_nunca": "Casi nunca (0,3 usos/mes)",
}

# =========================================================
# 3. CATEGORIAS
# =========================================================
CATEGORIAS = [
    "streaming_video",
    "musica",
    "software",
    "gimnasio_salud",
    "educacion",
    "juegos",
    "almacenamiento_nube",
    "otros",
]

# Etiquetas legibles para las categorias (clave interna -> texto).
ETIQUETAS_CATEGORIA = {
    "streaming_video": "Streaming de video",
    "musica": "Musica",
    "software": "Software",
    "gimnasio_salud": "Gimnasio y salud",
    "educacion": "Educacion",
    "juegos": "Juegos",
    "almacenamiento_nube": "Almacenamiento en la nube",
    "otros": "Otros",
}

# =========================================================
# 4. CATALOGO DE SERVICIOS (datos de consulta)
# precio_mensual: valor de ejemplo en la moneda indicada
# url_cancelar: None = pendiente de verificar (no inventar enlaces)
# =========================================================
SERVICIOS = [
    {"id": 1,  "nombre": "Netflix",         "categoria": "streaming_video",     "precio_mensual": 8.0,   "moneda": "USD", "url_cancelar": None},
    {"id": 2,  "nombre": "Disney+",         "categoria": "streaming_video",     "precio_mensual": 8.0,   "moneda": "USD", "url_cancelar": None},
    {"id": 3,  "nombre": "Prime Video",     "categoria": "streaming_video",     "precio_mensual": 5.0,   "moneda": "USD", "url_cancelar": None},
    {"id": 4,  "nombre": "Spotify",         "categoria": "musica",              "precio_mensual": 18000, "moneda": "COP", "url_cancelar": None},
    {"id": 5,  "nombre": "YouTube Premium", "categoria": "musica",              "precio_mensual": 20000, "moneda": "COP", "url_cancelar": None},
    {"id": 6,  "nombre": "Duolingo Plus",   "categoria": "educacion",           "precio_mensual": 10.0,  "moneda": "USD", "url_cancelar": None},
    {"id": 7,  "nombre": "Google One",      "categoria": "almacenamiento_nube", "precio_mensual": 12000, "moneda": "COP", "url_cancelar": None},
    {"id": 8,  "nombre": "iCloud+",         "categoria": "almacenamiento_nube", "precio_mensual": 4000,  "moneda": "COP", "url_cancelar": None},
    {"id": 9,  "nombre": "Gimnasio",        "categoria": "gimnasio_salud",      "precio_mensual": 90000, "moneda": "COP", "url_cancelar": None},
    {"id": 10, "nombre": "Xbox Game Pass",  "categoria": "juegos",              "precio_mensual": 12.0,  "moneda": "USD", "url_cancelar": None},
]


# =========================================================
# 5. FUNCIONES DE CONSULTA Y CALCULO
# =========================================================
def a_cop(precio, moneda):
    """Convierte un precio a pesos colombianos.

    Si la moneda es USD se multiplica por la TRM y se suma el recargo
    internacional (si lo hay). Cualquier otra moneda se devuelve tal cual.
    """
    if moneda == "USD":
        return precio * TRM_COP_USD * (1 + RECARGO_COBRO_INTERNACIONAL)
    return precio


def buscar_por_nombre(texto):
    """Busca servicios cuyo nombre contenga el texto (sin importar mayusculas)."""
    texto = texto.strip().lower()
    return [s for s in SERVICIOS if texto in s["nombre"].lower()]


def listar_por_categoria(categoria):
    """Devuelve todos los servicios de una categoria."""
    return [s for s in SERVICIOS if s["categoria"] == categoria]


def costo_mensual_cop(servicio):
    """Devuelve el precio mensual de un servicio del catalogo ya en COP."""
    return a_cop(servicio["precio_mensual"], servicio["moneda"])


def evaluar(servicio, frecuencia):
    """Calcula costo por uso, ahorro anual y recomendacion.

    servicio: diccionario con "nombre", "precio_mensual" y "moneda".
    frecuencia: una de las claves de FRECUENCIAS_USO.
    """
    if frecuencia not in FRECUENCIAS_USO:
        raise ValueError(f"Frecuencia invalida. Opciones: {list(FRECUENCIAS_USO)}")

    usos_mes = FRECUENCIAS_USO[frecuencia]
    # Validacion de division por cero: una frecuencia siempre debe tener usos > 0.
    if usos_mes <= 0:
        raise ValueError("La frecuencia de uso debe ser mayor que cero.")

    mensual = a_cop(servicio["precio_mensual"], servicio["moneda"])
    costo_por_uso = mensual / usos_mes

    # Condicionales: la decision depende de los umbrales definidos arriba.
    if costo_por_uso >= UMBRAL_CANCELAR:
        decision = "cancelar"
    elif costo_por_uso >= UMBRAL_REVISAR:
        decision = "revisar"
    else:
        decision = "mantener"

    return {
        "servicio": servicio["nombre"],
        "costo_mensual_cop": round(mensual),
        "costo_por_uso_cop": round(costo_por_uso),
        "ahorro_anual_si_cancela_cop": round(mensual * 12) if decision == "cancelar" else 0,
        "decision": decision,
    }


def resumen(mis_servicios):
    """
    mis_servicios: lista de tuplas (nombre_servicio, frecuencia_uso)
    Ejemplo: [("Netflix", "casi_nunca"), ("Spotify", "diario")]
    """
    resultados = []
    for nombre, frecuencia in mis_servicios:
        encontrados = buscar_por_nombre(nombre)
        if not encontrados:
            continue
        resultados.append(evaluar(encontrados[0], frecuencia))

    ahorro_total = sum(r["ahorro_anual_si_cancela_cop"] for r in resultados)
    return {"detalle": resultados, "ahorro_anual_total_cop": ahorro_total}


# =========================================================
# 6. PRUEBA RAPIDA: python nuki_datos.py
# =========================================================
if __name__ == "__main__":
    ejemplo = [
        ("Netflix", "casi_nunca"),
        ("Spotify", "diario"),
        ("Gimnasio", "mensual"),
        ("Duolingo", "semanal"),
    ]
    r = resumen(ejemplo)
    for fila in r["detalle"]:
        print(fila)
    print(f"\nAhorro anual total: ${r['ahorro_anual_total_cop']:,} COP")
