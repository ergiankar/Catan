import streamlit as st
import pandas as pd
import os
import uuid
from datetime import datetime

FILE_NAME = "matches.csv"
MAX_PLAYERS = 6


# ---------- Helpers ----------
def points_for_position(pos: int) -> int:
    return 3 if pos == 1 else 2 if pos == 2 else 1 if pos == 3 else 0


def load_matches():
    if not os.path.exists(FILE_NAME):
        return pd.DataFrame(columns=["match_id", "date", "player", "position", "points"])

    df = pd.read_csv(FILE_NAME)

    # Compatibilidad con versiones antiguas
    if "match_id" not in df.columns:
        df["match_id"] = [f"legacy_{i}" for i in range(len(df))]

    if "date" not in df.columns:
        df["date"] = str(datetime.now().date())

    return df


def save_match(rows):
    df = load_matches()
    df = pd.concat([df, pd.DataFrame(rows)], ignore_index=True)
    df.to_csv(FILE_NAME, index=False)


# ---------- Pantalla ----------
st.title("📋 Registro de Partidas")

with st.form("match_form"):
    st.subheader("➕ Añadir partida")

    date = st.date_input("Fecha", value=datetime.now().date())

    players = []
    positions = []

    for i in range(1, MAX_PLAYERS + 1):
        col1, col2 = st.columns([3, 1])
        with col1:
            name = st.text_input(f"Jugador {i}", key=f"player_{i}")
        with col2:
            pos = st.number_input(
                f"Pos {i}",
                min_value=1,
                max_value=MAX_PLAYERS,
                step=1,
                key=f"pos_{i}"
            )

        players.append(name.strip())
        positions.append(pos)

    submitted = st.form_submit_button("Guardar partida")

if submitted:
    entries = [(players[i], positions[i]) for i in range(MAX_PLAYERS) if players[i]]

    if len(entries) < 2:
        st.error("Debe haber al menos 2 jugadores.")
    else:
        used_positions = [pos for _, pos in entries]
        if len(set(used_positions)) != len(used_positions):
            st.error("No puede haber posiciones repetidas.")
        else:
            match_id = str(uuid.uuid4())[:8]
            rows = []

            for player, pos in entries:
                rows.append({
                    "match_id": match_id,
                    "date": str(date),
                    "player": player,
                    "position": pos,
                    "points": points_for_position(pos)
                })

            save_match(rows)
            st.success("Partida guardada correctamente ✅")


# ---------- Clasificación ----------
st.divider()
st.subheader("🏆 Clasificación")

df = load_matches()

if df.empty:
    st.write("No hay partidas registradas.")
else:
    ranking = (
        df.groupby("player")
        .agg(
            total_points=("points", "sum"),
            matches=("match_id", "nunique"),
            wins=("position", lambda x: (x == 1).sum()),
            podiums=("position", lambda x: (x <= 3).sum()),
        )
        .sort_values(by=["total_points", "wins"], ascending=False)
        .reset_index()
    )

    st.dataframe(ranking, hide_index=True)