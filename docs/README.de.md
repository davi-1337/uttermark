# UtterMark

[Interaktive Ergebnisse](https://uttermark.davi.fly/?lang=de) · [Hugging Face](https://huggingface.co/spaces/davia1337/UtterMark)

[English](../README.md) · [Português do Brasil](README.pt-BR.md) · [Messverfahren auf Englisch](protocol.md)

> Wir treffen uns an Gleis 4, nein, Gleis 9.

Im fertigen Text soll nur das richtige Gleis stehen.

> Wir treffen uns an Gleis 9.

Alle fünf Swift-Varianten ließen den ursprünglichen Satz unverändert. Auch die anderen sieben eindeutigen Korrekturen im deutschen Test blieben stehen. Die einzelnen Antworten findest du in [den gespeicherten Ausgaben](../predictions-de/) unter `de-v1-12-0`.

**UtterMark** vergleicht Programme, die diktierte Texte überarbeiten. Der deutsche Test umfasst 34 eigens verfasste Beispiele aus 19 Gruppen. Elf Texte sollen unverändert bleiben. Bei einem davon ist eine Rückfrage nötig. Der Haupttest enthält je 34 Beispiele auf brasilianischem Portugiesisch, auf Englisch und mit Sprachwechseln. Beide Tests werden getrennt ausgewertet.

## Lokal ausführen

Du brauchst Python ab Version 3.10. Nach dem Klonen läuft die Auswertung offline mit der Standardbibliothek. Die Antworten der Modelle liegen bereits im Repository.

```sh
git clone https://github.com/davi-1337/uttermark.git
cd uttermark
python3 uttermark.py --track de verify
python3 uttermark.py --track de table
python3 uttermark.py verify
python3 uttermark.py table
python3 -m unittest -v
```

`verify` prüft die SHA-256-Prüfsummen der Eingaben und Antworten, berechnet alle Kennzahlen neu und vergleicht sie mit der veröffentlichten JSON-Datei.

## Eigenes Programm testen

```sh
mkdir -p .local
python3 uttermark.py --track de inputs > .local/de.jsonl
python3 uttermark.py --track de copy > .local/de.json
sha=$(python3 uttermark.py digest .local/de.json)
python3 uttermark.py --track de score .local/de.json --frozen "$sha" --details
```

Der Befehl `copy` übernimmt jeden Text unverändert. Er erreicht 11 von 34 exakten Treffern. Ersetze diesen Schritt durch dein eigenes Programm. Gib nur das Feld `verbatim` an das Modell weiter. Verwende die ID anschließend, um die Antwort zuzuordnen.

Speichere alle 34 Antworten als ein JSON-Objekt. Ein Eintrag sieht so aus.

```json
{
  "de-v1-12-0": {
    "text": "Wir treffen uns an Gleis 9.",
    "review": false
  }
}
```

Setze `review` auf `true`, wenn das Programm eine Rückfrage stellt. Im Beispiel „Für die Bühne brauchen wir 8 Stühle und 3 Tische. Korrektur, 6.“ ist unklar, was mit der Sechs gemeint ist. Hier soll der Text stehen bleiben und das Programm nachfragen.

Der [gezielt angepasste DizFIO-Adapter](../predictions-de/targeted.json) setzte sechs der acht Korrekturen vollständig um und traf 24 der 34 Referenztexte. Im Bühnenbeispiel legte er sich ohne Rückfrage auf sechs Stühle fest.

> Für die Bühne brauchen wir 6 Stühle und 3 Tische.

Der experimentelle englische Adapter [DizFIO D](https://huggingface.co/davia1337/DizFIO) lieferte im Bühnenbeispiel dieselbe Antwort. Er traf ebenfalls 24 von 34 deutschen Referenztexten und löste sechs der acht Korrekturen. Der mittlere Zeichenabstand war bei D am kleinsten. Das 95%-Intervall für den Unterschied zum gezielt angepassten Adapter reicht von −0,0697 bis 0,0080 und schließt null ein.

## Ergebnisse lesen

Je kleiner der mittlere Zeichenabstand, desto besser. *Exact* zählt vollständig übereinstimmende Texte, *Repairs* vollständig umgesetzte Korrekturen. *Clean changed* erfasst unnötige Änderungen. *Review missed* zählt unterlassene Rückfragen. Die Zeitmessung beginnt beim vorliegenden Text. Sprachaufnahme und Erkennung sind darin nicht enthalten.

Alle Beispiele sind synthetisch. Die Modelle liefen mit denselben Einstellungen wie im Haupttest. Die Zahlen erlauben keine Aussage über Dialekte oder die Zeitersparnis beim Diktieren. [Deutsche Ergebnisse](../README.md#german-results) · [Haupttest](../README.md#core-results) · [Code unter Apache-2.0](../LICENSE) · [Daten unter CC0](../data/LICENSE)
