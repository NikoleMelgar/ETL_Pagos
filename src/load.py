from src.database import engine


def cargar_postgresql(resultado, nombre_tabla):

    resultado.to_sql(
        name=nombre_tabla,
        con=engine,
        if_exists="replace",
        index=False
    )

    return True