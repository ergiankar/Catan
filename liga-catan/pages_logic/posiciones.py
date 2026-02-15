import streamlit as st
import pandas as pd
import os
import json
from datetime import datetime

from components.reparto_board import reparto_board_widget, reset_reparto_board_state

POSITIONS_FILE = "posiciones.csv"


def _ensure_positions_file():
    if not os.path.exists(POSITIONS_FILE):
        pd.DataFrame(columns=["player", "building", "data", "date", "game_id"]).to_csv(POSITIONS_FILE, index=False)


def append_position_row(player: str, building: str, data: dict, date: str, game_id: str):
    _ensure_positions_file()
    df = pd.read_csv(POSITIONS_FILE)
    row = {
        "player": player,
        "building": building,
        "data": json.dumps(data, ensure_ascii=False),
        "date": date,
        "game_id": game_id,
    }
    df2 = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    df2.to_csv(POSITIONS_FILE, index=False)


def show_asignar_posiciones():
    st.title("📍 Partida → Asignar posiciones")

    # 1) Validar que existe partida en sesión
    if "current_game" not in st.session_state:
        st.warning("No hay partida en sesión. Ve primero a **PARTIDA → REGISTRAR JUGADORES**.")
        return

    game = st.session_state.current_game
    players = [p["player"] for p in game["players"]]
    game_id = game.get("game_id", "unknown")
    date = game.get("date", str(datetime.now().date()))

    # Estado local de la pantalla
    st.session_state.setdefault("pos_selected_player", None)
    st.session_state.setdefault("pos_step", "select")  # select | board | ask_next
    st.session_state.setdefault("pos_done_players", set())
    st.session_state.setdefault("pos_current_player_count", 0)  # cuántos registros lleva ese jugador

    # Calcula jugadores pendientes (en sesión)
    pending = [p for p in players if p not in st.session_state.pos_done_players]

    if not pending:
        st.success("✅ Todos los jugadores han registrado posiciones.")
        st.info("Si quieres, puedes seguir registrando más (repeticiones) eligiendo un jugador manualmente.")
        pending = players[:]  # permitir elegir cualquiera

    # 2) Selección de jugador
    if st.session_state.pos_step == "select":
        st.subheader("Selecciona jugador")

        selected = st.selectbox(
            "Jugador",
            options=pending,
            index=0,
            key="pos_player_selectbox",
        )

        if st.button("➡️ Empezar", type="primary"):
            st.session_state.pos_selected_player = selected
            st.session_state.pos_step = "board"
            st.session_state.pos_current_player_count = 0
            reset_reparto_board_state("pos_board")
            st.rerun()

    # 3) Tablero para ese jugador
    if st.session_state.pos_step == "board":
        player = st.session_state.pos_selected_player
        st.subheader(f"Registrando para: **{player}**")

        board_data = reparto_board_widget("pos_board")

        st.divider()
        c1, c2 = st.columns([2, 1])

        with c2:
            st.caption("Acciones")
            save = st.button("💾 Guardar posición", type="primary", use_container_width=True)
            cancel = st.button("Cancelar", use_container_width=True)

        if cancel:
            st.session_state.pos_step = "select"
            st.session_state.pos_selected_player = None
            st.rerun()

        if save:
            # Validación mínima
            if board_data["junction"] not in ("Poblado", "Ciudad"):
                st.error("Selecciona primero **Poblado/Ciudad** en la unión (punto negro).")
                return

            # Al menos 1 hex con número+recurso (para que tenga sentido)
            hexes = board_data["hexes"]
            any_ready = any((v["number"] is not None and v["resource"] is not None) for v in hexes.values())
            if not any_ready:
                st.error("Configura al menos 1 hexágono (número + recurso).")
                return

            append_position_row(
                player=player,
                building=board_data["junction"],
                data=board_data,
                date=date,
                game_id=game_id,
            )

            st.session_state.pos_current_player_count += 1
            st.session_state.pos_step = "ask_next"
            st.rerun()

    # 4) Pregunta: ¿otro para mismo jugador o siguiente?
    if st.session_state.pos_step == "ask_next":
        player = st.session_state.pos_selected_player
        count = st.session_state.pos_current_player_count

        st.success(f"✅ Guardado correctamente para **{player}** (registros: {count}).")
        st.write("¿Quieres registrar otro **Poblado/Ciudad** para el mismo jugador?")

        c1, c2 = st.columns(2)
        with c1:
            if st.button("✅ Sí, otro más", type="primary", use_container_width=True):
                reset_reparto_board_state("pos_board")
                st.session_state.pos_step = "board"
                st.rerun()

        with c2:
            if st.button("➡️ No, siguiente jugador", use_container_width=True):
                # marcamos este jugador como “ya hizo al menos uno”
                st.session_state.pos_done_players.add(player)
                st.session_state.pos_selected_player = None
                st.session_state.pos_step = "select"
                st.rerun()

    st.divider()
    st.caption("Guardado en posiciones.csv (para usarlo luego en DADOS).")