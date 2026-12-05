# Nuki 🧾

**Nuki encuentra lo que se te olvido.**

Portal web empresarial de tecnología financiera personal que detecta cobros recurrentes olvidados y convierte cada suscripción en una decisión clara: **mantener, revisar o cancelar**.

> Los datos son **ficticios**, viven en `st.session_state`, **no son permanentes y no se comparten entre usuarios**. Al recargar la página se restablecen los 10 registros de ejemplo.

---

## 1. Estructura del proyecto

| Archivo | Función |
|---|---|
| `app.py` | Punto de entrada. Los seis módulos, formularios, gráficos y validaciones. |
| `nuki_datos.py` | Variables, catálogo, frecuencias, umbrales y funciones de cálculo. |
| `requirements.txt` | Solo Streamlit, Pandas y Plotly. |
| `.gitignore` | Excluye `.venv`, `__pycache__`, `.env` y secretos. |
| `README.md` | Esta guía. |

Módulos del portal: **Inicio, Dashboard, Registros, Operaciones, Reportes y Acerca de**.

---

## 2. Instalación

Se recomienda un entorno virtual `.venv` dentro de la carpeta del proyecto.

### Windows (PowerShell)

```powershell
cd "C:\Users\yilde\OneDrive\Documents\Proyecto predeterminado"
py -3.15 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si PowerShell bloquea la activación, ejecuta primero:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### macOS / Linux

```bash
cd ruta/al/proyecto
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

> Si tu Python no es 3.15, usa el comando disponible (`python3` o `py -3.12`). El proyecto funciona con Python 3.10 o superior.

---

## 3. Ejecución

```bash
streamlit run app.py
```

Streamlit abre el navegador en `http://localhost:8501`. Para definir puerto:

```bash
streamlit run app.py --server.port 8502
```

---

## 4. Pruebas

### 4.1 Prueba rápida de la lógica pura (sin navegador)

```bash
python nuki_datos.py
```

Salida esperada (extracto):

```
{'servicio': 'Netflix', 'costo_mensual_cop': 32000, 'costo_por_uso_cop': 106667, 'ahorro_anual_si_cancela_cop': 384000, 'decision': 'cancelar'}
{'servicio': 'Spotify', 'costo_mensual_cop': 18000, 'costo_por_uso_cop': 600, 'ahorro_anual_si_cancela_cop': 0, 'decision': 'mantener'}
Ahorro anual total: $1,464,000 COP
```

También puedes verificar casos inválidos en la consola:

```bash
python -c "import nuki_datos as n; print(n.a_cop(10, 'USD')); print(n.buscar_por_nombre('net')); print(n.listar_por_categoria('musica'))"
```

### 4.2 Prueba manual en la interfaz (checklist)

1. **Navegación:** recorre los seis módulos desde el menú lateral; ningún botón debe estar inactivo sin motivo.
2. **Creación válida:** en *Registros → Crear*, escribe un ID nuevo (sugerido automáticamente), nombre, precio, moneda y frecuencia. Guarda. Verifica el mensaje de éxito.
3. **Creación inválida:** intenta guardar con el ID `SRV-001` (duplicado), con precio `0` o con nombre vacío. Debes ver un error y la lista no debe cambiar.
4. **Consulta y filtros:** busca por nombre o ID, filtra por categoría y por estado.
5. **Edición:** cambia el precio de `Spotify` a `30000` y guarda. El gasto mensual del dashboard debe aumentar en `12000` COP.
6. **Eliminación:** intenta borrar sin marcar la confirmación (error, sin cambios); luego marca la confirmación y elimina. El contador de registros debe bajar.
7. **Operación válida:** en *Operaciones → Evaluar suscripción*, elige `Netflix` con `casi_nunca`. Debe mostrar decisión **Cancelar** y ahorro anual.
8. **Operación inválida:** en *Convertir a COP*, deja el precio en `0` o intenta una cancelación sin confirmar. No debe haber cambios en los registros.
9. **Aplicar cancelación:** en *Simular cancelación*, selecciona `Gimnasio`, confirma y aplica. El indicador "A cancelar" y el gasto mensual del dashboard deben actualizarse.
10. **Indicadores:** vuelve al Dashboard y comprueba que los cuatro valores y los dos gráficos reflejan los cambios.
11. **CSV:** en *Reportes*, filtra por una categoría y descarga `nuki_reporte.csv`. Ábrelo y verifica las columnas y los filtros aplicados. Con filtros sin resultados, el botón debe estar deshabilitado.
12. **Restablecer:** en el sidebar, expande *Datos de prueba*, marca la confirmación y restablece. Los 10 registros originales deben volver.

### 4.3 Prueba automatizada de cálculos (opcional)

Sin instalar la app completa puedes comprobar las reglas con Python puro:

```bash
python -c "import nuki_datos as n; r=n.evaluar({'nombre':'X','precio_mensual':90000,'moneda':'COP'},'mensual'); assert r['decision']=='cancelar'; assert r['ahorro_anual_si_cancela_cop']==1080000; print('OK')"
```

---

## 5. Reglas de negocio

- TRM ficticia: `4000` COP por USD (`TRM_COP_USD`).
- Recargo internacional: `0 %` por defecto (`RECARGO_COBRO_INTERNACIONAL`).
- Umbrales de decisión sobre el **costo por uso** (COP):
  - `>= 20 000` → **cancelar**
  - `>= 8 000` y `< 20 000` → **revisar**
  - `< 8 000` → **mantener**
- Ahorro anual = costo mensual × 12, solo si la decisión es *cancelar*.
- Frecuencias: diario (30), varias veces por semana (12), semanal (4), mensual (1), casi nunca (0,3 usos/mes).

Los precios son aproximados y deben verificarse antes de publicar.

---

## 6. Publicación

### GitHub

```bash
git init
git add app.py nuki_datos.py requirements.txt README.md .gitignore
git commit -m "Nuki: portal de control de suscripciones"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/TU_REPOSITORIO.git
git push -u origin main
```

### Streamlit Community Cloud

1. Entra a <https://share.streamlit.io> con tu cuenta de GitHub (no se crea nada desde la app).
2. **New app** → selecciona el repositorio, la rama `main` y el archivo `app.py`.
3. Streamlit instala automáticamente `requirements.txt`.
4. Opcional: en *Advanced settings*, elige Python 3.11–3.13 para mayor compatibilidad.
5. **Deploy**. No hace falta configurar secretos ni bases de datos.

---

## 7. Limitaciones

- Sin base de datos: los cambios se pierden al cerrar la sesión.
- Sin APIs, claves, cuentas ni pagos.
- Sin enlaces reales de cancelación (`url_cancelar = None`).
- Las decisiones son orientativas y no son asesoría financiera.
