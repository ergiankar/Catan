import streamlit as st

from pages_logic.registro import show_registrar_jugadores
from pages_logic.posiciones import show_asignar_posiciones
from pages_logic.dados import show_dados
from pages_logic.clasificacion import show_clasificacion
from pages_logic.inicio import show_inicio
from pages_logic.ayuda import show_ayuda
from pages_logic.podio import show_podio

st.set_page_config(page_title="Liga Catan", page_icon="🏆", layout="wide")

st.sidebar.title("📌 Menú")

main = st.sidebar.radio(
    "Sección",
    ["INICIO", "CLASIFICACION", "AYUDA", "PARTIDA"],
    index=0
)

# Submenú solo si PARTIDA
sub = None
if main == "PARTIDA":
    st.sidebar.markdown("### PARTIDA")
    sub = st.sidebar.radio(
        "Opciones",
        ["REGISTRAR JUGADORES", "ASIGNAR POSICIONES", "DADOS", "PODIO"],
        index=0
    )

# Router
if main == "INICIO":
    show_inicio()
elif main == "CLASIFICACION":
    show_clasificacion()
elif main == "AYUDA":
    show_ayuda()
elif main == "PARTIDA":
    if sub == "REGISTRAR JUGADORES":
        show_registrar_jugadores()
    elif sub == "ASIGNAR POSICIONES":
        show_asignar_posiciones()
    elif sub == "DADOS":
        show_dados()
    elif sub == "PODIO":
        show_podio()