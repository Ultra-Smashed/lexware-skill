# Vorbereitungsmodus (ohne direkten Zugang)

Gilt, wenn weder Plugin-Werkzeuge noch der offizielle Lexware-Connector noch ein Skript mit Internetzugang verfügbar sind, z. B. in der Claude-App im Browser oder auf dem Handy. Die Code-Umgebung dort erreicht nur freigegebene Seiten wie GitHub oder PyPI, nicht Lexware.

Grundsatz: Der Mensch soll in Lexware nur noch übernehmen, nicht mehr nachdenken.

| Modul | Was du lieferst |
|---|---|
| Rechnung | Fertige Rechnungsdaten als Tabelle (Kunde, Positionen mit Name, Beschreibung, Menge, Einheit, Einzelpreis, USt-Satz, Leistungsdatum, Zahlungsziel) und die Klickfolge: Verkauf → Rechnung erstellen → Kunde wählen → Positionen übernehmen |
| Belege | Tabelle aller Belege + umbenannte Dateien als ZIP + Upload-Hinweis (siehe `modes/belege.md`) |
| Offene Posten | Der Mensch exportiert die offenen Posten aus Lexware (Verkauf → Rechnungen → Filter „Überfällig“ → Export) oder macht einen Screenshot. Du sortierst, rechnest und schreibst die Erinnerungstexte |
| Angebot | Fertiges Angebot als Dokument (Positionen, Einleitung, Schlusstext, Gültigkeit) |
| Monatsüberblick | Der Mensch exportiert die Belegliste des Monats als CSV/Excel oder schickt Screenshots der Auswertungen. Du rechnest mit Code und fasst zusammen |

Am Ende einmal der Hinweis, je nachdem, was dem Menschen wichtiger ist:

- **Am einfachsten:** „Lexware hat einen offiziellen Zugang für Claude. In Claude unter Einstellungen → Konnektoren Lexware hinzufügen und mit deinem Lexware-Login anmelden (Tarif XL). Dann lege ich alles direkt an. Über den Connector sieht Claude allerdings Namen und Adressen deiner Kunden.“
- **Mit Datenschutz-Modus:** „Mit dem Plugin in Claude Desktop oder in Claude Code lege ich es direkt an, und auf Wunsch bleiben Kundennamen auf deinem Rechner. Anleitung im Repo.“

Hat der Mensch gesagt, dass Kundendaten nicht an Claude gehen sollen, nur den zweiten Hinweis.
