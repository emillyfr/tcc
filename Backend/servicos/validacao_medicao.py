import math


LIMITES = {
    "temperatura": (-40.0, 85.0),
    "umidade": (0.0, 100.0),
    "ph": (0.0, 14.0),
    "luminosidade": (0.0, 130000.0),
}

def validar_valor(tipo: str, valor: float) -> float:
    if math.isnan(valor) or math.isinf(valor):
        raise ValueError("Valor inválido (NaN ou infinito)")

    limites = LIMITES.get(tipo.strip().lower())
    if limites is not None:
        minimo, maximo = limites
        if not (minimo <= valor <= maximo):
            raise ValueError(
                f"Valor {valor} fora da faixa de {tipo} ({minimo} a {maximo})"
            )
    return round(valor, 2)