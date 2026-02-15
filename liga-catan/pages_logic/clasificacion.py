import streamlit as st
import pandas as pd
import os

PLAYERS_FILE = "players.csv"
MATCHES_FILE = "matches.csv"  # si existe, lo usamos


def _load_players() -> list[str]:
    if not os.path.exists(PLAYERS_FILE):
        return []
    df = pd.read_csv(PLAYERS_FILE)
    if "player" not in df.columns:
        return []
    return sorted(df["player"].dropna().astype(str).unique().tolist(), key=lambda x: x.lower())


def _load_stats() -> pd.DataFrame:
    """
    Devuelve DF con columnas:
    player, matches, points, podiums
    """
    players = _load_players()

    # Fallback: solo players.csv
    base = pd.DataFrame({"player": players})
    base["matches"] = 0
    base["points"] = 0
    base["podiums"] = 0

    # Si hay matches.csv, calculamos stats reales
    if not os.path.exists(MATCHES_FILE):
        return base

    try:
        m = pd.read_csv(MATCHES_FILE)
    except Exception:
        return base

    # Esperamos algo tipo: game_id, date, player, position, points...
    if "player" not in m.columns:
        return base

    # Normalizar columnas por si faltan
    if "points" not in m.columns:
        m["points"] = 0
    if "position" not in m.columns:
        m["position"] = None
    if "game_id" not in m.columns:
        # si no existe game_id, contamos filas como partidas
        m["game_id"] = range(len(m))

    m["player"] = m["player"].astype(str)
    m["points"] = pd.to_numeric(m["points"], errors="coerce").fillna(0).astype(int)

    # Podios: position <= 3
    pos_num = pd.to_numeric(m["position"], errors="coerce")
    m["_podium"] = (pos_num <= 3).fillna(False)

    stats = (
        m.groupby("player", as_index=False)
        .agg(
            matches=("game_id", "nunique"),
            points=("points", "sum"),
            podiums=("_podium", "sum"),
        )
    )

    # Merge con base para incluir jugadores que existan aunque no tengan partidas
    out = base.merge(stats, on="player", how="left", suffixes=("", "_calc"))
    out["matches"] = out["matches_calc"].fillna(out["matches"]).astype(int)
    out["points"] = out["points_calc"].fillna(out["points"]).astype(int)
    out["podiums"] = out["podiums_calc"].fillna(out["podiums"]).astype(int)
    out = out[["player", "matches", "points", "podiums"]]

    return out


def show_clasificacion():
    st.title("🏆 Clasificación")

    df = _load_stats()

    # Orden tipo “liga”
    df = df.sort_values(
        by=["points", "podiums", "matches", "player"],
        ascending=[False, False, False, True],
    ).reset_index(drop=True)

    # CSS estilo “LaLiga”
    st.markdown(
        """
        <style>
          .liga-wrap{max-width:1100px;margin:0 auto;}
          .liga-header{
            background: linear-gradient(90deg, #b30000, #ff2d2d);
            color: white;
            padding: 18px 22px;
            border-radius: 14px;
            font-weight: 800;
            letter-spacing: 1px;
            display:flex;
            align-items:center;
            justify-content:space-between;
            box-shadow: 0 6px 18px rgba(0,0,0,0.18);
          }
          .liga-header .title{font-size: 24px;}
          .liga-table{
            margin-top: 14px;
            border-radius: 14px;
            overflow:hidden;
            box-shadow: 0 10px 24px rgba(0,0,0,0.12);
          }
          .liga-row{
            display:grid;
            grid-template-columns: 56px 56px 1fr 150px 120px 120px;
            gap: 10px;
            align-items:center;
            padding: 12px 16px;
            background:#0f172a;
            color:#e5e7eb;
            border-bottom: 1px solid rgba(255,255,255,0.06);
          }
          .liga-row:nth-child(even){background:#111c33;}
          .liga-row.head{
            background:#0b1220;
            font-weight:700;
            color:#cbd5e1;
            text-transform:uppercase;
            font-size: 12px;
          }
          .rank{
            width:34px;height:34px;border-radius:10px;
            display:flex;align-items:center;justify-content:center;
            background: rgba(255,255,255,0.08);
            font-weight:800;
          }
          .avatar{
            width:34px;height:34px;border-radius:10px;
            display:flex;align-items:center;justify-content:center;
            background: rgba(255,255,255,0.08);
            font-size: 18px;
          }
          .cell-right{text-align:right;}
          .player{font-weight:700;}
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="liga-wrap">
          <div class="liga-header">
            <div class="title">CLASIFICACIÓN</div>
            <div style="opacity:0.9;font-weight:600;">Liga Catan</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Cabecera tabla
    st.markdown(
        """
        <div class="liga-wrap liga-table">
          <div class="liga-row head">
            <div>#</div>
            <div>ICONO</div>
            <div>JUGADOR</div>
            <div class="cell-right">PARTIDAS</div>
            <div class="cell-right">PUNTOS</div>
            <div class="cell-right">PODIOS</div>
          </div>
        """,
        unsafe_allow_html=True,
    )

    # Filas
    for idx, row in df.iterrows():
        rank = idx + 1
        player = row["player"]
        matches = int(row["matches"])
        points = int(row["points"])
        podiums = int(row["podiums"])

        # Avatar provisional: sombrero de paja
        avatar = "👒"

        st.markdown(
            f"""
            <div class="liga-row">
              <div><div class="rank">{rank}</div></div>
              <div><div class="avatar">{avatar}</div></div>
              <div class="player">{player}</div>
              <div class="cell-right">{matches}</div>
              <div class="cell-right"><b>{points}</b></div>
              <div class="cell-right">{podiums}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("</div></div>", unsafe_allow_html=True)