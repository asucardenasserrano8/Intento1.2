from datetime import date

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Finanzas Personales",
    page_icon="💰",
    layout="wide",
)

st.title("💰 App Financiera Personal")
st.caption("Herramienta para planificar presupuesto, ahorro, inversiones y créditos.")

with st.sidebar:
    st.header("Configuración")
    moneda = st.selectbox("Moneda", ["USD", "EUR", "COP", "MXN", "ARS"])
    fecha_corte = st.date_input("Fecha de análisis", value=date.today())
    st.markdown("---")
    st.info(
        "Sube este archivo como `App.py` en Streamlit Cloud y define esta ruta "
        "como **Ruta del archivo principal**."
    )


tab_presupuesto, tab_ahorro, tab_credito, tab_meta = st.tabs(
    ["📊 Presupuesto", "📈 Ahorro e Inversión", "🏦 Crédito", "🎯 Meta financiera"]
)


with tab_presupuesto:
    st.subheader("Presupuesto mensual")
    col1, col2 = st.columns(2)

    with col1:
        ingreso_principal = st.number_input(
            f"Ingreso principal ({moneda})",
            min_value=0.0,
            value=2500.0,
            step=50.0,
        )
        ingreso_adicional = st.number_input(
            f"Ingresos adicionales ({moneda})",
            min_value=0.0,
            value=300.0,
            step=50.0,
        )

    with col2:
        gastos_data = pd.DataFrame(
            {
                "Categoría": [
                    "Vivienda",
                    "Alimentación",
                    "Transporte",
                    "Servicios",
                    "Entretenimiento",
                ],
                "Monto": [700.0, 350.0, 150.0, 120.0, 100.0],
            }
        )
        gastos_edit = st.data_editor(
            gastos_data,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            key="gastos_editor",
        )

    ingresos_totales = ingreso_principal + ingreso_adicional
    gastos_totales = float(gastos_edit["Monto"].sum()) if not gastos_edit.empty else 0.0
    balance = ingresos_totales - gastos_totales
    tasa_ahorro = (balance / ingresos_totales * 100) if ingresos_totales else 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Ingresos", f"{moneda} {ingresos_totales:,.2f}")
    m2.metric("Gastos", f"{moneda} {gastos_totales:,.2f}")
    m3.metric("Balance", f"{moneda} {balance:,.2f}")
    m4.metric("Tasa de ahorro", f"{tasa_ahorro:.1f}%")

    if balance < 0:
        st.error("Tus gastos superan tus ingresos. Ajusta tu presupuesto para evitar déficit.")
    elif tasa_ahorro < 10:
        st.warning("Tu tasa de ahorro es baja. Intenta alcanzar al menos un 10%.")
    else:
        st.success("Buen trabajo: tu presupuesto mantiene un ahorro saludable.")


with tab_ahorro:
    st.subheader("Proyección de ahorro e inversión")
    col1, col2, col3 = st.columns(3)
    aporte_inicial = col1.number_input(
        f"Aporte inicial ({moneda})", min_value=0.0, value=1000.0, step=100.0
    )
    aporte_mensual = col2.number_input(
        f"Aporte mensual ({moneda})", min_value=0.0, value=250.0, step=25.0
    )
    interes_anual = col3.slider("Rendimiento anual (%)", min_value=0.0, max_value=25.0, value=8.0)
    anos = st.slider("Horizonte (años)", min_value=1, max_value=40, value=10)

    meses = anos * 12
    tasa_mensual = interes_anual / 100 / 12

    datos = []
    saldo = aporte_inicial
    for mes in range(1, meses + 1):
        saldo = saldo * (1 + tasa_mensual) + aporte_mensual
        datos.append({"Mes": mes, "Saldo proyectado": saldo})

    df_ahorro = pd.DataFrame(datos)
    st.line_chart(df_ahorro.set_index("Mes"))

    total_aportado = aporte_inicial + aporte_mensual * meses
    interes_ganado = saldo - total_aportado

    a1, a2, a3 = st.columns(3)
    a1.metric("Capital final", f"{moneda} {saldo:,.2f}")
    a2.metric("Total aportado", f"{moneda} {total_aportado:,.2f}")
    a3.metric("Ganancia por interés", f"{moneda} {interes_ganado:,.2f}")


with tab_credito:
    st.subheader("Calculadora de crédito")
    c1, c2, c3 = st.columns(3)
    monto = c1.number_input(f"Monto del préstamo ({moneda})", min_value=1.0, value=10000.0, step=500.0)
    tasa_anual = c2.number_input("Interés anual (%)", min_value=0.0, value=14.5, step=0.1)
    plazo_anos = c3.number_input("Plazo (años)", min_value=1, value=3, step=1)

    n = int(plazo_anos * 12)
    r = tasa_anual / 100 / 12

    if r == 0:
        cuota = monto / n
    else:
        cuota = monto * (r * (1 + r) ** n) / ((1 + r) ** n - 1)

    total_pagado = cuota * n
    intereses_totales = total_pagado - monto

    p1, p2, p3 = st.columns(3)
    p1.metric("Cuota mensual", f"{moneda} {cuota:,.2f}")
    p2.metric("Total pagado", f"{moneda} {total_pagado:,.2f}")
    p3.metric("Intereses", f"{moneda} {intereses_totales:,.2f}")

    with st.expander("Ver tabla de amortización"):
        saldo_pendiente = monto
        filas = []
        for mes in range(1, n + 1):
            interes_mes = saldo_pendiente * r
            capital_mes = cuota - interes_mes
            saldo_pendiente = max(0, saldo_pendiente - capital_mes)
            filas.append(
                {
                    "Mes": mes,
                    "Cuota": cuota,
                    "Interés": interes_mes,
                    "Abono a capital": capital_mes,
                    "Saldo": saldo_pendiente,
                }
            )

        df_amort = pd.DataFrame(filas)
        st.dataframe(df_amort.style.format("{:.2f}"), use_container_width=True)


with tab_meta:
    st.subheader("Plan para alcanzar una meta financiera")
    g1, g2, g3 = st.columns(3)
    meta = g1.number_input(f"Meta objetivo ({moneda})", min_value=1.0, value=15000.0, step=500.0)
    actual = g2.number_input(f"Ahorro actual ({moneda})", min_value=0.0, value=2500.0, step=100.0)
    meses_meta = g3.slider("Tiempo para lograr la meta (meses)", min_value=1, max_value=240, value=24)

    faltante = max(0.0, meta - actual)
    ahorro_requerido = faltante / meses_meta

    st.metric("Ahorro mensual requerido", f"{moneda} {ahorro_requerido:,.2f}")
    progreso = min(actual / meta, 1.0)
    st.progress(progreso, text=f"Progreso actual: {progreso * 100:.1f}%")

    st.write(
        "Consejo: automatiza el ahorro mensual y destina incrementos de ingresos "
        "directamente a tu meta para alcanzarla antes."
    )


st.markdown("---")
st.caption(
    "Esta app es educativa y no sustituye la asesoría financiera profesional. "
    f"Última actualización de análisis: {fecha_corte.strftime('%d/%m/%Y')}"
)
