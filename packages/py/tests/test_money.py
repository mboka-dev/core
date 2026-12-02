import pytest

from mboka import money


@pytest.mark.parametrize(
    "amount",
    [
        0,
        1,
        -1,
        10,
        -10,
        100,
        -100,
        999,
        1000,
        1500,
        125000,
        -125000,
        1000000,
        -1000000,
        2500000,
        12345678,
        -98765432,
        100000000,
        1500000000,
        -2000000000,
    ],
)

def test_parse_format_round_trip(amount):
    formatted = money.format(amount)
    parsed = money.parse(formatted)

    assert parsed == amount


@pytest.mark.parametrize(
    "value",
    [
        "",
        "   ",
        "abc",
        "125k",
        "12.50",
        "12,50",
        "1 25 000",
        "1.250 000",
        "1,250.000",
        "1F00",
        "12F34",
        "1F000",
        "FCFA 125000",
        "-",
    ],
)
def test_parse_rejects_invalid_amounts(value):
    with pytest.raises((TypeError, ValueError)):
        money.parse(value)

def test_parse_rejects_non_string():
    with pytest.raises(TypeError):
        money.parse(125000)


def test_parse_rejects_unsafe_integer():
    value = str(2**53)

    with pytest.raises(OverflowError):
        money.parse(value)


def test_parse_handles_unusual_inputs():
    assert money.parse("00123") == 123
    assert money.parse("1 000\n") == 1000
    assert money.parse("1 000\t") == 1000


@pytest.mark.parametrize(
    "value",
    [
        "1  000",
        "+1000",
        "1e3",
        "0x10",
    ],
)
def test_parse_rejects_unusual_inputs(value):
    with pytest.raises((TypeError, ValueError)):
        money.parse(value)
