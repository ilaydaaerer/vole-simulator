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