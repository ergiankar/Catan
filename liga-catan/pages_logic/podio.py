import streamlit as st

def _podium_css():
    st.markdown(
        """
        <style>
        .podium-wrap{
            display:flex;
            align-items:flex-end;
            justify-content:center;
            gap:28px;
            margin-top:20px;
            margin-bottom:10px;
        }
        .podium-col{
            width:170px;
            text-align:center;
        }
        .podium-box{
            border-radius:16px;
            border:2px solid rgba(0,0,0,0.08);
            box-shadow: 0 10px 22px rgba(0,0,0,0.08);
            display:flex;
            flex-direction:column;
            align-items:center;
            justify-content:flex-end;
            padding:14px 10px;
            position:relative;
            background:white;
        }
        .podium-1{ height:240px; }
        .podium-2{ height:190px; }
        .podium-3{ height:160px; }

        .badge{
            position:absolute;
            top:-14px;
            width:44px;
            height:44px;
            border-radius:999px;
            display:flex;
            align-items:center;
            justify-content:center;
            font-weight:900;
            border:2px solid rgba(0,0,0,0.08);
            background:white;
        }
        .gold { background: #ffd666; }
        .silver { background: #e6e6e6; }
        .bronze { background: #f3c59a; }

        .trophy{
            font-size:44px;
            margin-bottom:10px;
        }
        .place{
            font-size:22px;
            font-weight:900;
            margin-bottom:4px;
        }
        .hint{
            color:#666;
            font-size:12px;
            margin-top:4px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

def show_podio():
    st.title("🏆 Partida → Podio")

    game = st.session_state.get("current_game")
    if not game or not game.get("players"):
        st.warning("No hay partida en curso. Ve a **PARTIDA → REGISTRAR JUGADORES** primero.")
        return

    players = [p["player"] for p in game["players"] if p.get("player")]
    if len(players) < 3:
        st.warning("Necesitas al menos 3 jugadores en la partida para registrar podio.")
        return

    _podium_css()

    st.markdown("Elige el resultado final. No se pueden repetir jugadores.")

    # Estado por si vuelves a la pantalla
    st.session_state.setdefault("podio_1", None)
    st.session_state.setdefault("podio_2", None)
    st.session_state.setdefault("podio_3", None)

    # Helper: opciones excluyendo ya elegidos
    def options(exclude):
        return ["—"] + [x for x in players if x not in exclude]

    # Calcula exclusiones dinámicamente
    p1 = st.session_state.get("podio_1")
    p2 = st.session_state.get("podio_2")
    p3 = st.session_state.get("podio_3")

    # Layout podio visual
    st.markdown(
        """
        <div class="podium-wrap">
          <div class="podium-col">
            <div class="podium-box podium-2">
              <div class="badge silver">2</div>
              <div class="place">2º</div>
              <div class="hint">Plata</div>
            </div>
          </div>

          <div class="podium-col">
            <div class="podium-box podium-1">
              <div class="badge gold">1</div>
              <div class="trophy">🏆</div>
              <div class="place">1º</div>
              <div class="hint">Campeón</div>
            </div>
          </div>

          <div class="podium-col">
            <div class="podium-box podium-3">
              <div class="badge bronze">3</div>
              <div class="place">3º</div>
              <div class="hint">Bronce</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    c2, c1, c3 = st.columns([1, 1, 1])

    with c2:
        st.selectbox(
            "🥈 Segundo",
            options=options(exclude={p1, p3} - {None, "—"}),
            index=0 if p2 in (None, "—") else options(exclude={p1, p3} - {None, "—"}).index(p2),
            key="podio_2"
        )

    with c1:
        st.selectbox(
            "🏆 Ganador",
            options=options(exclude={p2, p3} - {None, "—"}),
            index=0 if p1 in (None, "—") else options(exclude={p2, p3} - {None, "—"}).index(p1),
            key="podio_1"
        )

    with c3:
        st.selectbox(
            "🥉 Tercero",
            options=options(exclude={p1, p2} - {None, "—"}),
            index=0 if p3 in (None, "—") else options(exclude={p1, p2} - {None, "—"}).index(p3),
            key="podio_3"
        )

    st.divider()

    # Validación + guardado en sesión (de momento)
    colA, colB = st.columns([1, 1])
    with colA:
        if st.button("💾 Guardar podio", type="primary", use_container_width=True):
            p1 = st.session_state.get("podio_1")
            p2 = st.session_state.get("podio_2")
            p3 = st.session_state.get("podio_3")

            if "—" in (p1, p2, p3) or None in (p1, p2, p3):
                st.error("Selecciona ganador, segundo y tercero.")
                return
            if len({p1, p2, p3}) != 3:
                st.error("No puedes repetir jugadores en el podio.")
                return

            # Guardamos en la partida actual
            game["podio"] = {"1": p1, "2": p2, "3": p3}
            st.session_state.current_game = game

            st.success(f"✅ Podio guardado: 1º {p1} · 2º {p2} · 3º {p3}")

    with colB:
        if st.button("🧹 Reset podio", use_container_width=True):
            st.session_state.podio_1 = None
            st.session_state.podio_2 = None
            st.session_state.podio_3 = None
            st.success("Podio reseteado.")