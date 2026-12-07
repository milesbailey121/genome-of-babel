
# scramble.py - a reversible shuffle of all 4**L genomes of L = LENGTH bases.
#     scramble(a)   = 4**L + f(a)          a = address, 0 <= a < 4**L
#     unscramble(g) = f_inv(g - 4**L)
#--------------------------------------------------------------------------------
# The added 4**L is sentinel bit to allow for easy flagging invalid input

# Feistel network
# ---------------
# Split a into two L-bit halves, a = (left, right). Each round does

#     (left, right)  ->  (right, left XOR H(right))

# where H = SHAKE-256(KEY + round number + right), trimmed to L bits.
# Because x XOR y XOR y = x, the same H undoes the round:

#     (left, right)  ->  (right XOR H(left), left)

# H is only ever recomputed, never inverted, so it can be a one-way hash.

# Rounds
# ------
# After one round the new left is just the old right. 3 rounds is the
# fewest where every address bit affects every base

import hashlib

LENGTH = 3200 # Bases
KEY = b"Jorge Luis Borges"
ROUNDS = 3


def mix(half, round_no, length):
    """Hash KEY + round number + one half into a number that fits in a half"""
    num_bytes = (length + 7) // 8                         # bytes needed for `length` bits
    data = KEY + bytes([round_no]) + half.to_bytes(num_bytes, "big")
    digest = hashlib.shake_256(data).digest(num_bytes)
    return int.from_bytes(digest, "big") % (2 ** length)  # trim extra bits from rounding up, prevents uneven halves


def split_halves(num, length):
    """Split a number into its top and bottom halves; `length` bits each"""
    return divmod(num, 2 ** length)


def join_halves(left, right, length):
    """Put two halves back together"""
    return left * 2 ** length + right


def scramble(address, length=LENGTH):
    """address -> genome integer (pass to int_to_seq)"""
    genome_count = 4 ** length
    if not 0 <= address < genome_count:
        raise ValueError(f"address must be between 0 and 4**{length} - 1")

    left, right = split_halves(address, length)
    for round_no in range(ROUNDS):
        new_left = right
        new_right = left ^ mix(right, round_no, length)
        left, right = new_left, new_right

    return genome_count + join_halves(left, right, length)   # adding genome_count sets the sentinel bit


def unscramble(seq_int, length=LENGTH):
    """genome integer (from seq_to_int) -> address. Runs scramble's rounds backwards."""
    genome_count = 4 ** length
    if not genome_count <= seq_int < 2 * genome_count:
        raise ValueError(f"not the integer of a {length}-base genome")

    left, right = split_halves(seq_int - genome_count, length)   # remove the sentinel bit first
    for round_no in reversed(range(ROUNDS)):
        old_right = left                                     
        old_left = right ^ mix(old_right, round_no, length)  # same hash again, so the XOR cancels
        left, right = old_left, old_right

    return join_halves(left, right, length)