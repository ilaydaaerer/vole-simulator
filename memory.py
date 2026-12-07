class Memory:
    def __init__(self):
        # 00'dan FF'ye kadar olan 256 tane 1 baytlık (başlangıçta 0) bellek hücresi
        self.cells= [0] * 256
        def read_byte(self, address):
            # Adres 0-255 aralığında kalmalı (örneğin FE + 2 = 00 dönüşü için)
            return self.cells[address & 0xFF]
        def write_byte(self, address, value):
            # Değeri 1 bayt (0-255) sınırında tutarak belleğe yaz
            self.cells[address & 0xFF] = value & 0xFF
            def reset (self):
                # Belleği tamamen sıfırla
                self.cells = [0] * 256