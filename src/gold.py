from datetime import date
from typing import Optional


def cambio_aplicavel(dia: date, cambios: dict) -> Optional[tuple]:
    """Devolve (data_ptax, cotacao) da PTAX do proprio dia ou do dia util
    anterior mais proximo. Nunca usa data posterior. Sem anterior, None."""
    anteriores = [d for d in cambios if d <= dia]
    if not anteriores:
        return None
    d = max(anteriores)
    return d, cambios[d]