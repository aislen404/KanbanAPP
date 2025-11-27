# 📋 Aplicacion para la gestión de tareas con Kanban

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Sistema completo de gestión de tareas con API REST desarrollada en FastAPI y una interfaz web Kanban moderna. Incluye métricas y estadísticas avanzadas para análisis de productividad.

## 🚀 Características Principales

### Backend (API REST)
- ✅ **CRUD completo** de tareas con validaciones robustas
- ✅ **Estados**: PENDIENTE, EN_PROGRESO, COMPLETADA, CANCELADA
- ✅ **Prioridades**: BAJA, MEDIA, ALTA, URGENTE
- ✅ **Filtros avanzados** por estado y prioridad
- ✅ **Paginación** para grandes volúmenes de datos
- ✅ **Validación de datos** con Pydantic
- ✅ **Reglas de negocio** (transiciones de estado controladas)
- ✅ **Manejo robusto de errores** con excepciones personalizadas
- ✅ **Métricas Kanban** (Throughput, Lead Time, Cycle Time, WIP)
- ✅ **Logging** completo de operaciones
- ✅ **Documentación interactiva** (Swagger UI / ReDoc)
- ✅ **Base de datos SQLite** con SQLAlchemy ORM

### Frontend (Aplicación Web Kanban)
- ✅ **Vista Kanban** con 4 columnas por estado
- ✅ **Drag & Drop** para mover tareas entre columnas
- ✅ **Panel de estadísticas** con métricas en tiempo real
- ✅ **Filtros y búsqueda** avanzada
- ✅ **Interfaz moderna y responsiva**
- ✅ **Notificaciones toast** para feedback del usuario

## 📊 Métricas y Estadísticas Kanban

El sistema incluye un panel completo de estadísticas con las siguientes métricas:

- **Throughput**: Tareas completadas por período (hoy, semana, mes)
- **WIP (Work In Progress)**: Tareas actualmente en progreso
- **Lead Time Promedio**: Tiempo desde creación hasta completado
- **Cycle Time Promedio**: Tiempo en el flujo de trabajo
- **Tasas de Completado y Cancelación**: Porcentajes de éxito
- **Distribución por Estado**: Visualización de tareas por estado
- **Distribución por Prioridad**: Análisis de prioridades
- **Actividad Reciente**: Tareas creadas y completadas por período

## Instalación

1. **Clonar o descargar el proyecto**

2. **Crear un entorno virtual (recomendado):**
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

## Uso

### Iniciar el servidor

```bash
uvicorn app.main:app --reload
```

El servidor se iniciará en `http://localhost:8000`

### Aplicación Web (Kanban)

Una vez iniciado el servidor, puedes acceder a la aplicación web Kanban en:

- **Aplicación Web**: http://localhost:8000/

La aplicación web incluye:
- ✅ **Vista Kanban** con columnas por estado (Pendiente, En Progreso, Completada, Cancelada)
- ✅ **Drag & Drop** para mover tareas entre columnas (cambia el estado automáticamente)
- ✅ **Panel de Estadísticas** con métricas Kanban en tiempo real
- ✅ **Crear/Editar/Eliminar** tareas con formularios modales
- ✅ **Filtros** por prioridad (Baja, Media, Alta, Urgente)
- ✅ **Búsqueda** de tareas por título o descripción
- ✅ **Contadores** de tareas por columna
- ✅ **Indicadores visuales** de prioridad con colores
- ✅ **Interfaz moderna y responsiva** (mobile-friendly)
- ✅ **Notificaciones toast** para feedback del usuario

#### Funcionalidades de la Aplicación Web

**Vista Kanban:**
- Las tareas se organizan en 4 columnas según su estado
- Cada columna muestra un contador de tareas
- Las tarjetas muestran título, descripción, prioridad y fecha de creación

**Drag & Drop:**
- Arrastra una tarea de una columna a otra para cambiar su estado
- La API valida automáticamente si la transición es permitida
- Si la transición no es válida, se muestra un mensaje de error

**Gestión de Tareas:**
- Click en "Nueva Tarea" para crear una tarea
- Click en el icono de editar (✏️) para modificar una tarea
- Click en el icono de eliminar (🗑️) para borrar una tarea
- Los cambios se guardan automáticamente en la base de datos

**Filtros y Búsqueda:**
- Usa el filtro de prioridad para ver solo tareas de una prioridad específica
- Usa la búsqueda para encontrar tareas por título o descripción
- Los filtros se pueden combinar

**Estadísticas:**
- Click en "Estadísticas" para ver el panel de métricas Kanban
- Las métricas se actualizan automáticamente al cambiar las tareas
- Visualización de distribuciones con gráficos de barras
- Métricas de throughput, lead time, cycle time y WIP

### Documentación interactiva

También puedes acceder a:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Endpoints

### GET `/`
Endpoint raíz que devuelve información básica de la API.

### GET `/tareas`
Lista todas las tareas con filtros opcionales.

**Parámetros de consulta:**
- `skip` (int, opcional): Número de registros a saltar (paginación). Default: 0
- `limit` (int, opcional): Número máximo de registros. Default: 100, Máximo: 1000
- `estado` (string, opcional): Filtrar por estado (PENDIENTE, EN_PROGRESO, COMPLETADA, CANCELADA)
- `prioridad` (string, opcional): Filtrar por prioridad (BAJA, MEDIA, ALTA, URGENTE)

**Ejemplo:**
```bash
GET /tareas?estado=EN_PROGRESO&prioridad=ALTA&skip=0&limit=10
```

### GET `/tareas/{tarea_id}`
Obtiene una tarea específica por su ID.

**Ejemplo:**
```bash
GET /tareas/1
```

### POST `/tareas`
Crea una nueva tarea.

**Body (JSON):**
```json
{
  "titulo": "Completar documentación",
  "descripcion": "Revisar y actualizar la documentación del proyecto",
  "estado": "PENDIENTE",
  "prioridad": "ALTA"
}
```

**Campos:**
- `titulo` (string, requerido): Título de la tarea (1-200 caracteres)
- `descripcion` (string, opcional): Descripción detallada (máximo 1000 caracteres)
- `estado` (string, opcional): Estado inicial. Default: "PENDIENTE"
- `prioridad` (string, opcional): Prioridad. Default: "MEDIA"

### PUT `/tareas/{tarea_id}`
Actualiza una tarea existente. Todos los campos son opcionales.

**Body (JSON):**
```json
{
  "titulo": "Título actualizado",
  "estado": "EN_PROGRESO",
  "prioridad": "URGENTE"
}
```

### DELETE `/tareas/{tarea_id}`
Elimina una tarea.

**Ejemplo:**
```bash
DELETE /tareas/1
```

### GET `/estadisticas`
Obtiene estadísticas y métricas Kanban de todas las tareas.

**Respuesta (JSON):**
```json
{
  "total_tareas": 25,
  "tareas_por_estado": {
    "PENDIENTE": 5,
    "EN_PROGRESO": 3,
    "COMPLETADA": 15,
    "CANCELADA": 2
  },
  "tareas_por_prioridad": {
    "BAJA": 8,
    "MEDIA": 10,
    "ALTA": 5,
    "URGENTE": 2
  },
  "wip": 3,
  "throughput": {
    "hoy": 2,
    "semana": 8,
    "mes": 25
  },
  "lead_time_promedio": 48.5,
  "cycle_time_promedio": 24.3,
  "tasa_completado": 60.0,
  "tasa_cancelacion": 8.0
}
```

**Ejemplo:**
```bash
curl -X GET "http://localhost:8000/estadisticas"
```

## Estados y Prioridades

### Estados
- `PENDIENTE`: Tarea creada pero no iniciada
- `EN_PROGRESO`: Tarea en proceso de ejecución
- `COMPLETADA`: Tarea finalizada
- `CANCELADA`: Tarea cancelada

### Prioridades
- `BAJA`: Prioridad baja
- `MEDIA`: Prioridad media (por defecto)
- `ALTA`: Prioridad alta
- `URGENTE`: Prioridad urgente

## Validaciones y Reglas de Negocio

### Validaciones de Campos

#### Título
- **Requerido**: Sí
- **Longitud mínima**: 1 carácter (después de eliminar espacios)
- **Longitud máxima**: 200 caracteres
- **Validación**: No puede estar vacío o contener solo espacios en blanco
- Los espacios al inicio y final se eliminan automáticamente

#### Descripción
- **Requerido**: No (opcional)
- **Longitud máxima**: 1000 caracteres
- **Validación**: Si se proporciona vacía o solo con espacios, se establece como `null`
- Los espacios al inicio y final se eliminan automáticamente

#### Estado
- **Valores permitidos**: PENDIENTE, EN_PROGRESO, COMPLETADA, CANCELADA
- **Valor por defecto**: PENDIENTE

#### Prioridad
- **Valores permitidos**: BAJA, MEDIA, ALTA, URGENTE
- **Valor por defecto**: MEDIA

### Reglas de Transición de Estado

La API valida las transiciones de estado según las siguientes reglas de negocio:

1. **Estados finales**: Las tareas con estado `COMPLETADA` o `CANCELADA` **no pueden cambiar de estado**.
   - Si intentas cambiar el estado de una tarea completada o cancelada, recibirás un error 400.

2. **Desde PENDIENTE**: Puede cambiar a:
   - `EN_PROGRESO`
   - `COMPLETADA`
   - `CANCELADA`

3. **Desde EN_PROGRESO**: Solo puede cambiar a:
   - `COMPLETADA`
   - `CANCELADA`

4. **Mismo estado**: Si intentas establecer el mismo estado actual, la operación se permite (no hay cambio).

### Validaciones de Parámetros

#### IDs
- Deben ser números enteros positivos (mayores que 0)
- IDs negativos o cero generan error 400

#### Paginación
- `skip`: Debe ser >= 0
- `limit`: Debe estar entre 1 y 1000

#### Actualización
- Al actualizar una tarea, debes proporcionar **al menos un campo** para actualizar
- Si intentas actualizar sin campos, recibirás un error 422

## Manejo de Errores

La API implementa un sistema robusto de manejo de errores con respuestas estructuradas:

### Códigos de Estado HTTP

- **200 OK**: Operación exitosa
- **201 Created**: Recurso creado exitosamente
- **204 No Content**: Recurso eliminado exitosamente
- **400 Bad Request**: Solicitud inválida (ID inválido, transición de estado inválida)
- **404 Not Found**: Recurso no encontrado
- **422 Unprocessable Entity**: Error de validación de datos
- **500 Internal Server Error**: Error interno del servidor

### Formato de Respuestas de Error

Todas las respuestas de error siguen un formato consistente:

```json
{
  "error": "Tipo de error",
  "detail": "Descripción detallada del error",
  "status_code": 400
}
```

Para errores de validación (422), se incluye un array de errores:

```json
{
  "error": "Error de validación de datos",
  "detail": "Los datos proporcionados no son válidos",
  "errores": [
    {
      "campo": "body -> titulo",
      "mensaje": "El título no puede estar vacío o contener solo espacios en blanco",
      "tipo": "value_error"
    }
  ],
  "status_code": 422
}
```

### Tipos de Errores

1. **Tarea no encontrada (404)**: Cuando se intenta acceder, actualizar o eliminar una tarea que no existe
2. **ID inválido (400)**: Cuando se proporciona un ID negativo o cero
3. **Transición de estado inválida (400)**: Cuando se intenta cambiar a un estado no permitido
4. **Error de validación (422)**: Cuando los datos proporcionados no cumplen las validaciones
5. **Error de base de datos (500)**: Cuando ocurre un error al interactuar con la base de datos
6. **Error interno (500)**: Para cualquier otro error inesperado

### Logging

La API registra todas las operaciones y errores:
- Operaciones exitosas (creación, actualización, eliminación)
- Errores de base de datos
- Errores inesperados con información completa (stack trace)

Los logs se pueden ver en la consola donde se ejecuta el servidor.

## Ejemplos de uso con cURL

### Crear una tarea
```bash
curl -X POST "http://localhost:8000/tareas" \
  -H "Content-Type: application/json" \
  -d '{
    "titulo": "Implementar nueva funcionalidad",
    "descripcion": "Desarrollar el módulo de autenticación",
    "estado": "PENDIENTE",
    "prioridad": "ALTA"
  }'
```

### Listar todas las tareas
```bash
curl -X GET "http://localhost:8000/tareas"
```

### Obtener una tarea específica
```bash
curl -X GET "http://localhost:8000/tareas/1"
```

### Actualizar una tarea
```bash
curl -X PUT "http://localhost:8000/tareas/1" \
  -H "Content-Type: application/json" \
  -d '{
    "estado": "EN_PROGRESO",
    "prioridad": "URGENTE"
  }'
```

### Eliminar una tarea
```bash
curl -X DELETE "http://localhost:8000/tareas/1"
```

### Filtrar tareas
```bash
curl -X GET "http://localhost:8000/tareas?estado=EN_PROGRESO&prioridad=ALTA"
```

### Ejemplos de Manejo de Errores

#### Error: Tarea no encontrada (404)
```bash
curl -X GET "http://localhost:8000/tareas/999"
```
**Respuesta:**
```json
{
  "error": "Tarea no encontrada",
  "detail": "Tarea con ID 999 no encontrada",
  "status_code": 404
}
```

#### Error: ID inválido (400)
```bash
curl -X GET "http://localhost:8000/tareas/-1"
```
**Respuesta:**
```json
{
  "error": "ID inválido",
  "detail": "ID inválido: -1. El ID debe ser un número entero positivo",
  "status_code": 400
}
```

#### Error: Título vacío (422)
```bash
curl -X POST "http://localhost:8000/tareas" \
  -H "Content-Type: application/json" \
  -d '{"titulo": "   ", "descripcion": "Test"}'
```
**Respuesta:**
```json
{
  "error": "Error de validación de datos",
  "detail": "Los datos proporcionados no son válidos",
  "errores": [
    {
      "campo": "body -> titulo",
      "mensaje": "El título no puede estar vacío o contener solo espacios en blanco",
      "tipo": "value_error"
    }
  ],
  "status_code": 422
}
```

#### Error: Transición de estado inválida (400)
```bash
# Primero, crear una tarea y completarla
curl -X PUT "http://localhost:8000/tareas/1" \
  -H "Content-Type: application/json" \
  -d '{"estado": "COMPLETADA"}'

# Intentar cambiar de COMPLETADA a EN_PROGRESO (no permitido)
curl -X PUT "http://localhost:8000/tareas/1" \
  -H "Content-Type: application/json" \
  -d '{"estado": "EN_PROGRESO"}'
```
**Respuesta:**
```json
{
  "error": "Transición de estado inválida",
  "detail": "Transición de estado inválida: no se puede cambiar de 'COMPLETADA' a 'EN_PROGRESO'",
  "status_code": 400
}
```

#### Error: Actualizar sin campos (422)
```bash
curl -X PUT "http://localhost:8000/tareas/1" \
  -H "Content-Type: application/json" \
  -d '{}'
```
**Respuesta:**
```json
{
  "error": "Error de validación de datos",
  "detail": "Los datos proporcionados no son válidos",
  "errores": [
    {
      "campo": "body",
      "mensaje": "Debe proporcionar al menos un campo para actualizar",
      "tipo": "value_error"
    }
  ],
  "status_code": 422
}
```

## 📁 Estructura del Proyecto

```
UOC_DEMO_API/
├── app/
│   ├── __init__.py
│   ├── main.py          # Aplicación FastAPI, endpoints y manejo de errores
│   ├── models.py        # Modelos de base de datos (SQLAlchemy)
│   ├── schemas.py       # Esquemas Pydantic para validación
│   ├── crud.py          # Operaciones CRUD y cálculo de estadísticas
│   ├── database.py      # Configuración de base de datos SQLite
│   └── exceptions.py    # Excepciones personalizadas
├── static/              # Archivos estáticos de la aplicación web
│   ├── index.html       # Interfaz Kanban HTML
│   ├── styles.css       # Estilos CSS modernos y responsivos
│   └── app.js           # Lógica JavaScript (API calls, drag & drop, estadísticas)
├── .gitignore          # Archivos a ignorar en Git
├── requirements.txt     # Dependencias del proyecto
├── README.md           # Este archivo
└── tareas.db           # Base de datos SQLite (se crea automáticamente)
```

## 🛠️ Tecnologías Utilizadas

### Backend
- **FastAPI** 0.104.1 - Framework web moderno y rápido para Python
- **SQLAlchemy** 2.0.23 - ORM para interactuar con la base de datos
- **Pydantic** 2.5.0 - Validación de datos y serialización
- **Uvicorn** 0.24.0 - Servidor ASGI de alto rendimiento
- **SQLite** - Base de datos ligera y embebida

### Frontend
- **HTML5** - Estructura semántica
- **CSS3** - Estilos modernos con variables CSS y animaciones
- **JavaScript (ES6+)** - Lógica de la aplicación, drag & drop, consumo de API
- **Font Awesome** - Iconos

## 📝 Requisitos Previos

- Python 3.11 o superior
- pip (gestor de paquetes de Python)

## 🔧 Instalación y Configuración

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/UOC_DEMO_API.git
cd UOC_DEMO_API
```

### 2. Crear entorno virtual (recomendado)

```bash
python -m venv venv

# En Linux/Mac:
source venv/bin/activate

# En Windows:
venv\Scripts\activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

## 🚀 Uso

### Iniciar el servidor

```bash
uvicorn app.main:app --reload
```

El servidor se iniciará en `http://localhost:8000`

### Acceder a la aplicación

- **Aplicación Web Kanban**: http://localhost:8000/
- **Documentación Swagger UI**: http://localhost:8000/docs
- **Documentación ReDoc**: http://localhost:8000/redoc
- **API de Estadísticas**: http://localhost:8000/estadisticas

## 📚 Documentación de la API

La documentación interactiva está disponible en:
- **Swagger UI**: `/docs` - Interfaz interactiva para probar los endpoints
- **ReDoc**: `/redoc` - Documentación alternativa con mejor formato

## 🧪 Pruebas

Para probar la API puedes usar:

1. **Swagger UI** en `/docs` - Interfaz web interactiva
2. **cURL** - Ver ejemplos en la sección de ejemplos
3. **Postman** - Importar la colección desde Swagger
4. **Aplicación Web** - Interfaz Kanban completa

## 📌 Notas Importantes

- La base de datos SQLite (`tareas.db`) se crea automáticamente al iniciar la aplicación
- Los timestamps de creación y actualización se gestionan automáticamente
- La aplicación web está completamente integrada con la API REST
- Las estadísticas se calculan en tiempo real desde la base de datos
- El sistema valida automáticamente las transiciones de estado según reglas de negocio

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 👤 Autor

Tu nombre - [@tu-usuario](https://github.com/tu-usuario)

## 🙏 Agradecimientos

- FastAPI por el excelente framework
- SQLAlchemy por el ORM robusto
- La comunidad de Python por las herramientas y recursos

---

⭐ Si este proyecto te ha sido útil, considera darle una estrella en GitHub

