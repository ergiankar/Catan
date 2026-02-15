import streamlit as st

st.set_page_config(page_title="Reparto", page_icon="🃏", layout="wide")

from components.reparto_board import render_reparto_cartas

render_reparto_cartas()