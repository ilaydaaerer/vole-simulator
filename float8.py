class FloatOverflowError(Exception):
    """Üs değeri +3 sınırını aştığında fırlatılır."""


def unpack_float8(byte_val: int) -> tuple[int, int, int]:
    """8-bitlik bayttan (sign, exp, mantissa) değerlerini döndürür.
    exp gerçek üs değeridir (excess-4 gösteriminden çevrilir).
    """
    b = byte_val & 0xFF
    sign = (b >> 7) & 0x01
    exp_raw = (b >> 4) & 0x07
    mantissa = b & 0x0F
    exp = exp_raw - 4
    return sign, exp, mantissa


def pack_float8(sign: int, exp: int, mantissa: int) -> int:
    """(sign, gerçek_exp, 4_bit_mantissa) değerlerini 8-bit bayta paketler."""
    if exp > 3:
        raise FloatOverflowError("FLOAT OVERFLOW")

    exp_raw = exp + 4
    if exp_raw < 0:
        return 0x00
    if exp_raw > 7:
        raise FloatOverflowError("FLOAT OVERFLOW")

    s = 1 if (sign & 0x01) else 0
    m = mantissa & 0x0F
    if s == 0 and exp_raw == 0 and m == 0:
        return 0x00

    return ((s << 7) | (exp_raw << 4) | m) & 0xFF
