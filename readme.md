# Sistema de conciliación de pagos

Aplicación desarrollada en Python para procesar información de facturación y pagos bancarios, aplicar reglas de conciliación y generar métricas operativas.

El sistema permite identificar facturas pagadas, facturas impagas, pagos pendientes de revisión y pagos bancarios sin factura.

## Vista general

Este proyecto implementa un proceso ETL que transforma archivos de facturación y pagos bancarios en información consolidada para su análisis y seguimiento.

### Flujo del proceso

```mermaid
flowchart TD
    A[Archivo de facturación Excel] --> C[cargar_datos]
    B[Archivo de pagos bancarios Excel] --> C

    C --> D[preparar_datos]
    D --> E[Limpieza y transformación]
    E --> F[conciliar_pagos]
    F --> G[agregar_pagos_sin_factura]

    G --> H[Resultado consolidado]
    G --> I[Pagos bancarios]

    H --> J[Métricas operativas]
    I --> J

    J --> K[Dashboard Streamlit]
    H --> L[Exportación a Excel]
    J --> M[Historial de conciliaciones]
```

## Funcionalidades

- Procesamiento de archivos de facturación.
- Procesamiento de archivos de pagos bancarios.
- Limpieza y transformación de datos.
- Extracción de CUIT.
- Normalización de fechas.
- Limpieza de importes monetarios.
- Conciliación automática de pagos.
- Detección de pagos bancarios sin factura.
- Generación de resultados consolidados.
- Cálculo de métricas financieras y operativas.
- Visualización mediante dashboard.
- Consulta del historial de conciliaciones.
- Visualización de información por cliente.
- Exportación de resultados a Excel.
- Protección de acceso mediante autenticación.

## Reglas de conciliación

El sistema relaciona las facturas con los pagos bancarios utilizando los siguientes criterios:

- CUIT coincidente.
- Importe coincidente.
- Fecha del pago posterior a la fecha de la factura.
- Pago que no haya sido utilizado anteriormente.

Cuando un pago es utilizado en una conciliación, se marca para evitar que vuelva a asignarse a otra factura.

## Estados de conciliación

El sistema puede generar los siguientes estados:

- `PAGADA`
- `IMPAGA`
- `PAGADO BANCO`
- `PENDIENTE REVISION`
- `PAGO BANCO SIN FACTURA`
- `SIN COINCIDENCIA`

## Proceso ETL

### 1. Extracción

Se leen los archivos de facturación y pagos bancarios desde archivos Excel.

### 2. Transformación

Se realizan las siguientes operaciones:

- Limpieza de valores monetarios.
- Extracción de CUIT desde campos de texto.
- Conversión y normalización de fechas.
- Eliminación de filas que no corresponden a facturas.
- Ordenamiento de registros.
- Preparación de columnas para la conciliación.

### 3. Conciliación

Se buscan pagos compatibles con cada factura utilizando el CUIT, el importe y la fecha.

Los pagos utilizados se marcan para evitar duplicaciones.

### 4. Detección de pagos sin factura

Se identifican pagos bancarios que no tienen una factura relacionada.

El sistema intenta asociarlos con un cliente mediante el CUIT disponible.

### 5. Resultados y métricas

El proceso genera:

- Facturas procesadas.
- Pagos bancarios.
- Resultado consolidado.
- Pagos bancarios sin factura.
- Métricas financieras.
- Métricas operativas.
- Detalle de información por cliente.

## Tecnologías utilizadas

- Python
- Pandas
- NumPy
- Streamlit
- OpenPyXL
- PyArrow
- PostgreSQL
- SQLAlchemy
- Requests
- python-dotenv
- Git
- GitHub

## Estructura del proyecto

```text
ETL_Pagos/
│
├── .streamlit/
│   └── config.toml
│
├── .vscode/
│   └── settings.json
│
├── etl/
│   ├── __init__.py
│   ├── pipeline.py
│   └── resultado.py
│
├── pages/
│   ├── Clientes.py
│   ├── Conciliacion.py
│   ├── Historial.py
│   └── Procesar.py
│
├── src/
│   ├── .env.example
│   ├── __init__.py
│   ├── database.py
│   └── load.py
│
├── .gitignore
├── app.py
├── auth.py
├── usuarios.py
├── requirements.txt
└── README.md
```

### Descripción de los componentes

- **`etl/`**: contiene la lógica principal del procesamiento y la conciliación de datos.
- **`etl/pipeline.py`**: contiene el flujo principal del proceso ETL.
- **`etl/resultado.py`**: contiene funciones relacionadas con la preparación y consolidación de resultados.
- **`pages/`**: contiene las páginas de la aplicación desarrollada con Streamlit.
- **`app.py`**: es el punto de entrada principal de la aplicación.
- **`auth.py`**: contiene la lógica relacionada con la autenticación y protección de acceso.
- **`usuarios.py`**: contiene información o funciones relacionadas con los usuarios.
- **`src/database.py`**: contiene la configuración y las funciones relacionadas con la base de datos.
- **`src/load.py`**: contiene funciones relacionadas con la carga de datos procesados.
- **`src/.env.example`**: contiene una plantilla de variables de entorno.
- **`requirements.txt`**: contiene las dependencias necesarias para ejecutar el proyecto.
- **`.streamlit/config.toml`**: contiene la configuración de la aplicación Streamlit.

### Carpeta `etl`

Contiene la lógica principal del procesamiento de datos.

- `pipeline.py`: contiene el flujo principal del proceso ETL.
- `resultado.py`: contiene funciones relacionadas con la preparación y consolidación de resultados.
- `__init__.py`: permite utilizar la carpeta como paquete de Python.

### Carpeta `pages`

Contiene las páginas de la aplicación desarrollada con Streamlit.

- `Clientes.py`: información relacionada con los clientes.
- `Conciliacion.py`: visualización y gestión de la conciliación.
- `Historial.py`: consulta del historial de procesos.
- `Procesar.py`: carga y procesamiento de archivos.

### Archivo `app.py`

Es el punto de entrada principal de la aplicación.

Se encarga de configurar Streamlit, proteger el acceso, cargar el historial y mostrar el dashboard principal.

### Archivo `auth.py`

Contiene la lógica relacionada con la autenticación y protección de acceso.

### Archivo `usuarios.py`

Contiene información o funciones relacionadas con los usuarios del sistema.

### Archivo `requirements.txt`

Contiene las dependencias necesarias para ejecutar el proyecto.

## Instalación

Clonar el repositorio:

```bash
git clone https://github.com/NikoleMelgar/ETL_Pagos.git
```

Ingresar a la carpeta:

```bash
cd ETL_Pagos
```

Crear un entorno virtual:

```bash
python -m venv .venv
```

Activar el entorno virtual en Windows:

```bash
.venv\Scripts\activate
```

Activar el entorno virtual en Linux o macOS:

```bash
source .venv/bin/activate
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

## Ejecución

Ejecutar la aplicación con:

```bash
python -m streamlit run app.py
```

Luego abrir la dirección local indicada por Streamlit en el navegador.

## Función principal del proceso ETL

El proceso completo es coordinado por la función:

```python
ejecutar_etl(archivo_facturacion, archivo_pagos)
```

Esta función devuelve:

- Facturas procesadas.
- Pagos bancarios.
- Resultado consolidado.
- Pagos sin factura.
- Métricas.
- Detalle por cliente.

## Mejoras futuras

- Incorporar pruebas unitarias.
- Incorporar validaciones de calidad de datos.
- Agregar registros de actividad mediante logging.
- Separar la configuración mediante variables de entorno.
- Conectar el proceso con PostgreSQL.
- Automatizar la ejecución del pipeline.
- Incorporar Docker.
- Incorporar Apache Airflow.
- Incorporar dbt.
- Incorporar pruebas automatizadas.
- Mejorar el manejo de errores.
- Agregar documentación técnica más detallada.

## Autora

**Nikole Melgar**

Proyecto desarrollado como parte de mi formación en Ingeniería de Datos.
