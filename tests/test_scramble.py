import itertools
import random

import pytest

from babel import scramble as scramble_module
from babel.coder import int_to_seq, seq_to_int
from babel.scramble import mix, scramble, unscramble

SMALL_LENGTHS = [1, 2, 3, 4, 5]
LENGTH = scramble_module.LENGTH


# --- Round trips: together these show every address <-> exactly one genome ---

@pytest.mark.parametrize("length", SMALL_LENGTHS)
def test_every_address_round_trips(length):
    """For a tiny genome length, every address -> genome -> the same address."""
    for address in range(4 ** length):
        assert unscramble(scramble(address, length), length) == address


@pytest.mark.parametrize("length", SMALL_LENGTHS)
def test_every_genome_round_trips(length):
    """For a tiny genome length, every genome -> address -> the same genome.
    (Proves every genome has an address, not just that addresses come back.)"""
    for bases in itertools.product("ACGT", repeat=length):
        seq = "".join(bases)
        address = unscramble(seq_to_int(seq), length)
        assert int_to_seq(scramble(address, length)) == seq


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_full_length_round_trip(seed):
    """A random 3200-base address -> genome -> the same address."""
    rng = random.Random(seed)  # seeded, so a failure repeats
    address = rng.randrange(4 ** LENGTH)
    assert unscramble(scramble(address)) == address


# --- Output shape ---

@pytest.mark.parametrize("length", SMALL_LENGTHS)
def test_genome_has_correct_length(length):
    """int_to_seq(scramble(address, length)) has exactly `length` bases."""
    for address in range(4 ** length):
        assert len(int_to_seq(scramble(address, length))) == length


@pytest.mark.parametrize("length", [1, 3, 5, 7, 9])
def test_mix_fits_in_half(length):
    """mix(...) is always below 2**length, including lengths that aren't
    a multiple of 8 (where the % trim matters)."""
    for half in range(2 ** length):
        for round_no in range(scramble_module.ROUNDS):
            assert 0 <= mix(half, round_no, length) < 2 ** length


# --- Behaviour of the library ---

def test_same_address_same_genome():
    """Scrambling the same address twice gives the same genome."""
    assert scramble(12345) == scramble(12345)


def test_address_zero_is_not_all_a():
    """Address 0 shouldn't map to 'AAAA...'."""
    assert int_to_seq(scramble(0)) != "A" * LENGTH


@pytest.mark.parametrize("other", [1, 4 ** LENGTH // 2], ids=["lowest bit", "highest bit"])
def test_neighbouring_addresses_look_unrelated(other):
    """Addresses that differ in one bit give genomes that differ in most bases.
    Random genomes match on about 1 base in 4, so roughly 2400 of 3200 should
    differ. The highest-bit case fails if ROUNDS drops below 3."""
    genome_a = int_to_seq(scramble(0))
    genome_b = int_to_seq(scramble(other))
    differing = sum(a != b for a, b in zip(genome_a, genome_b))
    assert differing > 2200


def test_different_key_gives_different_library(monkeypatch):
    """Changing KEY changes the genome for the same address."""
    before = scramble(12345)
    monkeypatch.setattr(scramble_module, "KEY", b"a different key")
    assert scramble(12345) != before


# --- Bad input ---

@pytest.mark.parametrize("bad_address", [-1, 4 ** 3])
def test_scramble_rejects_out_of_range_address(bad_address):
    """scramble(bad_address, length=3) raises ValueError."""
    with pytest.raises(ValueError):
        scramble(bad_address, length=3)


@pytest.mark.parametrize("bad_seq", ["", "AC", "ACGT"])
def test_unscramble_rejects_wrong_length_genome(bad_seq):
    """unscramble(seq_to_int(bad_seq), length=3) raises ValueError."""
    with pytest.raises(ValueError):
        unscramble(seq_to_int(bad_seq), length=3)
