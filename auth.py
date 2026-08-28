
# ============================================================
# auth.py
# Sistema de autenticación
# ============================================================

import streamlit as st

from usuarios import verificar_usuario


# ============================================================
# CONFIGURACIÓN DE AUTENTICACIÓN
# ============================================================

def inicializar_autenticacion():

    if "autenticado" not in st.session_state:
        st.session_state.autenticado = False

    if "usuario" not in st.session_state:
        st.session_state.usuario = None


# ============================================================
# LOGIN
# ============================================================

def mostrar_login():

    # --------------------------------------------------------
    # ENCABEZADO DEL LOGIN
    # --------------------------------------------------------

    st.title("🔐 Iniciar sesión")

    st.write(
        "Ingresá tu usuario y contraseña "
        "para acceder al sistema."
    )

    st.write("")


    # --------------------------------------------------------
    # FORMULARIO
    # --------------------------------------------------------

    with st.form("form_login"):

        usuario = st.text_input(
            "Usuario",
            placeholder="Ingresá tu usuario",
        )

        password = st.text_input(
            "Contraseña",
            type="password",
            placeholder="Ingresá tu contraseña",
        )

        ingresar = st.form_submit_button(
            "🔓 Ingresar",
            use_container_width=True,
            type="primary",
        )


    # --------------------------------------------------------
    # VALIDACIÓN
    # --------------------------------------------------------

    if ingresar:

        usuario = usuario.strip()

        if not usuario or not password:

            st.error(
                "⚠️ Completá usuario y contraseña."
            )

            return False


        # ----------------------------------------------------
        # VERIFICAR USUARIO
        # ----------------------------------------------------

        if verificar_usuario(
            usuario,
            password,
        ):

            st.session_state.autenticado = True
            st.session_state.usuario = usuario

            st.rerun()


        else:

            st.error(
                "❌ Usuario o contraseña incorrectos."
            )


    return False


# ============================================================
# VERIFICAR SI EL USUARIO ESTÁ AUTENTICADO
# ============================================================

def usuario_autenticado():

    inicializar_autenticacion()

    return st.session_state.autenticado


# ============================================================
# CERRAR SESIÓN
# ============================================================

def cerrar_sesion():

    st.session_state.autenticado = False
    st.session_state.usuario = None

    # Limpiar también posibles datos temporales
    # de la aplicación si los hubiera.

    st.rerun()


# ============================================================
# PROTEGER LA PÁGINA
# ============================================================

def proteger():

    inicializar_autenticacion()

    # --------------------------------------------------------
    # Si NO está autenticado
    # --------------------------------------------------------

    if not st.session_state.autenticado:

        mostrar_login()

        # Detener la ejecución del resto de la aplicación
        st.stop()

