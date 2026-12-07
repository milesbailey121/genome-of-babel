import sys

sys.set_int_max_str_digits(6400) #3200

BASE_MAP = {"A": 0b00, "C": 0b01, "G": 0b10, "T": 0b11}
BIT_MAP = "ACGT"

def seq_to_int(seq: str) -> int:
    seq_int= 1 # Start at 1 to avoid loss of leading As
    for base in seq:
        seq_int= (seq_int<< 2) | BASE_MAP[base] # Bitwise leftshift
    return seq_int

def int_to_seq(seq_int: int) -> str:
    if seq_int < 1 or seq_int.bit_length() % 2 == 0:
        raise ValueError(f"{seq_int} is not a valid sequence encoding")
    length = (seq_int.bit_length() - 1) // 2   # Get bit length removing 1
    return "".join(BIT_MAP[(seq_int >> (2 * i)) & 0b11] for i in reversed(range(length)))