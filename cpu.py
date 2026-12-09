class CPU:
    def __init__(self, memory):
        # Arkadasinin yazdigi Memory nesnesini CPU'ya bagliyoruz
        self.memory = memory
        
        # R0'dan RF'ye kadar 16 adet 1 baytlik register (baslangicta hepsi 0)
        self.registers = [0] * 16
        
        # Program Counter (PC): siradaki komutun adresi (1 bayt: 00-FF)
        self.pc = 0x00
        
        # Instruction Register (IR): o an calisan 2 baytlik komut
        self.ir = 0x0000
        
        # Durma kontrolu ve 1000 adim siniri sayaci
        self.halted = False
        self.step_count = 0

    def fetch(self):
        """
        1. PC ve PC+1 adreslerindeki 2 bayti bellekten okur ve IR'ye yazar.
        2. PC degerini 2 artirir (FE + 2 = 00 olacak sekilde 1 bayt sinirinda tutar).
        """
        byte1 = self.memory.read_byte(self.pc)
        byte2 = self.memory.read_byte((self.pc + 1) & 0xFF)
        
        # Iki 1-baytlik veriyi birlestirip 2-baytlik (4 hex basamakli) komut yap
        self.ir = (byte1 << 8) | byte2
        
        # PC'yi 2 artir ve 0xFF (255) sinirinda tut
        self.pc = (self.pc + 2) & 0xFF

    def step(self):
        """Tek bir makine dongusu (Fetch - Decode - Execute) calistirir."""
        if self.halted:
            return

        if self.step_count >= 1000:
            self.halted = True
            return "STEP LIMIT REACHED"

        # 1. Fetch asamasi
        self.fetch()
        self.step_count += 1

        # 2. Decode ve Execute asamalari (Sonraki adimda op-code 4, 5, 7, 8, 9, A, B, C eklenecek)
