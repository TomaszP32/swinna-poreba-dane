import csv
import os
import re
import pdfplumber
import requests

SUB = "res4"
DOM = "imgw.pl"
SCIEZKA = "/products/hydro/monitor-lite-products/BIULETYN_CODZIENNY.pdf"
URL = f"https://{SUB}.{DOM}{SCIEZKA}"
PDF_PATH = "biuletyn.pdf"
CSV_PATH = "swinna_poreba.csv"
HEADERS = [
    "data",
    "doplyw_m3s",
    "odplyw_m3s",
    "pojemnosc_akt_mln_m3",
    "pojemnosc_max_mln_m3",
    "wolna_rezerwa_mln_m3",
    "zmiana_doby_mln_m3",
]

resp = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
resp.raise_for_status()
if not resp.content.startswith(b"%PDF"):
    raise ValueError(f"To nie PDF: {resp.status_code} {resp.content[:200]!r}")

with open(PDF_PATH, "wb") as f:
    f.write(resp.content)

with pdfplumber.open(PDF_PATH) as pdf:
    tekst = pdf.pages[1].extract_text() or ""

m_data = re.search(r"(\d{2}\.\d{2}\.\d{4})\s*r\.\s*na godz\.", tekst)
if not m_data:
    raise ValueError("Brak daty na stronie 2")
data = m_data.group(1)

m_w = re.search(
    r"SWINNA\s+POR[EĘ]BA\s+([-\d.,]+)\s+([-\d.,]+)\s+([-\d.,]+)\s+([-\d.,]+)\s+([-\d.,]+)\s+([-\d.,]+)",
    tekst,
    re.IGNORECASE,
)
wartosci = [v.replace(",", ".") for v in m_w.groups()] if m_w else [""] * 6
wiersz = [data, *wartosci]

istnieje = os.path.exists(CSV_PATH)
juz = False
if istnieje:
    with open(CSV_PATH, encoding="utf-8") as f:
        juz = any(r and r[0] == data for r in csv.reader(f, delimiter=";"))

if not juz:
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        if not istnieje:
            w.writerow(HEADERS)
        w.writerow(wiersz)
print("GOTOWE:", wiersz)
