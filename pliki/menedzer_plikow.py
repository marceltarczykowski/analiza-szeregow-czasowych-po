import csv
import json
import os
from model.szereg_czasowy import PunktCzasowy, SzeregCzasowy
from wyjatki.bledy_szeregu import BlednySzeregCzasowyError


class MenedzerPlikow:
    @staticmethod
    def wczytaj_szeregi(sciezka: str) -> list[SzeregCzasowy]:
        if not os.path.exists(sciezka):
            raise BlednySzeregCzasowyError(f"Plik nie istnieje: {sciezka}")

        if sciezka.lower().endswith(".csv"):
            return MenedzerPlikow._wczytaj_csv(sciezka)
        elif sciezka.lower().endswith(".json"):
            return MenedzerPlikow._wczytaj_json(sciezka)
        else:
            raise BlednySzeregCzasowyError("Obsługiwane są tylko pliki .csv oraz .json!")

    @staticmethod
    def _wczytaj_csv(sciezka: str) -> list[SzeregCzasowy]:
        with open(sciezka, mode="r", encoding="utf-8") as plik:
            czytnik = csv.reader(plik)
            naglowki = next(czytnik, None)
            if not naglowki or len(naglowki) < 2:
                raise BlednySzeregCzasowyError("Plik CSV musi mieć kolumnę czasu oraz co najmniej jedną kolumnę wartości.")

            kolumny_punktow = {nazwa: [] for nazwa in naglowki[1:]}

            for wiersz in czytnik:
                if not wiersz:
                    continue
                czas = wiersz[0].strip()
                for idx, nazwa_kolumny in enumerate(naglowki[1:], start=1):
                    surowa_wartosc = wiersz[idx].strip() if idx < len(wiersz) else ""
                    if surowa_wartosc == "" or surowa_wartosc.lower() in ("null", "nan", "brak"):
                        wartosc = None
                    else:
                        try:
                            wartosc = float(surowa_wartosc.replace(",", "."))
                        except ValueError:
                            wartosc = None  # traktujemy błędny wpis jako brak do wyczyszczenia
                    kolumny_punktow[nazwa_kolumny].append(PunktCzasowy(czas, wartosc))

            return [SzeregCzasowy(nazwa, punkty) for nazwa, punkty in kolumny_punktow.items()]

    @staticmethod
    def _wczytaj_json(sciezka: str) -> list[SzeregCzasowy]:
        with open(sciezka, mode="r", encoding="utf-8") as plik:
            dane = json.load(plik)

        if not isinstance(dane, list) or len(dane) == 0:
            raise BlednySzeregCzasowyError("Plik JSON musi zawierać listę obiektów z polami 'czas' i 'wartosc'.")

        punkty = []
        for element in dane:
            czas = str(element.get("czas", ""))
            surowa = element.get("wartosc", None)
            try:
                wartosc = float(surowa) if surowa is not None else None
            except (ValueError, TypeError):
                wartosc = None
            punkty.append(PunktCzasowy(czas, wartosc))

        return [SzeregCzasowy("Szereg_JSON", punkty)]

    @staticmethod
    def eksportuj_wyniki_json(sciezka: str, wyniki: list[dict]):
        with open(sciezka, mode="w", encoding="utf-8") as plik:
            json.dump(wyniki, plik, indent=4, ensure_ascii=False)