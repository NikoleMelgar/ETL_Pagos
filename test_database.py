from src.database import engine


try:

    with engine.connect():

        print("✅ PostgreSQL conectado correctamente")


except Exception as error:

    print("❌ Error de conexión:")
    print(error)