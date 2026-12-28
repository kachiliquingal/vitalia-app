"""Utilidades puras de fecha y hora en zona horaria de Ecuador (America/Guayaquil)."""

from datetime import date, datetime, time, timedelta, timezone, tzinfo
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.compartido.errores import ReglaNegocioError


def _obtener_zona_ecuador() -> tzinfo:
    try:
        return ZoneInfo("America/Guayaquil")
    except ZoneInfoNotFoundError:
        return timezone(timedelta(hours=-5), name="America/Guayaquil")


ZONA_ECUADOR: tzinfo = _obtener_zona_ecuador()


def ahora_ecuador() -> datetime:
    """Devuelve la fecha y hora actual en America/Guayaquil."""
    return datetime.now(ZONA_ECUADOR)


def fecha_hoy_ecuador(referencia: datetime | None = None) -> date:
    """Devuelve la fecha calendario en America/Guayaquil."""
    momento = referencia if referencia is not None else ahora_ecuador()
    validar_con_zona_horaria(momento, "fecha")
    return momento.astimezone(ZONA_ECUADOR).date()


def rango_dia_ecuador(fecha: date) -> tuple[datetime, datetime]:
    """Devuelve el intervalo [00:00, siguiente 00:00) de una fecha en hora de Ecuador."""
    inicio = datetime.combine(fecha, time.min, tzinfo=ZONA_ECUADOR)
    fin = inicio + timedelta(days=1)
    return inicio, fin


def medianoche_siguiente_ecuador(fecha: date) -> datetime:
    """Devuelve las 00:00 del día siguiente en America/Guayaquil (reinicio de cuota)."""
    return datetime.combine(fecha + timedelta(days=1), time.min, tzinfo=ZONA_ECUADOR)


def validar_con_zona_horaria(valor: datetime, campo: str) -> datetime:
    """Exige que un datetime incluya zona horaria explícita."""
    if (
        not isinstance(valor, datetime)
        or valor.tzinfo is None
        or valor.tzinfo.utcoffset(valor) is None
    ):
        raise ReglaNegocioError(
            f"El campo '{campo}' debe incluir zona horaria.",
            codigo=f"{campo}_invalido",
        )
    return valor
