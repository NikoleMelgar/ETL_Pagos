# ============================================================
# usuarios.py
# ============================================================

import hashlib


def hash_password(password):
    """Convierte una contraseña en un hash SHA-256."""
    return hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()


# ============================================================
# USUARIOS
# ============================================================
#
# Para agregar otro usuario:
#
# "juan": hash_password("MiClave123"),
#
# IMPORTANTE:
# Cambiá estas contraseñas antes de publicar la aplicación.
#

USUARIOS = {
    "nikole": hash_password("kuki"),
    "dani": hash_password("kuki"),
    "yenny": hash_password("kuki"),
}


def verificar_usuario(username, password):
    """Devuelve True si usuario y contraseña son correctos."""

    username = username.strip()

    if username not in USUARIOS:
        return False

    password_hash = hash_password(password)

    return password_hash == USUARIOS[username]