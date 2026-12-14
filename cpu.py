from memory import execute_memory_io

try:
    from float8 import add_float8, decode_float8_to_float as float8_to_str, FloatOverflowError
except ImportError:
    add_float8 = None
    float8_to_str = None
    FloatOverflowError = Exception


class CPU:
    def __init__(self, memory):
        self.memory = memory
        self.registers = [0] * 16
        self.pc = 0x00
        self.ir = 0x0000
        self.halted = False
        self.step_count = 0
        self.last_trace = ""

    def fetch(self):
        byte1 = self.memory.read_byte(self.pc)
        byte2 = self.memory.read_byte((self.pc + 1) & 0xFF)
        self.ir = (byte1 << 8) | byte2
        self.pc = (self.pc + 2) & 0xFF

    def _to_signed(self, value):
        return value - 256 if value >= 128 else value

    def disassemble(self, ir):
        op = (ir >> 12) & 0xF
        r = (ir >> 8) & 0xF
        s = (ir >> 4) & 0xF
        t = ir & 0xF
        xy = ir & 0xFF

        if op == 0x0:
            return "INVALID"
        elif op == 0x1:
            return f"LOAD R{r:X}<-[{xy:02X}]"
        elif op == 0x2:
            return f"LOAD R{r:X}<-{xy:02X}"
        elif op == 0x3:
            return f"STORE [{xy:02X}]<-R{r:X}"
        elif op == 0x4:
            return f"MOVE R{s:X}<-R{r:X}"
        elif op == 0x5:
            return f"ADD R{r:X}<-R{s:X}+R{t:X}"
        elif op == 0x6:
            return f"ADDF R{r:X}<-R{s:X}+R{t:X}"
        elif op == 0x7:
            return f"OR R{r:X}<-R{s:X}|R{t:X}"
        elif op == 0x8:
            return f"AND R{r:X}<-R{s:X}&R{t:X}"
        elif op == 0x9:
            return f"XOR R{r:X}<-R{s:X}^R{t:X}"
        elif op == 0xA:
            return f"ROT R{r:X}>>{t:X}"
        elif op == 0xB:
            return f"JUMP {xy:02X} if R{r:X}==R0"
        elif op == 0xC:
            return "HALT"
        elif op == 0xD:
            return f"LOAD R{r:X}<-[R{t:X}]"
        elif op == 0xE:
            return f"STORE [R{t:X}]<-R{r:X}"
        elif op == 0xF:
            return f"OUT R{r:X} (mode {t:X})"
        return "UNKNOWN"

    def step(self):
        if self.halted:
            return None

        if self.step_count >= 1000:
            self.halted = True
            return "STEP LIMIT REACHED"

        instr_pc = self.pc
        self.fetch()
        self.step_count += 1

        opcode = (self.ir >> 12) & 0xF
        r = (self.ir >> 8) & 0xF
        s = (self.ir >> 4) & 0xF
        t = self.ir & 0xF
        xy = self.ir & 0xFF

        desc = self.disassemble(self.ir)

        if opcode == 0x0:
            self.pc = instr_pc
            self.halted = True
            self.last_trace = f"{desc} | INVALID INSTRUCTION"
            return "INVALID INSTRUCTION"

        elif opcode in (0x1, 0x2, 0x3, 0xD, 0xE, 0xF):
            out = execute_memory_io(
                opcode, r, s, t, xy, self.registers, self.memory, float8_to_str
            )
            if opcode == 0xF:
                self.last_trace = f"{desc} | out={out}"
                return {"output": out}
            self.last_trace = f"{desc} | R{r:X}={self.registers[r]:02X}"

        elif opcode == 0x4:
            self.registers[s] = self.registers[r]
            self.last_trace = f"{desc} | R{s:X}={self.registers[s]:02X}"

        elif opcode == 0x5:
            val_s = self.registers[s]
            val_t = self.registers[t]
            result = (val_s + val_t) & 0xFF

            s_signed = self._to_signed(val_s)
            t_signed = self._to_signed(val_t)
            r_signed = self._to_signed(result)
            overflow = (s_signed >= 0 and t_signed >= 0 and r_signed < 0) or (
                s_signed < 0 and t_signed < 0 and r_signed >= 0
            )

            self.registers[r] = result
            ovf_text = " [OVERFLOW]" if overflow else ""
            self.last_trace = f"{desc} | R{r:X}={result:02X}{ovf_text}"

        elif opcode == 0x6:
            if add_float8 is not None:
                try:
                    res = add_float8(self.registers[s], self.registers[t])
                except FloatOverflowError:
                    self.pc = instr_pc
                    self.halted = True
                    self.last_trace = f"{desc} | FLOAT OVERFLOW"
                    return "FLOAT OVERFLOW"
                self.registers[r] = res & 0xFF
                self.last_trace = f"{desc} | R{r:X}={self.registers[r]:02X}"

        elif opcode == 0x7:
            self.registers[r] = (self.registers[s] | self.registers[t]) & 0xFF
            self.last_trace = f"{desc} | R{r:X}={self.registers[r]:02X}"

        elif opcode == 0x8:
            self.registers[r] = (self.registers[s] & self.registers[t]) & 0xFF
            self.last_trace = f"{desc} | R{r:X}={self.registers[r]:02X}"

        elif opcode == 0x9:
            self.registers[r] = (self.registers[s] ^ self.registers[t]) & 0xFF
            self.last_trace = f"{desc} | R{r:X}={self.registers[r]:02X}"

        elif opcode == 0xA:
            shift = t % 8
            val = self.registers[r]
            rotated = ((val >> shift) | (val << (8 - shift))) & 0xFF if shift else val
            self.registers[r] = rotated
            self.last_trace = f"{desc} | R{r:X}={rotated:02X}"

        elif opcode == 0xB:
            if self.registers[r] == self.registers[0]:
                self.pc = xy
                self.last_trace = f"{desc} | JUMP -> {self.pc:02X}"
            else:
                self.last_trace = f"{desc} | NO JUMP"

        elif opcode == 0xC:
            self.pc = instr_pc
            self.halted = True
            self.last_trace = f"{desc} | HALT"
            return "HALT"

        return None
