"""Ayuda comun para la busqueda de los listados (se usa en los casos de uso Listar*)."""


def coincide(texto_buscado, *campos) -> bool:
    """True si el texto aparece en alguno de los campos (sin distinguir mayusculas).
    Sin texto buscado, todo coincide."""
    if not texto_buscado:
        return True
    t = texto_buscado.strip().lower()
    return any(c is not None and t in str(c).lower() for c in campos)
