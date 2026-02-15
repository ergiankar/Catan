import streamlit as st
import pandas as pd
import os
import json
import time
import streamlit.components.v1 as components
from collections import defaultdict
import base64


POSITIONS_FILE = "posiciones.csv"

RESOURCE_EMOJI = {
    "Piedra": "🪨",
    "Ladrillos": "🧱",
    "Ovejas": "🐑",
    "Madera": "🌲",
    "Trigo": "🌾",
    "Moneda": "🪙",
    "Papel": "📜",
    "Tela": "🧵",
}

def play_mp3(path: str):
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()

    components.html(
        f"""
        <audio autoplay>
          <source src="data:audio/mpeg;base64,{b64}" type="audio/mpeg">
        </audio>
        """,
        height=0,
    )

def _load_positions() -> pd.DataFrame:
    if not os.path.exists(POSITIONS_FILE):
        return pd.DataFrame(columns=["player", "building", "data"])
    df = pd.read_csv(POSITIONS_FILE)
    for col in ["player", "building", "data"]:
        if col not in df.columns:
            df[col] = ""
    return df


def _normalize_building(b: str) -> str:
    b = (b or "").strip().lower()
    if b in ("ciudad", "castle", "castillo"):
        return "Ciudad"
    return "Poblado"

def catan_effect():
    st.markdown(
        """
        <div style="text-align:center; margin-top:20px;">
            <div style="
                font-size:80px;
                animation: explode 0.8s ease-out;
            ">
                ⚔️🔥🏰
            </div>
        </div>

        <style>
        @keyframes explode {
            0% { transform: scale(0.3); opacity:0; }
            40% { transform: scale(1.3); opacity:1; }
            70% { transform: scale(1.1); }
            100% { transform: scale(1); }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

def _payout_for(building: str, resource: str) -> dict:
    res = (resource or "").strip()
    cards = defaultdict(int)
    extras = defaultdict(int)

    if building == "Poblado":
        cards[res] += 1
        return {"cards": dict(cards), "extras": dict(extras)}

    # Ciudad/Castillo
    if res in ("Trigo", "Ladrillos"):
        cards[res] += 2
    else:
        cards[res] += 1

    if res == "Piedra":
        extras["Moneda"] += 1
    elif res == "Madera":
        extras["Papel"] += 1
    elif res == "Ovejas":
        extras["Tela"] += 1

    return {"cards": dict(cards), "extras": dict(extras)}


def _beep():
    # Nota: algunos navegadores bloquean autoplay si no fue "user gesture".
    # Como el temporizador se inicia con un click, suele funcionar.
    components.html(
        """
        <audio autoplay>
          <source src="https://www.soundjay.com/buttons/sounds/beep-07.mp3" type="audio/mpeg">
        </audio>
        """,
        height=0,
    )
def _beep_button():
    components.html(
        """
        <button onclick="(function(){
          const a = new Audio('https://www.soundjay.com/buttons/sounds/beep-07.mp3');
          a.play();
        })()" style="
          padding:10px 14px;border-radius:10px;border:1px solid #ccc;
          background:#fff; cursor:pointer; font-weight:700;">
          🔊 Reproducir sonido
        </button>
        """,
        height=60,
    )
def play_mp3(path: str):
    """Reproduce un mp3 local con autoplay (sin controles)."""
    try:
        with open(path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()

        components.html(
            f"""
            <audio autoplay>
              <source src="data:audio/mpeg;base64,{b64}" type="audio/mpeg">
            </audio>
            """,
            height=0,
        )
    except Exception as e:
        st.warning(f"No pude reproducir el audio: {e}")


def catan_effect():
    """Efecto visual temático al acabar el temporizador."""
    st.markdown(
        """
        <div style="text-align:center; margin-top:18px;">
            <div style="font-size:80px; animation: explode 0.8s ease-out;">
                ⚔️🔥🏰
            </div>
        </div>

        <style>
        @keyframes explode {
            0% { transform: scale(0.3); opacity:0; }
            40% { transform: scale(1.3); opacity:1; }
            70% { transform: scale(1.1); }
            100% { transform: scale(1); }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
def robber_animation():
    components.html(
        """
        <div id="robber-container">
            <div id="robber">🕵️‍♂️💰</div>
        </div>

        <style>
        #robber-container {
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            pointer-events: none;
            z-index: 9999;
        }

        #robber {
            position: absolute;
            top: 50%;
            left: -100px;
            font-size: 100px;
            animation: run 3s linear forwards;
        }

        @keyframes run {
            0% { left: -120px; transform: translateY(-50%) scaleX(1); }
            50% { transform: translateY(-50%) scaleX(1.2); }
            100% { left: 110vw; transform: translateY(-50%) scaleX(1); }
        }
        </style>
        """,
        height=150  # 👈 MUY IMPORTANTE (no 0)
    )

def show_dados():
    st.title("🎲 Partida → Dados")

    df = _load_positions()
    if df.empty:
        st.warning("Aún no hay datos en posiciones.csv. Ve a **PARTIDA → ASIGNAR POSICIONES** y guarda posiciones.")
        return

    # Estado
    st.session_state.setdefault("timer_running", False)

    # Placeholder para ocultar/mostrar la parte de abajo
    result_block = st.empty()

    # ---------------- Temporizador ----------------
    st.subheader("⏱️ Temporizador")
    st.caption("Pulsa para iniciar una cuenta atrás (por ahora fija a 10 segundos).")

    if st.button("🚨 Iniciar temporizador (10s)", type="primary", use_container_width=True, key="timer_start_10s"):
        st.session_state.timer_running = True
        st.rerun()  # oculta la parte de abajo inmediatamente

    if st.session_state.timer_running:
        # Ocultar resultados durante el timer
        result_block.empty()

        placeholder = st.empty()
        for remaining in range(10, 0, -1):
            placeholder.markdown(
                f"""
                <div style="font-size:64px; font-weight:800; text-align:center; padding:10px;">
                    {remaining}
                </div>
                """,
                unsafe_allow_html=True,
            )
            time.sleep(1)

        placeholder.markdown(
            """
            <div style="font-size:56px; font-weight:900; text-align:center; padding:10px;">
                ¡TIEMPO!
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Sonido + efecto Catan
        play_mp3("assets/endTime.mp3")
        catan_effect()

        st.success("⏰ Tiempo terminado.")

        # Fin del timer (NO rerun aquí, para que el efecto y audio no se corten)
        st.session_state.timer_running = False

    st.divider()

    # ---------------- RESULTADOS (solo si NO hay temporizador) ----------------
    if not st.session_state.timer_running:
        with result_block.container():
            dice_options = list(range(2, 13))  # incluye 7
            dice = st.selectbox("Selecciona el resultado del dado", options=dice_options, index=0)

            st.subheader(f"Resultado para dado = **{dice}**")

            # 🕶️ LADRÓN
            if dice == 7:
                st.error("🕶️ ¡El ladrón ataca Catan!")
                robber_animation()
                play_mp3("assets/next.mp3")  # tu mp3 del ladrón
                return

            # Reparto normal (si NO es 7)
            player_cards = defaultdict(lambda: defaultdict(int))
            player_extras = defaultdict(lambda: defaultdict(int))

            for _, row in df.iterrows():
                player = str(row.get("player", "")).strip()
                if not player:
                    continue

                building = _normalize_building(str(row.get("building", "")))
                data_raw = row.get("data", "")

                try:
                    data = json.loads(data_raw) if isinstance(data_raw, str) and data_raw else {}
                except Exception:
                    data = {}

                hexes = data.get("hexes", {}) or {}
                for _, hv in hexes.items():
                    num = hv.get("number", None)
                    res = hv.get("resource", None)
                    if num is None or res is None:
                        continue

                    if int(num) == int(dice):
                        payout = _payout_for(building, res)
                        for rname, n in payout["cards"].items():
                            player_cards[player][rname] += n
                        for ename, n in payout["extras"].items():
                            player_extras[player][ename] += n

            players_sorted = sorted(
                set(list(player_cards.keys()) + list(player_extras.keys())),
                key=lambda x: x.lower()
            )

            any_rewards = False
            for p in players_sorted:
                cards = dict(player_cards[p])
                extras = dict(player_extras[p])

                if not cards and not extras:
                    continue

                any_rewards = True
                parts = []

                for rname, n in sorted(cards.items()):
                    emoji = RESOURCE_EMOJI.get(rname, "")
                    parts.append(f"{emoji} **{n}** carta(s) de **{rname}**")

                for ename, n in sorted(extras.items()):
                    emoji = RESOURCE_EMOJI.get(ename, "")
                    parts.append(f"{emoji} **{n}** {ename}")

                st.markdown(f'### Jugador "{p}" recibe:')
                st.write(" · ".join(parts))

            if not any_rewards:
                st.info("Nadie recibe cartas con este resultado.")