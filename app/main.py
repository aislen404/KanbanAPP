from fastapi import FastAPI, Depends, HTTPException, Query, Request, status
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List, Optional
from pydantic import ValidationError
import logging
import os

from app import crud, schemas, models, database
from app.exceptions import (
    TareaNotFoundException,
    ValidacionError,
    EstadoInvalidoError,
    CampoVacioError,
    IDInvalidoError
)

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="API de Gestión de Tareas",
    description="API REST para gestionar tareas con estados y prioridades",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especifica los orígenes permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Obtener directorio de archivos estáticos
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
logger.info(f"Directorio estático: {static_dir}")
logger.info(f"Directorio existe: {os.path.exists(static_dir)}")

# Montar archivos estáticos ANTES de definir las rutas
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
    logger.info("Archivos estáticos montados en /static")
else:
    logger.warning(f"Directorio estático no encontrado: {static_dir}")

# Inicializar base de datos al arrancar
@app.on_event("startup")
def startup_event():
    try:
        database.init_db()
        logger.info("Base de datos inicializada correctamente")
    except Exception as e:
        logger.error(f"Error al inicializar la base de datos: {str(e)}")
        raise


# Manejo global de excepciones
@app.exception_handler(TareaNotFoundException)
async def tarea_not_found_handler(request: Request, exc: TareaNotFoundException):
    """Maneja excepciones de tarea no encontrada"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "Tarea no encontrada",
            "detail": exc.detail,
            "status_code": exc.status_code
        }
    )


@app.exception_handler(ValidacionError)
async def validacion_error_handler(request: Request, exc: ValidacionError):
    """Maneja excepciones de validación"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "Error de validación",
            "detail": exc.detail,
            "status_code": exc.status_code
        }
    )


@app.exception_handler(EstadoInvalidoError)
async def estado_invalido_handler(request: Request, exc: EstadoInvalidoError):
    """Maneja excepciones de estado inválido"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "Transición de estado inválida",
            "detail": exc.detail,
            "status_code": exc.status_code
        }
    )


@app.exception_handler(IDInvalidoError)
async def id_invalido_handler(request: Request, exc: IDInvalidoError):
    """Maneja excepciones de ID inválido"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "ID inválido",
            "detail": exc.detail,
            "status_code": exc.status_code
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Maneja errores de validación de Pydantic"""
    errors = []
    for error in exc.errors():
        field = " -> ".join(str(loc) for loc in error["loc"])
        errors.append({
            "campo": field,
            "mensaje": error["msg"],
            "tipo": error["type"]
        })
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Error de validación de datos",
            "detail": "Los datos proporcionados no son válidos",
            "errores": errors,
            "status_code": status.HTTP_422_UNPROCESSABLE_ENTITY
        }
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    """Maneja errores de SQLAlchemy"""
    logger.error(f"Error de base de datos: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Error de base de datos",
            "detail": "Ocurrió un error al procesar la solicitud. Por favor, intente nuevamente.",
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Maneja cualquier otra excepción no capturada"""
    logger.error(f"Error inesperado: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Error interno del servidor",
            "detail": "Ocurrió un error inesperado. Por favor, contacte al administrador.",
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR
        }
    )


@app.get("/estadisticas", response_model=dict, tags=["Estadísticas"])
def obtener_estadisticas(db: Session = Depends(database.get_db)):
    """
    Obtiene estadísticas y métricas Kanban de las tareas.
    
    Incluye:
    - Total de tareas
    - Distribución por estado y prioridad
    - WIP (Work In Progress)
    - Throughput (tareas completadas por período)
    - Lead Time promedio
    - Cycle Time promedio
    - Tasas de completado y cancelación
    """
    try:
        estadisticas = crud.get_estadisticas(db)
        return estadisticas
    except Exception as e:
        logger.error(f"Error al obtener estadísticas: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al calcular las estadísticas"
        )


@app.get("/", tags=["General"], include_in_schema=False)
async def root():
    """Endpoint raíz - Sirve la aplicación web"""
    static_file = os.path.join(static_dir, "index.html")
    if os.path.exists(static_file):
        logger.info(f"Sirviendo archivo HTML: {static_file}")
        return FileResponse(
            static_file,
            media_type="text/html",
            headers={
                "Cache-Control": "no-cache, no-store, must-revalidate",
                "Pragma": "no-cache",
                "Expires": "0"
            }
        )
    logger.warning(f"Archivo HTML no encontrado: {static_file}")
    return {
        "message": "API de Gestión de Tareas",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "operational",
        "note": "Aplicación web no disponible. Archivos estáticos no encontrados."
    }


@app.get("/tareas", response_model=List[schemas.TareaResponse], tags=["Tareas"])
def listar_tareas(
    skip: int = Query(0, ge=0, description="Número de registros a saltar"),
    limit: int = Query(100, ge=1, le=1000, description="Número máximo de registros a retornar"),
    estado: Optional[models.EstadoTarea] = Query(None, description="Filtrar por estado"),
    prioridad: Optional[models.PrioridadTarea] = Query(None, description="Filtrar por prioridad"),
    db: Session = Depends(database.get_db)
):
    """
    Lista todas las tareas con filtros opcionales.
    
    - **skip**: Número de registros a saltar (paginación)
    - **limit**: Número máximo de registros a retornar
    - **estado**: Filtrar por estado (PENDIENTE, EN_PROGRESO, COMPLETADA, CANCELADA)
    - **prioridad**: Filtrar por prioridad (BAJA, MEDIA, ALTA, URGENTE)
    """
    try:
        tareas = crud.get_tareas(db, skip=skip, limit=limit, estado=estado, prioridad=prioridad)
        return tareas
    except ValidacionError:
        raise
    except Exception as e:
        logger.error(f"Error al listar tareas: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener las tareas"
        )


@app.get("/tareas/{tarea_id}", response_model=schemas.TareaResponse, tags=["Tareas"])
def obtener_tarea(tarea_id: int, db: Session = Depends(database.get_db)):
    """
    Obtiene una tarea específica por su ID.
    
    - **tarea_id**: ID de la tarea a obtener (debe ser un número entero positivo)
    """
    try:
        if tarea_id <= 0:
            raise IDInvalidoError(tarea_id)
        
        tarea = crud.get_tarea(db, tarea_id=tarea_id)
        if tarea is None:
            raise TareaNotFoundException(tarea_id)
        return tarea
    except (TareaNotFoundException, IDInvalidoError):
        raise
    except Exception as e:
        logger.error(f"Error al obtener tarea {tarea_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al obtener la tarea"
        )


@app.post("/tareas", response_model=schemas.TareaResponse, status_code=201, tags=["Tareas"])
def crear_tarea(tarea: schemas.TareaCreate, db: Session = Depends(database.get_db)):
    """
    Crea una nueva tarea.
    
    - **titulo**: Título de la tarea (requerido, 1-200 caracteres)
    - **descripcion**: Descripción detallada (opcional, máximo 1000 caracteres)
    - **estado**: Estado inicial (por defecto: PENDIENTE)
    - **prioridad**: Prioridad (por defecto: MEDIA)
    """
    try:
        nueva_tarea = crud.create_tarea(db=db, tarea=tarea)
        return nueva_tarea
    except (ValidacionError, ValidationError):
        raise
    except Exception as e:
        logger.error(f"Error al crear tarea: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al crear la tarea"
        )


@app.put("/tareas/{tarea_id}", response_model=schemas.TareaResponse, tags=["Tareas"])
def actualizar_tarea(
    tarea_id: int,
    tarea_update: schemas.TareaUpdate,
    db: Session = Depends(database.get_db)
):
    """
    Actualiza una tarea existente.
    
    - **tarea_id**: ID de la tarea a actualizar (debe ser un número entero positivo)
    - Todos los campos son opcionales, solo se actualizan los proporcionados
    - **Reglas de negocio**: 
      - Las tareas COMPLETADAS o CANCELADAS no pueden cambiar de estado
      - PENDIENTE puede cambiar a EN_PROGRESO, COMPLETADA o CANCELADA
      - EN_PROGRESO solo puede cambiar a COMPLETADA o CANCELADA
    """
    try:
        if tarea_id <= 0:
            raise IDInvalidoError(tarea_id)
        
        tarea_actualizada = crud.update_tarea(db=db, tarea_id=tarea_id, tarea_update=tarea_update)
        if tarea_actualizada is None:
            raise TareaNotFoundException(tarea_id)
        return tarea_actualizada
    except (TareaNotFoundException, IDInvalidoError, EstadoInvalidoError, ValidacionError, ValidationError):
        raise
    except Exception as e:
        logger.error(f"Error al actualizar tarea {tarea_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al actualizar la tarea"
        )


@app.delete("/tareas/{tarea_id}", status_code=204, tags=["Tareas"])
def eliminar_tarea(tarea_id: int, db: Session = Depends(database.get_db)):
    """
    Elimina una tarea.
    
    - **tarea_id**: ID de la tarea a eliminar (debe ser un número entero positivo)
    """
    try:
        if tarea_id <= 0:
            raise IDInvalidoError(tarea_id)
        
        eliminada = crud.delete_tarea(db=db, tarea_id=tarea_id)
        if not eliminada:
            raise TareaNotFoundException(tarea_id)
        return JSONResponse(status_code=204, content=None)
    except (TareaNotFoundException, IDInvalidoError, ValidacionError):
        raise
    except Exception as e:
        logger.error(f"Error al eliminar tarea {tarea_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error al eliminar la tarea"
        )
