from fastapi import HTTPException, status


class TareaNotFoundException(HTTPException):
    """Excepción cuando no se encuentra una tarea"""
    def __init__(self, tarea_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarea con ID {tarea_id} no encontrada"
        )


class ValidacionError(HTTPException):
    """Excepción para errores de validación"""
    def __init__(self, mensaje: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=mensaje
        )


class EstadoInvalidoError(HTTPException):
    """Excepción para transiciones de estado inválidas"""
    def __init__(self, estado_actual: str, estado_nuevo: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Transición de estado inválida: no se puede cambiar de '{estado_actual}' a '{estado_nuevo}'"
        )


class CampoVacioError(HTTPException):
    """Excepción para campos vacíos o solo espacios en blanco"""
    def __init__(self, campo: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El campo '{campo}' no puede estar vacío o contener solo espacios en blanco"
        )


class IDInvalidoError(HTTPException):
    """Excepción para IDs inválidos"""
    def __init__(self, tarea_id: int):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"ID inválido: {tarea_id}. El ID debe ser un número entero positivo"
        )

