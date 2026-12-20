import csv
import os
import re
import pdfplumber
import requests

HOST = "res4" + ".imgw.pl"
PATH = "/products/hydro/monitor-lite-products/BIULETYN_CODZIENNY.pdf"
URL = "https://" + HOST + PATH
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


def pobierz_dane():
    print("Pobieram z:", URL)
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
        raise ValueError("Nie znaleziono daty komunikatu na stronie 2.")
    data = m_data.group(1)

    m_wiersz = re.search(
        r"SWINNA\s+POR[EĘ]BA\s+([-\d.,]+)\s+([-\d.,]+)\s+([-\d.,]+)\s+([-\d.,]+)\s+([-\d.,]+)\s+([-\d.,]+)",
        tekst,
        re.IGNORECASE,
    )
    if not m_wiersz:
        return [data, "", "", "", "", "", ""]

    wartosci = [v.replace(",", ".") for v in m_wiersz.groups()]
    return [data, *wartosci]


def zapisz_csv(wiersz):
    istnieje = os.path.exists(CSV_PATH)
    if istnieje:
        with open(CSV_PATH, encoding="utf-8") as f:
            if any(r and r[0] == wiersz[0] for r in csv.reader(f, delimiter=";")):
                print(f"Wpis dla {wiersz[0]} już istnieje.")
                return

    with open(CSV_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=";")
        if not istnieje:
            writer.writerow(HEADERS)
        writer.writerow(wiersz)
    print("Zapisano:", wiersz)


if __name__ == "__main__":
    zapisz_csv(pobierz_dane())
