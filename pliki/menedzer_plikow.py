import csv
import json
import math
import os
from model.szereg_czasowy import PunktCzasowy, SzeregCzasowy
from wyjatki.bledy_szeregu import BlednySzeregCzasowyError


class MenedzerPlikow:
    @staticmethod
    def _parsuj_wartosc(surowa) -> float | None:
        if surowa is None or isinstance(surowa, bool):
            return None
        if isinstance(surowa, (int, float)):
            wartosc = float(surowa)
            return wartosc if math.isfinite(wartosc) else None

        tekst = str(surowa).strip()
        if tekst == "" or tekst.lower() in ("null", "nan", "brak"):
            return None
        try:
            wartosc = float(tekst.replace(",", "."))
            return wartosc if math.isfinite(wartosc) else None
        except ValueError:
            return None  # traktujemy błędny wpis jako brak do wyczyszczenia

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
                    surowa_wartosc = wiersz[idx] if idx < len(wiersz) else ""
                    wartosc = MenedzerPlikow._parsuj_wartosc(surowa_wartosc)
                    kolumny_punktow[nazwa_kolumny].append(PunktCzasowy(czas, wartosc))

            return [SzeregCzasowy(nazwa, punkty) for nazwa, punkty in kolumny_punktow.items()]

    @staticmethod
    def _wczytaj_json(sciezka: str) -> list[SzeregCzasowy]:
        try:
            with open(sciezka, mode="r", encoding="utf-8") as plik:
                dane = json.load(plik)
        except json.JSONDecodeError as e:
            raise BlednySzeregCzasowyError("Plik JSON ma niepoprawną składnię.") from e

        if not isinstance(dane, list) or len(dane) == 0 or not isinstance(dane[0], dict):
            raise BlednySzeregCzasowyError("Plik JSON musi zawierać niepustą listę obiektów.")

        klucze = list(dane[0].keys())
        if len(klucze) < 2:
            raise BlednySzeregCzasowyError("Obiekty JSON muszą mieć pole czasu oraz co najmniej jedno pole wartości.")

        klucz_czasu = "czas" if "czas" in klucze else klucze[0]
        klucze_wartosci = [k for k in klucze if k != klucz_czasu]
        kolumny_punktow = {nazwa: [] for nazwa in klucze_wartosci}

        for element in dane:
            if not isinstance(element, dict):
                raise BlednySzeregCzasowyError("Wszystkie elementy w pliku JSON muszą być obiektami.")
            czas = str(element.get(klucz_czasu, "")).strip()
            for nazwa in klucze_wartosci:
                wartosc = MenedzerPlikow._parsuj_wartosc(element.get(nazwa))
                kolumny_punktow[nazwa].append(PunktCzasowy(czas, wartosc))

        return [SzeregCzasowy(nazwa, punkty) for nazwa, punkty in kolumny_punktow.items()]

    @staticmethod
    def eksportuj_wyniki_json(sciezka: str, wyniki: list[dict]):
        with open(sciezka, mode="w", encoding="utf-8") as plik:
            json.dump(wyniki, plik, indent=4, ensure_ascii=False)