from pydantic import BaseModel, Field, field_validator, model_validator
from datetime import datetime
from typing import Optional
from app.models import EstadoTarea, PrioridadTarea
import re


class TareaBase(BaseModel):
    titulo: str = Field(..., min_length=1, max_length=200, description="Título de la tarea")
    descripcion: Optional[str] = Field(None, max_length=1000, description="Descripción detallada de la tarea")
    estado: EstadoTarea = Field(default=EstadoTarea.PENDIENTE, description="Estado actual de la tarea")
    prioridad: PrioridadTarea = Field(default=PrioridadTarea.MEDIA, description="Prioridad de la tarea")

    @field_validator('titulo')
    @classmethod
    def validar_titulo(cls, v: str) -> str:
        """Valida que el título no esté vacío después de eliminar espacios"""
        if not v or not v.strip():
            raise ValueError("El título no puede estar vacío o contener solo espacios en blanco")
        # Eliminar espacios al inicio y final
        titulo_limpio = v.strip()
        # Validar que no tenga solo espacios
        if not titulo_limpio:
            raise ValueError("El título no puede estar vacío o contener solo espacios en blanco")
        # Validar longitud después de limpiar
        if len(titulo_limpio) > 200:
            raise ValueError("El título no puede exceder 200 caracteres")
        return titulo_limpio

    @field_validator('descripcion')
    @classmethod
    def validar_descripcion(cls, v: Optional[str]) -> Optional[str]:
        """Valida la descripción"""
        if v is None:
            return None
        # Eliminar espacios al inicio y final
        descripcion_limpia = v.strip() if v else None
        if descripcion_limpia and len(descripcion_limpia) > 1000:
            raise ValueError("La descripción no puede exceder 1000 caracteres")
        return descripcion_limpia if descripcion_limpia else None


class TareaCreate(BaseModel):
    titulo: str = Field(..., min_length=1, max_length=200, description="Título de la tarea")
    descripcion: Optional[str] = Field(None, max_length=1000, description="Descripción detallada de la tarea")
    estado: Optional[EstadoTarea] = Field(default=EstadoTarea.PENDIENTE, description="Estado inicial de la tarea")
    prioridad: Optional[PrioridadTarea] = Field(default=PrioridadTarea.MEDIA, description="Prioridad de la tarea")

    @field_validator('titulo')
    @classmethod
    def validar_titulo(cls, v: str) -> str:
        """Valida que el título no esté vacío después de eliminar espacios"""
        if not v or not v.strip():
            raise ValueError("El título no puede estar vacío o contener solo espacios en blanco")
        titulo_limpio = v.strip()
        if not titulo_limpio:
            raise ValueError("El título no puede estar vacío o contener solo espacios en blanco")
        if len(titulo_limpio) > 200:
            raise ValueError("El título no puede exceder 200 caracteres")
        return titulo_limpio

    @field_validator('descripcion')
    @classmethod
    def validar_descripcion(cls, v: Optional[str]) -> Optional[str]:
        """Valida la descripción"""
        if v is None:
            return None
        descripcion_limpia = v.strip() if v else None
        if descripcion_limpia and len(descripcion_limpia) > 1000:
            raise ValueError("La descripción no puede exceder 1000 caracteres")
        return descripcion_limpia if descripcion_limpia else None

    @model_validator(mode='after')
    def validar_campos(self):
        """Validaciones adicionales del modelo"""
        # Validar que si hay descripción, no esté vacía
        if self.descripcion is not None and self.descripcion.strip() == "":
            self.descripcion = None
        return self


class TareaUpdate(BaseModel):
    titulo: Optional[str] = Field(None, min_length=1, max_length=200, description="Título de la tarea")
    descripcion: Optional[str] = Field(None, max_length=1000, description="Descripción detallada de la tarea")
    estado: Optional[EstadoTarea] = Field(None, description="Estado actual de la tarea")
    prioridad: Optional[PrioridadTarea] = Field(None, description="Prioridad de la tarea")

    @field_validator('titulo')
    @classmethod
    def validar_titulo(cls, v: Optional[str]) -> Optional[str]:
        """Valida que el título no esté vacío después de eliminar espacios"""
        if v is None:
            return None
        if not v.strip():
            raise ValueError("El título no puede estar vacío o contener solo espacios en blanco")
        titulo_limpio = v.strip()
        if not titulo_limpio:
            raise ValueError("El título no puede estar vacío o contener solo espacios en blanco")
        if len(titulo_limpio) > 200:
            raise ValueError("El título no puede exceder 200 caracteres")
        return titulo_limpio

    @field_validator('descripcion')
    @classmethod
    def validar_descripcion(cls, v: Optional[str]) -> Optional[str]:
        """Valida la descripción"""
        if v is None:
            return None
        descripcion_limpia = v.strip() if v else None
        if descripcion_limpia and len(descripcion_limpia) > 1000:
            raise ValueError("La descripción no puede exceder 1000 caracteres")
        # Si la descripción está vacía después de limpiar, retornar None
        return descripcion_limpia if descripcion_limpia else None

    @model_validator(mode='after')
    def validar_al_menos_un_campo(self):
        """Valida que al menos un campo esté presente para actualizar"""
        if not any([self.titulo, self.descripcion is not None, self.estado, self.prioridad]):
            raise ValueError("Debe proporcionar al menos un campo para actualizar")
        return self


class TareaResponse(TareaBase):
    id: int
    fecha_creacion: datetime
    fecha_actualizacion: Optional[datetime] = None

    class Config:
        from_attributes = True
