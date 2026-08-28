import hashlib
import streamlit as st


def hash_password(password):
    return hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()


USUARIOS = {
    username: hash_password(password)
    for username, password in st.secrets["usuarios"].items()
}


def verificar_usuario(username, password):
    username = username.strip()

    if username not in USUARIOS:
        return False

    password_hash = hash_password(password)

    return password_hash == USUARIOS[username]