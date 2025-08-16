# app.py — Constantes clínicas (domésticos y silvestres)
# -----------------------------------------------------
# ✔️ Hecho para ejecutarse en Streamlit y desplegarse desde GitHub.
# ✔️ Incluye:
#    - Selección de especie (domésticos / silvestres)
#    - Ingreso de signos vitales para verificación
#    - Botón “Verificar respuestas” (valida contra rangos)
#    - Botón “Diferenciar especies” (tabla comparativa con resaltado)
#    - Glosario básico y aviso de uso educativo
# -----------------------------------------------------

import streamlit as st
import pandas as pd
from typing import Dict, Tuple, Any

st.set_page_config(
    page_title="Constantes clínicas — Vet",
    page_icon="🐾",
    layout="wide"
)

# ------------------------------
# Datos base (rangos aproximados)
# NOTA: Valores orientativos para uso educativo. Ajuste según su protocolo local.
# Unidades: 
#   - Frecuencia cardiaca (FC): latidos/min
#   - Frecuencia respiratoria (FR): respiraciones/min
#   - Temperatura (Temp): °C
#   - TLLC (Tiempo de Llenado Capilar): segundos
#   - Peso: kg (referencial, no evaluado dentro de rangos)
# Fuente sugerida para validación/ajuste en su práctica: manuales veterinarios y guías locales.
# ------------------------------

SPECIES: Dict[str, Dict[str, Dict[str, Tuple[float, float]]]] = {
    "Domésticos": {
        "Perro": {
            "FC": (60, 140),
            "FR": (10, 35),
            "Temp": (38.3, 39.2),
            "TLLC": (1.0, 2.0)
        },
        "Gato": {
            "FC": (140, 220),
            "FR": (20, 30),
            "Temp": (38.1, 39.2),
            "TLLC": (1.0, 2.0)
        },
        "Conejo": {
            "FC": (130, 325),
            "FR": (30, 60),
            "Temp": (38.5, 40.0),
            "TLLC": (1.0, 2.0)
        },
        "Cuy (Cobayo)": {
            "FC": (230, 380),
            "FR": (40, 100),
            "Temp": (37.2, 39.5),
            "TLLC": (1.0, 2.0)
        },
        "Hurón": {
            "FC": (180, 250),
            "FR": (33, 36),
            "Temp": (37.8, 40.0),
            "TLLC": (1.0, 2.0)
        }
    },
    "Silvestres": {
        # ⚠️ Los rangos son muy variables entre especies y condiciones.
        # A continuación, valores referenciales comunes para fines educativos.
        "Zorro (Vulpes spp.)": {
            "FC": (70, 160),
            "FR": (15, 40),
            "Temp": (38.0, 39.5),
            "TLLC": (1.0, 2.0)
        },
        "Venado (Odocoileus spp.)": {
            "FC": (55, 110),
            "FR": (10, 30),
            "Temp": (38.5, 39.7),
            "TLLC": (1.0, 2.0)
        },
        "Vizcacha": {
            "FC": (120, 250),
            "FR": (30, 60),
            "Temp": (37.5, 39.5),
            "TLLC": (1.0, 2.0)
        },
        "Ave rapaz (p. ej., halcón)": {
            "FC": (180, 400),
            "FR": (15, 60),
            "Temp": (39.5, 42.0),
            "TLLC": (1.0, 2.0)
        }
    }
}

# ------------------------------
# Utilidades
# ------------------------------

def within_range(value: float, r: Tuple[float, float]) -> bool:
    return r[0] <= value <= r[1]

@st.cache_data
def build_table_for_group(group_name: str) -> pd.DataFrame:
    data = []
    for sp, params in SPECIES[group_name].items():
        row = {
            "Especie": sp,
            "FC (lpm)": f"{params['FC'][0]}–{params['FC'][1]}",
            "FR (rpm)": f"{params['FR'][0]}–{params['FR'][1]}",
            "Temp (°C)": f"{params['Temp'][0]}–{params['Temp'][1]}",
            "TLLC (s)": f"{params['TLLC'][0]}–{params['TLLC'][1]}"
        }
        data.append(row)
    df = pd.DataFrame(data)
    return df

@st.cache_data
def build_comparison_df(group_name: str) -> pd.DataFrame:
    rows = []
    for sp, params in SPECIES[group_name].items():
        rows.append({
            "Especie": sp,
            "FC_min": params['FC'][0], "FC_max": params['FC'][1],
            "FR_min": params['FR'][0], "FR_max": params['FR'][1],
            "Temp_min": params['Temp'][0], "Temp_max": params['Temp'][1],
            "TLLC_min": params['TLLC'][0], "TLLC_max": params['TLLC'][1]
        })
    return pd.DataFrame(rows)

# ------------------------------
# UI — Lado izquierdo
# ------------------------------

st.title("🐾 Constantes clínicas — Animales domésticos y silvestres")
st.caption("Aplicación educativa. No sustituye el juicio clínico ni protocolos oficiales.")

with st.sidebar:
    st.header("Configuración")
    group = st.radio("Grupo", list(SPECIES.keys()), index=0)
    species_list = list(SPECIES[group].keys())

    especie = st.selectbox("Especie", species_list, index=0)
    st.divider()
    st.markdown("**Ingrese los valores observados**")

    col_a, col_b = st.columns(2)
    with col_a:
        fc = st.number_input("FC (lpm)", min_value=0.0, step=1.0)
        fr = st.number_input("FR (rpm)", min_value=0.0, step=1.0)
    with col_b:
        temp = st.number_input("Temperatura (°C)", min_value=0.0, step=0.1, format="%.1f")
        tllc = st.number_input("TLLC (s)", min_value=0.0, step=0.1)

    peso = st.number_input("Peso (kg) (opcional)", min_value=0.0, step=0.1)

    verificar = st.button("✅ Verificar respuestas")
    comparar = st.button("🧬 Diferenciar especies")

# ------------------------------
# Panel principal
# ------------------------------

left, right = st.columns([1.2, 1])

with left:
    st.subheader(f"Rangos de referencia — {group}")
    st.dataframe(build_table_for_group(group), use_container_width=True)

    if verificar:
        st.markdown("### Resultado de verificación")
        ref = SPECIES[group][especie]

        checks = {
            "FC (lpm)": (fc, ref["FC"]),
            "FR (rpm)": (fr, ref["FR"]),
            "Temp (°C)": (temp, ref["Temp"]),
            "TLLC (s)": (tllc, ref["TLLC"]) 
        }

        any_entered = any(v[0] > 0 for v in checks.values())
        if not any_entered:
            st.info("Ingrese al menos un valor clínico para verificar.")
        else:
            for label, (value, r) in checks.items():
                if value == 0:
                    continue
                ok = within_range(value, r)
                status = "🟢 Dentro de rango" if ok else "🔴 Fuera de rango"
                st.write(f"**{label}:** {value} → {status} (ref: {r[0]}–{r[1]})")

            if peso > 0:
                st.caption("El peso no se valida; úselo como apoyo para la valoración clínica.")

with right:
    st.subheader("Glosario rápido")
    with st.expander("Ver glosario"):
        st.markdown(
            """
            - **FC (lpm):** Frecuencia cardiaca (latidos por minuto).  
            - **FR (rpm):** Frecuencia respiratoria (respiraciones por minuto).  
            - **Temperatura (°C):** Temperatura corporal.  
            - **TLLC (s):** Tiempo de llenado capilar en segundos.  

            **Consejo:** Considere estrés, manejo, ambiente y condición del paciente. Los rangos son orientativos y pueden variar por edad, raza, tamaño, estación y estado fisiológico.
            """
        )

    st.subheader("Aviso")
    st.markdown(
        """
        Esta herramienta es **educativa**. Para decisiones clínicas, consulte manuales, 
        guías y protocolos locales, y use su **juicio profesional**.
        """
    )

# ------------------------------
# Diferenciar especies (comparación)
# ------------------------------

if comparar:
    st.markdown("## Comparativa entre especies")
    df = build_comparison_df(group)

    def style_ranges(df_: pd.DataFrame) -> Any:
        # Resalta mínimos y máximos por parámetro
        styled = df_.style
        for base in ["FC", "FR", "Temp", "TLLC"]:
            col_min, col_max = f"{base}_min", f"{base}_max"
            min_of_mins = df_[col_min].min()
            max_of_maxs = df_[col_max].max()
            styled = styled.apply(lambda s: [
                "background-color: #d1ffd6" if (s.name == col_min and v == min_of_mins) else ""
                for v in s
            ], axis=0)
            styled = styled.apply(lambda s: [
                "background-color: #ffd1d1" if (s.name == col_max and v == max_of_maxs) else ""
                for v in s
            ], axis=0)
        return styled

    st.dataframe(style_ranges(df), use_container_width=True)

    st.info(
        "**Cómo leer la tabla:** columnas *_min* y *_max* muestran el rango por especie. "
        "Se resaltan en verde los mínimos más bajos y en rojo los máximos más altos por parámetro, "
        "para ayudar a diferenciar especies que tienden a presentar rangos más extremos."
    )

# ------------------------------
# Pie de página
# ------------------------------

st.caption("© 2025 — App educativa de constantes clínicas (Streamlit)")


# ------------------------------
# Requisitos (para requirements.txt)
# ------------------------------
# streamlit>=1.36
# pandas>=2.0
