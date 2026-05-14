
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Cash Reserve Dashboard", layout="wide")

st.title("📊 Cash Reserve Risk Dashboard")

uploaded_file = st.file_uploader("Cargar archivo Excel", type=["xlsx"])

if uploaded_file:
    df = pd.read_excel(uploaded_file)

    st.subheader("Vista previa de datos")
    st.dataframe(df.head())

    required_cols = ["Cliente", "Reserve_Actual"]

    missing = [c for c in required_cols if c not in df.columns]

    if missing:
        st.error(f"Faltan columnas requeridas: {missing}")
    else:

        total_clients = len(df)
        negative_clients = len(df[df["Reserve_Actual"] < 0])
        positive_clients = len(df[df["Reserve_Actual"] > 0])
        zero_clients = len(df[df["Reserve_Actual"] == 0])

        exposure = df[df["Reserve_Actual"] < 0]["Reserve_Actual"].sum()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Clientes Totales", total_clients)
        col2.metric("Clientes Negativos", negative_clients)
        col3.metric("Clientes Positivos", positive_clients)
        col4.metric("Exposure Negativo", f"${abs(exposure):,.0f}")

        st.divider()

        st.subheader("Distribución de Clientes")

        pie_df = pd.DataFrame({
            "Estado": ["Positivos", "Negativos", "En Cero"],
            "Cantidad": [positive_clients, negative_clients, zero_clients]
        })

        fig_pie = px.pie(
            pie_df,
            names="Estado",
            values="Cantidad",
            hole=0.4
        )

        st.plotly_chart(fig_pie, use_container_width=True)

        st.subheader("Top Clientes con Mayor Impacto")

        negatives = df[df["Reserve_Actual"] < 0].sort_values(
            by="Reserve_Actual"
        ).head(10)

        fig_bar = px.bar(
            negatives,
            x="Cliente",
            y="Reserve_Actual"
        )

        st.plotly_chart(fig_bar, use_container_width=True)

        st.subheader("Insights Automáticos")

        insights = []

        if negative_clients > 0:
            insights.append(
                f"Se identificaron {negative_clients} clientes con reserva negativa."
            )

        if abs(exposure) > 50000:
            insights.append(
                "⚠️ La exposición negativa supera niveles históricos esperados."
            )

        if len(negatives) > 0:
            top_client = negatives.iloc[0]["Cliente"]
            insights.append(
                f"El cliente con mayor impacto negativo es: {top_client}."
            )

        for insight in insights:
            st.info(insight)

        st.subheader("Recommended Actions")

        actions = pd.DataFrame({
            "Acción": [
                "Incrementar hold percentage",
                "Monitoreo semanal",
                "Revisión operativa",
                "Evaluar freeze temporal"
            ]
        })

        st.table(actions)

        st.success("Reporte generado correctamente.")
