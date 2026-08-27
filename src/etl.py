import pandas as pd
import re
from pathlib import Path
from load import cargar_postgresql


# ==================================================
# CONFIGURACION DE RUTAS
# ==================================================

ENTRADAS = Path("entradas")
SALIDAS = Path("salidas")


# ==================================================
# FUNCIONES AUXILIARES
# ==================================================

def obtener_cuit(texto):
    """
    Extrae CUIT/CUIL desde un texto.
    Ejemplo:
    'Pago Proveedor CUIL 30535394101'
    devuelve:
    '30535394101'
    """

    if pd.isna(texto):
        return None

    encontrado = re.search(r"\d{11}", str(texto))

    if encontrado:
        return encontrado.group()

    return None



def limpiar_importe(valor):
    """
    Convierte importes tipo:
    $ 225.060,00

    a:
    225060.00
    """

    try:

        valor = (
            str(valor)
            .replace("$", "")
            .replace(".", "")
            .replace(",", ".")
            .strip()
        )

        return float(valor)

    except Exception:
        return None


def limpiar_importe_pagos(valor):

    try:
        valor = str(valor).strip()

        return float(valor)

    except Exception:
        return None



# ==================================================
# 1. EXTRACT
# ==================================================

def cargar_datos():

    facturas = pd.read_excel(
        ENTRADAS / "FACTURACION.xlsx",
        header=1
    )


    pagos = pd.read_excel(
        ENTRADAS / "Pagos.xls",
        header=2
    )


    return facturas, pagos

    print(pagos["Importe"].dtype)
    

# ==================================================
# 2. TRANSFORMACION
# ==================================================

def preparar_datos(facturas, pagos):


    # Eliminamos filas que no son facturas

    facturas = facturas[
        facturas["Fechacomprobante"] != "Fechacomprobante"
    ]


    # Limpiar importes

    facturas["Total"] = (
        facturas["Total"]
        .apply(limpiar_importe)
    )

   
    pagos["Importe"] = (   pagos["Importe"].apply(limpiar_importe_pagos))

    # Extraer CUIT

    facturas["CUIT"] = (
        facturas["Identificacion"]
        .apply(obtener_cuit)
    )


    pagos["CUIT"] = (
        pagos["Descripción"]
        .apply(obtener_cuit)
    )


    # Fechas

    facturas["Fechacomprobante"] = pd.to_datetime(
        facturas["Fechacomprobante"],
        dayfirst=True
    )


    pagos["Fecha"] = pd.to_datetime(
        pagos["Fecha"],
        dayfirst=True
    )


    # Ordenar

    facturas = facturas.sort_values(
        ["CUIT", "Fechacomprobante"]
    )


    pagos = pagos.sort_values(
        ["CUIT", "Fecha"]
    )


    # Columnas de control

    facturas["Estado"] = "PENDIENTE"
    facturas["Nro. Transacción"] = None
    facturas["Fecha Pago"] = None


    pagos["Usado"] = False


    return facturas, pagos



# ==================================================
# 3. CONCILIACION DE PAGOS
# ==================================================

def conciliar_pagos(facturas, pagos):

      facturas["Fechacomprobante"] = pd.to_datetime(
        facturas["Fechacomprobante"],
        dayfirst=True,
        errors="coerce"
    )

      pagos["Fecha"] = pd.to_datetime(
        pagos["Fecha"],
        dayfirst=True,
        errors="coerce"
    )

      for indice_factura, factura in facturas.iterrows():

        cuit = factura["CUIT"]
        total = factura["Total"]
        estado_manual = factura["Estado delpago"]
        fecha_comprobante = factura["Fechacomprobante"]


        coincidencias = pagos[
            (pagos["CUIT"] == cuit)
            &
            (pagos["Importe"] == total)
            &
            (pagos["Usado"] == False)
            &
            (pagos["Fecha"] > fecha_comprobante)
        ]


        if not coincidencias.empty:

            pago = coincidencias.iloc[0]

            facturas.at[
                indice_factura,
                "Estado"
            ] = "PAGADO BANCO"


            facturas.at[
                indice_factura,
                "Nro. Transacción"
            ] = pago["Nro. Transacción"]


            facturas.at[
                indice_factura,
                "Fecha Pago"
            ] = pago["Fecha"]


            pagos.at[
                pago.name,
                "Usado"
            ] = True


        elif estado_manual == "PAGADA":

            facturas.at[
                indice_factura,
                "Estado"
            ] = "PAGADO MANUAL"


        elif estado_manual == "IMPAGA":

            facturas.at[
                indice_factura,
                "Estado"
            ] = "IMPAGA"


        else:

            facturas.at[
                indice_factura,
                "Estado"
            ] = "PENDIENTE REVISION"


            print(
                f"No encontrado pago para {factura['Nro. deComprobante']}"
            )


      return facturas



# ==================================================
# 4. LOAD
# ==================================================

def guardar_resultado(facturas):


    resultado = facturas[
        [
            "Nro. deComprobante",
            "Razon Social",
            "CUIT",
            "Total",
            "Nro. Transacción",
            "Fecha Pago",
            "Estado"
        ]
    ]


    SALIDAS.mkdir(
        exist_ok=True
    )


    resultado.to_excel(
        SALIDAS / "control_pagos.xlsx",
        index=False
    )


    return resultado



# ==================================================
# 5. CONSULTA CLIENTE
# ==================================================

def consultar_cliente(facturas, cuit):


    cliente = facturas[
        facturas["CUIT"] == cuit
    ]


    if cliente.empty:

        print("Cliente no encontrado")
        return


    print(
        cliente[
            [
                "Nro. deComprobante",
                "Razon Social",
                "Total",
                "Estado"
            ]
        ]
    )

# ==================================================
# Generamos pagos_banco para crear el archivo
# ==================================================

def generar_pagos_banco(pagos, facturas):

    pagos_banco = pagos[
        [
            "Fecha",
            "CUIT",
            "Importe",
            "Nro. Transacción"
        ]
    ].copy()

    # Renombramos las columnas para que sean más claras
    pagos_banco = pagos_banco.rename(
        columns={
            "Fecha": "Fecha Pago"
        }
    )

    # Buscar Razón Social desde las facturas
    razon_social = (
        facturas[
            ["CUIT", "Razon Social"]
        ]
        .drop_duplicates("CUIT")
    )

    pagos_banco = pagos_banco.merge(
        razon_social,
        on="CUIT",
        how="left"
    )

    # Orden de las columnas
    pagos_banco = pagos_banco[
        [
            "Fecha Pago",
            "Nro. Transacción",
            "CUIT",
            "Razon Social",
            "Importe"
        ]
    ]

    # Ordenar por fecha
    pagos_banco = pagos_banco.sort_values(
        ["Fecha Pago", "CUIT"]
    )

    pagos_banco["Importe"] = pagos_banco["Importe"].astype(float)
    pagos_banco["Importe"] = pagos_banco["Importe"].apply(lambda x: f"${x:,.2f}")

    
    pagos_banco = pagos_banco.sort_values(["CUIT", "Fecha Pago"],
    na_position="last").reset_index(drop=True)

    return pagos_banco

def guardar_pagos_banco(pagos_banco):

    SALIDAS.mkdir(
        exist_ok=True
    )

    pagos_banco.to_excel(
        SALIDAS / "pagos_banco.xlsx",
        index=False
    )

    return pagos_banco

####
def agregar_pagos_sin_factura(facturas, pagos):

    # ==================================================
    # ESTADO DE LAS FACTURAS
    # ==================================================

    facturas_resultado = facturas.copy()

    facturas_resultado["Estado Conciliación Banco"] = (
        facturas_resultado["Estado"].map(
            lambda estado:
                "CONCILIADO"
                if estado == "PAGADO BANCO"
                else estado
        )
    )


    # ==================================================
    # PAGOS DEL BANCO QUE NO FUERON UTILIZADOS
    # ==================================================

    pagos_sin_factura = pagos[
        pagos["Usado"] == False
    ].copy()


    if pagos_sin_factura.empty:

        return facturas_resultado


    # ==================================================
    # BUSCAR RAZÓN SOCIAL POR CUIT
    # ==================================================

    clientes = (
        facturas[
            [
                "CUIT",
                "Razon Social"
            ]
        ]
        .dropna(subset=["CUIT"])
        .drop_duplicates("CUIT")
    )


    pagos_sin_factura = pagos_sin_factura.merge(
        clientes,
        on="CUIT",
        how="left"
    )


    # ==================================================
    # ARMAR LAS FILAS DE PAGOS SIN FACTURA
    # ==================================================

    pagos_sin_factura["Fechacomprobante"] = pd.NaT

    pagos_sin_factura["Tipo deComprobante"] = None

    pagos_sin_factura["Nro. deComprobante"] = None

    pagos_sin_factura["Total"] = pagos_sin_factura["Importe"]

    pagos_sin_factura["Fecha Pago"] = pagos_sin_factura["Fecha"]

    pagos_sin_factura["Estado"] = (
        "PAGO BANCO SIN FACTURA"
    )

    pagos_sin_factura["Estado Conciliación Banco"] = (
        "SIN COINCIDENCIA"
    )


    # ==================================================
    # COLUMNAS FINALES
    # ==================================================

    columnas = [
        "Fechacomprobante",
        "Nro. deComprobante",
        "Tipo deComprobante",
        "Razon Social",
        "CUIT",
        "Total",
        "Nro. Transacción",
        "Fecha Pago",
        "Estado",
        "Estado Conciliación Banco"
    ]


    pagos_sin_factura = pagos_sin_factura[
        columnas
    ]


    facturas_resultado = facturas_resultado[
        columnas
    ]


    # ==================================================
    # UNIR FACTURAS + PAGOS SIN FACTURA
    # ==================================================

    resultado = pd.concat(
        [
            facturas_resultado,
            pagos_sin_factura
        ],
        ignore_index=True
    )

    resultado = resultado.sort_values(["CUIT", "Fechacomprobante", "Fecha Pago"],
    na_position="last").reset_index(drop=True)

    return resultado


    # Agregar los pagos sin factura
    resultado = pd.concat(
        [
            facturas[
                [
                    "Nro. deComprobante",
                    "Razon Social",
                    "CUIT",
                    "Total",
                    "Nro. Transacción",
                    "Fecha Pago",
                    "Estado",
                    "Estado Conciliación Banco"
                ]
            ],
            pagos_sin_factura
        ],
        ignore_index=True
    )

    return resultado

# ==================================================
# PROGRAMA PRINCIPAL
# ==================================================

if __name__ == "__main__":

    # ==================================================
    # EXTRACT
    # ==================================================

    facturas, pagos = cargar_datos()


    # ==================================================
    # TRANSFORM
    # ==================================================

    facturas, pagos = preparar_datos(
        facturas,
        pagos
    )


    # ==================================================
    # CONCILIACION
    # ==================================================

    facturas = conciliar_pagos(
        facturas,
        pagos
    )


    # ==================================================
    # CREAR CONTROL PAGOS
    # ==================================================

    resultado_final = agregar_pagos_sin_factura(
        facturas,
        pagos
    )


    # ==================================================
    # MOSTRAR CONTROL
    # ==================================================

    print("\n====================================")
    print("CONTROL DE PAGOS")
    print("====================================")

    print(resultado_final)


    # ==================================================
    # CONTROL TOTAL DE PAGOS DEL BANCO
    # ==================================================

    total_pagos_banco = pagos["Importe"].sum()

    total_conciliado = pagos.loc[
        pagos["Usado"] == True,
        "Importe"
    ].sum()

    total_sin_factura = pagos.loc[
        pagos["Usado"] == False,
        "Importe"
    ].sum()


    print("\n====================================")
    print("CONTROL DE IMPORTES")
    print("====================================")

    print(
        f"Total pagos banco: "
        f"${total_pagos_banco:,.2f}"
    )

    print(
        f"Total conciliado: "
        f"${total_conciliado:,.2f}"
    )

    print(
        f"Total sin factura: "
        f"${total_sin_factura:,.2f}"
    )

    print(
        f"Conciliado + sin factura: "
        f"${total_conciliado + total_sin_factura:,.2f}"
    )


    # ==================================================
    # VERIFICACION
    # ==================================================

    diferencia = (
        total_pagos_banco
        -
        (
            total_conciliado
            +
            total_sin_factura
        )
    )


    print(
        f"Diferencia: "
        f"${diferencia:,.2f}"
    )


    # ==================================================
    # PREPARAR DATOS PARA POSTGRESQL
    # ==================================================

    resultado_final["Total"] = pd.to_numeric(
        resultado_final["Total"],
        errors="coerce"
    )


    resultado_final["Nro. Transacción"] = pd.to_numeric(
        resultado_final["Nro. Transacción"],
        errors="coerce"
    )

    resultado_excel = resultado_final.copy()
    resultado_excel["Total"] = resultado_excel["Total"].astype(float)
    resultado_excel["Total"] = resultado_excel["Total"].apply(lambda x: f"${x:,.2f}")
     


    # ==================================================
    # GUARDAR EN POSTGRESQL
    # ==================================================

    cargar_postgresql(
        resultado_excel,
        "control_pagos"
    )


    # ==================================================
    # GUARDAR EXCEL
    # ==================================================

    SALIDAS.mkdir(
        exist_ok=True
    )

    resultado_excel.to_excel(
    SALIDAS / "control_pagos.xlsx",
    index=False
)


    # ==================================================
    # GENERAR ARCHIVO PAGOS BANCO
    # ==================================================

    pagos_banco = generar_pagos_banco(
        pagos,
        facturas
    )


    guardar_pagos_banco(
        pagos_banco
    )


    # ==================================================
    # GUARDAR PAGOS BANCO EN POSTGRESQL
    # ==================================================

    cargar_postgresql(
        pagos_banco,
        "pagos_banco"
    )


    # ==================================================
    # CONSULTA CLIENTE
    # ==================================================

    cuit_cliente = "30547586340"

    consulta = facturas[
        facturas["CUIT"] == cuit_cliente
    ]

    consultapagos = pagos[
        pagos["CUIT"] == cuit_cliente
    ]


    print("\n====================================")
    print("FACTURAS DEL CLIENTE")
    print("====================================")

    print(
        consulta[
            [
                "CUIT",
                "Nro. deComprobante",
                "Razon Social",
                "Total",
                "Estado"
            ]
        ]
    )


    print("\n====================================")
    print("PAGOS DEL BANCO DEL CLIENTE")
    print("====================================")

    print(
        consultapagos[
            [
                "Fecha",
                "CUIT",
                "Importe",
                "Nro. Transacción",
                "Usado"
            ]
        ]
    )


    print("\n====================================")
    print("TIPOS DE DATOS")
    print("====================================")

    print(
        "Total:",
        resultado_final["Total"].dtype
    )

    print(
        "Importe pagos:",
        pagos["Importe"].dtype
    )

    print(
        "Columnas pagos:",
        pagos.columns.tolist()
    )




