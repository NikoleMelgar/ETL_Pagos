# ============================================================
# etl/resultado.py
# ============================================================

from pathlib import Path
import pickle


# Archivo donde se guarda el último resultado
ARCHIVO_RESULTADO = (
    Path(__file__).resolve().parent
    / "ultimo_resultado.pkl"
)


def guardar_resultado(resultado):
    """
    Guarda el resultado completo del ETL.
    """

    with open(
        ARCHIVO_RESULTADO,
        "wb",
    ) as archivo:

        pickle.dump(
            resultado,
            archivo,
        )


def cargar_resultado():
    """
    Carga el último resultado del ETL.

    Devuelve None si todavía no existe.
    """

    if not ARCHIVO_RESULTADO.exists():
        return None

    try:

        with open(
            ARCHIVO_RESULTADO,
            "rb",
        ) as archivo:

            return pickle.load(
                archivo
            )

    except Exception:

        return None


def eliminar_resultado():
    """
    Elimina el resultado guardado.
    """

    if ARCHIVO_RESULTADO.exists():

        ARCHIVO_RESULTADO.unlink()