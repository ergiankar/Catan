import streamlit as st
import pandas as pd
import os
import json
from collections import defaultdict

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
POSITIONS_FILE = "posiciones.csv"


def _load_positions() -> pd.DataFrame:
    if not os.path.exists(POSITIONS_FILE):
        return pd.DataFrame(columns=["player", "building", "data"])
    df = pd.read_csv(POSITIONS_FILE)
    # Normaliza columnas mínimas
    for col in ["player", "building", "data"]:
        if col not in df.columns:
            df[col] = ""
    return df


def _normalize_building(b: str) -> str:
    b = (b or "").strip().lower()
    if b in ("ciudad", "castle", "castillo"):
        return "Ciudad"
    return "Poblado"  # default


def _payout_for(building: str, resource: str) -> dict:
    """
    Devuelve dict con lo que recibe por un match:
    - cards: {resource: n}
    - extras: {Moneda/Papel/Tela: n}
    """
    res = (resource or "").strip()

    cards = defaultdict(int)
    extras = defaultdict(int)

    if building == "Poblado":
        cards[res] += 1
        return {"cards": dict(cards), "extras": dict(extras)}

    # Ciudad / Castillo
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


def show_dados():
    st.title("🎲 Partida → Dados")

    df = _load_positions()
    if df.empty:
        st.warning("Aún no hay datos en posiciones.csv. Ve a **PARTIDA → ASIGNAR POSICIONES** y guarda posiciones.")
        return
    dice_options = [n for n in range(2, 13) if n != 7]
    dice = st.selectbox("Selecciona el resultado del dado", options=dice_options, index=0)

    # Acumuladores por jugador
    player_cards = defaultdict(lambda: defaultdict(int))   # player -> resource -> n
    player_extras = defaultdict(lambda: defaultdict(int))  # player -> extra -> n
    player_details = defaultdict(list)                     # player -> list of strings

    # Recorremos todas las posiciones guardadas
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

        # Cada hex con (number, resource)
        for hid, hv in hexes.items():
            try:
                num = hv.get("number", None)
                res = hv.get("resource", None)
            except Exception:
                continue

            if num is None or res is None:
                continue

            if int(num) == int(dice):
                payout = _payout_for(building, res)

                # Sumar cartas
                for rname, n in payout["cards"].items():
                    player_cards[player][rname] += n

                # Sumar extras
                for ename, n in payout["extras"].items():
                    player_extras[player][ename] += n

                # Detalle
                detail_parts = []
                # cartas
                for rname, n in payout["cards"].items():
                    detail_parts.append(f"{n}× {rname}")
                # extras
                for ename, n in payout["extras"].items():
                    detail_parts.append(f"{n}× {ename}")
                player_details[player].append(f"{building} ({hid}): " + ", ".join(detail_parts))

    # Mostrar resultado
    st.subheader(f"Resultado para dado = **{dice}**")

    any_rewards = any(player_cards[p] or player_extras[p] for p in set(list(player_cards.keys()) + list(player_extras.keys())))
    if not any_rewards:
        st.info("Nadie recibe cartas con este resultado.")
        return

    # Orden estable por nombre
    players_sorted = sorted(set(list(player_cards.keys()) + list(player_extras.keys())), key=lambda x: x.lower())

    for p in players_sorted:
        cards = dict(player_cards[p])
        extras = dict(player_extras[p])
        details = player_details.get(p, [])

        # Si no recibió nada, lo omitimos
        if not cards and not extras:
            continue

        # Frase tipo: Jugador "Jean" recibe X cartas de Y...
        parts = []
        for rname, n in sorted(cards.items()):
            emoji = RESOURCE_EMOJI.get(rname, "")
            parts.append(f"{emoji} **{n}** carta(s) de **{rname}**")

        for ename, n in sorted(extras.items()):
            emoji = RESOURCE_EMOJI.get(ename, "")
            parts.append(f"{emoji} **{n}** {ename}")

        st.markdown(f'### Jugador "{p}" recibe:')
        st.write(" · ".join(parts))

        # Detalle expandible
        with st.expander("Ver detalle"):
            for line in details:
                st.write(f"- {line}")