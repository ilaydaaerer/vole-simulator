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

def decode_float8_to_float(byte_val: int) -> float:
    """Yalnızca F komutunda X=3 çıktısı için sayısal değeri üretir."""
    b = byte_val & 0xFF
    if b == 0x00:
        return 0.0

    sign, exp, mantissa = unpack_float8(b)
    magnitude = (mantissa / 16.0) * (2.0 ** exp)
    return -magnitude if sign == 1 else magnitude


def add_float8(a_byte: int, b_byte: int) -> int:
    """İki 8-bit kayan nokta sayısını toplar (işlem kodu 6).
    Kesme (truncation) uygular; yuvarlama yapmaz.
    """
    a = a_byte & 0xFF
    b = b_byte & 0xFF

    if a == 0x00:
        return b
    if b == 0x00:
        return a

    sign_a, exp_a, man_a = unpack_float8(a)
    sign_b, exp_b, man_b = unpack_float8(b)

    # Kesme (truncation) sırasında alt bitleri korumak için 4 bit kesir payı ekle
    work_a = man_a << 4
    work_b = man_b << 4

    # Üsleri eşitle
    while exp_a < exp_b:
        work_a >>= 1
        exp_a += 1

    while exp_b < exp_a:
        work_b >>= 1
        exp_b += 1

    exp = exp_a

    # İşaretlere göre toplama veya çıkarma
    if sign_a == sign_b:
        res_sign = sign_a
        res_work = work_a + work_b
    else:
        if work_a >= work_b:
            res_sign = sign_a
            res_work = work_a - work_b
        else:
            res_sign = sign_b
            res_work = work_b - work_a

    if res_work == 0:
        return 0x00

    # Üst taşma varsa sağa kaydırıp üssü artır
    while res_work >= 0x100:
        res_work >>= 1
        exp += 1
        if exp > 3:
            raise FloatOverflowError("FLOAT OVERFLOW")

    # Mantis 4-bit aralığına (8..15 -> üst 4 bit >= 8) gelene kadar sola kaydır
    while (res_work >> 4) < 8:
        res_work <<= 1
        exp -= 1
        if exp < -4:
            return 0x00

    # Yuvarlama yapmadan kes (truncation)
    mantissa_4bit = (res_work >> 4) & 0x0F
    if mantissa_4bit == 0:
        return 0x00

    return pack_float8(res_sign, exp, mantissa_4bit)

