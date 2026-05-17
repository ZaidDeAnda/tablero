import pandas as pd

import streamlit as st

from utils.database import get_mongo_client, create_dataframe_from_cursor


def check_password():
    user_dict = {
        "zaid" : {
            "password" : "zaid",
            "tags" : ["mapa", "map2", "tickets"],
            "ticket" : "Dirección Jurídica"
        },
        "leslie" : {
            "password" : "leslie",
            "tags" : ["principal", "gabinete","infancia", "pobreza", "checs","tickets"]
        },

        "Martha.herrera": {
            "password": "marthaherrera",
            "tags": ["principal", "gabinete", "infancia", "pobreza", "checs"]

        }
    }
    """Returns `True` if the user had a correct password."""

    def password_entered():
        """Checks whether a password entered by the user is correct."""
        if st.session_state["username"] in user_dict and st.session_state["password"] == user_dict[st.session_state["username"]]["password"]:
            # st.runtime.legacy_caching.clear_cache()
            st.session_state["password_correct"] = True
            st.session_state["tags"] = user_dict[
                st.session_state["username"]]["tags"]
            if "ticket" in user_dict[st.session_state["username"]].keys():
                st.session_state["ticket"] = user_dict[st.session_state["username"]]["ticket"] 
            st.session_state["username"] = st.session_state["username"]
            del st.session_state["password"]
        else:
            st.session_state["password_correct"] = False

    sb1 = st.sidebar.empty()
    sb2 = st.sidebar.empty()
    sb3 = st.sidebar.empty()

    if "password_correct" not in st.session_state:
        # First run, show inputs for username + password.
        sb1.text_input("Correo", key="username")
        sb2.text_input("Contraseña",
                       type="password",
                       on_change=password_entered,
                       key="password")
        return False
    elif not st.session_state["password_correct"]:
        # Password not correct, show input + error.
        sb1.text_input("Correo", key="username")
        sb2.text_input("Contraseña",
                       type="password",
                       on_change=password_entered,
                       key="password")
        sb3.error("😕 Usuario desconocido o contraseña errónea")
        return False
    else:
        # Password correct.
        sb3.success("Datos ingresados correctamente")
        return True


@st.cache
def get_user():
    return st.session_state["username"]
