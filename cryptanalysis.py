from collections import Counter
from cipher import _alpha


def index_of_coincidence(text: str) -> float:
    """
    Calcula el Índice de Coincidencia (IC).
    IC alto (~0.065 inglés, ~0.075 español) → texto en lenguaje natural.
    IC bajo (~0.038) → texto aleatorio o cifrado con clave correcta aún no encontrada.
    """
    text = _alpha(text)
    n = len(text)
    if n < 2:
        return 0.0
    counts = Counter(text)
    return sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))


def kasiski_factors(ciphertext: str) -> Counter:
    """
    Test de Kasiski: busca secuencias repetidas de 3-5 letras y factoriza
    las distancias entre ellas. La longitud de clave divide esas distancias.
    """
    text = _alpha(ciphertext)
    spacings = []
    for length in range(3, 6):
        seen: dict = {}
        for i in range(len(text) - length):
            seq = text[i : i + length]
            if seq in seen:
                spacings.append(i - seen[seq])
            else:
                seen[seq] = i

    factor_counts: Counter = Counter()
    for spacing in spacings:
        for f in range(2, 21):
            if spacing % f == 0:
                factor_counts[f] += 1
    return factor_counts


def estimate_key_lengths(ciphertext: str, top_n: int = 10) -> list:
    """
    Combina Kasiski e IC para estimar las longitudes de clave más probables.
    Retorna una lista ordenada de candidatos con su puntuación.
    """
    text    = _alpha(ciphertext)
    kasiski = kasiski_factors(ciphertext)

    results = []
    for length in range(2, 21):
        substrings = [text[i::length] for i in range(length)]
        avg_ic = sum(index_of_coincidence(s) for s in substrings) / length
        results.append({"length": length, "ic": avg_ic, "kasiski": kasiski.get(length, 0)})

    max_k = max(r["kasiski"] for r in results) or 1
    for r in results:
        r["score"] = (r["ic"] / 0.065) * 0.6 + (r["kasiski"] / max_k) * 0.4

    results.sort(key=lambda x: -x["score"])
    return results[:top_n]


def best_shift_for_group(substring: str, freq_table: dict) -> int:
    """
    Determina el desplazamiento César más probable para un grupo de letras
    comparando su distribución de frecuencias con la del idioma esperado.
    """
    substring = _alpha(substring)
    n = len(substring)
    if n == 0:
        return 0
    counts    = Counter(substring)
    best, best_score = 0, float("inf")
    for s in range(26):
        score = 0.0
        for i in range(26):
            observed = counts.get(chr((i + s) % 26 + ord("A")), 0) / n
            expected = freq_table[chr(i + ord("A"))] / 100.0
            score   += (observed - expected) ** 2
        if score < best_score:
            best_score, best = score, s
    return best


def crack_key(ciphertext: str, key_length: int, freq_table: dict) -> str:
    """
    Reconstruye la clave dividiendo el texto en grupos (uno por posición de clave)
    y aplicando análisis de frecuencias a cada grupo por separado.
    """
    text = _alpha(ciphertext)
    return "".join(
        chr(best_shift_for_group(text[i::key_length], freq_table) + ord("A"))
        for i in range(key_length)
    )
