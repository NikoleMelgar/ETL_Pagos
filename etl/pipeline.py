import pandas as pd
import re
from src.load import cargar_postgresql
from io import BytesIO
#from src.load import cargar_postgresql


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def obtener_cuit(texto):

    if pd.isna(texto):
        return None

    encontrado = re.search(
        r"\d{11}",
        str(texto)
    )

    if encontrado:
        return encontrado.group()

    return None


def limpiar_importe(valor):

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


# ============================================================
# EXTRACT
# ============================================================

def cargar_datos(
    archivo_facturacion,
    archivo_pagos
):

    # --------------------------------------------------------
    # FACTURACIÓN
    # --------------------------------------------------------

    facturas = pd.read_excel(
        archivo_facturacion,
        header=1
    )

    # --------------------------------------------------------
    # PAGOS
    # --------------------------------------------------------

    pagos = pd.read_excel(
        archivo_pagos,
        header=2
    )

    return facturas, pagos


# ============================================================
# TRANSFORMACIÓN
# ============================================================

def preparar_datos(
    facturas,
    pagos
):

    facturas = facturas.copy()
    pagos = pagos.copy()

    # --------------------------------------------------------
    # ELIMINAR FILAS QUE NO SON FACTURAS
    # --------------------------------------------------------

    facturas = facturas[
        facturas["Fechacomprobante"]
        != "Fechacomprobante"
    ].copy()

    # --------------------------------------------------------
    # LIMPIAR IMPORTES
    # --------------------------------------------------------

    facturas["Total"] = (
        facturas["Total"]
        .apply(limpiar_importe)
    )

    pagos["Importe"] = (
        pagos["Importe"]
        .apply(limpiar_importe_pagos)
    )

    # --------------------------------------------------------
    # EXTRAER CUIT
    # --------------------------------------------------------

    facturas["CUIT"] = (
        facturas["Identificacion"]
        .apply(obtener_cuit)
    )

    pagos["CUIT"] = (
        pagos["Descripción"]
        .apply(obtener_cuit)
    )

    # --------------------------------------------------------
    # FECHAS
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # ORDENAR
    # --------------------------------------------------------

    facturas = facturas.sort_values(
        [
            "CUIT",
            "Fechacomprobante"
        ]
    )

    pagos = pagos.sort_values(
        [
            "CUIT",
            "Fecha"
        ]
    )

    # --------------------------------------------------------
    # COLUMNAS DE CONTROL
    # --------------------------------------------------------

    facturas["Estado"] = "PENDIENTE"

    facturas["Nro. Transacción"] = None

    facturas["Fecha Pago"] = pd.NaT

    pagos["Usado"] = False

    return facturas, pagos


# ============================================================
# CONCILIACIÓN
# ============================================================

def conciliar_pagos(
    facturas,
    pagos
):

    facturas = facturas.copy()
    pagos = pagos.copy()

    for indice_factura, factura in facturas.iterrows():

        cuit = factura["CUIT"]

        total = factura["Total"]

        estado_manual = factura["Estado delpago"]

        fecha_comprobante = factura[
            "Fechacomprobante"
        ]

        coincidencias = pagos[
            (pagos["CUIT"] == cuit)
            &
            (pagos["Importe"] == total)
            &
            (pagos["Usado"] == False)
            &
            (pagos["Fecha"] > fecha_comprobante)
        ]

        # ----------------------------------------------------
        # PAGO EN BANCO ENCONTRADO
        # ----------------------------------------------------

        if not coincidencias.empty:

            pago = coincidencias.iloc[0]

            facturas.at[
                indice_factura,
                "Estado"
            ] = "PAGADO BANCO"

            facturas.at[
                indice_factura,
                "Nro. Transacción"
            ] = pago[
                "Nro. Transacción"
            ]

            facturas.at[
                indice_factura,
                "Fecha Pago"
            ] = pago[
                "Fecha"
            ]

            pagos.at[
                pago.name,
                "Usado"
            ] = True

        # ----------------------------------------------------
        # PAGO MANUAL
        # ----------------------------------------------------

        elif estado_manual == "PAGADA":

            facturas.at[
                indice_factura,
                "Estado"
            ] = "PAGADO MANUAL"

        # ----------------------------------------------------
        # IMPAGA
        # ----------------------------------------------------

        elif estado_manual == "IMPAGA":

            facturas.at[
                indice_factura,
                "Estado"
            ] = "IMPAGA"

        # ----------------------------------------------------
        # PENDIENTE
        # ----------------------------------------------------

        else:

            facturas.at[
                indice_factura,
                "Estado"
            ] = "PENDIENTE REVISION"

    return facturas, pagos


# ============================================================
# AGREGAR PAGOS SIN FACTURA
# ============================================================

def agregar_pagos_sin_factura(
    facturas,
    pagos
):

    facturas_resultado = facturas.copy()

    # --------------------------------------------------------
    # ESTADO CONCILIACIÓN BANCO
    # --------------------------------------------------------

    facturas_resultado[
        "Estado Conciliación Banco"
    ] = facturas_resultado[
        "Estado"
    ].map(
        lambda estado:
            "CONCILIADO"
            if estado == "PAGADO BANCO"
            else estado
    )

    # --------------------------------------------------------
    # PAGOS SIN FACTURA
    # --------------------------------------------------------

    pagos_sin_factura = pagos[
        pagos["Usado"] == False
    ].copy()

    if pagos_sin_factura.empty:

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

        return facturas_resultado[
            columnas
        ]

    # --------------------------------------------------------
    # BUSCAR RAZÓN SOCIAL
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # CREAR COLUMNAS
    # --------------------------------------------------------

    pagos_sin_factura[
        "Fechacomprobante"
    ] = pd.NaT

    pagos_sin_factura[
        "Tipo deComprobante"
    ] = None

    pagos_sin_factura[
        "Nro. deComprobante"
    ] = None

    pagos_sin_factura[
        "Total"
    ] = pagos_sin_factura[
        "Importe"
    ]

    pagos_sin_factura[
        "Fecha Pago"
    ] = pagos_sin_factura[
        "Fecha"
    ]

    pagos_sin_factura[
        "Estado"
    ] = "PAGO BANCO SIN FACTURA"

    pagos_sin_factura[
        "Estado Conciliación Banco"
    ] = "SIN COINCIDENCIA"

    # --------------------------------------------------------
    # COLUMNAS FINALES
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # UNIR RESULTADOS
    # --------------------------------------------------------

    resultado = pd.concat(
        [
            facturas_resultado,
            pagos_sin_factura
        ],
        ignore_index=True
    )

    resultado = resultado.sort_values(
        [
            "CUIT",
            "Fechacomprobante",
            "Fecha Pago"
        ],
        na_position="last"
    ).reset_index(
        drop=True
    )

    return resultado


# ============================================================
# GENERAR PAGOS BANCO
# ============================================================

def generar_pagos_banco(
    pagos,
    facturas
):

    pagos_banco = pagos[
        [
            "Fecha",
            "CUIT",
            "Importe",
            "Nro. Transacción"
        ]
    ].copy()

    # --------------------------------------------------------
    # RENOMBRAR FECHA
    # --------------------------------------------------------

    pagos_banco = pagos_banco.rename(
        columns={
            "Fecha": "Fecha Pago"
        }
    )

    # --------------------------------------------------------
    # BUSCAR RAZÓN SOCIAL
    # --------------------------------------------------------

    razon_social = (
        facturas[
            [
                "CUIT",
                "Razon Social"
            ]
        ]
        .drop_duplicates("CUIT")
    )

    pagos_banco = pagos_banco.merge(
        razon_social,
        on="CUIT",
        how="left"
    )

    # --------------------------------------------------------
    # ORDEN COLUMNAS
    # --------------------------------------------------------

    pagos_banco = pagos_banco[
        [
            "Fecha Pago",
            "Nro. Transacción",
            "CUIT",
            "Razon Social",
            "Importe"
        ]
    ]

    pagos_banco = pagos_banco.sort_values(
        [
            "CUIT",
            "Fecha Pago"
        ]
    ).reset_index(
        drop=True
    )

    return pagos_banco


# ============================================================
# EJECUTAR ETL COMPLETO
# ============================================================

def ejecutar_etl(
    archivo_facturacion,
    archivo_pagos
):

    # ========================================================
    # 1. EXTRACT
    # ========================================================

    facturas, pagos = cargar_datos(
        archivo_facturacion,
        archivo_pagos
    )

    # ========================================================
    # 2. TRANSFORM
    # ========================================================

    facturas, pagos = preparar_datos(
        facturas,
        pagos
    )

    # ========================================================
    # 3. CONCILIACIÓN
    # ========================================================

    facturas, pagos = conciliar_pagos(
        facturas,
        pagos
    )

    # ========================================================
    # 4. RESULTADO FINAL
    # ========================================================

    resultado_final = agregar_pagos_sin_factura(
        facturas,
        pagos
    )

    # ========================================================
    # 5. PAGOS BANCO
    # ========================================================

    pagos_banco = generar_pagos_banco(
        pagos,
        facturas
    )

    # ========================================================
    # 6. MÉTRICAS
    # ========================================================

    total_facturado = (
        pd.to_numeric(
            facturas["Total"],
            errors="coerce"
        )
        .fillna(0)
        .sum()
    )

    total_pagos_banco = (
        pd.to_numeric(
            pagos["Importe"],
            errors="coerce"
        )
        .fillna(0)
        .sum()
    )

    total_conciliado = (
        pagos.loc[
            pagos["Usado"] == True,
            "Importe"
        ]
        .fillna(0)
        .sum()
    )

    total_sin_factura = (
        pagos.loc[
            pagos["Usado"] == False,
            "Importe"
        ]
        .fillna(0)
        .sum()
    )

    cantidad_conciliados = (
        facturas["Estado"]
        .eq("PAGADO BANCO")
        .sum()
    )

    cantidad_sin_factura = (
        pagos["Usado"]
        .eq(False)
        .sum()
    )

    diferencia = (
        total_pagos_banco
        -
        (
            total_conciliado
            +
            total_sin_factura
        )
    )

    metricas = {

        "cantidad_facturas":
            len(facturas),

        "cantidad_pagos":
            len(pagos),

        "cantidad_conciliados":
            int(cantidad_conciliados),

        "cantidad_sin_factura":
            int(cantidad_sin_factura),

        "total_facturado":
            float(total_facturado),

        "total_pagos_banco":
            float(total_pagos_banco),

        "total_conciliado":
            float(total_conciliado),

        "total_sin_factura":
            float(total_sin_factura),

        "diferencia":
            float(diferencia)
    }

    # ========================================================
    # 7. PREPARAR PARA POSTGRESQL
    # ========================================================

    resultado_postgres = resultado_final.copy()

    resultado_postgres["Total"] = pd.to_numeric(
        resultado_postgres["Total"],
        errors="coerce"
    )

    resultado_postgres[
        "Nro. Transacción"
    ] = pd.to_numeric(
        resultado_postgres[
            "Nro. Transacción"
        ],
        errors="coerce"
    )

    # ========================================================
    # 8. GUARDAR CONTROL PAGOS
    # ========================================================

    cargar_postgresql(
        resultado_postgres,
        "control_pagos"
    )

    # ========================================================
    # 9. GUARDAR PAGOS BANCO
    # ========================================================

    pagos_postgres = pagos_banco.copy()

    pagos_postgres["Importe"] = pd.to_numeric(
        pagos_postgres["Importe"],
        errors="coerce"
    )

    pagos_postgres[
        "Nro. Transacción"
    ] = pd.to_numeric(
        pagos_postgres[
            "Nro. Transacción"
        ],
        errors="coerce"
    )

    cargar_postgresql(
        pagos_postgres,
        "pagos_banco"
    )

    # ========================================================
    # 10. DEVOLVER RESULTADOS A STREAMLIT
    # ========================================================

 

    detalle_clientes = (
    facturas[
        [
            "CUIT",
            "Razon Social"
        ]
    ]
    .dropna(subset=["CUIT"])
    .drop_duplicates("CUIT")
    .reset_index(drop=True)
)

    return {

    "facturas":
        facturas,

    "pagos":
        pagos,

    "resultado":
        resultado_final,

    "pagos_banco":
        pagos_banco,

    "metricas":
        metricas,

    "detalle_clientes":
        detalle_clientes,
}