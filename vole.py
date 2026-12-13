import sys
from memory import Memory
from cpu import CPU


def parse_args(args):
    # Terminalden girilen dosya yolunu, --trace ve --start parametrelerini kontrol edip ayiklar
    if len(args) < 2:
        print("Kullanim: python vole.py <program.txt> [--trace] [--start XY]")
        sys.exit(1)

    filepath = args[1]
    trace_mode = False
    start_addr = 0x00

    # 2. argumandan itibaren opsiyonel bayraklari tek tek kontrol et
    i = 2
    while i < len(args):
        if args[i] == "--trace":
            trace_mode = True
            i += 1
        elif args[i] == "--start":
            # --start yazildiktan sonra mutlaka 2 basamakli hex adres gelmeli
            if i + 1 >= len(args):
                print("Hata: --start parametresinden sonra 2 basamakli hex adres girilmelidir.")
                sys.exit(1)
            try:
                # Hex adresi tam sayiya cevir ve 1 bayt (0-255) sinirinda tut
                start_addr = int(args[i + 1], 16) & 0xFF
            except ValueError:
                print(f"Hata: Gecersiz baslangic adresi '{args[i + 1]}'")
                sys.exit(1)
            i += 2
        else:
            print(f"Hata: Bilinmeyen parametre '{args[i]}'")
            sys.exit(1)

    return filepath, trace_mode, start_addr


def print_final_state(cpu, memory, initial_cells, halt_reason):
    # Program bittikten sonra durma nedenini, yazmaclari ve degisen bellek hucrelerini yazdirir
    print("\nFINAL STATE:")
    print(f"{halt_reason} at PC={cpu.pc:02X}")

    print("REGISTERS:")
    # Yazmaclari iki satir halinde (R0-R7 ve R8-RF) R0=00 formatinda ekrana bas
    row1 = " ".join(f"R{r:X}={cpu.registers[r]:02X}" for r in range(8))
    row2 = " ".join(f"R{r:X}={cpu.registers[r]:02X}" for r in range(8, 16))
    print(row1)
    print(row2)

    print("MEMORY:")
    # Program baslamadan onceki bellek ile son hali karsilastirip degisen hucreleri listele
    changed = []
    for addr in range(256):
        if memory.cells[addr] != initial_cells[addr]:
            changed.append(f"[{addr:02X}]={memory.cells[addr]:02X}")

    if changed:
        for item in changed:
            print(item)
    else:
        print("None")


def main():
    # Terminal argumanlarini al
    filepath, trace_mode, start_addr = parse_args(sys.argv)

    # Bellegi olustur ve program dosyasini bellege yukle
    memory = Memory()
    errors = memory.load_program(filepath)

    # Dosyada hatali satir varsa ekrana listele ve programi calistirmadan durdur
    if errors:
        print("Program yuklenemedi. Bulunan hatalar:")
        for err in errors:
            print(" -", err)
        sys.exit(1)

    # Program calistiktan sonra hangi hucrelerin degistigini bulmak icin ilk halinin kopyasini al
    initial_cells = memory.cells.copy()

    # CPU'yu baslat ve program sayacini (PC) baslangic adresine ayarla
    cpu = CPU(memory)
    cpu.pc = start_addr

    outputs = []
    halt_reason = "HALT"

    # CPU durana kadar (HALT veya hata) komut dongusunu calistir
    while not cpu.halted:
        current_pc = cpu.pc
        status = cpu.step()

        # --trace parametresi verildiyse her adimda PC ve calisan komutu (IR) goster
        if trace_mode:
            print(f"TRACE | Step {cpu.step_count:03d} | PC={current_pc:02X} | IR={cpu.ir:04X}")

        # F komutu cikti urettiyse listeye ekle, durma sinyali geldiyse nedenini kaydet
        if isinstance(status, dict) and "output" in status and status["output"] is not None:
            outputs.append(str(status["output"]))
        elif isinstance(status, str) and status in ("HALT", "INVALID INSTRUCTION", "STEP LIMIT REACHED", "FLOAT OVERFLOW"):
            halt_reason = status

    # Program boyunca uretilen ciktilari yazdir (cikti yoksa None bas)
    print("OUTPUT:")
    if outputs:
        for out in outputs:
            print(out)
    else:
        print("None")

    # En sonda tum yazmaclarin ve degisen bellegin son durumunu bas
    print_final_state(cpu, memory, initial_cells, halt_reason)


if __name__ == "__main__":
    main()