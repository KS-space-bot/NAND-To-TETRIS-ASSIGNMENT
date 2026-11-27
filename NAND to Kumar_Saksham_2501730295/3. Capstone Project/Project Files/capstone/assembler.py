import sys
import re

COMP_MAP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "M": "1110000",
    "!D": "0001101", "!A": "0110001", "!M": "1110001",
    "-D": "0001111", "-A": "0110011", "-M": "1110011",
    "D+1": "0011111", "A+1": "0110111", "M+1": "1110111",
    "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
    "D+A": "0000010", "D+M": "1000010", "M+D": "1000010", "D-A": "0010011",
    "D-M": "1010011", "A-D": "0000111", "M-D": "1000111",
    "D&A": "0000000", "D&M": "1000000", "D|A": "0010101",
    "D|M": "1010101",
}

DEST_MAP = {
    "": "000", "M": "001", "D": "010", "MD": "011", "DM": "011",
    "A": "100", "AM": "101", "MA": "101", "AD": "110", "DA": "110",
    "AMD": "111", "ADM": "111", "DAM": "111", "DMA": "111", "MAD": "111", "MDA": "111",
}

JUMP_MAP = {
    "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111",
}

PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "R0": 0, "R1": 1, "R2": 2, "R3": 3, "R4": 4, "R5": 5, "R6": 6, "R7": 7,
    "R8": 8, "R9": 9, "R10": 10, "R11": 11, "R12": 12, "R13": 13, "R14": 14, "R15": 15,
    "SCREEN": 16384, "KBD": 24576,
}

def clean_line(line):
    line = re.sub(r"//.*", "", line)
    return line.strip()

def assemble(lines):
    symbols = dict(PREDEFINED)
    seen_labels = set()
    instructions = []
    rom_addr = 0
    for raw in lines:
        s = clean_line(raw)
        if not s:
            continue
        if s.startswith("(") and s.endswith(")"):
            label = s[1:-1].strip()
            if label in seen_labels:
                print(f"Warning: duplicate label ({label})")
            seen_labels.add(label)
            symbols[label] = rom_addr
        else:
            instructions.append(s)
            rom_addr += 1
    next_var = 16
    out = []
    for inst in instructions:
        if inst.startswith("@"):
            val = inst[1:].strip()
            if val.isdigit():
                addr = int(val)
            else:
                if val not in symbols:
                    symbols[val] = next_var
                    next_var += 1
                addr = symbols[val]
            out.append(format(addr & 0x7FFF, "016b"))
        else:
            if "=" in inst:
                dest_str, rest = inst.split("=", 1)
            else:
                dest_str, rest = "", inst
            if ";" in rest:
                comp_str, jump_str = rest.split(";", 1)
            else:
                comp_str, jump_str = rest, ""
            c_bits = COMP_MAP[comp_str.strip()]
            d_bits = DEST_MAP[dest_str.strip()]
            j_bits = JUMP_MAP[jump_str.strip()]
            out.append("111" + c_bits + d_bits + j_bits)
    return out

def main():
    if len(sys.argv) < 2:
        sys.exit(1)
    src = sys.argv[1]
    with open(src, "r", encoding="utf-8") as f:
        lines = f.readlines()
    bits = assemble(lines)
    dst = src[:-4] + ".hack" if src.endswith(".asm") else src + ".hack"
    with open(dst, "w", encoding="utf-8") as f:
        f.write("\n".join(bits) + "\n")

if __name__ == "__main__":
    main()
