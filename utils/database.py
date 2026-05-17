import pandas as pd
import pymongo
import streamlit as st
from PIL import Image
import warnings
warnings.filterwarnings('ignore')

from plotly.subplots import make_subplots
import plotly.graph_objects as go
import plotly.express as px

from utils.tickets.months import months

@st.cache(allow_output_mutation=True)
def get_mongo_client(config):
    """Get the mongo client and store it in cache.

        Params
        ------
        config : Config
            Configuration object containing email details.
        
        Returns
        -------
        client
            The mongo client connected to the database.
        """
    db_mongo = config.get_config()['db_mongo']
    user = db_mongo["user"]
    password = db_mongo["password"]
    cluster = db_mongo["cluster"]
    client = pymongo.MongoClient(
        f"mongodb+srv://{user}:{password}@{cluster}/?retryWrites=true&w=majority"
    )
    return client

def get_mongo_client_debug(config):
    """Get the mongo client.

        Params
        ------
        config : Config
            Configuration object containing email details.
        
        Returns
        -------
        client
            The mongo client connected to the database.
        """
    db_mongo = config.get_config()['db_mongo']
    user = db_mongo["user"]
    password = db_mongo["password"]
    cluster = db_mongo["cluster"]
    client = pymongo.MongoClient(
        f"mongodb+srv://{user}:{password}@{cluster}/?retryWrites=true&w=majority"
    )
    return client

def create_dataframe_from_cursor(cursor):
    """Transform the cursor from mongo into a dataframe

        Params
        ------
        cursor : cursor
            Cursor pointing to a mongo collection.
        
        Returns
        -------
        df
            The dataframe made from the mongo cursor.
        """
    df = None
    for document in cursor:
        if df is not None:
            df = df.append(document, ignore_index=True)
        else:
            df = pd.DataFrame(document, index=[0])
    df.drop("_id", axis=1, inplace=True)
    return df

def get_centros_names(cursor):
    return [document["centro"] for document in cursor]

def get_centro_direccion(selected_center, locations_collection):
    direccion_cursor = locations_collection.find({
                                                    "centro" : selected_center
                                                })

    return direccion_cursor[0]

def update_centro_direccion(direcciones_collection, selected_center, updated_directions_dict):
    direcciones_collection.update_one(
        {
            "centro" : selected_center
        },
        {
            "$set" : {
                    "municipio" : updated_directions_dict["municipio"],
                    "calle" : updated_directions_dict["calle"],
                    "entre_calles" : updated_directions_dict["entre_calles"],
                    "colonia" : updated_directions_dict["colonia"],
                    "CP" : updated_directions_dict["CP"]
            }
        }
    )

# image upload and save to file
@st.cache
def load_image(imagen):
    img = Image.open(imagen)
    return img

def completar_centro(data_dict, collection, centro_id):
    collection.update_one(
        {
            "_id" : centro_id
        },
        {
            "$set" : data_dict
        }
    )

def change_to_categorical(diagnosticos_dataframe, rh_keys):

    categorical_df = pd.DataFrame(columns = ["centro","rol"])

    rh_df = diagnosticos_dataframe[rh_keys]
    rh_df = rh_df.set_index(diagnosticos_dataframe["centro"])
    rh_df = rh_df.loc[~rh_df["administrador"].isnull()]

    for row in rh_df.iterrows():
        for rh in rh_keys:
            categorical_df = categorical_df.append(
                {
                    "centro" : row[0], 
                    "rol" : rh, 
                    "cantidad" : row[1][rh]
                }, 
                ignore_index=True)
    
    return categorical_df

def create_month_column(dataframe):
    dataframe["mes"] = dataframe["fecha"].map(lambda fecha: fecha[3:5]).map(months)
    return dataframe

def create_summary_graph(dataframe):
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=("Reportes por mes","Reportes por error","Reportes por status","Reportes por nivel"),
        shared_yaxes=True
    )

    color_dict = {subsecretaria[0] : px.colors.qualitative.Light24[i] for i, subsecretaria in enumerate(dataframe["direccion"].value_counts().items())}

    for subsecretaria, _ in dataframe["direccion"].value_counts().items():
        fig.add_trace(go.Histogram(x=dataframe.loc[dataframe["direccion"] == subsecretaria]["mes"], name=subsecretaria, legendgroup=subsecretaria, marker_color=color_dict[subsecretaria]), row=1, col=1)
        fig.add_trace(go.Histogram(x=dataframe.loc[dataframe["direccion"] == subsecretaria]["error"], name=subsecretaria, legendgroup=subsecretaria, marker_color=color_dict[subsecretaria], showlegend=False), row=1, col=2)
        fig.add_trace(go.Histogram(x=dataframe.loc[dataframe["direccion"] == subsecretaria]["status"], name=subsecretaria, legendgroup=subsecretaria, marker_color=color_dict[subsecretaria], showlegend=False), row=2, col=1)
        fig.add_trace(go.Histogram(x=dataframe.loc[dataframe["direccion"] == subsecretaria]["nivel"], name=subsecretaria, legendgroup=subsecretaria, marker_color=color_dict[subsecretaria], showlegend=False), row=2, col=2)

    fig.update_layout(
        {
            "width" : 1800,
            "height" : 1400
        },
        barmode="stack"
    )

    return fig

def generate_center_graphs(tickets_df, graph_cols):

    fig_size_dict = {
        "height" : 400,
        "width" : 800
    }

    monthly_reports = px.histogram(tickets_df, x="mes", color="status")

    error_reports = px.histogram(tickets_df, x="mes", color="error")

    status_reports = px.pie(tickets_df, values=tickets_df["status"].value_counts().values, names=tickets_df["status"].value_counts().index)

    nivel_reports = px.pie(tickets_df, values=tickets_df["nivel"].value_counts().values, names=tickets_df["nivel"].value_counts().index)

    monthly_reports.update_layout(fig_size_dict)

    error_reports.update_layout(fig_size_dict)

    status_reports.update_layout(fig_size_dict)

    nivel_reports.update_layout(fig_size_dict)

    return [monthly_reports, status_reports, error_reports, nivel_reports]

def load_ticket_database(config):
    client = get_mongo_client(config)
    database = client.tickets_database
    collection = database.reports
    cursor = collection.find({})

    tickets_df = create_dataframe_from_cursor(cursor)
    tickets_df = create_month_column(tickets_df)
    tickets_df = tickets_df.loc[tickets_df["direccion"] != ""]

    return tickets_df