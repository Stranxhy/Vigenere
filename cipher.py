import re


def _alpha(text: str) -> str:
    """Retorna solo las letras mayúsculas del texto."""
    return re.sub(r"[^A-Z]", "", text.upper())


def vigenere_encrypt(plaintext: str, key: str) -> str:
    """Cifra el texto usando el algoritmo Vigenère. Fórmula: C = (P + K) mod 26"""
    key = _alpha(key)
    if not key:
        raise ValueError("La clave no puede estar vacía.")
    result, k = [], 0
    for ch in plaintext.upper():
        if ch.isalpha():
            shift = ord(key[k % len(key)]) - ord("A")
            result.append(chr((ord(ch) - ord("A") + shift) % 26 + ord("A")))
            k += 1
        else:
            result.append(ch)  # espacios y signos pasan sin cambio
    return "".join(result)


def vigenere_decrypt(ciphertext: str, key: str) -> str:
    """Descifra el texto usando el algoritmo Vigenère. Fórmula: P = (C - K) mod 26"""
    key = _alpha(key)
    if not key:
        raise ValueError("La clave no puede estar vacía.")
    result, k = [], 0
    for ch in ciphertext.upper():
        if ch.isalpha():
            shift = ord(key[k % len(key)]) - ord("A")
            result.append(chr((ord(ch) - ord("A") - shift) % 26 + ord("A")))
            k += 1
        else:
            result.append(ch)
    return "".join(result)
