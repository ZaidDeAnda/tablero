# Tablero# Tablero de Indicadores SII

Aplicación desarrollada en **Streamlit** para visualizar indicadores, reportes y tableros relacionados con la Secretaría de Igualdad e Inclusión.

## Descripción

Este proyecto contiene un tablero interactivo que centraliza distintas visualizaciones e indicadores de la Secretaría de Igualdad e Inclusión. La aplicación permite consultar reportes embebidos de Power BI, visualizar información de programas sociales, revisar indicadores del Sistema CHECS, consultar mapas, analizar tickets y mostrar información relacionada con centros comunitarios.

El acceso a las visualizaciones se controla mediante un sistema básico de autenticación, donde cada usuario puede tener permisos distintos según los módulos asignados.

## Funcionalidades principales

- Inicio de sesión con usuario y contraseña.
- Visualización de tableros embebidos de Power BI.
- Consulta de indicadores principales.
- Consulta de indicadores de gabinete.
- Visualización de información de primera infancia.
- Consulta de estatus del Sistema CHECS.
- Visualización del algoritmo de pobreza.
- Consulta de mapas y fichas de áreas prioritarias.
- Visualización de mapas de distritos electorales.
- Consulta y resumen del sistema de tickets.
- Conexión con bases de datos SQL Server.
- Conexión con MongoDB para consulta de información.
- Filtros interactivos por sexo, edad, municipio, origen y programa.

## Archivos principales

```text
.
├── README.md
├── resumen_indicadores.py
├── config.yaml
└── utils
    ├── authentication.py
    ├── buttons.py
    ├── config.py
    ├── database.py
    ├── mapas
    └── tickets
```

### `resumen_indicadores.py`

Archivo principal de la aplicación. Configura la página de Streamlit, muestra el título del tablero y ejecuta el sistema de autenticación antes de cargar las visualizaciones disponibles.

### `config.yaml`

Archivo de configuración utilizado para almacenar parámetros de conexión, principalmente relacionados con MongoDB.

### `utils/authentication.py`

Contiene la lógica de autenticación de usuarios. Define usuarios, contraseñas y permisos de acceso a los diferentes módulos del tablero.

### `utils/buttons.py`

Contiene las funciones que renderizan cada sección del tablero. Incluye visualizaciones embebidas de Power BI, consultas a bases de datos, filtros, tablas, mapas y gráficas.

### `utils/config.py`

Clase auxiliar para leer el archivo `config.yaml` y cargar la configuración del proyecto.

### `utils/database.py`

Funciones auxiliares para conectarse a MongoDB, transformar datos en DataFrames y generar gráficas utilizadas en el tablero.

### `utils/mapas`

Carpeta destinada a almacenar imágenes o recursos relacionados con mapas.

### `utils/tickets`

Carpeta con archivos auxiliares para el módulo de tickets.

## Requisitos

Para ejecutar el proyecto se recomienda contar con Python 3.8 o superior.

Instala las dependencias principales con:

```bash
pip install streamlit pandas matplotlib sqlalchemy plotly pymongo pillow pyyaml
```

En caso de usar conexión con SQL Server, también puede ser necesario instalar un driver compatible, por ejemplo:

```bash
pip install pyodbc
```

IMPORTANTE: para funcionar, este archivo necesita un `config.yml` que con la estructura:

```yaml
db_mongo:
  user: 
  password: 
  cluster: 
```

## Ejecución

Para correr la aplicación localmente:

```bash
streamlit run resumen_indicadores.py
```

Después de ejecutar el comando, Streamlit abrirá la aplicación en el navegador.

## Uso esperado

1. Ejecutar la aplicación con Streamlit.
2. Ingresar usuario y contraseña en la barra lateral.
3. Seleccionar una visualización disponible desde el menú lateral.
4. Aplicar filtros cuando el módulo lo permita.
5. Consultar tablas, gráficas, mapas o reportes embebidos.

## Módulos disponibles

El tablero incluye distintas secciones, entre ellas:

- Indicadores principales.
- Indicadores de gabinete.
- Primera infancia.
- Sistema CHECS.
- Algoritmo de pobreza.
- Ficha de áreas prioritarias.
- Mapas de distritos electorales.
- Sistema de tickets.

## Tecnologías utilizadas

- Python
- Streamlit
- Pandas
- Matplotlib
- Plotly
- SQLAlchemy
- MongoDB
- PyMongo
- Power BI Embedded
- YAML

## Consideraciones importantes

Actualmente el proyecto contiene credenciales y parámetros de conexión escritos directamente en el código y en archivos de configuración. Para un entorno productivo, se recomienda mover esta información a variables de entorno o a un sistema seguro de secretos.

Ejemplo recomendado:

```python
import os

USERNAME = os.getenv("DB_USERNAME")
PASSWORD = os.getenv("DB_PASSWORD")
SERVER = os.getenv("DB_SERVER")
DATABASE = os.getenv("DB_NAME")
```

## Objetivo del proyecto

Centralizar en una sola aplicación la consulta de indicadores, mapas, reportes y sistemas de seguimiento utilizados por la Secretaría de Igualdad e Inclusión, facilitando el acceso a información clave para análisis y toma de decisiones.

## Estado del proyecto

Proyecto en desarrollo para uso interno en actividades de seguimiento, consulta y visualización de indicadores institucionales.