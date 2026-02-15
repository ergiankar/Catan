import streamlit as st
import pandas as pd
import os
import uuid
from datetime import datetime

PLAYERS_FILE = "players.csv"
MAX_PLAYERS = 6

# Colores: nombre -> hex
COLOR_OPTIONS = {
    "Rojo": "#d9534f",
    "Azul": "#0275d8",
    "Amarillo": "#f0ad4e",
    "Verde": "#5cb85c",
    "Morado": "#6f42c1",
    "Blanco": "#f7f7f7",
}

COLOR_NAMES = list(COLOR_OPTIONS.keys())


def _ensure_players_file():
    if not os.path.exists(PLAYERS_FILE):
        pd.DataFrame(columns=["player", "created_at"]).to_csv(PLAYERS_FILE, index=False)


def load_players() -> pd.DataFrame:
    _ensure_players_file()
    df = pd.read_csv(PLAYERS_FILE)
    df["player"] = df["player"].astype(str)
    return df


def save_new_players(new_names: list[str]) -> None:
    """Inserta en players.csv los que no existan (case-insensitive)."""
    if not new_names:
        return

    df = load_players()
    existing = set(df["player"].str.strip().str.lower().tolist())

    now = datetime.now().isoformat(timespec="seconds")
    rows = []
    for name in new_names:
        n = name.strip()
        if not n:
            continue
        if n.lower() not in existing:
            rows.append({"player": n, "created_at": now})
            existing.add(n.lower())

    if rows:
        df2 = pd.concat([df, pd.DataFrame(rows)], ignore_index=True)
        df2.to_csv(PLAYERS_FILE, index=False)


def color_bar(label: str, hex_color: str, key: str):
    """Selector de color tipo 'barra' (compacto). Devuelve label seleccionado."""
    # Usamos un selectbox, pero lo “pintamos” con CSS y lo estrechamos.
    # Streamlit no permite selectores de color 100% custom sin componentes externos.
    # Esto es un término medio: compacto + previsualización.
    st.markdown(
        f"""
        <div style="display:flex; align-items:center; gap:10px;">
          <div style="width:26px; height:18px; border-radius:4px; border:1px solid #999; background:{hex_color};"></div>
          <div style="font-size:0.9rem; color:#666;">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

def color_swatches(key: str, default: str = "Rojo") -> str:
    if key not in st.session_state:
        st.session_state[key] = default

    current = st.session_state[key]

    st.markdown(
        """
        <style>
        /* Botones cuadrados */
        div[data-testid="stButton"] > button {
            padding: 0 !important;
            min-height: 26px !important;
            height: 26px !important;
            min-width: 34px !important;
            width: 34px !important;
            border-radius: 7px !important;
            border: 1px solid #bbb !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(len(COLOR_NAMES), gap="small")
    for idx, name in enumerate(COLOR_NAMES):
        hex_color = COLOR_OPTIONS[name]
        is_selected = (name == current)

        with cols[idx]:
            if st.button(" ", key=f"{key}_{name}"):
                st.session_state[key] = name
                current = name

            # Foco fuerte en el seleccionado
            outline = "3px solid #111" if is_selected else "1px solid #999"
            glow = "0 0 0 4px rgba(0,0,0,0.15), 0 0 10px rgba(0,0,0,0.25)" if is_selected else "none"
            scale = "scale(1.08)" if is_selected else "scale(1.0)"

            st.markdown(
                f"""
                <div style="
                    width:34px;height:26px;
                    border-radius:7px;
                    border:{outline};
                    background:{hex_color};
                    margin-top:-40px;
                    box-shadow:{glow};
                    transform:{scale};
                    pointer-events:none;">
                </div>
                """,
                unsafe_allow_html=True,
            )

    return current

def show_registrar_jugadores():
    st.title("👥 Partida → Registrar jugadores")

    st.markdown(
        """
**Se avecina tormenta…**  
Los mercaderes murmuran, los caminos se cierran y las cartas se barajan.  
Elige la fecha y convoca a tus colonos: hoy se decide quién dominará Catan.
"""
    )

    players_df = load_players()
    existing_players = sorted(players_df["player"].dropna().unique().tolist(), key=lambda x: x.lower())

    # ---- Estado de configuración previa (Aceptar) ----
    st.session_state.setdefault("setup_confirmed", False)
    st.session_state.setdefault("setup_date", datetime.now().date())
    st.session_state.setdefault("setup_num_players", 4)

    # ---- Paso 1: Configurar partida + botón Aceptar ----
    c1, c2, c3 = st.columns([2, 2, 1])
    with c1:
        date = st.date_input("📅 Fecha de la partida", value=st.session_state.setup_date, key="setup_date_input")
    with c2:
        num_players = st.selectbox(
            "👥 Número de jugadores",
            options=list(range(2, MAX_PLAYERS + 1)),
            index=list(range(2, MAX_PLAYERS + 1)).index(st.session_state.setup_num_players)
            if st.session_state.setup_num_players in range(2, MAX_PLAYERS + 1)
            else 2,
            key="setup_num_players_input",
        )
    with c3:
        st.write("")  # alineación
        accepted = st.button("✅ Aceptar", use_container_width=True)

    if accepted:
        st.session_state.setup_confirmed = True
        st.session_state.setup_date = date
        st.session_state.setup_num_players = int(num_players)

        # reset de posibles inputs de jugadores previos (para evitar “fantasmas”)
        #st.session_state.pop("register_players_submitted", None)

    # ---- Paso 2: Formulario Jugadores (solo si Aceptar) ----
    if not st.session_state.setup_confirmed:
        st.info("Configura la fecha y el número de jugadores y pulsa **Aceptar** para continuar.")
        return

    st.divider()


    # Bloque "azul" SOLO aquí
    with st.container(border=True):
        st.subheader("Jugadores")

        chosen_players: list[str] = []
        chosen_colors: list[str] = []

        for i in range(st.session_state.setup_num_players):
            st.markdown(f"### Jugador {i+1}")
            left, right = st.columns([3, 1])

            # --- Nombre / existente ---
            with left:
                mode = st.radio(
                    "Seleccionar / Nuevo",
                    ["Existente", "Nuevo"],
                    horizontal=True,
                    key=f"mode_{i}",
                )

                if mode == "Existente":
                    if existing_players:
                        p = st.selectbox("Jugador", options=existing_players, key=f"existing_{i}")
                    else:
                        st.info("Aún no hay jugadores guardados. Crea uno nuevo.")
                        p = ""
                    chosen_players.append(p.strip())
                else:
                    p = st.text_input("Nombre del jugador", key=f"new_{i}", placeholder="Ej: Jean")
                    chosen_players.append(p.strip())

            # --- Color swatches (actualiza en vivo) ---
            with right:
                st.caption("Color")
                color_key = f"color_{i}"
                current_color_name = color_swatches(color_key, default="Rojo")
                chosen_colors.append(current_color_name)

            st.write("")

        # ✅ Botón una sola vez (fuera del for) + key única
        st.divider()
        b1, b2, b3 = st.columns([6, 2, 2])
        with b3:
            submitted = st.button(
                "💾 Guardar",
                key="save_players",
                use_container_width=True,
                type="primary",
            )

        if not submitted:
            return

        # ---------- Validaciones ----------
        if any(not p for p in chosen_players):
            st.error("Hay jugadores vacíos. Rellena todos los nombres o selecciona un jugador existente.")
            return

        lower_names = [p.lower() for p in chosen_players]
        if len(set(lower_names)) != len(lower_names):
            st.error("No puedes repetir el mismo jugador en la misma partida.")
            return

        if len(set(chosen_colors)) != len(chosen_colors):
            st.error("No puedes repetir color en la misma partida.")
            return

        # ---------- Persistencia SOLO en players.csv ----------
        save_new_players(chosen_players)

        # ---------- Partida en sesión ----------
        game_id = str(uuid.uuid4())[:8]
        game = {
            "game_id": game_id,
            "date": str(st.session_state.setup_date),
            "players": [{"player": p, "color": c} for p, c in zip(chosen_players, chosen_colors)],
            "positions": {},
            "points": {},
        }
        st.session_state.current_game = game

        st.success(f"✅ Jugadores guardados. Partida en curso (ID: {game_id}) creada en sesión.")
        st.info("Ahora ve a **PARTIDA → ASIGNAR POSICIONES**.")