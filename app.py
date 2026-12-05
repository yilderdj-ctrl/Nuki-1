"""
Nuki - Portal web empresarial de tecnologia financiera personal
================================================================
Punto de entrada de la aplicacion Streamlit.

Estructura del archivo (de arriba hacia abajo):
  1. Importaciones y configuracion de pagina
  2. Estilos visuales (HTML/CSS simple, sin JavaScript)
  3. Funciones de datos, validacion y calculo
  4. Estado de sesion (datos ficticios, NO permanentes)
  5. Funciones que dibujan cada uno de los seis modulos
  6. Menu lateral y enrutamiento

Nota para el estudiante: los datos viven en st.session_state. Se pierden al
cerrar/cargar de nuevo la pagina y NO se comparten entre usuarios.
"""

# =========================================================
# 1. IMPORTACIONES Y CONFIGURACION
# =========================================================
import math
from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

# Importamos las reglas de negocio del archivo de datos (capa separada).
from nuki_datos import (
    CATEGORIAS,
    ETIQUETAS_CATEGORIA,
    ETIQUETAS_FRECUENCIA,
    FRECUENCIAS_USO,
    MONEDA,
    NOMBRE_APP,
    RECARGO_COBRO_INTERNACIONAL,
    SERVICIOS,
    SLOGAN,
    TRM_COP_USD,
    UMBRAL_CANCELAR,
    UMBRAL_REVISAR,
    a_cop,
)

# Configuracion general de la pagina (debe ir antes de cualquier st.*).
st.set_page_config(
    page_title=f"{NOMBRE_APP} | Control de suscripciones",
    page_icon="🧾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Constantes de la interfaz.
COLORES = {
    "primario": "#0F4C81",
    "acento": "#00B4D8",
    "exito": "#2A9D8F",
    "alerta": "#E9C46A",
    "peligro": "#E76F51",
    "fondo": "#F4F7FB",
    "texto": "#1B2A41",
    "gris": "#5B6B80",
}
DECISION_COLOR = {
    "cancelar": COLORES["peligro"],
    "revisar": COLORES["alerta"],
    "mantener": COLORES["exito"],
}
DECISION_ETIQUETA = {
    "cancelar": "Cancelar",
    "revisar": "Revisar",
    "mantener": "Mantener",
}
MONEDAS = ["COP", "USD"]
LIMITE_PRECIO = 100_000_000.0  # rango maximo permitido por campo (validacion)


# =========================================================
# 2. ESTILOS VISUALES
# =========================================================
ESTILO_GLOBAL = """
<style>
  .stApp { background-color: #F4F7FB; }
  [data-testid="stSidebar"] {
      background: linear-gradient(180deg, #0F4C81 0%, #07325A 100%);
  }
  [data-testid="stSidebar"] * { color: #FFFFFF !important; }
  [data-testid="stSidebar"] .stRadio label { font-weight: 600; }
  div.block-container { padding-top: 2rem; }
  h1, h2, h3 { color: #0F4C81; }
  .stButton > button {
      border-radius: 8px;
      font-weight: 600;
  }
  .stDownloadButton > button { background-color: #2A9D8F; color: white; }
</style>
"""


def aplicar_estilo():
    """Inyecta CSS simple: solo cambia colores, bordes y espaciado."""
    st.markdown(ESTILO_GLOBAL, unsafe_allow_html=True)


def tarjeta(titulo, valor, detalle, color):
    """Devuelve HTML de una tarjeta de indicador (sin JavaScript)."""
    return (
        '<div style="background:#FFFFFF;border-left:5px solid '
        + color
        + ';border-radius:12px;padding:16px;box-shadow:0 2px 8px rgba(15,76,129,0.10);">'
        + '<div style="font-size:0.78rem;color:'
        + COLORES["gris"]
        + ';font-weight:700;text-transform:uppercase;">'
        + titulo
        + "</div>"
        + '<div style="font-size:1.55rem;color:'
        + COLORES["primario"]
        + ';font-weight:800;margin:6px 0;">'
        + valor
        + "</div>"
        + '<div style="font-size:0.82rem;color:'
        + COLORES["gris"]
        + ';">'
        + detalle
        + "</div></div>"
    )


def formatear_cop(valor):
    """Formatea un numero como pesos colombianos."""
    return f"${valor:,.0f} {MONEDA}"


# Streamlit 1.50+ reemplazo use_container_width por width="stretch".
# Este helper mantiene la app compatible con versiones anteriores sin avisos.
VERSION_STREAMLIT = tuple(int(p) for p in st.__version__.split(".")[:2] if p.isdigit())


def ancho_completo():
    """Devuelve el argumento de ancho segun la version instalada."""
    if VERSION_STREAMLIT >= (1, 50):
        return {"width": "stretch"}
    return {"use_container_width": True}


# =========================================================
# 3. FUNCIONES DE DATOS, VALIDACION Y CALCULO
# =========================================================
def registros_iniciales():
    """Devuelve 10 registros ficticios alineados con el catalogo de Nuki."""
    return [
        {"id": "SRV-001", "nombre": "Netflix",         "categoria": "streaming_video",     "precio_mensual": 8.0,   "moneda": "USD", "frecuencia_uso": "casi_nunca",        "activo": True,  "fecha_registro": "2026-01-15", "notas": "Plan basico de ejemplo"},
        {"id": "SRV-002", "nombre": "Disney+",         "categoria": "streaming_video",     "precio_mensual": 8.0,   "moneda": "USD", "frecuencia_uso": "mensual",           "activo": True,  "fecha_registro": "2026-01-20", "notas": "Renovacion automatica"},
        {"id": "SRV-003", "nombre": "Prime Video",     "categoria": "streaming_video",     "precio_mensual": 5.0,   "moneda": "USD", "frecuencia_uso": "casi_nunca",        "activo": True,  "fecha_registro": "2026-02-03", "notas": "Incluido en otra membresia"},
        {"id": "SRV-004", "nombre": "Spotify",         "categoria": "musica",              "precio_mensual": 18000, "moneda": "COP", "frecuencia_uso": "diario",            "activo": True,  "fecha_registro": "2026-02-10", "notas": "Uso diario para estudiar"},
        {"id": "SRV-005", "nombre": "YouTube Premium", "categoria": "musica",              "precio_mensual": 20000, "moneda": "COP", "frecuencia_uso": "varias_veces_semana", "activo": True,  "fecha_registro": "2026-02-18", "notas": "Sin anuncios"},
        {"id": "SRV-006", "nombre": "Duolingo Plus",   "categoria": "educacion",           "precio_mensual": 10.0,  "moneda": "USD", "frecuencia_uso": "semanal",           "activo": True,  "fecha_registro": "2026-03-01", "notas": "Practica de idiomas"},
        {"id": "SRV-007", "nombre": "Google One",      "categoria": "almacenamiento_nube", "precio_mensual": 12000, "moneda": "COP", "frecuencia_uso": "mensual",           "activo": True,  "fecha_registro": "2026-03-05", "notas": "Copia de seguridad"},
        {"id": "SRV-008", "nombre": "iCloud+",         "categoria": "almacenamiento_nube", "precio_mensual": 4000,  "moneda": "COP", "frecuencia_uso": "casi_nunca",        "activo": True,  "fecha_registro": "2026-03-12", "notas": "Espacio duplicado"},
        {"id": "SRV-009", "nombre": "Gimnasio",        "categoria": "gimnasio_salud",      "precio_mensual": 90000, "moneda": "COP", "frecuencia_uso": "mensual",           "activo": True,  "fecha_registro": "2026-03-20", "notas": "Plan mensual"},
        {"id": "SRV-010", "nombre": "Xbox Game Pass",  "categoria": "juegos",              "precio_mensual": 12.0,  "moneda": "USD", "frecuencia_uso": "mensual",           "activo": True,  "fecha_registro": "2026-04-02", "notas": "Catalogo de juegos"},
    ]


def inicializar_estado(forzar=False):
    """Crea el estado de sesion solo la primera vez (o al restablecer)."""
    if forzar or "registros" not in st.session_state:
        st.session_state.registros = registros_iniciales()
        st.session_state.contador_operaciones = 0
        st.session_state.historial_operaciones = []


def notificar(tipo, texto):
    """Guarda un mensaje para mostrarlo despues de un st.rerun()."""
    st.session_state.notificacion = {"tipo": tipo, "texto": texto}


def mostrar_notificacion():
    """Muestra y limpia el mensaje pendiente (success, error, etc.)."""
    aviso = st.session_state.pop("notificacion", None)
    if aviso is not None:
        getattr(st, aviso["tipo"])(aviso["texto"])


def registrar_operacion(descripcion):
    """Lleva un historial simple de operaciones realizadas en la sesion."""
    st.session_state.contador_operaciones += 1
    hora = datetime.now().strftime("%H:%M:%S")
    st.session_state.historial_operaciones.append((hora, descripcion))


def sugerir_id(registros):
    """Genera el siguiente identificador libre: SRV-001, SRV-002, ..."""
    numeros = []
    for registro in registros:
        partes = registro["id"].split("-")
        if len(partes) == 2 and partes[1].isdigit():
            numeros.append(int(partes[1]))
    return f"SRV-{max(numeros, default=0) + 1:03d}"


def buscar_registro(registros, id_registro):
    """Devuelve un registro por su ID, o None si no existe."""
    for registro in registros:
        if registro["id"] == id_registro:
            return registro
    return None


def validar_registro(id_registro, nombre, precio, moneda, categoria, frecuencia,
                     registros, id_original=None):
    """Valida TODOS los campos antes de crear o editar.

    Devuelve (es_valido: bool, mensaje: str). No modifica nada.
    """
    id_normalizado = str(id_registro).strip()
    nombre_normalizado = str(nombre).strip()

    if not id_normalizado:
        return False, "El identificador es obligatorio."
    if not nombre_normalizado:
        return False, "El nombre del servicio es obligatorio."

    # Conversion segura del precio: evita textos y valores no numericos.
    try:
        precio_numero = float(precio)
    except (TypeError, ValueError):
        return False, "El precio debe ser un numero."
    if not math.isfinite(precio_numero) or precio_numero <= 0:
        return False, "El precio debe ser mayor que cero."
    if precio_numero > LIMITE_PRECIO:
        return False, f"El precio no puede superar {formatear_cop(LIMITE_PRECIO)}."

    if moneda not in MONEDAS:
        return False, "La moneda debe ser COP o USD."
    if categoria not in CATEGORIAS:
        return False, "Selecciona una categoria valida."
    if frecuencia not in FRECUENCIAS_USO:
        return False, "Selecciona una frecuencia de uso valida."
    # Validacion de division por cero antes de calcular costo por uso.
    if FRECUENCIAS_USO[frecuencia] <= 0:
        return False, "La frecuencia elegida produce division por cero."

    # Identificador unico: se compara ignoring mayusculas; se permite el propio ID al editar.
    for registro in registros:
        if (registro["id"].strip().lower() == id_normalizado.lower()
                and registro["id"] != id_original):
            return False, f"El identificador '{id_normalizado}' ya esta en uso."

    return True, "Datos validos."


def decidir(costo_por_uso):
    """Aplica los umbrales de decision del negocio."""
    if costo_por_uso >= UMBRAL_CANCELAR:
        return "cancelar"
    if costo_por_uso >= UMBRAL_REVISAR:
        return "revisar"
    return "mantener"


def enriquecer_registro(registro):
    """Calcula las columnas derivadas de UN registro.

    Aqui ocurren los calculos reales: conversion a COP, costo por uso,
    decision y ahorro anual. Nada esta escrito a mano.
    """
    usos_mes = FRECUENCIAS_USO[registro["frecuencia_uso"]]
    mensual_cop = a_cop(float(registro["precio_mensual"]), registro["moneda"])
    costo_por_uso = mensual_cop / usos_mes
    decision = decidir(costo_por_uso)

    return {
        "id": registro["id"],
        "servicio": registro["nombre"],
        "categoria": registro["categoria"],
        "categoria_visible": ETIQUETAS_CATEGORIA.get(registro["categoria"], registro["categoria"]),
        "precio_original": float(registro["precio_mensual"]),
        "moneda": registro["moneda"],
        "frecuencia_uso": registro["frecuencia_uso"],
        "frecuencia_visible": ETIQUETAS_FRECUENCIA.get(registro["frecuencia_uso"], registro["frecuencia_uso"]),
        "activo": bool(registro["activo"]),
        "fecha_registro": registro["fecha_registro"],
        "notas": registro["notas"],
        "usos_mes": usos_mes,
        "costo_mensual_cop": round(mensual_cop),
        "costo_por_uso_cop": round(costo_por_uso),
        "decision": decision,
        "decision_visible": DECISION_ETIQUETA[decision],
        "ahorro_anual_si_cancela_cop": round(mensual_cop * 12) if decision == "cancelar" else 0,
    }


def construir_tabla(registros, solo_activos=False):
    """Convierte la lista de registros en un DataFrame enriquecido."""
    filas = []
    for registro in registros:
        if solo_activos and not registro["activo"]:
            continue
        filas.append(enriquecer_registro(registro))

    columnas = [
        "id", "servicio", "categoria", "categoria_visible", "precio_original", "moneda",
        "frecuencia_uso", "frecuencia_visible", "activo", "fecha_registro", "notas",
        "usos_mes", "costo_mensual_cop", "costo_por_uso_cop", "decision",
        "decision_visible", "ahorro_anual_si_cancela_cop",
    ]
    return pd.DataFrame(filas, columns=columnas)


def tabla_para_mostrar(tabla):
    """Devuelve una copia con formato de moneda para mostrar en pantalla."""
    if tabla.empty:
        return tabla
    copia = tabla.copy()
    copia["precio_original"] = copia.apply(
        lambda fila: f"{fila['precio_original']:,.2f} {fila['moneda']}", axis=1
    )
    for columna in ("costo_mensual_cop", "costo_por_uso_cop", "ahorro_anual_si_cancela_cop"):
        copia[columna] = copia[columna].map(lambda valor: f"${valor:,.0f}")
    copia["decision"] = copia["decision"].map(lambda valor: DECISION_ETIQUETA[valor])
    return copia.rename(columns={
        "id": "ID",
        "servicio": "Servicio",
        "categoria_visible": "Categoría",
        "precio_original": "Precio original",
        "frecuencia_visible": "Frecuencia",
        "activo": "Activo",
        "costo_mensual_cop": "Costo mensual",
        "costo_por_uso_cop": "Costo por uso",
        "decision": "Decisión",
        "ahorro_anual_si_cancela_cop": "Ahorro anual",
    })


COLUMNAS_VISIBLES = [
    "ID", "Servicio", "Categoría", "Precio original", "Frecuencia",
    "Costo mensual", "Costo por uso", "Decisión", "Ahorro anual", "Activo",
]


def dibujar_tabla(tabla):
    """Muestra la tabla formateada; maneja el caso de lista vacia."""
    if tabla.empty:
        st.info("No hay registros que coincidan con los filtros actuales.")
        return
    st.dataframe(
        tabla_para_mostrar(tabla)[COLUMNAS_VISIBLES],
        hide_index=True,
        **ancho_completo(),
    )


# =========================================================
# 4. MENU LATERAL Y ENRUTAMIENTO
# =========================================================
SECCIONES = ["Inicio", "Dashboard", "Registros", "Operaciones", "Reportes", "Acerca de"]


def dibujar_sidebar():
    """Construye el menu lateral con resumen en vivo y opcion de reinicio."""
    st.sidebar.markdown(
        f"""
        <div style="border:1px solid rgba(255,255,255,0.35);border-radius:12px;padding:14px;margin-bottom:12px;">
          <div style="font-size:1.8rem;font-weight:800;">🧾 {NOMBRE_APP}</div>
          <div style="font-size:0.85rem;opacity:0.9;">{SLOGAN}</div>
          <div style="font-size:0.75rem;opacity:0.75;margin-top:8px;">Tecnología financiera personal</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tabla_activa = construir_tabla(st.session_state.registros, solo_activos=True)
    if tabla_activa.empty:
        gasto_mensual = 0
        cantidad_activos = 0
    else:
        gasto_mensual = int(tabla_activa["costo_mensual_cop"].sum())
        cantidad_activos = len(tabla_activa)

    st.sidebar.caption("Resumen en vivo de la sesión")
    st.sidebar.metric("Servicios activos", cantidad_activos)
    st.sidebar.metric("Gasto mensual", formatear_cop(gasto_mensual))
    st.sidebar.caption("Datos ficticios · temporales · no compartidos")

    st.sidebar.markdown("---")
    st.sidebar.markdown("**Menú principal**")
    seccion = st.sidebar.radio("Ir a", SECCIONES, key="nav_principal", label_visibility="collapsed")

    st.sidebar.markdown("---")
    with st.sidebar.expander("⚙️ Datos de prueba"):
        st.caption("Restablece los 10 registros de ejemplo.")
        confirmar = st.checkbox("Confirmo restablecer los datos", key="chk_restablecer")
        if st.button("Restablecer datos de ejemplo", key="btn_restablecer"):
            if confirmar:
                inicializar_estado(forzar=True)
                notificar("success", "Datos de ejemplo restablecidos correctamente.")
                st.rerun()
            else:
                st.error("Debes confirmar antes de restablecer. No se modificó nada.")

    return seccion


# =========================================================
# 5. MODULO: INICIO
# =========================================================
def pagina_inicio():
    """Presenta la empresa, el problema y el objetivo."""
    st.markdown(
        f"""
        <div style="background:linear-gradient(120deg,#0F4C81 0%,#00B4D8 100%);
                    border-radius:18px;padding:34px;color:#FFFFFF;margin-bottom:22px;">
          <div style="font-size:0.85rem;letter-spacing:2px;text-transform:uppercase;opacity:0.85;">Portal empresarial · {SLOGAN}</div>
          <h1 style="color:#FFFFFF;margin:10px 0 6px;font-size:2.6rem;">Bienvenido a {NOMBRE_APP}</h1>
          <div style="font-size:1.1rem;max-width:820px;">
            Tecnología financiera personal para detectar cobros recurrentes que ya no aportan valor
            y convertirlos en decisiones claras: mantener, revisar o cancelar.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_problema, col_objetivo = st.columns(2)
    with col_problema:
        st.subheader("🎯 El problema")
        st.write(
            "La gente pierde dinero en cobros recurrentes que ya no usa, porque nadie se los recuerda. "
            "Una suscripción pequeña parece inofensiva, pero se renueva mes tras mes sin que nadie "
            "evalúe si sigue sirviendo."
        )
        st.info(
            f"Ejemplo: un servicio de {formatear_cop(20000)} al mes usado una sola vez al mes "
            f"cuesta {formatear_cop(20000)} por uso y supera el umbral de cancelación "
            f"({formatear_cop(UMBRAL_CANCELAR)})."
        )
    with col_objetivo:
        st.subheader("🚀 El objetivo")
        st.write(
            f"{NOMBRE_APP} organiza tus suscripciones ficticias, estima el costo real de cada uso "
            "y muestra cuánto podrías ahorrar en un año. El objetivo es que una persona sin "
            "conocimientos financeiros pueda decidir con datos, no con corazonadas."
        )
        st.success(
            "Resultado esperado: menos cobros olvidados y una recomendación explicada para cada servicio."
        )

    st.subheader("Cómo funciona")
    paso1, paso2, paso3 = st.columns(3)
    with paso1:
        st.markdown("**1. Registra**")
        st.caption("Crea tus suscripciones con precio, moneda y frecuencia de uso.")
    with paso2:
        st.markdown("**2. Evalúa**")
        st.caption("Nuki convierte la moneda y calcula el costo por uso con reglas claras.")
    with paso3:
        st.markdown("**3. Decide**")
        st.caption("Revisa el dashboard, aplica cancelaciones y descarga tu reporte.")

    st.subheader("Catálogo de consulta")
    st.caption(
        f"{len(SERVICIOS)} servicios de ejemplo · TRM {TRM_COP_USD} COP/USD · "
        f"recargo internacional {RECARGO_COBRO_INTERNACIONAL:.0%}"
    )
    catalogo = pd.DataFrame([
        {
            "Servicio": servicio["nombre"],
            "Categoría": ETIQUETAS_CATEGORIA[servicio["categoria"]],
            "Precio de ejemplo": f"{servicio['precio_mensual']:,.2f} {servicio['moneda']}",
            "Equivalente mensual": formatear_cop(a_cop(servicio["precio_mensual"], servicio["moneda"])),
        }
        for servicio in SERVICIOS
    ])
    st.dataframe(catalogo, hide_index=True, **ancho_completo())
    st.caption("Los precios son aproximados y deben verificarse antes de publicar.")


# =========================================================
# 6. MODULO: DASHBOARD
# =========================================================
def pagina_dashboard():
    """Cuatro indicadores, dos graficos interactivos y alertas."""
    st.header("📊 Dashboard")
    st.caption("Todos los valores se calculan con los registros activos de la sesión.")

    tabla = construir_tabla(st.session_state.registros, solo_activos=True)

    if tabla.empty:
        st.warning("No hay registros activos. Crea uno en **Registros** para ver el dashboard.")
        return

    gasto_mensual = int(tabla["costo_mensual_cop"].sum())
    ahorro_anual = int(tabla["ahorro_anual_si_cancela_cop"].sum())
    cantidad_cancelar = int((tabla["decision"] == "cancelar").sum())
    cantidad_revisar = int((tabla["decision"] == "revisar").sum())

    # Cuadricula 2x2: evita que las cifras largas se partan en pantallas medianas.
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(tarjeta("Servicios activos", str(len(tabla)), "Registros en seguimiento", COLORES["acento"]), unsafe_allow_html=True)
    with c2:
        st.markdown(tarjeta("Gasto mensual", formatear_cop(gasto_mensual), "Suma de cobros activos", COLORES["primario"]), unsafe_allow_html=True)
    c3, c4 = st.columns(2)
    with c3:
        st.markdown(tarjeta("Ahorro anual potencial", formatear_cop(ahorro_anual), "Si se cancelan las recomendaciones", COLORES["exito"]), unsafe_allow_html=True)
    with c4:
        st.markdown(tarjeta("A cancelar", str(cantidad_cancelar), f"{cantidad_revisar} a revisar", COLORES["peligro"]), unsafe_allow_html=True)

    st.subheader("Alertas")
    if cantidad_cancelar > 0:
        nombres = ", ".join(tabla.loc[tabla["decision"] == "cancelar", "servicio"].tolist())
        st.warning(f"🚨 {cantidad_cancelar} servicio(s) superan el umbral de cancelación: **{nombres}**.")
    else:
        st.success("✅ Ningún servicio supera el umbral de cancelación en este momento.")
    if cantidad_revisar > 0:
        st.info(f"🔎 {cantidad_revisar} servicio(s) están en revisión (costo por uso entre {formatear_cop(UMBRAL_REVISAR)} y {formatear_cop(UMBRAL_CANCELAR)}).")

    st.subheader("Gráficos interactivos")
    grafico1, grafico2 = st.columns(2)

    with grafico1:
        st.markdown("**Gasto mensual por categoría**")
        por_categoria = (
            tabla.groupby("categoria_visible", as_index=False)["costo_mensual_cop"]
            .sum()
            .sort_values("costo_mensual_cop", ascending=False)
        )
        fig_bar = px.bar(
            por_categoria,
            x="categoria_visible",
            y="costo_mensual_cop",
            text_auto=True,
            color_discrete_sequence=[COLORES["acento"]],
            labels={"categoria_visible": "Categoría", "costo_mensual_cop": "COP / mes"},
        )
        fig_bar.update_layout(xaxis_tickangle=-30, showlegend=False, margin=dict(t=20, b=120))
        st.plotly_chart(fig_bar, **ancho_completo())

    with grafico2:
        st.markdown("**Distribución de decisiones**")
        conteos = tabla.groupby("decision_visible", as_index=False).size().rename(columns={"size": "cantidad"})
        mapa_colores = {DECISION_ETIQUETA[clave]: valor for clave, valor in DECISION_COLOR.items()}
        fig_pie = px.pie(
            conteos,
            names="decision_visible",
            values="cantidad",
            color="decision_visible",
            color_discrete_map=mapa_colores,
            hole=0.45,
        )
        fig_pie.update_traces(textinfo="percent+label")
        fig_pie.update_layout(margin=dict(t=20, b=20))
        st.plotly_chart(fig_pie, **ancho_completo())

    with st.expander("Ver detalle calculado de los servicios"):
        dibujar_tabla(tabla)


# =========================================================
# 7. MODULO: REGISTROS (CRUD)
# =========================================================
def pagina_registros():
    """Crear, consultar, buscar, filtrar, editar y eliminar con confirmación."""
    st.header("🗂️ Registros")
    st.caption(
        "Los datos son ficticios, viven solo en esta sesión y no se comparten entre usuarios. "
        "Al recargar la página vuelven a los 10 ejemplos iniciales."
    )

    registros = st.session_state.registros
    tab_crear, tab_consultar, tab_editar, tab_eliminar = st.tabs(
        ["➕ Crear", "🔍 Consultar", "✏️ Editar", "🗑️ Eliminar"]
    )

    # ---------- CREAR ----------
    with tab_crear:
        st.subheader("Crear un registro")
        with st.form("form_crear_registro", clear_on_submit=True):
            id_nuevo = st.text_input("Identificador único", value=sugerir_id(registros), key="new_id")
            nombre_nuevo = st.text_input("Nombre del servicio", placeholder="Ej.: HBO Max", key="new_nombre")
            categoria_nueva = st.selectbox("Categoría", CATEGORIAS, format_func=lambda c: ETIQUETAS_CATEGORIA[c], key="new_categoria")
            col_precio, col_moneda = st.columns([2, 1])
            with col_precio:
                precio_nuevo = st.number_input("Precio mensual", min_value=0.0, max_value=float(LIMITE_PRECIO), value=0.0, step=1000.0, format="%.2f", key="new_precio")
            with col_moneda:
                moneda_nueva = st.selectbox("Moneda", MONEDAS, key="new_moneda")
            frecuencia_nueva = st.selectbox("Frecuencia de uso", list(FRECUENCIAS_USO), format_func=lambda f: ETIQUETAS_FRECUENCIA[f], key="new_frecuencia")
            activo_nuevo = st.checkbox("Servicio activo", value=True, key="new_activo")
            notas_nuevas = st.text_area("Notas (opcional)", key="new_notas")
            guardar = st.form_submit_button("Guardar registro")

        if guardar:
            es_valido, mensaje = validar_registro(
                id_nuevo, nombre_nuevo, precio_nuevo, moneda_nueva,
                categoria_nueva, frecuencia_nueva, registros,
            )
            if not es_valido:
                st.error(f"No se guardó nada: {mensaje}")
            else:
                # Solo se modifica la lista después de pasar TODAS las validaciones.
                st.session_state.registros.append({
                    "id": id_nuevo.strip().upper(),
                    "nombre": nombre_nuevo.strip(),
                    "categoria": categoria_nueva,
                    "precio_mensual": float(precio_nuevo),
                    "moneda": moneda_nueva,
                    "frecuencia_uso": frecuencia_nueva,
                    "activo": activo_nuevo,
                    "fecha_registro": datetime.now().strftime("%Y-%m-%d"),
                    "notas": notas_nuevas.strip(),
                })
                registrar_operacion(f"Creó el registro {id_nuevo.strip().upper()}")
                notificar("success", f"Registro **{nombre_nuevo.strip()}** creado correctamente.")
                st.rerun()

    # ---------- CONSULTAR (buscar y filtrar) ----------
    with tab_consultar:
        st.subheader("Consultar, buscar y filtrar")
        busqueda = st.text_input("Buscar por nombre o ID", key="cons_busqueda")
        opciones_categoria = ["Todas"] + CATEGORIAS
        filtro_categoria = st.selectbox(
            "Filtrar por categoría", opciones_categoria,
            format_func=lambda c: "Todas" if c == "Todas" else ETIQUETAS_CATEGORIA[c],
            key="cons_categoria",
        )
        filtro_estado = st.selectbox("Filtrar por estado", ["Todos", "Activos", "Inactivos"], key="cons_estado")

        tabla = construir_tabla(registros)
        if busqueda.strip():
            texto = busqueda.strip().lower()
            tabla = tabla[
                tabla["servicio"].str.lower().str.contains(texto, regex=False)
                | tabla["id"].str.lower().str.contains(texto, regex=False)
            ]
        if filtro_categoria != "Todas":
            tabla = tabla[tabla["categoria"] == filtro_categoria]
        if filtro_estado == "Activos":
            tabla = tabla[tabla["activo"]]
        elif filtro_estado == "Inactivos":
            tabla = tabla[~tabla["activo"]]

        st.caption(f"{len(tabla)} registro(s) encontrado(s)")
        dibujar_tabla(tabla)

    # ---------- EDITAR ----------
    with tab_editar:
        st.subheader("Editar un registro")
        ids = [registro["id"] for registro in registros]
        if not ids:
            st.info("No hay registros para editar.")
        else:
            id_editar = st.selectbox("Registro a editar", ids, key="sel_editar")
            registro = buscar_registro(registros, id_editar)
            # La clave dinámica fuerza a recargar el formulario al cambiar de registro.
            sufijo = id_editar.replace("-", "_")
            with st.form("form_editar_registro", clear_on_submit=False):
                nuevo_id = st.text_input("Identificador único", value=registro["id"], key=f"edit_id_{sufijo}")
                nombre_editado = st.text_input("Nombre del servicio", value=registro["nombre"], key=f"edit_nombre_{sufijo}")
                categoria_editada = st.selectbox(
                    "Categoría", CATEGORIAS,
                    index=CATEGORIAS.index(registro["categoria"]),
                    format_func=lambda c: ETIQUETAS_CATEGORIA[c],
                    key=f"edit_categoria_{sufijo}",
                )
                col_precio_e, col_moneda_e = st.columns([2, 1])
                with col_precio_e:
                    precio_editado = st.number_input(
                        "Precio mensual", min_value=0.0, max_value=float(LIMITE_PRECIO),
                        value=float(registro["precio_mensual"]), step=1000.0, format="%.2f",
                        key=f"edit_precio_{sufijo}",
                    )
                with col_moneda_e:
                    moneda_editada = st.selectbox("Moneda", MONEDAS, index=MONEDAS.index(registro["moneda"]), key=f"edit_moneda_{sufijo}")
                frecuencia_editada = st.selectbox(
                    "Frecuencia de uso", list(FRECUENCIAS_USO),
                    index=list(FRECUENCIAS_USO).index(registro["frecuencia_uso"]),
                    format_func=lambda f: ETIQUETAS_FRECUENCIA[f],
                    key=f"edit_frecuencia_{sufijo}",
                )
                activo_editado = st.checkbox("Servicio activo", value=registro["activo"], key=f"edit_activo_{sufijo}")
                notas_editadas = st.text_area("Notas", value=registro["notas"], key=f"edit_notas_{sufijo}")
                actualizar = st.form_submit_button("Guardar cambios")

            if actualizar:
                es_valido, mensaje = validar_registro(
                    nuevo_id, nombre_editado, precio_editado, moneda_editada,
                    categoria_editada, frecuencia_editada, registros,
                    id_original=id_editar,
                )
                if not es_valido:
                    st.error(f"No se guardó nada: {mensaje}")
                else:
                    # Se reemplaza el diccionario completo solo si todo es valido.
                    indice = next(i for i, r in enumerate(registros) if r["id"] == id_editar)
                    st.session_state.registros[indice] = {
                        "id": nuevo_id.strip().upper(),
                        "nombre": nombre_editado.strip(),
                        "categoria": categoria_editada,
                        "precio_mensual": float(precio_editado),
                        "moneda": moneda_editada,
                        "frecuencia_uso": frecuencia_editada,
                        "activo": activo_editado,
                        "fecha_registro": registro["fecha_registro"],
                        "notas": notas_editadas.strip(),
                    }
                    registrar_operacion(f"Editó el registro {id_editar}")
                    notificar("success", "Registro actualizado correctamente. Los indicadores ya se recalcularon.")
                    st.rerun()

    # ---------- ELIMINAR ----------
    with tab_eliminar:
        st.subheader("Eliminar un registro")
        ids = [registro["id"] for registro in registros]
        if not ids:
            st.info("No hay registros para eliminar.")
        else:
            id_borrar = st.selectbox("Registro a eliminar", ids, key="sel_eliminar")
            registro = buscar_registro(registros, id_borrar)
            st.warning(f"Vas a eliminar **{registro['nombre']}** ({id_borrar}). Esta acción no se puede deshacer en la sesión.")
            confirmar = st.checkbox("Confirmo que deseo eliminar este registro", key="chk_eliminar")
            if st.button("Eliminar definitivamente", key="btn_eliminar"):
                if not confirmar:
                    st.error("Operación rechazada: marca la confirmación. No se modificaron los datos.")
                elif buscar_registro(st.session_state.registros, id_borrar) is None:
                    st.error("El registro ya no existe. No se modificaron los datos.")
                else:
                    st.session_state.registros = [r for r in st.session_state.registros if r["id"] != id_borrar]
                    registrar_operacion(f"Eliminó el registro {id_borrar}")
                    notificar("success", f"Registro {id_borrar} eliminado correctamente.")
                    st.rerun()


# =========================================================
# 8. MODULO: OPERACIONES
# =========================================================
def pagina_operaciones():
    """Tres procesos de negocio con calculos y validaciones."""
    st.header("⚙️ Operaciones")
    st.caption("Procesos explicados paso a paso. Una operación inválida nunca modifica los datos.")

    tab_evaluar, tab_cancelar, tab_convertir = st.tabs(
        ["🧮 Evaluar suscripción", "✂️ Simular cancelación", "💱 Convertir a COP"]
    )

    registros = st.session_state.registros
    activos = [r for r in registros if r["activo"]]

    # ---------- OPERACION 1: EVALUAR ----------
    with tab_evaluar:
        st.subheader("1. Evaluar una suscripción")
        if not activos:
            st.info("No hay servicios activos para evaluar.")
        else:
            opciones = {f"{r['id']} · {r['nombre']}": r["id"] for r in activos}
            etiqueta = st.selectbox("Servicio", list(opciones), key="op_eval_servicio")
            frecuencia = st.selectbox(
                "Frecuencia real de uso", list(FRECUENCIAS_USO),
                format_func=lambda f: ETIQUETAS_FRECUENCIA[f],
                key="op_eval_frecuencia",
            )
            if st.button("Calcular evaluación", key="btn_op_evaluar"):
                registro = buscar_registro(registros, opciones[etiqueta])
                # Validaciones antes de calcular.
                if registro is None:
                    st.error("El registro seleccionado no existe. Operación rechazada.")
                elif registro["moneda"] not in MONEDAS:
                    st.error("Moneda no soportada. Operación rechazada.")
                elif frecuencia not in FRECUENCIAS_USO:
                    st.error("Frecuencia inválida. Operación rechazada.")
                elif FRECUENCIAS_USO[frecuencia] <= 0:
                    st.error("División por cero: la frecuencia debe tener usos > 0. Operación rechazada.")
                else:
                    resultado = enriquecer_registro({**registro, "frecuencia_uso": frecuencia})
                    usos = resultado["usos_mes"]
                    st.success(f"Decisión: **{DECISION_ETIQUETA[resultado['decision']]}**")
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Costo mensual", formatear_cop(resultado["costo_mensual_cop"]))
                    c2.metric("Usos por mes", f"{usos:g}")
                    c3.metric("Costo por uso", formatear_cop(resultado["costo_por_uso_cop"]))
                    st.write(
                        f"**Desglose:** {resultado['precio_original']:,.2f} {resultado['moneda']} "
                        f"× TRM {TRM_COP_USD} (si aplica) = {formatear_cop(resultado['costo_mensual_cop'])} al mes; "
                        f"dividido entre {usos:g} usos = {formatear_cop(resultado['costo_por_uso_cop'])} por uso."
                    )
                    if resultado["decision"] == "cancelar":
                        st.warning(f"Ahorro anual estimado si se cancela: **{formatear_cop(resultado['ahorro_anual_si_cancela_cop'])}**.")
                    elif resultado["decision"] == "revisar":
                        st.info("Está entre ambos umbrales: conviene revisar si realmente se usa.")
                    else:
                        st.info("El costo por uso es bajo: conviene mantener el servicio.")
                    registrar_operacion(f"Evaluó {registro['nombre']} → {resultado['decision']}")

    # ---------- OPERACION 2: SIMULAR Y APLICAR CANCELACION ----------
    with tab_cancelar:
        st.subheader("2. Simular y aplicar cancelaciones")
        if not activos:
            st.info("No hay servicios activos que puedan cancelarse.")
        else:
            opciones = {f"{r['id']} · {r['nombre']}": r["id"] for r in activos}
            seleccion = st.multiselect("Servicios a cancelar", list(opciones), key="op_cancelar_ids")
            if seleccion:
                ids = [opciones[s] for s in seleccion]
                filas = [enriquecer_registro(buscar_registro(registros, id_)) for id_ in ids]
                tabla_simulada = pd.DataFrame(filas)
                ahorro_mensual = int(tabla_simulada["costo_mensual_cop"].sum())
                ahorro_anual = ahorro_mensual * 12
                st.dataframe(
                    tabla_para_mostrar(tabla_simulada)[
                        ["ID", "Servicio", "Costo mensual", "Decisión", "Ahorro anual"]
                    ],
                    hide_index=True,
                    **ancho_completo(),
                )
                sc1, sc2 = st.columns(2)
                sc1.metric("Ahorro mensual", formatear_cop(ahorro_mensual))
                sc2.metric("Ahorro anual", formatear_cop(ahorro_anual))
                confirmar = st.checkbox("Confirmo aplicar la cancelación a los servicios seleccionados", key="chk_cancelar")
                if st.button("Aplicar cancelación", key="btn_aplicar_cancelar"):
                    # Validacion de consistencia: todos deben existir y estar activos.
                    if not confirmar:
                        st.error("Operación rechazada: falta la confirmación. No se modificaron los datos.")
                    else:
                        datos_viejos = st.session_state.registros
                        ids_validos = all(
                            buscar_registro(datos_viejos, id_) is not None
                            and buscar_registro(datos_viejos, id_)["activo"]
                            for id_ in ids
                        )
                        if not ids_validos:
                            st.error("Uno o más registros no existen o ya están inactivos. No se modificaron los datos.")
                        else:
                            # Se aplica la cancelacion solo desactivando los IDs validados.
                            for registro in st.session_state.registros:
                                if registro["id"] in ids:
                                    registro["activo"] = False
                            registrar_operacion(f"Canceló {len(ids)} servicio(s): {', '.join(ids)}")
                            notificar("success", f"{len(ids)} servicio(s) cancelados. El dashboard ya refleja el nuevo ahorro.")
                            st.rerun()
            else:
                st.info("Selecciona al menos un servicio para simular la cancelación.")

    # ---------- OPERACION 3: CONVERTIR ----------
    with tab_convertir:
        st.subheader("3. Convertir un precio a COP")
        st.caption(f"Usa la TRM ficticia de {TRM_COP_USD} COP por USD y un recargo del {RECARGO_COBRO_INTERNACIONAL:.0%}.")
        precio = st.number_input("Precio", min_value=0.0, value=0.0, step=1.0, format="%.2f", key="op_conv_precio")
        moneda = st.selectbox("Moneda de origen", MONEDAS, key="op_conv_moneda")
        if st.button("Convertir", key="btn_op_convertir"):
            if precio < 0 or not math.isfinite(precio):
                st.error("El precio debe ser un número positivo. Operación rechazada.")
            elif moneda not in MONEDAS:
                st.error("Moneda no soportada. Operación rechazada.")
            elif precio == 0:
                st.info("El precio es cero: la conversión es 0 COP (no se registró ninguna operación).")
            else:
                resultado = a_cop(precio, moneda)
                st.success(f"**{precio:,.2f} {moneda} = {formatear_cop(resultado)}**")
                if moneda == "USD":
                    st.caption(f"Cálculo: {precio:,.2f} × {TRM_COP_USD} × (1 + {RECARGO_COBRO_INTERNACIONAL}) = {resultado:,.2f} COP")
                registrar_operacion(f"Convirtió {precio:,.2f} {moneda} a COP")

    st.markdown("---")
    st.subheader("Historial de operaciones de esta sesión")
    if st.session_state.historial_operaciones:
        historial = pd.DataFrame(
            st.session_state.historial_operaciones, columns=["Hora", "Operación"]
        )
        st.dataframe(historial, hide_index=True, **ancho_completo())
    else:
        st.info("Aún no se han realizado operaciones en esta sesión.")


# =========================================================
# 9. MODULO: REPORTES
# =========================================================
def pagina_reportes():
    """Tabla filtrable, estadisticas y exportacion CSV."""
    st.header("📑 Reportes")
    st.caption("Filtra los registros de la sesión y exporta el resultado a CSV.")

    tabla = construir_tabla(st.session_state.registros, solo_activos=False)

    with st.expander("Filtros", expanded=True):
        f1, f2 = st.columns(2)
        with f1:
            busqueda = st.text_input("Buscar por nombre o ID", key="rep_busqueda")
            categorias_sel = st.multiselect(
                "Categorías", CATEGORIAS,
                format_func=lambda c: ETIQUETAS_CATEGORIA[c], key="rep_categorias",
            )
        with f2:
            decisiones_sel = st.multiselect(
                "Decisión", list(DECISION_ETIQUETA),
                format_func=lambda d: DECISION_ETIQUETA[d], key="rep_decisiones",
            )
            solo_activos = st.checkbox("Solo servicios activos", value=False, key="rep_activos")

    # Aplicamos filtros acumulativos sobre el DataFrame calculado.
    filtrada = tabla.copy()
    if busqueda.strip():
        texto = busqueda.strip().lower()
        filtrada = filtrada[
            filtrada["servicio"].str.lower().str.contains(texto, regex=False)
            | filtrada["id"].str.lower().str.contains(texto, regex=False)
        ]
    if categorias_sel:
        filtrada = filtrada[filtrada["categoria"].isin(categorias_sel)]
    if decisiones_sel:
        filtrada = filtrada[filtrada["decision"].isin(decisiones_sel)]
    if solo_activos:
        filtrada = filtrada[filtrada["activo"]]

    st.subheader("Estadísticas del reporte")
    if filtrada.empty:
        st.info("La combinación de filtros no devolvió registros. Ajusta los filtros para ver estadísticas.")
    else:
        gasto = int(filtrada["costo_mensual_cop"].sum())
        ahorro = int(filtrada["ahorro_anual_si_cancela_cop"].sum())
        promedio_uso = float(filtrada["costo_por_uso_cop"].mean())
        e1, e2, e3, e4 = st.columns(4)
        e1.metric("Registros", len(filtrada))
        e2.metric("Gasto mensual", formatear_cop(gasto))
        e3.metric("Ahorro anual", formatear_cop(ahorro))
        e4.metric("Costo por uso (promedio)", formatear_cop(promedio_uso))

    st.subheader("Tabla filtrable")
    if not filtrada.empty:
        dibujar_tabla(filtrada)
        st.caption("Ordena las columnas haciendo clic en su encabezado.")

    st.subheader("Exportación")
    csv_bytes = filtrada.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Desactivar y descargar CSV",
        data=csv_bytes,
        file_name="nuki_reporte.csv",
        mime="text/csv",
        disabled=filtrada.empty,
        key="rep_descargar_csv",
    )
    if filtrada.empty:
        st.caption("La descarga se habilita cuando haya al menos un registro filtrado.")

    if not filtrada.empty:
        st.subheader("Top 3 oportunidades de ahorro")
        oportunidades = (
            filtrada[filtrada["decision"] == "cancelar"]
            .sort_values("ahorro_anual_si_cancela_cop", ascending=False)
            .head(3)
        )
        if oportunidades.empty:
            st.info("No hay servicios con recomendación de cancelación en este reporte.")
        else:
            st.dataframe(
                tabla_para_mostrar(oportunidades)[["Servicio", "Costo mensual", "Ahorro anual"]],
                hide_index=True,
                **ancho_completo(),
            )


# =========================================================
# 10. MODULO: ACERCA DE
# =========================================================
def pagina_acerca():
    """Autor, tecnologias, asistencia de IA y limitaciones."""
    st.header("ℹ️ Acerca de Nuki")
    st.markdown(
        f"""
        <div style="background:#FFFFFF;border-left:5px solid {COLORES['acento']};
                    border-radius:12px;padding:20px;margin-bottom:18px;">
          <div style="font-size:1.3rem;font-weight:800;color:{COLORES['primario']};">{NOMBRE_APP}</div>
          <div style="color:{COLORES['gris']};">{SLOGAN}</div>
          <div style="margin-top:10px;color:{COLORES['texto']};">
            Portal demostrativo de tecnología financiera personal creado como ejercicio de
            Ingeniería Industrial: convierte datos simples en decisiones de gasto.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Autor y tecnologías")
        st.write("**Autor / alias:** yilde (estudiante de Ingeniería Industrial)")
        st.write("**Lenguaje:** Python 3")
        st.write("**Interfaz:** Streamlit")
        st.write("**Tablas:** Pandas")
        st.write("**Gráficos:** Plotly")
        st.write("**Datos:** archivo `nuki_datos.py` + `st.session_state`")
    with col2:
        st.subheader("Asistencia de IA")
        st.write(
            "El código fue construido con asistencia de IA (OpenCode) y revisado/adaptado "
            "por el autor. La IA ayudó a estructurar los módulos, redactar comentarios en "
            "español y proponer validaciones; las reglas de negocio y los umbrales están en "
            "`nuki_datos.py` y pueden modificarse libremente."
        )
        st.caption("No se usaron claves API, servicios de pago ni modelos locales dentro de la app.")

    st.subheader("Limitaciones")
    st.markdown(
        """
        - Los registros son **ficticios**, temporales y propios de cada sesión: **no son permanentes
          ni se comparten entre usuarios**. Al recargar se restablecen los ejemplos.
        - No hay base de datos externa, cuentas, contraseñas ni pasarelas de pago.
        - La TRM y los precios son **ejemplos aproximados**: deben verificarse antes de publicar.
        - No se inventan enlaces de cancelación (`url_cancelar = None` en el catálogo).
        - Las recomendaciones son orientativas y no constituyen asesoría financiera.
        """
    )
    st.info("Para publicar: sube el proyecto a GitHub y conéctalo desde Streamlit Community Cloud.")


# =========================================================
# 11. ARRANQUE
# =========================================================
def main():
    aplicar_estilo()
    inicializar_estado()
    seccion = dibujar_sidebar()
    mostrar_notificacion()

    if seccion == "Inicio":
        pagina_inicio()
    elif seccion == "Dashboard":
        pagina_dashboard()
    elif seccion == "Registros":
        pagina_registros()
    elif seccion == "Operaciones":
        pagina_operaciones()
    elif seccion == "Reportes":
        pagina_reportes()
    elif seccion == "Acerca de":
        pagina_acerca()


if __name__ == "__main__":
    main()
