from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from sqlalchemy import func, case
from typing import List, Optional, Dict
from datetime import datetime, timedelta
from app import models, schemas
from app.exceptions import EstadoInvalidoError, ValidacionError
import logging

logger = logging.getLogger(__name__)


def validar_transicion_estado(estado_actual: models.EstadoTarea, estado_nuevo: models.EstadoTarea) -> bool:
    """
    Valida si una transición de estado es válida.
    
    Reglas de negocio:
    - COMPLETADA y CANCELADA son estados finales (no se pueden cambiar)
    - PENDIENTE puede cambiar a EN_PROGRESO, COMPLETADA o CANCELADA
    - EN_PROGRESO puede cambiar a COMPLETADA o CANCELADA
    """
    if estado_actual == estado_nuevo:
        return True  # No hay cambio, es válido
    
    # Estados finales no pueden cambiar
    if estado_actual in [models.EstadoTarea.COMPLETADA, models.EstadoTarea.CANCELADA]:
        return False
    
    # PENDIENTE puede cambiar a cualquier estado excepto a sí mismo
    if estado_actual == models.EstadoTarea.PENDIENTE:
        return estado_nuevo in [
            models.EstadoTarea.EN_PROGRESO,
            models.EstadoTarea.COMPLETADA,
            models.EstadoTarea.CANCELADA
        ]
    
    # EN_PROGRESO solo puede cambiar a COMPLETADA o CANCELADA
    if estado_actual == models.EstadoTarea.EN_PROGRESO:
        return estado_nuevo in [
            models.EstadoTarea.COMPLETADA,
            models.EstadoTarea.CANCELADA
        ]
    
    return False


def get_tarea(db: Session, tarea_id: int) -> Optional[models.Tarea]:
    """Obtiene una tarea por su ID"""
    try:
        if tarea_id <= 0:
            raise ValueError(f"ID inválido: {tarea_id}")
        return db.query(models.Tarea).filter(models.Tarea.id == tarea_id).first()
    except Exception as e:
        logger.error(f"Error al obtener tarea {tarea_id}: {str(e)}")
        raise


def get_tareas(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    estado: Optional[models.EstadoTarea] = None,
    prioridad: Optional[models.PrioridadTarea] = None
) -> List[models.Tarea]:
    """Obtiene todas las tareas con filtros opcionales"""
    try:
        if skip < 0:
            raise ValueError("El parámetro 'skip' no puede ser negativo")
        if limit < 1 or limit > 1000:
            raise ValueError("El parámetro 'limit' debe estar entre 1 y 1000")
        
        query = db.query(models.Tarea)
        
        if estado:
            query = query.filter(models.Tarea.estado == estado)
        if prioridad:
            query = query.filter(models.Tarea.prioridad == prioridad)
        
        return query.offset(skip).limit(limit).all()
    except ValueError as e:
        raise ValidacionError(str(e))
    except Exception as e:
        logger.error(f"Error al obtener tareas: {str(e)}")
        raise


def create_tarea(db: Session, tarea: schemas.TareaCreate) -> models.Tarea:
    """Crea una nueva tarea"""
    try:
        db_tarea = models.Tarea(
            titulo=tarea.titulo,
            descripcion=tarea.descripcion,
            estado=tarea.estado or models.EstadoTarea.PENDIENTE,
            prioridad=tarea.prioridad or models.PrioridadTarea.MEDIA
        )
        db.add(db_tarea)
        db.commit()
        db.refresh(db_tarea)
        logger.info(f"Tarea creada exitosamente con ID: {db_tarea.id}")
        return db_tarea
    except IntegrityError as e:
        db.rollback()
        logger.error(f"Error de integridad al crear tarea: {str(e)}")
        raise ValidacionError("Error al crear la tarea. Verifique los datos proporcionados.")
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Error de base de datos al crear tarea: {str(e)}")
        raise ValidacionError("Error de base de datos al crear la tarea.")
    except Exception as e:
        db.rollback()
        logger.error(f"Error inesperado al crear tarea: {str(e)}")
        raise


def update_tarea(
    db: Session,
    tarea_id: int,
    tarea_update: schemas.TareaUpdate
) -> Optional[models.Tarea]:
    """Actualiza una tarea existente"""
    try:
        if tarea_id <= 0:
            raise ValueError(f"ID inválido: {tarea_id}")
        
        db_tarea = get_tarea(db, tarea_id)
        if not db_tarea:
            return None
        
        update_data = tarea_update.model_dump(exclude_unset=True)
        
        # Validar transición de estado si se está cambiando
        if 'estado' in update_data and update_data['estado'] != db_tarea.estado:
            nuevo_estado = update_data['estado']
            if not validar_transicion_estado(db_tarea.estado, nuevo_estado):
                raise EstadoInvalidoError(db_tarea.estado.value, nuevo_estado.value)
        
        # Aplicar actualizaciones
        for field, value in update_data.items():
            setattr(db_tarea, field, value)
        
        db.commit()
        db.refresh(db_tarea)
        logger.info(f"Tarea {tarea_id} actualizada exitosamente")
        return db_tarea
    except (EstadoInvalidoError, ValueError) as e:
        db.rollback()
        raise
    except IntegrityError as e:
        db.rollback()
        logger.error(f"Error de integridad al actualizar tarea {tarea_id}: {str(e)}")
        raise ValidacionError("Error al actualizar la tarea. Verifique los datos proporcionados.")
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Error de base de datos al actualizar tarea {tarea_id}: {str(e)}")
        raise ValidacionError("Error de base de datos al actualizar la tarea.")
    except Exception as e:
        db.rollback()
        logger.error(f"Error inesperado al actualizar tarea {tarea_id}: {str(e)}")
        raise


def delete_tarea(db: Session, tarea_id: int) -> bool:
    """Elimina una tarea"""
    try:
        if tarea_id <= 0:
            raise ValueError(f"ID inválido: {tarea_id}")
        
        db_tarea = get_tarea(db, tarea_id)
        if not db_tarea:
            return False
        
        db.delete(db_tarea)
        db.commit()
        logger.info(f"Tarea {tarea_id} eliminada exitosamente")
        return True
    except ValueError as e:
        db.rollback()
        raise ValidacionError(str(e))
    except SQLAlchemyError as e:
        db.rollback()
        logger.error(f"Error de base de datos al eliminar tarea {tarea_id}: {str(e)}")
        raise ValidacionError("Error de base de datos al eliminar la tarea.")
    except Exception as e:
        db.rollback()
        logger.error(f"Error inesperado al eliminar tarea {tarea_id}: {str(e)}")
        raise


def get_estadisticas(db: Session) -> Dict:
    """Calcula estadísticas y métricas Kanban de las tareas"""
    try:
        todas_las_tareas = db.query(models.Tarea).all()
        
        if not todas_las_tareas:
            return {
                "total_tareas": 0,
                "tareas_por_estado": {},
                "tareas_por_prioridad": {},
                "wip": 0,
                "throughput": {
                    "hoy": 0,
                    "semana": 0,
                    "mes": 0
                },
                "lead_time_promedio": None,
                "cycle_time_promedio": None,
                "tasa_completado": 0,
                "tasa_cancelacion": 0,
                "tareas_recientes": {
                    "completadas_hoy": 0,
                    "completadas_semana": 0,
                    "completadas_mes": 0,
                    "creadas_hoy": 0,
                    "creadas_semana": 0,
                    "creadas_mes": 0
                }
            }
        
        ahora = datetime.now()
        hoy = ahora.replace(hour=0, minute=0, second=0, microsecond=0)
        semana_pasada = hoy - timedelta(days=7)
        mes_pasado = hoy - timedelta(days=30)
        
        # Tareas por estado
        tareas_por_estado = {}
        for estado in models.EstadoTarea:
            count = len([t for t in todas_las_tareas if t.estado == estado])
            tareas_por_estado[estado.value] = count
        
        # Tareas por prioridad
        tareas_por_prioridad = {}
        for prioridad in models.PrioridadTarea:
            count = len([t for t in todas_las_tareas if t.prioridad == prioridad])
            tareas_por_prioridad[prioridad.value] = count
        
        # WIP (Work In Progress) - tareas en progreso
        wip = tareas_por_estado.get("EN_PROGRESO", 0)
        
        # Tareas completadas
        tareas_completadas = [t for t in todas_las_tareas if t.estado == models.EstadoTarea.COMPLETADA]
        tareas_canceladas = [t for t in todas_las_tareas if t.estado == models.EstadoTarea.CANCELADA]
        
        # Throughput (tareas completadas por período)
        completadas_hoy = [t for t in tareas_completadas 
                          if t.fecha_actualizacion and t.fecha_actualizacion >= hoy]
        completadas_semana = [t for t in tareas_completadas 
                             if t.fecha_actualizacion and t.fecha_actualizacion >= semana_pasada]
        completadas_mes = [t for t in tareas_completadas 
                           if t.fecha_actualizacion and t.fecha_actualizacion >= mes_pasado]
        
        # Tareas creadas por período
        creadas_hoy = [t for t in todas_las_tareas if t.fecha_creacion >= hoy]
        creadas_semana = [t for t in todas_las_tareas if t.fecha_creacion >= semana_pasada]
        creadas_mes = [t for t in todas_las_tareas if t.fecha_creacion >= mes_pasado]
        
        # Lead Time (tiempo desde creación hasta completado)
        lead_times = []
        for tarea in tareas_completadas:
            if tarea.fecha_creacion and tarea.fecha_actualizacion:
                lead_time = (tarea.fecha_actualizacion - tarea.fecha_creacion).total_seconds() / 3600  # en horas
                lead_times.append(lead_time)
        
        lead_time_promedio = sum(lead_times) / len(lead_times) if lead_times else None
        
        # Cycle Time (tiempo desde EN_PROGRESO hasta COMPLETADA)
        cycle_times = []
        for tarea in tareas_completadas:
            # Para simplificar, usamos la diferencia entre creación y completado
            # En un sistema real, necesitarías un historial de cambios de estado
            if tarea.fecha_creacion and tarea.fecha_actualizacion:
                cycle_time = (tarea.fecha_actualizacion - tarea.fecha_creacion).total_seconds() / 3600
                cycle_times.append(cycle_time)
        
        cycle_time_promedio = sum(cycle_times) / len(cycle_times) if cycle_times else None
        
        # Tasas
        total_tareas = len(todas_las_tareas)
        tasa_completado = (len(tareas_completadas) / total_tareas * 100) if total_tareas > 0 else 0
        tasa_cancelacion = (len(tareas_canceladas) / total_tareas * 100) if total_tareas > 0 else 0
        
        return {
            "total_tareas": total_tareas,
            "tareas_por_estado": tareas_por_estado,
            "tareas_por_prioridad": tareas_por_prioridad,
            "wip": wip,
            "throughput": {
                "hoy": len(completadas_hoy),
                "semana": len(completadas_semana),
                "mes": len(completadas_mes)
            },
            "lead_time_promedio": round(lead_time_promedio, 2) if lead_time_promedio else None,
            "cycle_time_promedio": round(cycle_time_promedio, 2) if cycle_time_promedio else None,
            "tasa_completado": round(tasa_completado, 2),
            "tasa_cancelacion": round(tasa_cancelacion, 2),
            "tareas_recientes": {
                "completadas_hoy": len(completadas_hoy),
                "completadas_semana": len(completadas_semana),
                "completadas_mes": len(completadas_mes),
                "creadas_hoy": len(creadas_hoy),
                "creadas_semana": len(creadas_semana),
                "creadas_mes": len(creadas_mes)
            }
        }
    except Exception as e:
        logger.error(f"Error al calcular estadísticas: {str(e)}")
        raise
