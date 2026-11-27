import time
from datetime import datetime
from pathlib import Path

import serial

PORT = "/dev/cu.usbmodem101"
BAUD = 9600
FOLDER_BONURI = Path("bonuri")


def scrie_bon(produse, total, stoc):
    acum = datetime.now()
    linii = [
        "=" * 34,
        "CASA DE MARCAT".center(34),
        acum.strftime("%d.%m.%Y  %H:%M:%S").center(34),
        "=" * 34,
    ]
    for nume, cant, pret in produse:
        linii.append(f"{nume:<12}{cant:>3} x {pret:>4} = {cant * pret:>6}")
    linii += [
        "-" * 34,
        f"{'TOTAL':<24}{total:>6} lei",
        "=" * 34,
        "STOC RAMAS",
    ]
    for nume, cant in stoc:
        linii.append(f"  {nume:<24}{cant:>4}")

    text = "\n".join(linii)
    print(text)

    FOLDER_BONURI.mkdir(exist_ok=True)
    fisier = FOLDER_BONURI / acum.strftime("bon_%Y%m%d_%H%M%S.txt")
    fisier.write_text(text + "\n", encoding="utf-8")
    print(f"Salvat in {fisier}\n")


def main():
    with serial.Serial(PORT, BAUD, timeout=1) as arduino:
        time.sleep(2)
        print("Conectat la Arduino. Astept bonuri...\n")

        produse, stoc, total = [], [], 0

        while True:
            linie = arduino.readline().decode(errors="ignore").strip()
            if not linie:
                continue

            parti = linie.split(";")
            tip = parti[0]

            if tip == "START":
                produse, stoc, total = [], [], 0
            elif tip == "ITEM":
                produse.append((parti[1], int(parti[2]), int(parti[3])))
            elif tip == "TOTAL":
                total = int(parti[1])
            elif tip == "STOC":
                stoc.append((parti[1], int(parti[2])))
            elif tip == "END":
                scrie_bon(produse, total, stoc)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nProgram oprit.")