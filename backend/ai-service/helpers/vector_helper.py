import hashlib
import math


def generate_mock_embedding(text: str, dimensions: int = 384) -> list[float]:
    digest = hashlib.sha256(text.encode()).digest()
    vector: list[float] = []
    for i in range(dimensions):
        byte_index = i % len(digest)
        value = (digest[byte_index] + (i * 17)) % 256
        vector.append((value / 127.5) - 1.0)
    magnitude = math.sqrt(sum(v * v for v in vector))
    if magnitude == 0:
        return vector
    return [v / magnitude for v in vector]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if len(a) != len(b) or not a:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    mag_a = math.sqrt(sum(x * x for x in a))
    mag_b = math.sqrt(sum(y * y for y in b))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)
