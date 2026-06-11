import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import datetime

st.set_page_config(
    page_title="Dashboard KPIs de Ventas 2026",
    page_icon="📊",
    layout="wide"
)

MESES_MAP = {
    'enero': datetime.date(2026, 1, 1),
    'febrero': datetime.date(2026, 2, 1),
    'marzo': datetime.date(2026, 3, 1),
    'abril': datetime.date(2026, 4, 1),
    'mayo': datetime.date(2026, 5, 1),
    'junio': datetime.date(2026, 6, 1),
    'julio': datetime.date(2026, 7, 1),
    'agosto': datetime.date(2026, 8, 1),
    'septiembre': datetime.date(2026, 9, 1),
    'octubre': datetime.date(2026, 10, 1),
    'noviembre': datetime.date(2026, 11, 1),
    'diciembre': datetime.date(2026, 12, 1)
}

COLORES_ASESORES = {
    'Tatiana': '#6366f1',
    'Yeison V': '#f59e0b',
}
PALETA = ['#6366f1', '#f59e0b', '#10b981', '#ef4444', '#3b82f6', '#ec4899']


def clean_text_month_column(df, col_name):
    df = df.dropna(subset=[col_name]).copy()
    df['Fecha_Filtro'] = df[col_name].astype(str).str.strip().str.lower().map(MESES_MAP)
    df = df.dropna(subset=['Fecha_Filtro'])
    return df


def process_ciclo_venta(df):
    df_part1 = df.iloc[:, 0:6].copy()
    df_part1.columns = ['Cliente', 'Asesor', 'Mes', 'Fecha Primer Contacto', 'Fecha Cierre', 'Días']
    df_part1 = df_part1.dropna(subset=['Cliente'])

    df_part2 = df.iloc[:, 7:13].copy()
    df_part2.columns = ['Cliente', 'Asesor', 'Mes', 'Fecha Primer Contacto', 'Fecha Cierre', 'Días']
    df_part2 = df_part2.dropna(subset=['Cliente'])

    df_combined = pd.concat([df_part1, df_part2], ignore_index=True)
    df_combined['Fecha_Filtro'] = pd.to_datetime(df_combined['Fecha Cierre'], errors='coerce').dt.date
    df_combined = df_combined.dropna(subset=['Fecha_Filtro'])
    df_combined['Días'] = pd.to_numeric(df_combined['Días'], errors='coerce')
    return df_combined


def kpi_card(col, label, value, delta=None, color="#6366f1"):
    with col:
        st.markdown(f"""
        <div style="background:white;border-left:5px solid {color};padding:16px 20px;
                    border-radius:8px;box-shadow:0 2px 8px rgba(0,0,0,0.07);margin-bottom:8px;">
            <div style="font-size:12px;color:#6b7280;font-weight:600;text-transform:uppercase;
                        letter-spacing:0.05em">{label}</div>
            <div style="font-size:26px;font-weight:700;color:#111827;margin-top:4px">{value}</div>
            {"" if delta is None else f'<div style="font-size:12px;color:#10b981;margin-top:2px">{delta}</div>'}
        </div>""", unsafe_allow_html=True)


# ─── UI ───────────────────────────────────────────────────────────────────────
st.markdown("""
    <h1 style='font-size:28px;font-weight:700;color:#111827;margin-bottom:4px'>
        📊 Dashboard KPIs de Ventas 2026
    </h1>
    <p style='color:#6b7280;margin-bottom:24px'>
        Suba el archivo <b>KPI_2026.xlsx</b> para visualizar todas las hojas automáticamente.
    </p>
""", unsafe_allow_html=True)

uploaded_file = st.file_uploader("Subir archivo Excel (.xlsx)", type=["xlsx"])

if uploaded_file is not None:
    try:
        excel_file = pd.ExcelFile(uploaded_file)
        sheet_names = excel_file.sheet_names

        st.sidebar.success("✅ Archivo cargado correctamente")
        st.sidebar.header("🗓️ Filtros Globales")

        date_range = st.sidebar.date_input(
            "Rango de fechas:",
            value=(datetime.date(2026, 1, 1), datetime.date(2026, 5, 31)),
            min_value=datetime.date(2025, 1, 1),
            max_value=datetime.date(2026, 12, 31)
        )
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_date, end_date = date_range
        else:
            start_date, end_date = datetime.date(2026, 1, 1), datetime.date(2026, 5, 31)

        tabs = st.tabs([f"📋 {s}" for s in sheet_names])

        for tab, sheet in zip(tabs, sheet_names):
            with tab:

                # ── 1. VENTAS VS META ────────────────────────────────────────────────
                if sheet == "Ventas vs Meta":
                    df_raw = pd.read_excel(uploaded_file, sheet_name=sheet)
                    df_clean = clean_text_month_column(df_raw, 'Mes')
                    df = df_clean[
                        (df_clean['Fecha_Filtro'] >= start_date) &
                        (df_clean['Fecha_Filtro'] <= end_date)
                    ].copy()

                    st.subheader("Ventas vs Meta por Asesor")

                    c1, c2, c3, c4 = st.columns(4)
                    total_ventas = df['Ventas '].sum()
                    total_meta = df['Meta '].sum()
                    cumplimiento_gral = total_ventas / total_meta if total_meta else 0
                    kpi_card(c1, "Ventas Totales", f"${total_ventas:,.0f}", color="#6366f1")
                    kpi_card(c2, "Meta Total", f"${total_meta:,.0f}", color="#f59e0b")
                    kpi_card(c3, "Cumplimiento General", f"{cumplimiento_gral:.1%}", color="#10b981")
                    kpi_card(c4, "Meses registrados", str(df['Mes'].nunique()), color="#3b82f6")

                    df_melt = df.melt(
                        id_vars=['Mes', 'Asesor'],
                        value_vars=['Ventas ', 'Meta '],
                        var_name='Métrica', value_name='Valor ($)'
                    )
                    fig1 = px.bar(
                        df_melt, x='Mes', y='Valor ($)', color='Métrica',
                        barmode='group', facet_col='Asesor',
                        title="Ventas vs Meta por Mes y Asesor",
                        text_auto='.2s',
                        color_discrete_map={'Ventas ': '#6366f1', 'Meta ': '#f59e0b'},
                        template='plotly_white'
                    )
                    fig1.update_traces(textposition='outside')
                    fig1.update_layout(legend_title_text='', height=420)
                    st.plotly_chart(fig1, use_container_width=True)

                    st.markdown("#### Cumplimiento por Asesor")
                    gcols = st.columns(df['Asesor'].nunique())
                    for idx, (asesor, grupo) in enumerate(df.groupby('Asesor')):
                        pct = grupo['Cumplimiento'].mean()
                        color_gauge = '#10b981' if pct >= 1 else ('#f59e0b' if pct >= 0.7 else '#ef4444')
                        fig_g = go.Figure(go.Indicator(
                            mode="gauge+number",
                            value=round(pct * 100, 1),
                            number={'suffix': '%'},
                            title={'text': asesor, 'font': {'size': 14}},
                            gauge={
                                'axis': {'range': [0, 120]},
                                'bar': {'color': color_gauge},
                                'steps': [
                                    {'range': [0, 70], 'color': '#fee2e2'},
                                    {'range': [70, 100], 'color': '#fef3c7'},
                                    {'range': [100, 120], 'color': '#d1fae5'}
                                ],
                                'threshold': {'line': {'color': 'black', 'width': 3}, 'value': 100}
                            }
                        ))
                        fig_g.update_layout(height=220, margin=dict(t=40, b=10, l=20, r=20))
                        with gcols[idx]:
                            st.plotly_chart(fig_g, use_container_width=True)

                    with st.expander("📄 Ver tabla completa"):
                        st.dataframe(df.drop(columns=['Fecha_Filtro']), use_container_width=True)

                # ── 2. TASA DE CIERRE ────────────────────────────────────────
                elif sheet == "Tasa de Cierre":
                    df_raw = pd.read_excel(uploaded_file, sheet_name=sheet)
                    df_clean = clean_text_month_column(df_raw, 'Fecha')
                    df = df_clean[
                        (df_clean['Fecha_Filtro'] >= start_date) &
                        (df_clean['Fecha_Filtro'] <= end_date)
                    ].copy()

                    if df['Tasa (%)'].max() <= 1.0:
                        df['Tasa (%)'] = df['Tasa (%)'] * 100

                    st.subheader("Tasa de Cierre por Asesor")

                    c1, c2, c3, c4 = st.columns(4)
                    kpi_card(c1, "Total Leads", f"{int(df['Leads'].sum()):,}", color="#6366f1")
                    kpi_card(c2, "Total Cierres", f"{int(df['Cierres'].sum()):,}", color="#10b981")
                    tasa_gral = df['Cierres'].sum() / df['Leads'].sum() * 100 if df['Leads'].sum() else 0
                    kpi_card(c3, "Tasa General", f"{tasa_gral:.1f}%", color="#f59e0b")
                    kpi_card(c4, "Meses analizados", str(df['Fecha'].nunique()), color="#3b82f6")

                    col_a, col_b = st.columns(2)
                    with col_a:
                        fig_line = px.line(
                            df, x='Fecha', y='Tasa (%)', color='Asesor', markers=True,
                            title="Evolución de Tasa de Cierre (%)",
                            color_discrete_map=COLORES_ASESORES,
                            template='plotly_white'
                        )
                        fig_line.update_layout(yaxis_title="Tasa (%)", height=360)
                        st.plotly_chart(fig_line, use_container_width=True)

                    with col_b:
                        leads_por_asesor = df.groupby('Asesor')['Leads'].sum().reset_index()
                        fig_pie = px.pie(
                            leads_por_asesor, values='Leads', names='Asesor',
                            title="Distribución de Leads por Asesor",
                            color='Asesor', color_discrete_map=COLORES_ASESORES,
                            hole=0.4, template='plotly_white'
                        )
                        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                        fig_pie.update_layout(height=360)
                        st.plotly_chart(fig_pie, use_container_width=True)

                    df_lc = df.melt(id_vars=['Fecha', 'Asesor'], value_vars=['Leads', 'Cierres'],
                                    var_name='Métrica', value_name='Cantidad')
                    fig_bar = px.bar(
                        df_lc, x='Fecha', y='Cantidad', color='Métrica',
                        barmode='group', facet_col='Asesor',
                        title="Leads vs Cierres por Mes",
                        color_discrete_map={'Leads': '#6366f1', 'Cierres': '#10b981'},
                        text_auto=True, template='plotly_white'
                    )
                    fig_bar.update_layout(height=380)
                    st.plotly_chart(fig_bar, use_container_width=True)

                    with st.expander("📄 Ver tabla completa"):
                        st.dataframe(df.drop(columns=['Fecha_Filtro']), use_container_width=True)

                # ── 3. TICKET PROMEDIO ───────────────────────────────────────
                elif sheet == "Ticket Promedio":
                    df_raw = pd.read_excel(uploaded_file, sheet_name=sheet)
                    df_raw = df_raw.dropna(subset=['Asesor'])
                    df_clean = clean_text_month_column(df_raw, 'Fecha')
                    df = df_clean[
                        (df_clean['Fecha_Filtro'] >= start_date) &
                        (df_clean['Fecha_Filtro'] <= end_date)
                    ].copy()

                    st.subheader("Ticket Promedio por Asesor")

                    c1, c2, c3 = st.columns(3)
                    kpi_card(c1, "Ticket Promedio General",
                             f"${df['Ticket Promedio'].mean():,.0f}", color="#6366f1")
                    kpi_card(c2, "Ticket Máximo",
                             f"${df['Ticket Promedio'].max():,.0f}", color="#10b981")
                    kpi_card(c3, "Total Clientes",
                             f"{int(df['Clientes'].sum()):,}", color="#f59e0b")

                    col_a, col_b = st.columns(2)
                    with col_a:
                        fig_bar = px.bar(
                            df, x='Fecha', y='Ticket Promedio', color='Asesor',
                            barmode='group',
                            title="Ticket Promedio Mensual por Asesor",
                            text_auto='.3s',
                            color_discrete_map=COLORES_ASESORES,
                            template='plotly_white'
                        )
                        fig_bar.update_traces(textposition='outside')
                        fig_bar.update_layout(height=380)
                        st.plotly_chart(fig_bar, use_container_width=True)

                    with col_b:
                        ventas_asesor = df.groupby('Asesor')['Ventas Totales ($)'].sum().reset_index()
                        fig_pie = px.pie(
                            ventas_asesor, values='Ventas Totales ($)', names='Asesor',
                            title="Participación en Ventas Totales",
                            color='Asesor', color_discrete_map=COLORES_ASESORES,
                            hole=0.4, template='plotly_white'
                        )
                        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                        fig_pie.update_layout(height=380)
                        st.plotly_chart(fig_pie, use_container_width=True)

                    fig_line = px.line(
                        df, x='Fecha', y='Ticket Promedio', color='Asesor', markers=True,
                        title="Tendencia del Ticket Promedio",
                        color_discrete_map=COLORES_ASESORES, template='plotly_white'
                    )
                    fig_line.update_layout(height=340, yaxis_tickprefix='$')
                    st.plotly_chart(fig_line, use_container_width=True)

                    with st.expander("📄 Ver tabla completa"):
                        st.dataframe(df.drop(columns=['Fecha_Filtro']), use_container_width=True)

                # ── 4. CICLO DE VENTA ────────────────────────────────────────
                elif sheet == "Ciclo de Venta":
                    df_raw = pd.read_excel(uploaded_file, sheet_name=sheet, header=0)
                    df_combined = process_ciclo_venta(df_raw)
                    df = df_combined[
                        (df_combined['Fecha_Filtro'] >= start_date) &
                        (df_combined['Fecha_Filtro'] <= end_date)
                    ].copy()

                    st.subheader("Ciclo de Venta — Análisis de Tiempos de Cierre")

                    # Calcular métricas
                    promedio = df['Días'].mean()
                    mediana  = df['Días'].median()
                    minimo   = df['Días'].min()
                    maximo   = df['Días'].max()

                    # Conteo EXACTO de clientes por valor
                    cnt_promedio = int((df['Días'].round(1) == round(promedio, 1)).sum())
                    cnt_mediana  = int((df['Días'] == mediana).sum())
                    cnt_rapidos  = int((df['Días'] == minimo).sum())
                    cnt_lentos   = int((df['Días'] == maximo).sum())

                    # KPI cards con conteo de clientes en delta
                    c1, c2, c3, c4 = st.columns(4)
                    kpi_card(c1, "Promedio de Días",
                             f"{promedio:.1f} días",
                             delta=f"👥 {cnt_promedio} cliente(s) en {promedio:.1f} días",
                             color="#6366f1")
                    kpi_card(c2, "Mediana de Días",
                             f"{mediana:.0f} días",
                             delta=f"👥 {cnt_mediana} cliente(s) en {mediana:.0f} días",
                             color="#f59e0b")
                    kpi_card(c3, "Cierre Más Rápido",
                             f"{minimo:.0f} días",
                             delta=f"👥 {cnt_rapidos} cliente(s)",
                             color="#10b981")
                    kpi_card(c4, "Cierre Más Lento",
                             f"{maximo:.0f} días",
                             delta=f"👥 {cnt_lentos} cliente(s)",
                             color="#ef4444")

                    # Gráfico promedio de días por mes y asesor
                    df_avg = df.groupby(['Mes', 'Asesor'])['Días'].mean().reset_index()
                    fig_avg = px.bar(
                        df_avg, x='Mes', y='Días', color='Asesor',
                        barmode='group', text_auto='.1f',
                        title="Promedio de Días de Ciclo por Mes",
                        color_discrete_map=COLORES_ASESORES, template='plotly_white'
                    )
                    fig_avg.update_layout(height=400)
                    st.plotly_chart(fig_avg, use_container_width=True)

                    # ── Top 5 cierres más rápidos y más lentos ───────────────
                    st.markdown("#### 🏆 Top 5 Cierres Más Rápidos vs Más Lentos")

                    top_rapidos = df.nsmallest(5, 'Días')[['Cliente', 'Asesor', 'Mes', 'Días']].copy()
                    top_rapidos['Tipo'] = '⚡ Más Rápido'

                    top_lentos = df.nlargest(5, 'Días')[['Cliente', 'Asesor', 'Mes', 'Días']].copy()
                    top_lentos['Tipo'] = '🐢 Más Lento'

                    df_tops = pd.concat([top_rapidos, top_lentos], ignore_index=True)
                    df_tops = df_tops.sort_values('Días')

                    fig_tops = px.bar(
                        df_tops,
                        x='Días',
                        y='Cliente',
                        color='Tipo',
                        orientation='h',
                        text='Días',
                        title="Top 5 Cierres Más Rápidos y Más Lentos",
                        color_discrete_map={'⚡ Más Rápido': '#10b981', '🐢 Más Lento': '#ef4444'},
                        hover_data=['Asesor', 'Mes'],
                        template='plotly_white'
                    )
                    fig_tops.update_traces(texttemplate='%{text:.0f} días', textposition='outside')
                    fig_tops.update_layout(
                        height=420,
                        yaxis={'categoryorder': 'total ascending'},
                        xaxis_title="Días al Cierre",
                        legend_title_text=''
                    )
                    st.plotly_chart(fig_tops, use_container_width=True)

                    with st.expander("📄 Ver detalle de clientes"):
                        st.dataframe(
                            df.drop(columns=['Fecha_Filtro']).sort_values('Días', ascending=False),
                            use_container_width=True
                        )

                # ── 5. ESTADO DE CUENTAS ─────────────────────────────────────
                elif sheet == "Estado de cuentas":
                    df_raw = pd.read_excel(uploaded_file, sheet_name=sheet, header=1)
                    df = df_raw.dropna(subset=['Mes']).copy()
                    df['Fecha_Filtro'] = df['Mes'].astype(str).str.strip().str.lower().map(MESES_MAP)
                    df = df.dropna(subset=['Fecha_Filtro'])
                    df = df[(df['Fecha_Filtro'] >= start_date) & (df['Fecha_Filtro'] <= end_date)]
                    df['Activas'] = pd.to_numeric(df['Activas'], errors='coerce')
                    df['Canceladas'] = pd.to_numeric(df['Canceladas'], errors='coerce')

                    st.subheader("Estado de Cuentas — Clientes Activos y Cancelaciones")

                    c1, c2, c3 = st.columns(3)
                    kpi_card(c1, "Total Activas (último mes)", f"{int(df['Activas'].iloc[-1]):,}", color="#10b981")
                    kpi_card(c2, "Total Canceladas", f"{int(df['Canceladas'].sum()):,}", color="#ef4444")
                    churn = df['Canceladas'].sum() / df['Activas'].sum() * 100 if df['Activas'].sum() else 0
                    kpi_card(c3, "Tasa de Churn", f"{churn:.2f}%", color="#f59e0b")

                    col_a, col_b = st.columns(2)
                    with col_a:
                        fig_bar = px.bar(
                            df, x='Mes', y=['Activas', 'Canceladas'], barmode='group',
                            title="Activas vs Canceladas por Mes",
                            color_discrete_map={'Activas': '#10b981', 'Canceladas': '#ef4444'},
                            text_auto=True, template='plotly_white'
                        )
                        fig_bar.update_layout(height=360, yaxis_title="Clientes")
                        st.plotly_chart(fig_bar, use_container_width=True)

                    with col_b:
                        ultimo = df.iloc[-1]
                        fig_pie = px.pie(
                            values=[ultimo['Activas'], ultimo['Canceladas']],
                            names=['Activas', 'Canceladas'],
                            title=f"Composición — {ultimo['Mes']}",
                            color_discrete_map={'Activas': '#10b981', 'Canceladas': '#ef4444'},
                            hole=0.4, template='plotly_white'
                        )
                        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
                        fig_pie.update_layout(height=360)
                        st.plotly_chart(fig_pie, use_container_width=True)

                    with st.expander("📄 Ver tabla completa"):
                        st.dataframe(df.drop(columns=['Fecha_Filtro']), use_container_width=True)

                # ── 6. SEDES NUEVAS ──────────────────────────────────────────
                elif sheet == "Sedes Nuevas":
                    df_raw = pd.read_excel(uploaded_file, sheet_name=sheet, header=1)
                    df = df_raw.dropna(subset=['Mes']).copy()
                    df['Fecha_Filtro'] = df['Mes'].astype(str).str.strip().str.lower().map(MESES_MAP)
                    df = df.dropna(subset=['Fecha_Filtro'])
                    df = df[(df['Fecha_Filtro'] >= start_date) & (df['Fecha_Filtro'] <= end_date)]
                    df['Sedes'] = pd.to_numeric(df['Sedes'], errors='coerce')

                    st.subheader("Sedes Nuevas Incorporadas")

                    c1, c2 = st.columns(2)
                    kpi_card(c1, "Total Sedes Nuevas", f"{int(df['Sedes'].sum())}", color="#6366f1")
                    kpi_card(c2, "Meses con aperturas", f"{int((df['Sedes'] > 0).sum())}", color="#10b981")

                    col_a, col_b = st.columns(2)
                    with col_a:
                        fig_bar = px.bar(
                            df, x='Mes', y='Sedes',
                            title="Sedes Nuevas por Mes",
                            text_auto=True,
                            color='Sedes',
                            color_continuous_scale='Blues',
                            template='plotly_white'
                        )
                        fig_bar.update_layout(height=360, coloraxis_showscale=False)
                        st.plotly_chart(fig_bar, use_container_width=True)

                    with col_b:
                        fig_line = px.line(
                            df, x='Mes', y='Sedes', markers=True,
                            title="Tendencia de Incorporación de Sedes",
                            template='plotly_white'
                        )
                        fig_line.update_traces(line_color='#6366f1', marker_size=10)
                        fig_line.update_layout(height=360)
                        st.plotly_chart(fig_line, use_container_width=True)

                    with st.expander("📄 Ver tabla completa"):
                        st.dataframe(df.drop(columns=['Fecha_Filtro']), use_container_width=True)

                else:
                    # Hoja genérica
                    df_raw = pd.read_excel(uploaded_file, sheet_name=sheet)
                    st.subheader(f"Datos — {sheet}")
                    st.dataframe(df_raw, use_container_width=True)

    except Exception as e:
        st.error(f"❌ Error al procesar el archivo: {e}")
        st.info("Verifique que el archivo conserve la estructura original de nombres de columnas.")

else:
    st.info("👋 Suba el archivo **KPI_2026.xlsx** para iniciar el análisis.")
    st.markdown("""
    **Hojas soportadas:**
    - 📈 Ventas vs Meta
    - 🎯 Tasa de Cierre
    - 💰 Ticket Promedio
    - ⏱️ Ciclo de Venta
    - 👥 Estado de cuentas
    - 🏢 Sedes Nuevas
    """)
