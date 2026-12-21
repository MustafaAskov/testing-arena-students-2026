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


def test_filter_by_temperature_grenzen():
    messungen = [
        ("Köln", 600, 14.9),
        ("Köln", 660, 15.0),
        ("Köln", 720, 20.0),
        ("Köln", 780, 20.1),
    ]
    ergebnis = filter_by_temperature(messungen, 15.0, 20.0)
    assert ergebnis == [("Köln", 660, 15.0), ("Köln", 720, 20.0)]


def test_filter_by_temperature_gleiche_grenzen():
    messungen = [("Köln", 600, 10.0), ("Bonn", 720, 18.5)]
    assert filter_by_temperature(messungen, 18.5, 18.5) == [("Bonn", 720, 18.5)]


def test_filter_by_temperature_reihenfolge():
    messungen = [
        ("Köln", 900, 19.0),
        ("Bonn", 600, 16.0),
        ("Aachen", 720, 18.0),
    ]
    ergebnis = filter_by_temperature(messungen, 15.0, 20.0)
    assert ergebnis == [
        ("Köln", 900, 19.0),
        ("Bonn", 600, 16.0),
        ("Aachen", 720, 18.0),
    ]


def test_filter_by_temperature_doppelte_messungen():
    messungen = [("Köln", 600, 18.0), ("Köln", 600, 18.0)]
    ergebnis = filter_by_temperature(messungen, 15.0, 20.0)
    assert ergebnis == [("Köln", 600, 18.0), ("Köln", 600, 18.0)]


def test_filter_by_temperature_kein_treffer():
    messungen = [("Köln", 600, 10.0)]
    assert filter_by_temperature(messungen, 15.0, 20.0) == []


def test_filter_by_temperature_leere_liste():
    assert filter_by_temperature([], 15.0, 20.0) == []


def test_filter_by_temperature_lower_groesser_als_upper():
    messungen = [("Köln", 600, 18.0)]
    with pytest.raises(ValueError):
        filter_by_temperature(messungen, 20.0, 15.0)


def test_filter_by_temperature_lower_groesser_als_upper_leere_liste():
    with pytest.raises(ValueError):
        filter_by_temperature([], 20.0, 15.0)


def test_filter_by_temperature_eingabe_unveraendert():
    messungen = [("Köln", 600, 10.0), ("Bonn", 720, 18.0)]
    kopie = list(messungen)
    filter_by_temperature(messungen, 15.0, 20.0)
    assert messungen == kopie


def test_filter_by_temperature_neue_liste():
    messungen = [("Köln", 600, 18.0), ("Bonn", 720, 19.0)]
    ergebnis = filter_by_temperature(messungen, 15.0, 20.0)
    assert ergebnis == messungen
    assert ergebnis is not messungen


def test_average_temperature_regular_values():
    measurements = [
        ("Köln", 600, 10.0),
        ("Köln", 720, 20.0),
    ]

    assert average_temperature(measurements, "Köln") == 15.0


def test_average_temperature_mehrere_staedte():
    messungen = [
        ("Köln", 600, 10.0),
        ("Bonn", 660, 40.0),
        ("Köln", 720, 20.0),
    ]
    assert average_temperature(messungen, "Köln") == 15.0


def test_average_temperature_eine_messung():
    messungen = [("Köln", 600, 12.5)]
    assert average_temperature(messungen, "Köln") == 12.5


def test_average_temperature_doppelte_werte():
    messungen = [
        ("Köln", 600, 10.0),
        ("Köln", 600, 10.0),
        ("Köln", 720, 40.0),
    ]
    assert average_temperature(messungen, "Köln") == 20.0


def test_average_temperature_negativ():
    messungen = [("Köln", 600, -10.0), ("Köln", 720, 10.0)]
    assert average_temperature(messungen, "Köln") == 0.0


def test_average_temperature_gross_und_kleinschreibung():
    messungen = [("Köln", 600, 10.0), ("köln", 720, 30.0)]
    assert average_temperature(messungen, "Köln") == 10.0


def test_average_temperature_aehnlicher_name():
    messungen = [("Köln", 600, 10.0), ("Köln-Deutz", 720, 30.0)]
    assert average_temperature(messungen, "Köln") == 10.0


def test_average_temperature_stadt_nicht_vorhanden():
    messungen = [("Köln", 600, 10.0)]
    with pytest.raises(ValueError):
        average_temperature(messungen, "Bonn")


def test_average_temperature_leere_liste():
    with pytest.raises(ValueError):
        average_temperature([], "Köln")


def test_average_temperature_eingabe_unveraendert():
    messungen = [("Köln", 600, 20.0), ("Bonn", 660, 15.0), ("Köln", 720, 10.0)]
    kopie = list(messungen)
    average_temperature(messungen, "Köln")
    assert messungen == kopie


def test_hottest_measurement_with_unique_maximum():
    measurements = [
        ("Köln", 600, 10.0),
        ("Düsseldorf", 720, 25.0),
        ("Bonn", 900, 20.0),
    ]

    assert hottest_measurement(measurements) == ("Düsseldorf", 720, 25.0)


def test_hottest_measurement_maximum_vorne():
    messungen = [("Köln", 600, 25.0), ("Bonn", 660, 10.0), ("Aachen", 720, 20.0)]
    assert hottest_measurement(messungen) == ("Köln", 600, 25.0)


def test_hottest_measurement_maximum_hinten():
    messungen = [("Köln", 600, 10.0), ("Bonn", 660, 20.0), ("Aachen", 720, 25.0)]
    assert hottest_measurement(messungen) == ("Aachen", 720, 25.0)


def test_hottest_measurement_eine_messung():
    assert hottest_measurement([("Köln", 600, 10.0)]) == ("Köln", 600, 10.0)


def test_hottest_measurement_nur_negative_temperaturen():
    messungen = [("Köln", 600, -10.0), ("Bonn", 660, -2.0), ("Aachen", 720, -5.0)]
    assert hottest_measurement(messungen) == ("Bonn", 660, -2.0)


def test_hottest_measurement_gleichstand_fruehere_uhrzeit_hinten():
    messungen = [("Köln", 900, 25.0), ("Bonn", 600, 25.0)]
    assert hottest_measurement(messungen) == ("Bonn", 600, 25.0)


def test_hottest_measurement_gleichstand_fruehere_uhrzeit_vorne():
    messungen = [("Köln", 600, 25.0), ("Bonn", 900, 25.0)]
    assert hottest_measurement(messungen) == ("Köln", 600, 25.0)


def test_hottest_measurement_gleiche_temperatur_und_uhrzeit():
    messungen = [("Köln", 600, 25.0), ("Bonn", 600, 25.0)]
    assert hottest_measurement(messungen) == ("Köln", 600, 25.0)


def test_hottest_measurement_temperatur_wichtiger_als_uhrzeit():
    messungen = [("Köln", 900, 25.0), ("Bonn", 600, 20.0)]
    assert hottest_measurement(messungen) == ("Köln", 900, 25.0)


def test_hottest_measurement_leere_liste():
    with pytest.raises(ValueError):
        hottest_measurement([])


def test_hottest_measurement_eingabe_unveraendert():
    messungen = [("Köln", 900, 20.0), ("Bonn", 600, 25.0), ("Aachen", 720, 10.0)]
    kopie = list(messungen)
    hottest_measurement(messungen)
    assert messungen == kopie
