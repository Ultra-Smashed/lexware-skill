# Lexware-Skill

Ein Skill für Claude. Der Lexware-Skill verbindet Claude mit Lexware Office. Du sagst „Rechnung an Müller, acht Stunden Beratung“, und der Entwurf liegt in Lexware. Dazu Belege aus Quittungsfotos, offene Posten mit fertiger Zahlungserinnerung, Angebote aus einem Sprachmemo und ein Monatsüberblick. Alles landet als Entwurf, festschreiben und versenden machst du selbst. Der Skill arbeitet über sein eigenes Plugin, ein Skript oder optional über den [offiziellen Lexware-Connector](#offizieller-lexware-connector-optional). Wer Kundennamen und Kontaktdaten nicht an Claude geben will, schaltet den optionalen [Datenschutz-Modus](#datenschutz) ein. Kostenlos, MIT-Lizenz.

| Modul | Was es macht |
| --- | --- |
| **Rechnung** | Aus einem Satz wird ein Rechnungsentwurf. Claude sucht den Kunden, fragt nach, was fehlt, und zeigt dir Netto, Steuer und Brutto, bevor es anlegt. Auch mehrere Rechnungen auf einmal. |
| **Belege** | Quittungsfotos und PDFs werden in Lexware hochgeladen und dort automatisch ausgelesen. Du prüfst sie unter Belege → Zu prüfen. |
| **Offene Posten** | Wer hat noch nicht bezahlt, seit wann, wie viel? Dazu die passende Zahlungserinnerung oder ein Mahnungsentwurf in Lexware. |
| **Angebot** | Sprachmemo nach dem Kundentermin rein, fertiges Angebot raus. Sagt der Kunde Ja, wird mit einem Satz die Rechnung daraus. |
| **Monatsüberblick** | Umsatz, Ausgaben, offene und überfällige Rechnungen, Top-Kunden und ungeprüfte Belege, plus drei To-dos für den Monatsabschluss. |

## Was du brauchst

- Lexware Office im Tarif XL. Nur dort gibt es die Public API, und nur Admins können Schlüssel anlegen.
- Für den direkten Zugriff: Claude Code, Claude Desktop mit dem Plugin oder der offizielle Lexware-Connector. Ohne eins davon arbeitet der Skill im Vorbereitungsmodus (siehe unten).
- Ein Claude-Konto mit eingeschalteter Code-Ausführung.

## Wo es direkt funktioniert

| Wo | Was passiert |
| --- | --- |
| **Claude Code** | Direkt: Das Skript `scripts/lexware.py` spricht mit der API. |
| **Claude Desktop mit Plugin** | Direkt: Das Plugin bringt einen kleinen lokalen Server mit (`mcp/server.mjs`, braucht Node.js 18+). Der Schlüssel bleibt auf deinem Rechner. |
| **Claude mit offiziellem Lexware-Connector** | Direkt über Lexwares eigenen Server, mit deinem Lexware-Login statt API-Schlüssel. Kein Quittungs-Upload, kein Datenschutz-Modus (siehe unten). |
| **Claude-App (Web, Handy) ohne Connector** | Vorbereitungsmodus: Claude baut alles fertig, du übernimmst es selbst. Die Code-Umgebung dort erreicht nur freigegebene Seiten. |

## Installation

### Claude-App (Web, Desktop)

Am schnellsten: den Link in einen neuen Chat einfügen und Claude bitten, den Skill zu installieren:

```
https://github.com/Ultra-Smashed/lexware-skill

Installier diesen Skill für mich.
```

Oder von Hand:

1. [`lexware.zip`](https://github.com/Ultra-Smashed/lexware-skill/raw/main/lexware.zip) herunterladen (nicht entpacken).
2. In Claude unter **Settings → Capabilities** den Schalter **Code execution and file creation** einschalten. In der neueren Ansicht heißt er **Create and edit files**.
3. **Customize → Skills** öffnen, auf **+** klicken, dann **Create skill → Upload a skill** und die ZIP-Datei wählen.

Als Plugin: **Customize → Plugins**, bei den persönlichen Plugins auf **+**, dann **Add from a repository** und `Ultra-Smashed/lexware-skill` eintragen. Nur so kommt in Claude Desktop der lokale Server für den direkten Zugriff mit.

Die Menünamen stehen hier so, wie Anthropic sie in der Hilfe nennt. In der deutschen Oberfläche können sie übersetzt sein.

### Claude Code

Als Plugin:

```
/plugin marketplace add Ultra-Smashed/lexware-skill
/plugin install lexware@lexware
```

Oder den Ordner kopieren:

```bash
git clone https://github.com/Ultra-Smashed/lexware-skill.git
cp -r lexware-skill/skills/lexware ~/.claude/skills/
```

Mit `cp` bekommst du nur den Skill. Er arbeitet dann über das Skript (braucht Python 3).

## Offizieller Lexware-Connector (optional)

Lexware betreibt seit November 2026 einen eigenen MCP-Server für Claude. Der Skill erkennt ihn und nutzt ihn, wenn kein Plugin da ist. Er schlägt ihn auch selbst vor, wenn er dir Arbeit spart, etwa wenn du sonst nur im Vorbereitungsmodus arbeiten könntest oder keinen API-Schlüssel anlegen kannst.

**Einrichten:** In Claude unter Einstellungen → Konnektoren Lexware hinzufügen und mit deinem Lexware-Login anmelden. Die genauen Schritte stehen in der [Lexware-Hilfe](https://help.lexware.de/de-form/articles/932707-lexware-office-mit-claude-oder-chatgpt-verbinden-mcp-server). Voraussetzung ist Lexware Office XL; laut Lexware wird Claude Desktop unterstützt.

**Was besser ist:** kein API-Schlüssel, kein Plugin, kein Node.js. Claude fragt vor jeder Aktion nach deiner Freigabe, und die Verbindung trennst du in Lexware unter Einstellungen → Erweiterungen.

**Was fehlt:**

- Dateien hochladen. Quittungen lädst du über den Link hoch, den Claude dir gibt, oder über das Plugin bzw. Claude Code.
- Entwürfe lassen sich über den Connector später nicht festschreiben, ändern oder löschen. Das machst du in Lexware.
- **Kein Datenschutz-Modus.** Über den Connector sieht Claude die Namen, Anschriften und E-Mail-Adressen deiner Kunden. Lexware schreibt das selbst in seiner Hilfe. Ist der Datenschutz-Modus an, nutzt der Skill den Connector nicht.

Die Abläufe des Skills (Rechnung aus einem Satz, Mahnstufen, Angebot aus Sprachmemo, Monatsüberblick) funktionieren auch über den Connector.

## API-Schlüssel

Nur für Plugin und Claude Code nötig, nicht für den offiziellen Connector.

1. **Schlüssel anlegen:** In Lexware Office unter Erweiterungen → Public API (direkt: app.lexware.de/addons/public-api) einen Schlüssel erstellen. Am besten mit Zugriff auf alle Bereiche.
2. **Claude geben:** Beim ersten Mal fragt Claude danach. Schick den Schlüssel einmal, Claude speichert ihn auf deinem Rechner und wiederholt ihn nie.
3. **Sicher bleiben:** Den Schlüssel nur in deinen eigenen Claude-Chat kopieren. Landet er woanders, lösch ihn in Lexware und leg einen neuen an.

Gespeichert wird er in `~/.config/lexware-skill/api-key` (nur für dich lesbar). Alternativ als Umgebungsvariable `LEXWARE_API_KEY`.

## Benutzen

Einfach schreiben, was du brauchst, zum Beispiel:

> Rechnung an Müller GmbH, 8 Stunden Beratung à 95 Euro, Leistung am 12. November.

> Wer hat noch nicht bezahlt? Schreib für alles über 14 Tage eine freundliche Zahlungserinnerung.

> Hier ist mein Sprachmemo vom Termin mit der Bäckerei Schulz. Mach daraus ein Angebot in Lexware.

Der Skill legt alles als Entwurf an. Festschreiben, versenden und als bezahlt markieren machst du in Lexware. Das ist Absicht: Eine festgeschriebene Rechnung lässt sich nicht mehr ändern.

## Datenschutz

**Ohne Datenschutz-Modus (Standard) und über den offiziellen Connector:** Was du Claude schreibst und was Claude aus Lexware liest, geht an Anthropic. Dazu gehören Kundennamen, Anschriften, Beträge und Leistungen. Der API-Schlüssel bleibt auf deinem Rechner, und alles landet nur als Entwurf. Anthropic verarbeitet die Daten in den USA. Beim offiziellen Connector gelten ab Claude die Bedingungen von Anthropic, nicht mehr die von Lexware.

Arbeitest du mit Daten deiner Kunden, brauchst du in der Regel einen Auftragsverarbeitungsvertrag (AVV). Anthropic bietet ihn für die gewerblichen Angebote an (Claude Team, Enterprise und die API), nicht für Free, Pro und Max. Stand Dezember 2026, keine Rechtsberatung.

### Optionaler Datenschutz-Modus

Der Modus ist standardmäßig aus. Schalte ihn ein, wenn Namen, Anschriften und Kontaktdaten deiner Kunden und Lieferanten deinen Rechner nicht verlassen sollen.

| Claude sieht | Bleibt auf deinem Rechner |
| --- | --- |
| Kürzel statt Namen: `K-10023` für Kundennummer 10023, `L-70001` für Lieferanten | Namen von Firmen und Personen |
| Beträge, Steuersätze, Rechnungsnummern, Daten | Anschrift, E-Mail, Telefon |
| Leistungsbezeichnungen und Beschreibungen (Namen darin werden ersetzt) | IBAN, USt-ID, Steuernummer, Notizen am Kontakt |

**Einschalten** geht auf drei Wegen:

- Im Chat: „Schalte im Lexware-Skill den Datenschutz-Modus ein.“
- In Claude Code mit dem Skript: `python3 ~/.claude/skills/lexware/scripts/lexware.py datenschutz an`
- Fest per Umgebungsvariable `LEXWARE_DATENSCHUTZ=1`. Dann kann Claude den Modus nicht ausschalten.

Ausschalten geht genauso mit `aus`. Claude schaltet ihn nur aus, wenn du es ausdrücklich sagst.

**Was sich ändert:** Du nennst Kunden mit ihrer Kundennummer, zum Beispiel „Rechnung an 10023, 8 Stunden Beratung à 95 Euro“. Neue Kunden legst du selbst in Lexware an. Belege lädt Claude nur hoch und sieht sie sich nicht an. Erinnerungstexte für E-Mails bekommen einen Platzhalter für den Namen.

**So funktioniert es:** Der lokale Server (`mcp/datenschutz.mjs`) bzw. das Skript (`scripts/datenschutz.py`) filtert jede Antwort von Lexware, bevor Claude sie sieht. Beim Anlegen setzt er die Kürzel wieder in echte Kontakte um. Die Zuordnung liegt in `~/.config/lexware-skill/kontakte-lokal.json` (nur für dich lesbar) und wird beim Ausschalten gelöscht.

**Grenzen:**

- Was du selbst schreibst oder hochlädst, geht an Claude. Steht ein Name in deiner Nachricht, ist er gesendet.
- Namen in Freitexten erkennt der Filter nur, wenn sie als Kontakt in Lexware stehen und mindestens drei Buchstaben haben.
- In der Claude-App (Vorbereitungsmodus) gibt es keinen lokalen Filter. Claude arbeitet dort nur mit Platzhaltern, wenn du Kunden per Nummer nennst.
- Über den offiziellen Lexware-Connector gibt es keinen Filter. Der Modus funktioniert nur mit dem Plugin in Claude Desktop oder in Claude Code. Ist er an, nutzt der Skill den Connector nicht.
- In Claude Code hat Claude Zugriff auf dein Terminal. Der Skill verbietet Claude, die Zuordnungsdatei zu lesen oder Lexware am Filter vorbei aufzurufen, technisch verhindern kann er das dort nicht. Am dichtesten ist der Modus in Claude Desktop mit dem Plugin, wenn Claude dort keine weiteren Datei- oder Terminal-Werkzeuge hat.
- Die Daten sind pseudonym, nicht anonym. Für dich bleiben sie personenbezogen, weil du die Zuordnung hast. Bei wenigen Kunden können Betrag, Datum und Leistung zusammen verraten, wer gemeint ist. Der Modus verringert, was an Anthropic geht. Einen AVV ersetzt er nicht.
- Für Berufsgeheimnisträger wie Steuerberater oder Anwälte hilft der Modus, er beantwortet die Frage nach der Verschwiegenheitspflicht aber nicht. Das klärst du mit deiner Kammer oder deinem Datenschutzbeauftragten.

## Dateien

```
skills/lexware/SKILL.md            Ablauf, Module, Regeln
skills/lexware/modes/               eine Anleitung pro Modul
skills/lexware/references/          Nachschlagewerk, connector.md = offizieller Lexware-Connector
skills/lexware/scripts/             Hilfsskripte (Python 3, ohne Zusatzpakete), datenschutz.py = Filter
mcp/server.mjs                      lokaler Server für das Plugin (Node.js 18+, ohne Zusatzpakete)
mcp/datenschutz.mjs                 Filter für den optionalen Datenschutz-Modus
tests/test_datenschutz.py           Test des Datenschutz-Modus mit nachgebautem Lexware-Server
.mcp.json                           bindet den Server ins Plugin ein
lexware.zip                         derselbe Skill-Ordner als ZIP für die Claude-App
.claude-plugin/                     plugin.json, marketplace.json
```

Nach einer Änderung im Skill-Ordner die ZIP neu bauen: `cd skills && zip -r ../lexware.zip lexware`.

**Keine Steuerberatung.** Der Skill ordnet, prüft und rechnet. Steuerliche Fragen klärst du mit deinem Steuerberater.

Nicht mit einem echten Konto getestet, gebaut nach der offiziellen API-Dokumentation. Den Datenschutz-Modus prüft `python3 tests/test_datenschutz.py` gegen einen nachgebauten Lexware-Server mit erfundenen Kunden. Alles Schreibende passiert als Entwurf und erst nach deinem Okay. Fehler gern als Issue melden.

Anleitung: [thanisch.co/wissen/guides/lexware-skill-claude](https://thanisch.co/wissen/guides/lexware-skill-claude)

MIT-Lizenz, siehe [LICENSE](LICENSE). Von [Christopher Thanisch](https://thanisch.co).
