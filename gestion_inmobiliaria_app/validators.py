import re

from django.core.exceptions import ValidationError


def validar_rut(valor):
    """Valida un RUT chileno con el algoritmo módulo 11. Formato exigido: 12345678-5."""
    if not re.fullmatch(r"\d{7,8}-[\dK]", valor):
        raise ValidationError(
            "Formato de RUT inválido. Use 12345678-5 (sin puntos, con guion y K en mayúscula)."
        )
    cuerpo, digito = valor.split("-")
    suma, factor = 0, 2
    for numero in reversed(cuerpo):
        suma += int(numero) * factor
        factor = 2 if factor == 7 else factor + 1
    resto = 11 - (suma % 11)
    esperado = "0" if resto == 11 else "K" if resto == 10 else str(resto)
    if digito != esperado:
        raise ValidationError("El dígito verificador del RUT no es válido.")
    return valor