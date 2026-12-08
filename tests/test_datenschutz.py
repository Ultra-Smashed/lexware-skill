#!/usr/bin/env python3
"""Test für den optionalen Datenschutz-Modus, ohne echtes Lexware-Konto.

Startet einen nachgebauten Lexware-Server mit erfundenen Kunden und prüft beide Wege:
den lokalen Plugin-Server (mcp/server.mjs) und das Skript (skills/lexware/scripts/lexware.py).

    python3 tests/test_datenschutz.py

Braucht Python 3 und Node.js 18+, keine Zusatzpakete.
"""
import json
import os
import subprocess
import sys
import tempfile
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SERVER = ROOT / "mcp" / "server.mjs"
SCRIPT = ROOT / "skills" / "lexware" / "scripts" / "lexware.py"

ID_MUELLER = "11111111-1111-4111-8111-111111111111"
ID_SCHMIDT = "22222222-2222-4222-8222-222222222222"
ID_OEZDEMIR = "33333333-3333-4333-8333-333333333333"
ID_OHNE = "44444444-4444-4444-8444-444444444444"
ID_WEBER = "55555555-5555-4555-8555-555555555555"
ID_INV = "99999999-9999-4999-8999-999999999999"

CONTACTS = [
    {"id": ID_MUELLER, "version": 3, "roles": {"customer": {"number": 10023}},
     "company": {"name": "Müller GmbH", "vatRegistrationId": "DE123456789", "taxNumber": "21/815/08150",
                 "contactPersons": [{"salutation": "Herr", "firstName": "Hans", "lastName": "Müller", "primary": True,
                                     "emailAddress": "hans.mueller@mueller-gmbh.de", "phoneNumber": "+49 221 1234567"}]},
     "addresses": {"billing": [{"street": "Hauptstraße 5", "zip": "50667", "city": "Köln", "countryCode": "DE"}]},
     "emailAddresses": {"business": ["info@mueller-gmbh.de"]},
     "phoneNumbers": {"business": ["0221 9876543"]},
     "note": "Ansprechpartner Hans, zahlt meist spät", "archived": False},
    {"id": ID_SCHMIDT, "version": 1, "roles": {"customer": {"number": 10024}},
     "person": {"salutation": "Frau", "firstName": "Anna", "lastName": "Schmidt"},
     "emailAddresses": {"private": ["anna@schmidt-mail.de"]}, "archived": False},
    {"id": ID_OEZDEMIR, "version": 1, "roles": {"vendor": {"number": 70001}},
     "company": {"name": "Bürobedarf Özdemir KG"}, "archived": False},
    {"id": ID_OHNE, "version": 1, "roles": {"customer": {}},
     "company": {"name": "Seeblick Pension AG"}, "archived": False},
    {"id": ID_WEBER, "version": 1, "roles": {"customer": {"number": 10025}},
     "company": {"name": "Weber Design GmbH",
                 "contactPersons": [{"firstName": "Hans", "lastName": "Weber"}]}, "archived": False},
]

VOUCHERLIST = [
    {"id": ID_INV, "voucherType": "invoice", "voucherStatus": "overdue", "voucherNumber": "RE0012",
     "voucherDate": "2026-10-01T00:00:00.000+02:00", "dueDate": "2026-10-15T00:00:00.000+02:00",
     "contactId": ID_MUELLER, "contactName": "Müller GmbH", "totalAmount": 904.4, "openAmount": 904.4, "currency": "EUR"},
    {"id": "88888888-8888-4888-8888-888888888888", "voucherType": "invoice", "voucherStatus": "open",
     "voucherNumber": "RE0013", "voucherDate": "2026-11-02T00:00:00.000+01:00",
     "dueDate": "2026-11-16T00:00:00.000+01:00", "contactName": "Petra Lang", "totalAmount": 119.0,
     "openAmount": 119.0, "currency": "EUR"},
]

INVOICE = {
    "id": ID_INV, "version": 2, "voucherNumber": "RE0012", "voucherStatus": "open",
    "voucherDate": "2026-10-01T00:00:00.000+02:00",
    "address": {"contactId": ID_MUELLER, "name": "Müller GmbH", "contactPerson": "Hans Müller",
                "street": "Hauptstraße 5", "zip": "50667", "city": "Köln", "countryCode": "DE"},
    "lineItems": [{"type": "custom", "name": "Beratung",
                   "description": "Workshop mit Hans Müller und Anna Schmidt, Rückfragen an "
                                  "hans.mueller@mueller-gmbh.de oder 0221 1234567. "
                                  "Konto: IBAN DE89 3704 0044 0532 0130 00. Hans bringt Unterlagen mit.",
                   "quantity": 8, "unitName": "Stunde",
                   "unitPrice": {"currency": "EUR", "netAmount": 95.0, "taxRatePercentage": 19}}],
    "totalPrice": {"currency": "EUR", "totalNetAmount": 760.0, "totalTaxAmount": 144.4, "totalGrossAmount": 904.4},
    "taxConditions": {"taxType": "net"},
    "introduction": "Vielen Dank für den Auftrag, Herr Müller.",
}

PROFILE = {"organizationId": "o-1", "companyName": "Thanisch Studio", "smallBusiness": False, "taxType": "net",
           "created": {"userId": "u-1", "userName": "Chris Thanisch", "userEmail": "chris@example.org"}}

FORBIDDEN = ["Müller", "Mueller", "mueller", "Hans", "Anna", "Schmidt", "Özdemir", "Hauptstraße", "Köln", "50667",
             "@", "1234567", "9876543", "DE89", "DE123456789", "21/815", "Petra", "Seeblick", "Weber",
             "zahlt meist spät"]

WRITES = []


class Lexware(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = dict(urllib.parse.parse_qsl(u.query))
        if u.path == "/v1/profile":
            return self._send(200, PROFILE)
        if u.path == "/v1/contacts":
            rows = CONTACTS
            if "number" in q:
                rows = [c for c in rows if any(str(r.get("number")) == q["number"] for r in c["roles"].values())]
            if "name" in q:
                n = q["name"].lower()
                rows = [c for c in rows if n in json.dumps(c, ensure_ascii=False).lower()]
            page, size = int(q.get("page", 0)), int(q.get("size", 25))
            part = rows[page * size:(page + 1) * size]
            return self._send(200, {"content": part, "last": (page + 1) * size >= len(rows), "number": page})
        if u.path.startswith("/v1/contacts/"):
            cid = u.path.rsplit("/", 1)[1]
            c = next((c for c in CONTACTS if c["id"] == cid), None)
            return self._send(200 if c else 404, c or {"message": "not found"})
        if u.path == "/v1/voucherlist":
            st = q.get("voucherStatus")
            rows = [r for r in VOUCHERLIST if st in ("any", r["voucherStatus"]) and q.get("voucherType") in ("any", "invoice")]
            if q.get("voucherType") != "invoice" and q.get("voucherType") != "any":
                rows = []
            return self._send(200, {"content": rows, "last": True})
        if u.path == f"/v1/invoices/{ID_INV}":
            return self._send(200, INVOICE)
        return self._send(404, {"message": "unbekannt " + u.path})

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"null")
        WRITES.append({"path": u.path, "query": u.query, "body": body})
        if u.path == "/v1/quotations":
            return self._send(400, {"message": "Ungültige Adresse für Müller GmbH (hans.mueller@mueller-gmbh.de)"})
        return self._send(200, {"id": "77777777-7777-4777-8777-777777777777", "resourceUri": "x", "version": 1})


FAILS = []


def check(cond, label):
    print(("  ok    " if cond else "  FEHLT ") + label)
    if not cond:
        FAILS.append(label)


def leaks(text):
    return [w for w in FORBIDDEN if w in text]


class Mcp:
    def __init__(self, env):
        self.p = subprocess.Popen(["node", str(SERVER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  env=env, text=True, bufsize=1)
        self.n = 0
        self.rpc("initialize", {"protocolVersion": "2025-06-18"})

    def rpc(self, method, params=None):
        self.n += 1
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params or {}}) + "\n")
        self.p.stdin.flush()
        return json.loads(self.p.stdout.readline())

    def tool(self, name, args=None):
        r = self.rpc("tools/call", {"name": name, "arguments": args or {}})["result"]
        return r["content"][0]["text"], bool(r.get("isError"))

    def close(self):
        self.p.stdin.close()
        self.p.wait(timeout=5)


def script(env, *args):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], env=env, capture_output=True, text=True)
    return r.stdout + r.stderr, r.returncode


def main():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), Lexware)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    home = tempfile.mkdtemp(prefix="lexware-home-")
    env = {**os.environ, "HOME": home, "LEXWARE_API_KEY": "test-schluessel-123456",
           "LEXWARE_API_KEY_BASE_URL": base, "LEXWARE_BASE_URL": base}
    env.pop("LEXWARE_DATENSCHUTZ", None)
    cfg = Path(home) / ".config" / "lexware-skill"

    print("Modus aus (Standard)")
    m = Mcp(env)
    tools = [t["name"] for t in m.rpc("tools/list")["result"]["tools"]]
    check("lexware_datenschutz" in tools, "Werkzeug lexware_datenschutz vorhanden")
    out, _ = m.tool("lexware_status")
    check("Datenschutz-Modus: aus" in out, "Status meldet: aus")
    out, _ = m.tool("lexware_request", {"method": "GET", "path": f"/v1/invoices/{ID_INV}"})
    check("Müller GmbH" in out and "Hauptstraße" in out, "ohne Modus kommt die Rechnung unverändert")
    check(not (cfg / "kontakte-lokal.json").exists(), "ohne Modus keine lokale Zuordnungsdatei")

    print("Plugin-Server, Modus an")
    out, err = m.tool("lexware_datenschutz", {"aktion": "an"})
    check(not err and "5 Kontakte" in out, "Einschalten ordnet 5 Kontakte zu")
    f = cfg / "kontakte-lokal.json"
    check(f.exists() and oct(f.stat().st_mode)[-3:] == "600", "Zuordnungsdatei existiert mit chmod 600")
    out, _ = m.tool("lexware_status")
    check("Datenschutz-Modus: an" in out, "Status meldet: an")
    check(not leaks(out), f"Status ohne Klardaten {leaks(out)}")

    out, _ = m.tool("lexware_request", {"method": "GET", "path": f"/v1/invoices/{ID_INV}"})
    inv_mcp = json.loads(out)
    check(not leaks(out), f"Rechnung ohne Klardaten {leaks(out)}")
    check(inv_mcp["address"]["name"] == "K-10023", "Rechnungsempfänger als K-10023")
    check(inv_mcp["address"]["contactId"] == ID_MUELLER, "contactId bleibt erhalten")
    check(inv_mcp["address"]["countryCode"] == "DE", "Ländercode bleibt (wichtig für Steuer)")
    check(inv_mcp["voucherDate"] == INVOICE["voucherDate"] and inv_mcp["voucherNumber"] == "RE0012",
          "Datum und Rechnungsnummer unverändert")
    check(inv_mcp["totalPrice"] == INVOICE["totalPrice"], "Beträge unverändert")
    d = inv_mcp["lineItems"][0]["description"]
    check("Workshop mit K-10023 und K-10024" in d, "Namen im Freitext werden zu Kürzeln")
    check("[Name] bringt" in d, "mehrdeutiger Vorname wird zu [Name]")
    check(inv_mcp["lineItems"][0]["name"] == "Beratung", "Positionsname bleibt")

    out, _ = m.tool("lexware_request", {"method": "GET", "path": "/v1/contacts", "query": {"number": 10023}})
    c = json.loads(out)["content"][0]
    check(not leaks(out), f"Kontakt ohne Klardaten {leaks(out)}")
    check(c["kuerzel"] == "K-10023" and c["company"]["name"] == "K-10023", "Kontakt trägt Kürzel K-10023")
    check(c["emailAddresses"] == "[entfernt]" and c["addresses"]["billing"][0]["street"] == "[entfernt]",
          "E-Mail und Straße entfernt")

    out, _ = m.tool("lexware_request", {"method": "GET", "path": "/v1/contacts", "query": {"size": 25}})
    check(not leaks(out), f"Kontaktliste ohne Klardaten {leaks(out)}")
    check("L-70001" in out, "Lieferant als L-70001")
    check(json.dumps(json.loads(out)).count('"X-') >= 1, "Kontakt ohne Nummer als X-…")

    out, _ = m.tool("lexware_request", {"method": "GET", "path": "/v1/voucherlist",
                                        "query": {"voucherType": "invoice", "voucherStatus": "any"}})
    check(not leaks(out), f"Belegliste ohne Klardaten {leaks(out)}")
    vl = json.loads(out)["content"]
    a_token = vl[1]["contactName"]
    check(vl[0]["contactName"] == "K-10023" and a_token.startswith("A-"), "Belegliste: K-10023 und A-… für Anschrift")

    out, _ = m.tool("lexware_request", {"method": "GET", "path": "/v1/contacts/K-10023"})
    check(json.loads(out).get("id") == ID_MUELLER and not leaks(out), "Kürzel im Pfad wird zur Kontakt-ID")

    WRITES.clear()
    body = {"voucherDate": "2026-12-08T00:00:00.000+01:00", "address": {"contactId": "K-10023"},
            "lineItems": [{"type": "custom", "name": "Beratung", "quantity": 2, "unitName": "Stunde",
                           "unitPrice": {"currency": "EUR", "netAmount": 95, "taxRatePercentage": 19}}],
            "totalPrice": {"currency": "EUR"}, "taxConditions": {"taxType": "net"},
            "shippingConditions": {"shippingType": "service", "shippingDate": "2026-12-05T00:00:00.000+01:00"},
            "introduction": "Hallo K-10023, wie besprochen. Kopie an K-Pop-Team."}
    out, err = m.tool("lexware_request", {"method": "POST", "path": "/v1/invoices", "body": body})
    check(not err and len(WRITES) == 1, "Rechnung wird angelegt")
    w = WRITES[-1]["body"] if WRITES else {}
    check(w.get("address", {}).get("contactId") == ID_MUELLER, "beim Senden wird K-10023 zur echten contactId")
    check(w.get("introduction") == "Hallo Müller GmbH, wie besprochen. Kopie an K-Pop-Team.",
          "Kürzel im Text wird zum Namen, andere Wörter bleiben")

    WRITES.clear()
    body2 = {**body, "address": {"contactId": ID_MUELLER, "name": "K-10023", "street": "[entfernt]"}}
    out, err = m.tool("lexware_request", {"method": "POST", "path": "/v1/invoices", "body": body2})
    check(err and "Platzhalter" in out and not WRITES, "„[entfernt]“ wird nie an Lexware geschickt")

    WRITES.clear()
    out, err = m.tool("lexware_request", {"method": "POST", "path": "/v1/invoices",
                                          "body": {**body, "address": {"contactId": a_token}}})
    check(err and "Anschrift ohne Kontakt" in out and not WRITES, "A-Kürzel ist keine contactId")

    out, err = m.tool("lexware_request", {"method": "POST", "path": "/v1/quotations", "body": {"x": 1}})
    check(err and not leaks(out) and "K-10023" in out, f"Fehlermeldung von Lexware gefiltert {leaks(out)}")

    print("Skript (Claude Code), gleicher Modus")
    out, rc = script(env, "datenschutz", "status")
    check(rc == 0 and "Datenschutz-Modus: an" in out, "Skript sieht den eingeschalteten Modus")
    out, rc = script(env, "request", "GET", f"/v1/invoices/{ID_INV}")
    check(rc == 0 and not leaks(out), f"Skript: Rechnung ohne Klardaten {leaks(out)}")
    check(json.loads(out) == inv_mcp, "Skript und Plugin-Server liefern dieselbe gefilterte Rechnung")
    out, rc = script(env, "offen", "--ueberfaellig")
    check(rc == 0 and "K-10023" in out and not leaks(out), f"Skript: überfällige Posten {leaks(out)}")
    out, rc = script(env, "offen")
    check(rc == 0 and a_token in out and not leaks(out), f"Skript: offene Posten mit Anschrift ohne Kontakt {leaks(out)}")
    out, rc = script(env, "kontakt", "10023")
    check(rc == 0 and "K-10023" in out and not leaks(out), f"Skript: Kontakt per Kundennummer {leaks(out)}")
    out, rc = script(env, "kontakt", "K-10024")
    check(rc == 0 and "K-10024" in out and not leaks(out), f"Skript: Kontakt per Kürzel {leaks(out)}")
    out, rc = script(env, "profil")
    check(rc == 0 and "Thanisch Studio" in out and "Datenschutz-Modus: an" in out, "Skript: Profil mit eigener Firma")
    WRITES.clear()
    tmp = Path(home) / "rechnung.json"
    tmp.write_text(json.dumps(body))
    out, rc = script(env, "request", "POST", "/v1/invoices", "--data", str(tmp))
    check(rc == 0 and WRITES and WRITES[-1]["body"]["address"]["contactId"] == ID_MUELLER,
          "Skript: K-10023 wird beim Senden zur contactId")
    WRITES.clear()
    tmp.write_text(json.dumps(body2))
    out, rc = script(env, "request", "POST", "/v1/invoices", "--data", str(tmp))
    check(rc != 0 and "Platzhalter" in out and not WRITES, "Skript: „[entfernt]“ wird nie geschickt")
    out, rc = script({**env}, "request", "GET", "/v1/gibtsnicht")
    check(rc != 0 and not leaks(out), "Skript: Fehlertext ohne Klardaten")

    print("Ausschalten")
    out, err = m.tool("lexware_datenschutz", {"aktion": "aus"})
    check(not err and not (cfg / "kontakte-lokal.json").exists() and not (cfg / "datenschutz").exists(),
          "Ausschalten löscht Schalter und Zuordnung")
    out, _ = m.tool("lexware_request", {"method": "GET", "path": f"/v1/invoices/{ID_INV}"})
    check("Müller GmbH" in out, "danach wieder ungefiltert")
    m.close()

    print("Umgebungsvariable")
    m = Mcp({**env, "LEXWARE_DATENSCHUTZ": "1"})
    out, _ = m.tool("lexware_request", {"method": "GET", "path": f"/v1/invoices/{ID_INV}"})
    check(not leaks(out), "LEXWARE_DATENSCHUTZ=1 schaltet den Modus ohne Schalter ein")
    out, err = m.tool("lexware_datenschutz", {"aktion": "aus"})
    check(err and "Umgebungsvariable" in out, "per Umgebungsvariable lässt er sich nicht aus Claude heraus abschalten")
    m.close()

    httpd.shutdown()
    print()
    if FAILS:
        print(f"{len(FAILS)} Prüfungen fehlgeschlagen.")
        sys.exit(1)
    print("Alle Prüfungen bestanden.")


if __name__ == "__main__":
    main()
