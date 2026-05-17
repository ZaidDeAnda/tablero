import streamlit as st
import streamlit.components.v1 as components
from sqlalchemy import create_engine
import pandas as pd
import os
import plotly.express as px

from utils.config import Config
from utils.database import get_mongo_client
from utils.database import generate_center_graphs
from utils.database import create_summary_graph
from utils.database import load_ticket_database
from utils.tickets.subsecretarias import subsecretarias

def button_one():
    components.iframe(
        "https://app.powerbi.com/view?r=eyJrIjoiODZmZTg2YWQtY2U1Yi00NTdmLThjM2YtODNhOTRjOGI1MzA1IiwidCI6IjE4MjhmYWJhLTg4ZmQtNDk5Zi1hZGRlLWQwZTBlNjg2Njc1NiJ9",
        height=700, width=1200)


def button_two():
    components.iframe(
        "https://app.powerbi.com/view?r=eyJrIjoiODgwNzk2NjMtYWQ3OS00OTE3LWEwMTItYzMxOTZjOTNkMzQ0IiwidCI6IjE4MjhmYWJhLTg4ZmQtNDk5Zi1hZGRlLWQwZTBlNjg2Njc1NiJ9",
        height=700, width=1200)


def button_three():
    SERVER = '10.153.70.108'
    DATABASE = 'IntegraGrupos'
    DRIVER = 'SQL Server'
    USERNAME = 'sa'
    PASSWORD = 'Sdsinfo12'
    DATABASE_CONNECTION = f'mssql://{USERNAME}:{PASSWORD}@{SERVER}/{DATABASE}?driver={DRIVER}'

    engine = create_engine(DATABASE_CONNECTION)
    connection = engine.connect()

    query = 'SELECT * FROM VW_PRIMERA_INFANCIA'

    st.session_state.data = pd.read_sql_query(query, connection)

    data = st.session_state.data.copy()

    st.write('#### Filtros')
    col1, col2, col3 = st.columns(3)
    sexo = col1.selectbox('Sexo', ['Todos', 'Hombre', 'Mujer'])
    edad = col2.selectbox('Edad', ['Todas', 'Primera Infancia (0-5)', '6-29', '30-65', '+65'])
    mun = col3.selectbox('Municipio', ['Todos'] + list(data['municipiodesc'].unique()))

    data['rango'] = pd.cut(data['edad'], [0, 6, 30, 65, 200], labels=['Primera Infancia (0-5)', '6-29', '30-65', '+65'])

    if sexo != 'Todos':
        data = data[data['P37_Sexo'] == sexo]

    if edad != 'Todas':
        data = data[data['rango'] == edad]

    if mun != 'Todos':
        data = data[data['municipiodesc'] == mun]

    st.write('#### Primera Infancia')

    table_data = data.groupby(['LeyendaCSIPS', 'EstatusBeneficiario']).count().reset_index().pivot(
        index='LeyendaCSIPS', columns='EstatusBeneficiario', values='IdBeneficiario1').fillna(0).astype(int)
    table_data['Total'] = table_data.sum(axis=1)
    st.table(table_data)

def button_four():
    #connection
    SERVER = '10.153.70.108'
    DATABASE = 'IntegraGrupos'
    DRIVER = 'SQL Server'
    USERNAME = 'sa'
    PASSWORD = 'Sdsinfo12'
    DATABASE_CONNECTION = f'mssql://{USERNAME}:{PASSWORD}@{SERVER}/{DATABASE}?driver={DRIVER}'

    engine = create_engine(DATABASE_CONNECTION)
    connection = engine.connect()

    query = 'select * from visor_sii'

    st.session_state.data = pd.read_sql_query(query, connection)

    ESTATUS = {1: 'Validando', 2: 'Validado', 3: 'Solicitud de Apoyo', 4: 'Beneficiado(a)',
               5: 'Cancelada', 6: 'Duplicado', 7: 'Rechazado', 8: 'Por solicitar',
               9: 'Fallecido (lista espera)', 10: 'Por beneficiar'}
    SEXO = {1: 'Hombre', 2: 'Mujer'}
    PROGRAMAS = {12: 'Hambre Cero',
                 13: 'Programa de Inclusión para Personas con Discapacidad en condición de vulnerabilidad',
                 5: 'Red de cuidados'}
    MUNICIPIOS = pd.read_json('auxiliar/muns.json').set_index('id_municipio')['nom_agem'].to_dict()

    # filter

    st.write('#### Filtros')
    col1, col2, col3, col4 = st.columns(4)
    sexo = col1.selectbox('Sexo', ['Todos', 'Hombre', 'Mujer'])
    edad = col2.selectbox('Edad', ['Todas', 'Primera Infancia (0-5)', '6-29', '30-65', '+65'])
    mun = col3.selectbox('Municipio', ['Todos'] + list(MUNICIPIOS.values()))
    origen = col4.selectbox('Origen', ['Todos'] + ['Ruta', 'Sistema CHECS'])

    # data

    data = st.session_state.data.copy()
    data['Estatus'] = data['IDEstatusBeneficiario'].map(ESTATUS)
    data['Sexo'] = data['IDSexo'].map(SEXO)
    data['Programa'] = data['IDPrograma'].map(PROGRAMAS)
    data = data.dropna(subset=['Estatus'])
    data['rango'] = pd.cut(data['edad'], [0, 5, 30, 65, 200], labels=['Primera Infancia (0-5)', '6-29', '30-65', '+65'])
    data['Municipio'] = data['Municipio'].map(MUNICIPIOS)
    data['origen'] = data['IDProgramaOrigen'].apply(lambda x: 'Ruta' if x == 9 else 'Sistema CHECS')

    if sexo != 'Todos':
        data = data[data['Sexo'] == sexo]
    if edad != 'Todas':
        data = data[data['rango'] == edad]
    if mun != 'Todos':
        data = data[data['Municipio'] == mun]
    if origen != 'Todos':
        data = data[data['origen'] == origen]

    # display

    st.write('#### Estatus Sistema CHECS')

    table_data = data.groupby(['Programa', 'Estatus']).count().reset_index().pivot(
        index='Programa', columns='Estatus', values='IDBeneficiario').fillna(0).astype(int)
    table_data['Total'] = table_data.sum(axis=1)
    st.table(table_data)


def button_five():
    SERVER = '10.153.70.108'
    DATABASE = 'IntegraGrupos'
    DRIVER = 'SQL Server'
    USERNAME = 'sa'
    PASSWORD = 'Sdsinfo12'
    DATABASE_CONNECTION = f'mssql://{USERNAME}:{PASSWORD}@{SERVER}/{DATABASE}?driver={DRIVER}'

    engine = create_engine(DATABASE_CONNECTION)
    connection = engine.connect()

    query = 'select * from visor_sii'

    st.session_state.data = pd.read_sql_query(query, connection)

    ESTATUS = {1: 'Validando', 2: 'Validado', 3: 'Solicitud de Apoyo', 4: 'Beneficiado(a)',
               5: 'Cancelada', 6: 'Duplicado', 7: 'Rechazado', 8: 'Por solicitar',
               9: 'Fallecido (lista espera)', 10: 'Por beneficiar'}
    SEXO = {1: 'Hombre', 2: 'Mujer'}
    MUNICIPIOS = pd.read_json('auxiliar/muns.json').set_index('id_municipio')['nom_agem'].to_dict()

    # filter

    st.write('#### Filtros')
    col1, col2, col3, col4 = st.columns(4)
    sexo = col1.selectbox('Sexo', ['Todos', 'Hombre', 'Mujer'])
    edad = col2.selectbox('Edad', ['Todas', 'Primera Infancia (0-5)', '6-29', '30-65', '+65'])
    mun = col3.selectbox('Municipio', ['Todos'] + list(MUNICIPIOS.values()))
    origen = col4.selectbox('Origen', ['Todos'] + ['Ruta', 'Sistema CHECS'])

    # data

    data = st.session_state.data.copy()
    data['Estatus'] = data['IDEstatusBeneficiario'].map(ESTATUS)
    data['Sexo'] = data['IDSexo'].map(SEXO)
    data = data.dropna(subset=['Estatus'])
    data['rango'] = pd.cut(data['edad'], [0, 5, 30, 65, 200], labels=['Primera Infancia (0-5)', '6-29', '30-65', '+65'])
    data['Municipio'] = data['Municipio'].map(MUNICIPIOS)
    data['origen'] = data['IDProgramaOrigen'].apply(lambda x: 'Ruta' if x == 9 else 'Sistema CHECS')
    data.loc[(data['TipoPobreza'] == 'Faltan datos') | (data['TipoPobreza'].isna()), 'TipoPobreza'] = 'Indefinido'

    if sexo != 'Todos':
        data = data[data['Sexo'] == sexo]
    if edad != 'Todas':
        data = data[data['rango'] == edad]
    if mun != 'Todos':
        data = data[data['Municipio'] == mun]
    if origen != 'Todos':
        data = data[data['origen'] == origen]

    # display

    st.write('#### Algoritmo de Pobreza Sistema CHECS')

    table_data = data.groupby(['TipoPobreza', 'Estatus']).count().reset_index().pivot(
        index='TipoPobreza', columns='Estatus', values='IDBeneficiario').fillna(0).astype(int)
    table_data['Total'] = table_data.sum(axis=1)
    st.table(table_data)

def button_six():
    mapas_path = "utils/mapas"
    for mapa_img in os.listdir(mapas_path):
        st.image(mapas_path+"/"+mapa_img, output_format="PNG")

def button_seven():
    components.iframe('https://www.google.com/maps/d/embed?mid=1eeTpKWHKSWuDspgYO1p6M0DEsNiOaEg&ehbc=2E312F" width="640" height="480',height=700, width=1200)

def button_tickets():

    config = Config()

    tickets_df = load_ticket_database(config)

    if "ticket" not in st.session_state:

        secretaria = st.selectbox(label="Seleccione un centro", options=subsecretarias, key="secretaria")
    
    else:

        selected_secretaria = st.session_state["ticket"]

        selected_index = subsecretarias.index(selected_secretaria)

        secretaria = st.selectbox(label="Seleccione un centro", options=subsecretarias, key="secretaria", index = selected_index, disabled=True)

    if secretaria != "Todas":
        tickets_df = tickets_df.loc[tickets_df["direccion"] == secretaria]

    if tickets_df.shape[0] != 0:

        graph_cols = st.columns(2)

        if secretaria != "Todas":
            
            figs = generate_center_graphs(tickets_df, graph_cols)
            
            graph_cols[0].subheader("Reportes mensuales")
            graph_cols[0].plotly_chart(figs[0])

            graph_cols[0].subheader("Status de los reportes")
            graph_cols[0].plotly_chart(figs[1])

            graph_cols[1].subheader("Reportes por tipo de error")
            graph_cols[1].plotly_chart(figs[2])

            graph_cols[1].subheader("Reportes por nivel de error")
            graph_cols[1].plotly_chart(figs[3])

        else:

            fig = create_summary_graph(tickets_df)

            st.subheader("Resumen del sistema de tickets")

            st.plotly_chart(fig)

    else:

        st.subheader("No hay tickets de dicha secretaria por el momento :(.")

def button_eight():
    config = Config()

    mongo_client = get_mongo_client(config)

    diagnosticos_df = get_diagnosticos_df(mongo_client)

    panel = st.selectbox("Selecciona el panel que quieres ver",
                         options=["Recursos humanos", "Servicios", "Computadoras", "Aulas", "Inventario", "Matriz"])

    if panel == "Recursos humanos":

        rh_df = get_rh_df(diagnosticos_df)

        promedio = rh_df.groupby("centro").sum().describe().loc["mean"]["cantidad"]

        fig = px.histogram(rh_df, x="centro", y="cantidad", color="rol", text_auto=True,
                           color_discrete_sequence=px.colors.qualitative.Dark24).update_xaxes(
            categoryorder='total descending')

        fig.add_hline(promedio, annotation_text=f"Promedio de personal = {promedio}")

        fig.update_layout(
            {
                "height": 1000,
                "width": 1400
            }
        )

        st.plotly_chart(fig)

    elif panel == "Servicios":

        servicios_df = get_servicios_df(diagnosticos_df)

        st.subheader("Estado de los servicios de agua")

        fig = px.pie(servicios_df, names=servicios_df["Agua"].value_counts().index,
                     values=servicios_df["Agua"].value_counts())

        fig.update_layout(
            {
                "height": 600,
                "width": 600,
                "legend_title_text": "Cantidad de servicios de agua"
            }
        )

        agua_cols = st.columns(2)

        agua_cols[0].plotly_chart(fig)

        sin_agua_df = servicios_df.loc[servicios_df["Agua"] == "0"]["Agua"]

        agua_cols[1].subheader("Centros que no cuentan con servicios de agua")

        agua_cols[1].dataframe(sin_agua_df)

        mucha_agua_df = servicios_df.loc[servicios_df["Agua"] == "7"]["Agua"]

        agua_cols[1].subheader("Centros que cuentan con demasiados servicios de agua")

        agua_cols[1].dataframe(mucha_agua_df)

        ##############################

        st.subheader("Estado de los servicios de Luz")

        fig = px.pie(servicios_df, names=servicios_df["Luz"].value_counts().index,
                     values=servicios_df["Luz"].value_counts())

        fig.update_layout(
            {
                "height": 600,
                "width": 600,
                "legend_title_text": "Cantidad de servicios de Luz"
            }
        )

        Luz_cols = st.columns(2)

        Luz_cols[0].plotly_chart(fig)

        sin_Luz_df = servicios_df.loc[servicios_df["Luz"] == "0"]["Luz"]

        Luz_cols[1].subheader("Centros que no cuentan con servicios de Luz")

        Luz_cols[1].dataframe(sin_Luz_df)

        ################################

        st.subheader("Estado de los servicios de Gas")

        fig = px.pie(servicios_df, names=servicios_df["Gas"].value_counts().index,
                     values=servicios_df["Gas"].value_counts())

        fig.update_layout(
            {
                "height": 600,
                "width": 600,
                "legend_title_text": "Cantidad de servicios de Gas"
            }
        )

        Gas_cols = st.columns(2)

        Gas_cols[0].plotly_chart(fig)

        sin_Gas_df = servicios_df.loc[servicios_df["Gas"] == "0"]["Gas"]

        Gas_cols[1].subheader("Centros que no cuentan con servicios de Gas")

        Gas_cols[1].dataframe(sin_Gas_df)

        ################################

        st.subheader("Estado de los servicios de teléfono")

        fig = px.pie(servicios_df, names=servicios_df["teléfono"].value_counts().index,
                     values=servicios_df["teléfono"].value_counts())

        fig.update_layout(
            {
                "height": 600,
                "width": 600,
                "legend_title_text": "Cantidad de servicios de teléfono"
            }
        )

        telefono_cols = st.columns(2)

        telefono_cols[0].plotly_chart(fig)

        sin_telefono_df = servicios_df.loc[servicios_df["teléfono"] == "0"]["teléfono"]

        telefono_cols[1].subheader("Centros que no cuentan con servicios de teléfono")

        telefono_cols[1].dataframe(sin_telefono_df)

    elif panel == "Computadoras":

        computadoras_df = get_computers_df(mongo_client)

        ##############

        st.subheader("Número de computadoras por centro")

        fig = px.histogram(computadoras_df, y="centro",
                           color_discrete_sequence=["crimson", "cornflowerblue"]).update_yaxes(
            categoryorder="total ascending")

        fig.update_layout(
            {
                "height": 600,
                "width": 1200
            }
        )

        st.plotly_chart(fig)

        ##############

        st.subheader("Número de computadoras con internet por centro")

        fig = px.histogram(computadoras_df, y="centro", color="internet",
                           color_discrete_sequence=["crimson", "cornflowerblue"]).update_yaxes(
            categoryorder="total ascending")

        fig.update_layout(
            {
                "height": 600,
                "width": 1200,
                "legend_title_text": "¿Cuenta con internet?"
            }
        )

        st.plotly_chart(fig)

        ##############

        st.subheader("Número de computadoras con tarjeteria por centro")

        fig = px.histogram(computadoras_df, y="centro", color="tarjeteria",
                           color_discrete_sequence=["crimson", "cornflowerblue"]).update_yaxes(
            categoryorder="total ascending")

        fig.update_layout(
            {
                "height": 600,
                "width": 1200,
                "legend_title_text": "¿Cuenta con tarjeteria?"
            }
        )

        st.plotly_chart(fig)

        ##############

        st.subheader("Número de computadoras con software de diseño grafico por centro")

        fig = px.histogram(computadoras_df, y="centro", color="software_diseño_grafico",
                           color_discrete_sequence=["crimson", "cornflowerblue"]).update_yaxes(
            categoryorder="total ascending")

        fig.update_layout(
            {
                "height": 600,
                "width": 1200,
                "legend_title_text": "¿Cuenta con software de diseño gráfico?"
            }
        )

        st.plotly_chart(fig)

        ##############

        st.subheader("Número de computadoras con paqueteria office por centro")

        fig = px.histogram(computadoras_df, y="centro", color="software_microsoft_office",
                           color_discrete_sequence=["crimson", "cornflowerblue"]).update_yaxes(
            categoryorder="total ascending")

        fig.update_layout(
            {
                "height": 600,
                "width": 1200,
                "legend_title_text": "¿Cuenta con paquetería office?"
            }
        )

        st.plotly_chart(fig)

        ##############

        st.subheader("Número de computadoras con mantenimiento programado por centro")

        fig = px.histogram(computadoras_df, y="centro", color="mantenimiento",
                           color_discrete_sequence=["crimson", "cornflowerblue"]).update_yaxes(
            categoryorder="total ascending")

        fig.update_layout(
            {
                "height": 600,
                "width": 1200,
                "legend_title_text": "¿Cuenta con mantenimiento programado?"
            }
        )

        st.plotly_chart(fig)

    elif panel == "Aulas":

        aulas_df = get_aulas_df(mongo_client)

        #################

        st.subheader("Distribución de aulas por uso en centro")

        fig = px.histogram(aulas_df, y="centro", color="uso", text_auto=True).update_yaxes(
            categoryorder="total ascending")

        fig.update_layout(
            {
                "height": 800,
                "width": 1600,
                "legend_title_text": "Tipo de aula"
            }
        )

        st.plotly_chart(fig)

    elif panel == "Inventario":

        inventory_df = get_inventory_quantity(diagnosticos_df)

        #################

        puertas_df = inventory_df.loc[inventory_df["elemento"] == "puertas"]

        st.subheader("Estado de las puertas por centro")

        fig = px.histogram(puertas_df, x="centro", color="estado", y="cantidad",
                           color_discrete_sequence=["crimson", "cornflowerblue"]).update_yaxes(
            categoryorder="total ascending")

        fig.update_layout(
            {
                "height": 800,
                "width": 1600,
                "legend_title_text": "Estado de las puertas"
            }
        )

        st.plotly_chart(fig)

        #################

        luminarias_df = inventory_df.loc[inventory_df["elemento"] == "luminarias"]

        st.subheader("Estado de las luminarias por centro")

        fig = px.histogram(luminarias_df, x="centro", color="estado", y="cantidad",
                           color_discrete_sequence=["crimson", "cornflowerblue"]).update_yaxes(
            categoryorder="total ascending")

        fig.update_layout(
            {
                "height": 800,
                "width": 1600,
                "legend_title_text": "Estado de las luminarias"
            }
        )

        st.plotly_chart(fig)

        #################

        ventiladores_df = inventory_df.loc[inventory_df["elemento"] == "ventiladores"]

        st.subheader("Estado de los ventiladores por centro")

        fig = px.histogram(ventiladores_df, x="centro", color="estado", y="cantidad",
                           color_discrete_sequence=["crimson", "cornflowerblue"]).update_yaxes(
            categoryorder="total ascending")

        fig.update_layout(
            {
                "height": 800,
                "width": 1600,
                "legend_title_text": "Estado de los ventiladores"
            }
        )

        st.plotly_chart(fig)

        #################

        ventiladores_df = inventory_df.loc[inventory_df["elemento"] == "ventiladores"]

        st.subheader("Estado de los ventiladores por centro")

        fig = px.histogram(ventiladores_df, x="centro", color="estado", y="cantidad",
                           color_discrete_sequence=["crimson", "cornflowerblue"]).update_yaxes(
            categoryorder="total ascending")

        fig.update_layout(
            {
                "height": 800,
                "width": 1600,
                "legend_title_text": "Estado de los ventiladores"
            }
        )

        st.plotly_chart(fig)

        #################

        estado_categorical_df = get_inventory_status(diagnosticos_df)

        #################

        st.subheader("Estado de los protectores de ventana por centro")

        protectores_df = estado_categorical_df.loc[estado_categorical_df["elemento"] == "protectores_ventana"]

        protectores_cols = st.columns(2)

        fig = px.pie(protectores_df, names="estado")

        fig.update_layout(
            {
                "height": 600,
                "width": 800,
                "legend_title_text": "Estado de los protectores de ventana"
            }
        )

        protectores_cols[0].plotly_chart(fig)

        protectores_cols[1].subheader("Centros con protectores en mal estado")

        malos_protectores_df = protectores_df.loc[protectores_df["estado"] == "Mala"]

        protectores_cols[1].dataframe(malos_protectores_df)

        #################

        st.subheader("Estado de los apagadores por centro")

        apagadores_df = estado_categorical_df.loc[estado_categorical_df["elemento"] == "apagadores"]

        apagadores_cols = st.columns(2)

        fig = px.pie(apagadores_df, names="estado")

        fig.update_layout(
            {
                "height": 600,
                "width": 800,
                "legend_title_text": "Estado de los apagadores"
            }
        )

        apagadores_cols[0].plotly_chart(fig)

        apagadores_cols[1].subheader("Centros conapagadores en mal estado")

        malos_apagadores_df = apagadores_df.loc[apagadores_df["estado"] == "Mala"]

        apagadores_cols[1].dataframe(malos_apagadores_df)

        #################

        st.subheader("Estado de los pisos por centro")

        pisos_df = estado_categorical_df.loc[estado_categorical_df["elemento"] == "piso"]

        pisos_cols = st.columns(2)

        fig = px.pie(pisos_df, names="estado")

        fig.update_layout(
            {
                "height": 600,
                "width": 800,
                "legend_title_text": "Estado de los pisos"
            }
        )

        pisos_cols[0].plotly_chart(fig)

        pisos_cols[1].subheader("Centros con pisos en mal estado")

        malos_pisos_df = pisos_df.loc[pisos_df["estado"] == "Mala"]

        pisos_cols[1].dataframe(malos_pisos_df)

        #################

        st.subheader("Estado de la pintura por centro")

        pintura_df = estado_categorical_df.loc[estado_categorical_df["elemento"] == "pintura"]

        pintura_cols = st.columns(2)

        fig = px.pie(pintura_df, names="estado")

        fig.update_layout(
            {
                "height": 600,
                "width": 800,
                "legend_title_text": "Estado de la pintura"
            }
        )

        pintura_cols[0].plotly_chart(fig)

        pintura_cols[1].subheader("Centros con pintura en mal estado")

        malos_pintura_df = pintura_df.loc[pintura_df["estado"] == "Mala"]

        pintura_cols[1].dataframe(malos_pintura_df)

        #################

        st.subheader("Estado de las persianas por centro")

        persianas_df = estado_categorical_df.loc[estado_categorical_df["elemento"] == "persianas"]

        persianas_cols = st.columns(2)

        fig = px.pie(persianas_df, names="estado")

        fig.update_layout(
            {
                "height": 600,
                "width": 800,
                "legend_title_text": "Estado de las persianas"
            }
        )

        persianas_cols[0].plotly_chart(fig)

        persianas_cols[1].subheader("Centros conpersianas en mal estado")

        malos_persianas_df = persianas_df.loc[persianas_df["estado"] == "Mala"]

        persianas_cols[1].dataframe(malos_persianas_df)

        #################

        st.subheader("Estado de los techos por centro")

        techos_df = estado_categorical_df.loc[estado_categorical_df["elemento"] == "techos"]

        techos_cols = st.columns(2)

        fig = px.pie(techos_df, names="estado")

        fig.update_layout(
            {
                "height": 600,
                "width": 800,
                "legend_title_text": "Estado de los techos"
            }
        )

        techos_cols[0].plotly_chart(fig)

        techos_cols[1].subheader("Centros con techos en mal estado")

        malos_techos_df = techos_df.loc[techos_df["estado"] == "Mala"]

        techos_cols[1].dataframe(malos_techos_df)

        #################

        st.subheader("Estado de los muros por centro")

        muros_df = estado_categorical_df.loc[estado_categorical_df["elemento"] == "muros"]

        muros_cols = st.columns(2)

        fig = px.pie(muros_df, names="estado")

        fig.update_layout(
            {
                "height": 600,
                "width": 800,
                "legend_title_text": "Estado de los muros"
            }
        )

        muros_cols[0].plotly_chart(fig)

        muros_cols[1].subheader("Centros con muros en mal estado")

        malos_muros_df = muros_df.loc[muros_df["estado"] == "Mala"]

        muros_cols[1].dataframe(malos_muros_df)

        #################

        st.subheader("Estado de la malla de acero por centro")

        malla_acero_df = estado_categorical_df.loc[estado_categorical_df["elemento"] == "malla_acero"]

        malla_acero_cols = st.columns(2)

        fig = px.pie(malla_acero_df, names="estado")

        fig.update_layout(
            {
                "height": 600,
                "width": 800,
                "legend_title_text": "Estado de la malla de acero"
            }
        )

        malla_acero_cols[0].plotly_chart(fig)

        malla_acero_cols[1].subheader("Centros con malla_acero en mal estado")

        malos_malla_acero_df = malla_acero_df.loc[malla_acero_df["estado"] == "Mala"]

        malla_acero_cols[1].dataframe(malos_malla_acero_df)

        #################

        st.subheader("Estado de la barda perimetral por centro")

        barda_perimetral_df = estado_categorical_df.loc[estado_categorical_df["elemento"] == "barda_perimetral"]

        barda_perimetral_cols = st.columns(2)

        fig = px.pie(barda_perimetral_df, names="estado")

        fig.update_layout(
            {
                "height": 600,
                "width": 800,
                "legend_title_text": "Estado de la barda perimetral"
            }
        )

        barda_perimetral_cols[0].plotly_chart(fig)

        barda_perimetral_cols[1].subheader("Centros con barda_perimetral en mal estado")

        malos_barda_perimetral_df = barda_perimetral_df.loc[barda_perimetral_df["estado"] == "Mala"]

        barda_perimetral_cols[1].dataframe(malos_barda_perimetral_df)
    elif panel == "Matriz":
        components.iframe("https://app.powerbi.com/view?r=eyJrIjoiYzM1MDNiMjItYTBkMS00OWQyLTkwN2EtMDllMjVlMjI3ZmE0IiwidCI6IjE4MjhmYWJhLTg4ZmQtNDk5Zi1hZGRlLWQwZTBlNjg2Njc1NiJ9",
                          height=700, width=1200)

button_map = {
    "principal" : {
        "nombre" : "Indicadores Principales",
        "funcion" : button_one
    },
    "gabinete" : {
        "nombre" : "Indicadores de Gabinete",
        "funcion" : button_two
    },
    "infancia" : {
        "nombre" : "Primera Infancia",
        "funcion" : button_three
    },
    "checs" : {
        "nombre" : "Sistema CHECS",
        "funcion" : button_four
    },
    "pobreza" : {
        "nombre" : "Algoritmo Pobreza",
        "funcion" : button_five
    },
    "mapa" : {
        "nombre" : "Ficha áreas prioritarias",
        "funcion" : button_six
    },
    "map2" : {
        "nombre" : "Mapas de Distritos Electorales",
        "funcion" : button_seven
    },
    "tickets" : {
        "nombre" : "Sistema de tickets",
        "funcion" : button_tickets
    }
}

def draw_buttons():

    if "master" in st.session_state.tags:
        mapped_tags = {button_map[tag]["nombre"] : tag for tag in list(button_map.keys())}
    else:
        mapped_tags = {button_map[tag]["nombre"] : tag for tag in st.session_state.tags}

    radio = st.sidebar.radio(label="Seleccione la visualizacion", options = mapped_tags)

    button_map[mapped_tags[radio]]["funcion"]()