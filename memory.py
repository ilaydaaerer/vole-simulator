class Memory:
    def __init__(self):
        # Vole makinesinin 256 hucrelik bellegini sıfırlarla baslatir
        self.cells = [0] * 256

    def read_byte(self, address):
        # Verilen adresteki 1 baytlik veriyi okur
        return self.cells[address & 0xFF]

    def write_byte(self, address, value):
        # Verilen adrese 1 baytlik deger yazar
        self.cells[address & 0xFF] = value & 0xFF

    def reset(self):
        # Tum bellek hucrelerini tekrar sıfırlar
        self.cells = [0] * 256

    def load_program(self, filepath):
        # Yeni program yuklemeden once eski bellegi temizler
        self.reset()
        errors = []
        # Dosyayi acip satirleri oku dosya yoksa cokmeden hata dondur

        try:
            with open(filepath, "r", encoding="utf-8") as file:
                lines = file.readlines()
        except FileNotFoundError:
            return [f"Dosya bulunamadi: {filepath}"]

        for line_num, raw_line in enumerate(lines, start=1):
            clean_line = raw_line.split(";")[0].strip()
            # Bos veya sadece yorum iceren satirlari atla

            if not clean_line:
                continue
            # Adres ve degeri ayiran ':' isaret kontrolu

            if ":" not in clean_line:
                errors.append(f"Satir {line_num}: ':' ayirici eksik -> '{raw_line.strip()}'")
                continue

            parts = clean_line.split(":")
            if len(parts) != 2:
                errors.append(f"Satir {line_num}: Birden fazla ':' kullanilmis -> '{raw_line.strip()}'")
                continue

            addr_str = parts[0].strip()
            val_str = parts[1].strip()
            # Adres 2 basamakli gecerli bir hex sayi olmali

            if len(addr_str) != 2 or not self._is_valid_hex(addr_str):
                errors.append(f"Satir {line_num}: Gecersiz adres '{addr_str}'")
                continue
            # Deger 2 basamakli veya 4 basamakli hex olmali 
            if len(val_str) not in (2, 4) or not self._is_valid_hex(val_str):
                errors.append(f"Satir {line_num}: Gecersiz deger '{val_str}'")
                continue
            # Kontrollerden gecen veriyi bellege yerlestir
            address = int(addr_str, 16)
            if len(val_str) == 2:
                # 1 baytlik veri ise dogrudan ilgili adrese yaz 
                self.write_byte(address, int(val_str, 16))
            elif len(val_str) == 4:
                # 2 baytlik komut ise ilk bayti adrese ikinci bayti bir sonraki adrese yaz
                high_byte = int(val_str[:2], 16)
                low_byte = int(val_str[2:], 16)
                self.write_byte(address, high_byte)
                self.write_byte(address + 1, low_byte)

        return errors

    def _is_valid_hex(self, hex_str):
        # Metnin 16lik tabana cevrilip cevilemedigini test eder
        try:
            int(hex_str, 16)
            return True
        except ValueError:
            return False
def execute_memory_io(opcode, r, s, t, xy, registers, memory, float_to_str_func=None):
    """
    Rol A: 1, 2, 3, D, E bellek komutlari ile F yazdirma komutunu calistirir.
    """
    output = None

    if opcode == 0x1:
        # 1RXY: XY bellek adresindeki degeri R yazmacina yukle
        registers[r] = memory.read_byte(xy)

    elif opcode == 0x2:
        # 2RXY: XY sayisini dogrudan R yazmacina yukle
        registers[r] = xy

    elif opcode == 0x3:
        # 3RXY: R yazmacindaki degeri XY bellek adresine kaydet
        memory.write_byte(xy, registers[r])

    elif opcode == 0xD:
        # DR0S: Adresi S (t) yazmacinda bulunan bellek hucresindeki degeri R'ye yukle
        addr = registers[t]
        registers[r] = memory.read_byte(addr)

    elif opcode == 0xE:
        # ER0S: R yazmacindaki degeri, adresi S (t) yazmacinda bulunan hucreye kaydet
        addr = registers[t]
        memory.write_byte(addr, registers[r])

    elif opcode == 0xF:
        # FR0X: R yazmacini X (t) moduna gore yazdir
        val = registers[r]
        if t == 0:
            # Iki basamakli hex (ornek: 0C)
            output = f"{val:02X}"
        elif t == 1:
            # Isaretli onluk tam sayi (two's complement)
            signed_val = val - 256 if val >= 128 else val
            output = str(signed_val)
        elif t == 2:
            # ASCII karakteri
            output = chr(val)
        elif t == 3:
            # 8-bit kayan nokta (Rol C fonksiyonu geldiginde baglanacak)
            if float_to_str_func:
                output = float_to_str_func(val)
            else:
                output = f"{val:02X}"

    return output