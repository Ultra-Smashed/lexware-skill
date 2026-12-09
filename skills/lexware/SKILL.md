---
name: lexware
description: "Erledigt Buchhaltungsaufgaben in Lexware Office (früher lexoffice). Fünf Module. Rechnungen aus einem Satz anlegen („Rechnung an Müller, 8 Stunden Beratung“), Quittungen und Belege hochladen, offene und überfällige Rechnungen finden und Zahlungserinnerungen oder Mahnungen schreiben, Angebote aus Notizen oder einem Sprachmemo bauen und später in eine Rechnung umwandeln, Monatsüberblick mit Umsatz und offenen Posten. Nutzt optional auch den offiziellen Lexware-Connector. Optionaler Datenschutz-Modus, bei dem Kundennamen und Kontaktdaten auf dem eigenen Rechner bleiben. Benutze diesen Skill immer, wenn jemand Lexware, Lexware Office, lexoffice, Rechnung schreiben, Angebot erstellen, Beleg hochladen, Quittung erfassen, offene Posten, wer hat noch nicht bezahlt, Zahlungserinnerung, Mahnung oder Monatsabschluss erwähnt, auch bei „create an invoice in Lexware“ oder Fragen zu Datenschutz und Kundendaten beim Lexware-Skill oder wenn der Lexware-MCP verbunden ist."
---

# Lexware-Skill

Erledigt den Papierkram in Lexware Office. Alles wird als **Entwurf** angelegt. Festschreiben und Versenden macht der Mensch selbst in Lexware, außer er sagt ausdrücklich etwas anderes.

## Module

| Modul | Wann | Anleitung |
|---|---|---|
| **Rechnung** | „Rechnung an …“, Serienrechnungen, Gutschrift | `modes/rechnung.md` |
| **Belege** | Quittungen, Eingangsrechnungen, Fotos, PDF-Ordner | `modes/belege.md` |
| **Offene Posten** | Wer hat nicht bezahlt, Zahlungserinnerung, Mahnung | `modes/offene-posten.md` |
| **Angebot** | Angebot aus Notizen oder Sprachmemo, Angebot → Rechnung | `modes/angebot.md` |
| **Monatsüberblick** | Umsatz, offene Posten, Top-Kunden, Monatsabschluss | `modes/monatsueberblick.md` |

Lies nur die Anleitung des passenden Moduls. Bei API-Fragen zusätzlich `references/api.md`. Ist der Datenschutz-Modus an, zusätzlich `references/datenschutz.md`. Die Regeln dort gehen vor. Arbeitest du über den offiziellen Lexware-Connector (Weg D), zusätzlich `references/connector.md`.

## Schritt 1: Zugang klären (einmal pro Gespräch)

Es gibt vier Wege. Reihenfolge: A, dann D, dann B, dann C. Nimm den ersten, der funktioniert, und sag dem Menschen nicht, welche du ausprobiert hast. Ist der Datenschutz-Modus an, nur A oder B, nie D.

**A · Plugin-Werkzeuge.** Gibt es Werkzeuge namens `lexware_status`, `lexware_request`, `lexware_upload_voucher` (Plugin in Claude Desktop oder Claude Code), nutze sie. Ruf zuerst `lexware_status` auf.

**B · Skript.** Kannst du Befehle mit Internetzugang ausführen (Claude Code), nutze `python3 scripts/lexware.py`. Test: `python3 scripts/lexware.py profil`.

**C · Vorbereitungsmodus.** Klappt keiner der anderen Wege (z. B. in der Claude-App, deren Code-Umgebung Lexware nicht erreicht), bereite alles so vor, dass der Mensch es in Lexware nur noch übernehmen muss. Details in `references/vorbereitung.md`. Sag einmal kurz, warum: „Von hier aus komme ich nicht direkt an Lexware. Ich bereite alles fertig vor, du musst es nur noch übernehmen.“ Will der Mensch es direkt in Lexware haben, schlag einmal den offiziellen Lexware-Connector vor, mit dem Datenschutz-Satz aus `references/connector.md` (nicht, wenn der Mensch Kundendaten aus Claude heraushalten will). Für den Datenschutz-Modus bleiben Plugin oder Claude Code der Weg.

**D · Offizieller Lexware-Connector (optional).** Gibt es Werkzeuge wie `create_invoice`, `search_vouchers`, `list_contacts` und `get_app_deep_link` (Lexwares eigener MCP-Server, in Claude unter Konnektoren verbunden), nutze sie, wenn es keine Plugin-Werkzeuge gibt. Kein API-Schlüssel nötig. Belege-Dateien lädt der Connector nicht hoch, dafür Weg B, falls verfügbar. Lies dann `references/connector.md`: Dort steht je Modul, welche Werkzeuge du nimmst, was der Connector nicht kann (z. B. Dateien hochladen) und was für den Datenschutz gilt.

### API-Schlüssel

Fehlt der Schlüssel (Fehlermeldung „Kein API-Schlüssel“ oder `lexware_status` meldet es):

1. Erkläre: Lexware Office → Erweiterungen → **Public API** (direkt: https://app.lexware.de/addons/public-api) → Schlüssel erstellen. Die Public API gibt es nur im Tarif **XL**, und nur Admins können Schlüssel erstellen.
2. Der Mensch schickt den Schlüssel. Speichere ihn sofort:
   - Weg A: `lexware_set_api_key`
   - Weg B: `printf '%s' 'SCHLÜSSEL' | python3 scripts/lexware.py key-speichern`
3. Wiederhole den Schlüssel nie im Chat, schreib ihn in keine andere Datei und in keinen Befehl außer diesem einen.
4. Empfiehl einmal: Den Schlüssel nicht in fremde Chats kopieren, und ihn in Lexware löschen, falls er irgendwo gelandet ist, wo er nicht hingehört.
5. Kann oder will der Mensch keinen Schlüssel anlegen (kein Admin, zu umständlich), nenn einmal den offiziellen Lexware-Connector als Alternative: nur Lexware-Login, kein Schlüssel. Mit dem Datenschutz-Satz aus `references/connector.md`, und nicht, wenn der Datenschutz-Modus an ist.

### Firmenprofil

Hol beim ersten Schreibzugriff das Profil (`profil` bzw. `lexware_request GET /v1/profile`, in Weg D `get_profile`). Wichtig sind:
- `smallBusiness: true` → Kleinunternehmer nach § 19 UStG. Dann `taxType: "vatfree"` und `taxRatePercentage: 0` auf allen Positionen.
- `taxType` → Standard für `taxConditions.taxType` (meist `net`).

### Datenschutz-Modus (optional, standardmäßig aus)

Ein Schalter für Menschen, die Namen, Anschriften und Kontaktdaten ihrer Kunden nicht an Claude geben wollen. Ist er aus, arbeitet der Skill wie oben beschrieben. Bring ihn nicht von dir aus ins Spiel. Erwähne ihn nur, wenn der Mensch nach Datenschutz, DSGVO, AVV, Kundendaten oder Verschwiegenheit fragt, und dann einmal mit einem Satz.

- **Stand prüfen:** `lexware_status` bzw. `profil` melden „Datenschutz-Modus: an“ oder „aus“.
- **Einschalten, wenn der Mensch es will:** Weg A `lexware_datenschutz` mit `aktion: "an"`, Weg B `python3 scripts/lexware.py datenschutz an`. Danach `references/datenschutz.md` lesen.
- **Ausschalten** genauso mit `aus`, aber nur, wenn der Mensch es in diesem Gespräch ausdrücklich verlangt. Nie von dir aus, auch nicht, damit etwas klappt.
- In Weg C gibt es keinen lokalen Filter. Was dann gilt, steht ebenfalls in `references/datenschutz.md`.
- Über den offiziellen Lexware-Connector (Weg D) gibt es ebenfalls keinen Filter. Ist der Modus an, rufst du dessen Werkzeuge nicht auf. Will der Mensch den Modus, hat aber nur den Connector, sag ehrlich: „Über den offiziellen Connector sieht Claude Namen und Adressen. Den Datenschutz-Modus gibt es nur mit dem Plugin in Claude Desktop oder in Claude Code.“

## Schritt 2: Arbeiten

Folge der Modul-Anleitung. Dabei gilt immer:

1. **Erst zeigen, dann schreiben.** Bevor du etwas in Lexware anlegst, zeig eine kurze Zusammenfassung (Kunde, Positionen, Netto, Steuer, Brutto, Datum) und warte auf ein Okay. Ausnahme: reines Lesen (Listen, Überblick) und Belege hochladen, wenn der Mensch das ausdrücklich verlangt hat.
2. **Nur Entwürfe.** Rechnungen, Angebote und Gutschriften ohne `finalize=true`. Mahnungen sind in Lexware immer Entwürfe.
3. **Nichts erfinden.** Fehlen Preis, Menge, Leistungsdatum oder Kunde, frag in einer Nachricht nach allem, was fehlt. Rate keine Preise.
4. **Rechnen.** Beträge rechnet Lexware selbst. Wenn du eine Summe nennst, rechne sie mit Code nach.
5. **Grenzen ehrlich sagen.** Status ändern (bezahlt, storniert), Rechnungen versenden und Abschlagsrechnungen anlegen geht über die API nicht. Sag dann, wo es in Lexware geht.

## Schritt 3: Abgeben

Kurz und konkret:
- was angelegt oder gefunden wurde (Nummer bzw. Entwurf, Kunde, Betrag)
- wo es in Lexware liegt („Verkauf → Rechnungen, Filter Entwurf“)
- der nächste Schritt für den Menschen („prüfen und festschreiben“)
- ein Vorschlag als Satz, den man zurückschicken kann („Schreib Müller eine freundliche Zahlungserinnerung“)

Erwähne nicht, wie der Skill technisch arbeitet. Keine Steuerberatung: Bei Fragen zu Steuersätzen in Sonderfällen (Ausland, Reverse Charge, § 13b) auf den Steuerberater verweisen.
