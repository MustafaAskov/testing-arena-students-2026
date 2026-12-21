# Testplan

Erwartete Ergebnisse kommen aus der SPECIFICATION.md.

## parse_time

Normale Fälle:
- "14:21" ergibt 861
- "09:05" ergibt 545
- "9:05" und "9:5" ergeben auch 545, führende Nullen sind optional

Grenzwerte:
- "00:00" ergibt 0
- "23:59" ergibt 1439
- "24:00" und "12:60" sind knapp drüber, also ValueError

Ungültig, immer ValueError:
- negative Werte: "-1:30", "12:-1"
- kein Doppelpunkt oder zu viele: "1230", "12:30:15"
- Buchstaben: "ab:30", "12:cd"
- ein Teil fehlt: "12:", ":30"
- leerer String

## parse_measurement

Normale Fälle:
- "Köln;14:21;21.7" ergibt ("Köln", 861, 21.7)

Spezialfälle:
- Leerzeichen um die Felder werden entfernt: " Köln ; 14:21 ; 21.7 "
- Leerzeichen im Namen bleibt: "Bad Honnef;14:21;21.7"
- negative Temperatur: -5.5
- Temperatur 20 ohne Komma muss trotzdem ein float sein
- Temperatur 1000 ist erlaubt, es gibt keine Plausibilitätsprüfung

Ungültig, immer ValueError:
- 2 Felder, 4 Felder, leere Zeile
- Stadt leer oder nur Leerzeichen
- Uhrzeit ungültig, z.B. 24:00
- Temperatur ist Text ("warm") oder fehlt
- kein String: None, 42

## filter_by_temperature

Normaler Fall:
- 10.0, 18.5 und 25.0 mit Bereich 15 bis 20, nur 18.5 bleibt übrig

Grenzwerte:
- Temperatur genau auf lower und genau auf upper, beide sind dabei
- 14.9 und 20.1 sind bei 15 bis 20 nicht dabei
- lower und upper gleich (18.5), Messungen mit 18.5 kommen zurück

Spezialfälle:
- Reihenfolge bleibt wie in der Eingabe
- doppelte Messungen bleiben doppelt
- kein Treffer ergibt leere Liste
- leere Liste ergibt leere Liste

Ungültig:
- lower größer als upper ergibt ValueError, auch bei leerer Liste

Seiteneffekte:
- Eingabeliste ist nach dem Aufruf unverändert
- Ergebnis ist eine neue Liste, auch wenn alle Messungen passen

## average_temperature

Normale Fälle:
- Köln mit 10.0 und 20.0 ergibt 15.0
- Bonn mit 40.0 dazwischen, für Köln bleibt es bei 15.0

Spezialfälle:
- nur eine Messung, Ergebnis ist deren Temperatur
- 10.0, 10.0 und 40.0 ergibt 20.0, doppelte Werte zählen mit
- -10.0 und 10.0 ergibt 0.0
- "Köln" und "köln" sind verschiedene Städte
- "Köln-Deutz" zählt nicht zu "Köln"

Ungültig, ValueError:
- Stadt kommt nicht vor
- leere Liste

Seiteneffekt:
- Eingabeliste ist nach dem Aufruf unverändert

## hottest_measurement

Normaler Fall:
- ein eindeutiges Maximum in der Mitte

Grenzwerte:
- Maximum ganz vorne
- Maximum ganz hinten
- nur eine Messung in der Liste

Spezialfälle:
- nur negative Temperaturen: -10.0, -2.0, -5.0, Ergebnis ist die mit -2.0
- gleiche Temperatur, die frühere Uhrzeit gewinnt (einmal steht sie vorne, einmal hinten)
- gleiche Temperatur und gleiche Uhrzeit, die erste in der Liste gewinnt (Köln vor Bonn)
- kühlere Messung mit früherer Uhrzeit gewinnt nicht

Ungültig:
- leere Liste ergibt ValueError

Seiteneffekt:
- Eingabeliste ist nach dem Aufruf unverändert
