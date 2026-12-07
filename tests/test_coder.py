import itertools
import random

import pytest

from babel.coder import int_to_seq, seq_to_int

# Worked by hand: a leading 1 (the sentinel), then 2 bits per base.
KNOWN = [
    ("", 0b1),
    ("A", 0b1_00),
    ("C", 0b1_01),
    ("G", 0b1_10),
    ("T", 0b1_11),
    ("AAAC", 0b1_00_00_00_01),
    ("GATTACA", 0b1_10_00_11_11_00_01_00),
]

@pytest.mark.parametrize("seq, n", KNOWN)
def test_seq_to_int_known_values(seq, n):
    assert seq_to_int(seq) == n

@pytest.mark.parametrize("seq, n", KNOWN)
def test_int_to_seq_known_values(seq, n):
    assert int_to_seq(n) == seq


def test_every_short_sequence_round_trips():
    # All 1365 sequences of length 0-5
    for length in range(6):
        for bases in itertools.product("ACGT", repeat=length):
            seq = "".join(bases)
            assert int_to_seq(seq_to_int(seq)) == seq


@pytest.mark.parametrize("length", [10, 100, 1000, 3200,10000,100000])
def test_long_random_sequence_round_trips(length):
    rng = random.Random(length)  # seeded
    seq = "".join(rng.choices("ACGT", k=length))
    seq_int = seq_to_int(seq)
    assert seq_int.bit_length() == 2 * length + 1  # 1 + 2 bits per base
    assert int_to_seq(seq_int) == seq


@pytest.mark.parametrize("bad", ["X", "a", "ACGN", "AC GT"])
def test_seq_to_int_rejects_unknown_bases(bad):
    #Non-valid input bases
    with pytest.raises(KeyError):
        seq_to_int(bad)


@pytest.mark.parametrize("bad", [0, -5, 0b10, 0b1000])
def test_int_to_seq_rejects_invalid_ints(bad):
    # Non-valid input integers
    with pytest.raises(ValueError):
        int_to_seq(bad)
