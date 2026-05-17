import streamlit as st
import matplotlib

from utils.buttons import draw_buttons
from utils.authentication import check_password

matplotlib.use('Qt5Agg')

st.set_page_config(
    page_title="Tablero de indicadores SII ",
    page_icon="⭐",
    layout="wide",
)

st.markdown(
    """
<style>
.sidebar .sidebar-content {
    background-image: linear-gradient(#2e7bcf,#2e7bcf);
    color: white;
}
</style>
""",
    unsafe_allow_html=True,
)

st.title("Tablero de indicadores SII")
st.header("Secretaría de igualdad e inclusión")

pass_space = st.empty()
log_space = st.empty()

if check_password():

    draw_buttons()