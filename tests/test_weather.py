"""Starter tests for the weather module.

These tests deliberately cover only ordinary examples. They show how pytest works,
but they are not a sufficient test suite for the specification in SPECIFICATION.md.
"""

import pytest

from weather import (
    average_temperature,
    filter_by_temperature,
    hottest_measurement,
    parse_measurement,
    parse_time,
)


def test_parse_time_regular_time():
    assert parse_time("14:21") == 861


@pytest.mark.parametrize("zeit, erwartet", [
    ("00:00", 0),
    ("23:59", 1439),
    ("09:05", 545),
    ("9:05", 545),
    ("9:5", 545),
])
def test_parse_time_gueltig(zeit, erwartet):
    assert parse_time(zeit) == erwartet


def test_parse_time_stunde_zu_gross():
    with pytest.raises(ValueError):
        parse_time("24:00")


def test_parse_time_minute_zu_gross():
    with pytest.raises(ValueError):
        parse_time("12:60")


@pytest.mark.parametrize("zeit", ["-1:30", "12:-1"])
def test_parse_time_negativ(zeit):
    with pytest.raises(ValueError):
        parse_time(zeit)


@pytest.mark.parametrize("zeit", ["1230", "12:30:15", "ab:30", "12:cd", "12:", ":30", ""])
def test_parse_time_falsches_format(zeit):
    with pytest.raises(ValueError):
        parse_time(zeit)


def test_parse_measurement_regular_line():
    assert parse_measurement("Köln;14:21;21.7") == ("Köln", 861, 21.7)


def test_parse_measurement_leerzeichen():
    assert parse_measurement(" Köln ; 14:21 ; 21.7 ") == ("Köln", 861, 21.7)


def test_parse_measurement_leerzeichen_im_namen():
    assert parse_measurement("Bad Honnef;14:21;21.7") == ("Bad Honnef", 861, 21.7)


@pytest.mark.parametrize("text, erwartet", [
    ("-5.5", -5.5),
    ("20", 20.0),
    ("1000", 1000.0),
])
def test_parse_measurement_temperatur(text, erwartet):
    ergebnis = parse_measurement("Köln;14:21;" + text)
    assert ergebnis == ("Köln", 861, erwartet)
    assert isinstance(ergebnis[2], float)


@pytest.mark.parametrize("zeile", ["", "Köln;14:21", "Köln;14:21;21.7;extra"])
def test_parse_measurement_falsche_anzahl_felder(zeile):
    with pytest.raises(ValueError):
        parse_measurement(zeile)


@pytest.mark.parametrize("zeile", [";14:21;21.7", "   ;14:21;21.7"])
def test_parse_measurement_stadt_leer(zeile):
    with pytest.raises(ValueError):
        parse_measurement(zeile)


def test_parse_measurement_ungueltige_uhrzeit():
    with pytest.raises(ValueError):
        parse_measurement("Köln;24:00;21.7")


@pytest.mark.parametrize("zeile", ["Köln;14:21;warm", "Köln;14:21;"])
def test_parse_measurement_ungueltige_temperatur(zeile):
    with pytest.raises(ValueError):
        parse_measurement(zeile)


@pytest.mark.parametrize("wert", [None, 42])
def test_parse_measurement_kein_string(wert):
    with pytest.raises(ValueError):
        parse_measurement(wert)


def test_filter_by_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 18.5),
        ("Bonn", 900, 25.0),
    ]

    assert filter_by_temperature(measurements, 15.0, 20.0) == [
        ("Düsseldorf", 720, 18.5)
    ]


def test_average_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Köln", 720, 20.0),
    ]

    assert average_temperature(measurements, "Köln") == 15.0


def test_hottest_measurement_with_unique_maximum():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 25.0),
        ("Bonn", 900, 20.0),
    ]

    assert hottest_measurement(measurements) == ("Düsseldorf", 720, 25.0)
