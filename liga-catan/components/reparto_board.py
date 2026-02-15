# components/reparto_board.py
import streamlit as st
import math
import plotly.graph_objects as go
from streamlit_plotly_events import plotly_events


def render_reparto_cartas():
    st.title("🃏 Reparto de cartas")

    # ---------- Estado ----------
    if "hex_data" not in st.session_state:
        st.session_state.hex_data = {
            "H1": {"number": None, "resource": None},
            "H2": {"number": None, "resource": None},
            "H3": {"number": None, "resource": None},
        }

    st.session_state.setdefault("selected_hex", None)
    st.session_state.setdefault("show_hex_selector", False)
    st.session_state.setdefault("junction_choice", None)
    st.session_state.setdefault("show_junction_selector", False)

    # ---------- Recursos ----------
    RESOURCES = ["Piedra", "Ladrillos", "Ovejas", "Madera", "Trigo"]
    RESOURCE_COLOR = {
        "Piedra": "#808080",     # Gris
        "Ladrillos": "#d9534f",  # Rojo
        "Ovejas": "#a8e6a3",     # Verde claro
        "Madera": "#1f7a1f",     # Verde oscuro
        "Trigo": "#ffd24d",      # Amarillo
        None: "#d9d9d9"          # Sin recurso
    }

    # ---------- Geometría ----------
    r = 1.0
    vx, vy = 0.0, 0.0
    centers = {
        "H1": (0.0, -r),
        "H2": (math.sqrt(3) / 2 * r, 0.5 * r),
        "H3": (-math.sqrt(3) / 2 * r, 0.5 * r),
    }
    hex_ids = ["H1", "H2", "H3"]

    def hex_points(cx, cy, radius):
        pts = []
        for k in range(6):
            ang = math.radians(90 + 60 * k)  # pointy-top
            x = cx + radius * math.cos(ang)
            y = cy + radius * math.sin(ang)
            pts.append((x, y))
        pts.append(pts[0])
        return pts

    # ---------- Figura (solo 4 trazas: 3 hex + unión) ----------
    fig = go.Figure()
    annotations = []

    for hid in hex_ids:
        cx, cy = centers[hid]
        pts = hex_points(cx, cy, r)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]

        data = st.session_state.hex_data[hid]
        fill = RESOURCE_COLOR.get(data["resource"], RESOURCE_COLOR[None])

        is_selected = (st.session_state.selected_hex == hid)

        fig.add_trace(go.Scatter(
            x=xs,
            y=ys,
            mode="lines",
            fill="toself",
            fillcolor=fill,
            opacity=0.95 if is_selected else 0.75,
            line=dict(width=3, color="black"),
            hovertemplate=f"{hid} (click)<extra></extra>",
            showlegend=False,
        ))

        # Número como annotation (no añade traces)
        if data["number"] is not None:
            annotations.append(dict(
                x=cx, y=cy,
                text=str(data["number"]),
                showarrow=False,
                font=dict(size=28, color="#333333"),
            ))

    # Punto unión (4ª traza)
    fig.add_trace(go.Scatter(
        x=[vx],
        y=[vy],
        mode="markers",
        marker=dict(size=14, color="black"),
        hovertemplate="Unión (click)<extra></extra>",
        showlegend=False,
    ))

    fig.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        height=420,
        showlegend=False,
        annotations=annotations,
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False, scaleanchor="x", scaleratio=1)

    st.subheader("Tablero (clicable)")

    clicked = plotly_events(
        fig,
        click_event=True,
        hover_event=False,
        select_event=False,
        override_height=420,
        key="plotly_hex_click_reparto_v2",
    )

    # ---------- Click handling por curveNumber ----------
    # 0,1,2 -> hex; 3 -> unión
    if clicked:
        curve = clicked[0].get("curveNumber")
        if curve in (0, 1, 2):
            hid = hex_ids[curve]
            st.session_state.selected_hex = hid
            st.session_state.show_hex_selector = True
            st.session_state.show_junction_selector = False
        elif curve == 3:
            st.session_state.show_junction_selector = True
            st.session_state.show_hex_selector = False

    # ---------- UI selección hex ----------
    if st.session_state.show_hex_selector and st.session_state.selected_hex:
        hid = st.session_state.selected_hex
        st.subheader(f"Configurar {hid}")

        options_num = list(range(2, 13))
        current_num = st.session_state.hex_data[hid]["number"]
        current_res = st.session_state.hex_data[hid]["resource"]

        idx_num = options_num.index(current_num) if current_num in options_num else 0
        idx_res = RESOURCES.index(current_res) if current_res in RESOURCES else 0

        c1, c2 = st.columns(2)
        with c1:
            chosen_num = st.selectbox(
                "Número (2–12):",
                options_num,
                index=idx_num,
                key=f"hex_num_{hid}"
            )
        with c2:
            chosen_res = st.selectbox(
                "Recurso:",
                RESOURCES,
                index=idx_res,
                key=f"hex_res_{hid}"
            )

        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("Guardar", key=f"save_hex_{hid}"):
                st.session_state.hex_data[hid]["number"] = int(chosen_num)
                st.session_state.hex_data[hid]["resource"] = chosen_res
                st.success(f"{hid} → {chosen_res} / {chosen_num} ✅")
                st.session_state.show_hex_selector = False

        with b2:
            if st.button("Borrar", key=f"clear_hex_{hid}"):
                st.session_state.hex_data[hid]["number"] = None
                st.session_state.hex_data[hid]["resource"] = None
                st.info(f"{hid} reseteado.")
                st.session_state.show_hex_selector = False

        with b3:
            if st.button("Cerrar", key=f"close_hex_{hid}"):
                st.session_state.show_hex_selector = False

    # ---------- UI Unión ----------
    if st.session_state.show_junction_selector:
        st.subheader("Unión de los 3 hexágonos")

        st.session_state.junction_choice = st.selectbox(
            "Construcción:",
            ["Poblado", "Ciudad"],
            index=0 if st.session_state.junction_choice in (None, "Poblado") else 1,
            key="junction_choice_select"
        )

        b1, b2 = st.columns(2)
        with b1:
            if st.button("Guardar unión", key="save_junction"):
                st.success(f"Unión → {st.session_state.junction_choice} ✅")
                st.session_state.show_junction_selector = False
        with b2:
            if st.button("Cancelar", key="cancel_junction"):
                st.session_state.show_junction_selector = False

    # ---------- Reset ----------
    st.divider()
    if st.button("Reset tablero"):
        st.session_state.hex_data = {
            "H1": {"number": None, "resource": None},
            "H2": {"number": None, "resource": None},
            "H3": {"number": None, "resource": None},
        }
        st.session_state.junction_choice = None
        st.session_state.selected_hex = None
        st.session_state.show_hex_selector = False
        st.session_state.show_junction_selector = False
        st.success("Tablero reseteado ✅")