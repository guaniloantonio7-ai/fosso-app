import streamlit as st
import os
import base64
import database as db

# Claves maestras para perfiles globales
CLAVES_GLOBALES = {
    "GERENCIA": "FOSSO.Ger2026#",
    "SUPERVISION": "FOSSO.Sup2026*"
}

def _img_b64(ruta):
    if os.path.exists(ruta):
        with open(ruta, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

def login_ui():
    logo_path = os.path.join("assets", "logo_fosso.png")
    if not os.path.exists(logo_path):
        logo_path = os.path.join("assets", "icono_app.png")

    col_izq, col_centro, col_der = st.columns([1, 1.4, 1])

    with col_centro:
        if os.path.exists(logo_path):
            b64 = _img_b64(logo_path)
            st.markdown(
                f"""
                <div style="text-align: center; margin-top: 15px; margin-bottom: 10px;">
                    <img src="data:image/png;base64,{b64}" style="max-width: 240px; height: auto;" />
                </div>
                """,
                unsafe_allow_html=True
            )
        st.markdown(
            "<h4 style='text-align: center; color: #1B4D2E; margin-bottom: 20px;'>Plataforma de Gestión Operativa</h4>",
            unsafe_allow_html=True
        )

        # Obtener operaciones activas desde la base de datos
        conn = db.get_connection()
        cur = conn.cursor()
        cur.execute("SELECT DISTINCT operacion FROM sedes_operaciones WHERE activo = 1 ORDER BY operacion")
        operaciones_disp = [r["operacion"] for r in cur.fetchall()]
        conn.close()

        with st.container(border=True):
            cargo_sel = st.selectbox(
                "Seleccione su Cargo:",
                ["GERENCIA", "SUPERVISION", "ADMINISTRACION"]
            )

            operacion_sel = None
            if cargo_sel == "ADMINISTRACION":
                if operaciones_disp:
                    operacion_sel = st.selectbox("Seleccione su Operación:", operaciones_disp)
                else:
                    st.warning("No hay operaciones registradas. Contacte a Gerencia.")

            nombre_usuario = st.text_input("Nombre y Apellido:", placeholder="Ej. Ing. Antonio Guanilo")
            clave_ingresada = st.text_input("Contraseña:", type="password", placeholder="Ingrese su clave de acceso")

            if st.button("Ingresar a la Plataforma", use_container_width=True):
                if not nombre_usuario.strip():
                    st.error("Por favor, ingrese su nombre y apellido.")
                    return

                # Validación para GERENCIA y SUPERVISION
                if cargo_sel in ["GERENCIA", "SUPERVISION"]:
                    if clave_ingresada == CLAVES_GLOBALES[cargo_sel]:
                        st.session_state["autenticado"] = True
                        st.session_state["usuario"] = {
                            "nombre": nombre_usuario.strip().upper(),
                            "cargo": cargo_sel,
                            "es_liderazgo": (cargo_sel == "GERENCIA"),
                            "puede_eliminar": True,
                            "ver_dashboard": True,
                            "operacion_asignada": None  # Acceso global
                        }
                        st.rerun()
                    else:
                        st.error("Contraseña incorrecta para el cargo seleccionado.")

                # Validación para ADMINISTRACION (por Operación)
                elif cargo_sel == "ADMINISTRACION":
                    if not operacion_sel:
                        st.error("Debe seleccionar una operación válida.")
                        return

                    conn = db.get_connection()
                    cur = conn.cursor()
                    cur.execute(
                        "SELECT clave_admin FROM sedes_operaciones WHERE operacion = ? AND activo = 1 LIMIT 1",
                        (operacion_sel,)
                    )
                    fila = cur.fetchone()
                    conn.close()

                    if fila and clave_ingresada == fila["clave_admin"]:
                        st.session_state["autenticado"] = True
                        st.session_state["usuario"] = {
                            "nombre": nombre_usuario.strip().upper(),
                            "cargo": f"ADMINISTRACIÓN ({operacion_sel})",
                            "es_liderazgo": False,
                            "puede_eliminar": False,
                            "ver_dashboard": False,
                            "operacion_asignada": operacion_sel
                        }
                        st.rerun()
                    else:
                        st.error(f"Contraseña incorrecta para la operación {operacion_sel}.")
