from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor
from model.szereg_czasowy import SzeregCzasowy
from strategie.czyszczenie import StrategiaCzyszczenia
from strategie.trend import StrategiaTrendu
from wyjatki.bledy_szeregu import BledneParametryAnalizyError


class AbstrakcyjnyAnalizatorSzeregu(ABC):
    """Klasa bazowa dla analizatorów szeregów czasowych."""

    def __init__(self, strategia_czyszczenia: StrategiaCzyszczenia,
                 strategia_trendu: StrategiaTrendu, okres_sezonowosci: int):
        if okres_sezonowosci < 2:
            raise BledneParametryAnalizyError("Okres sezonowości musi wynosić co najmniej 2!")
        self._strategia_czyszczenia = strategia_czyszczenia
        self._strategia_trendu = strategia_trendu
        self._okres_sezonowosci = okres_sezonowosci

    @abstractmethod
    def analizuj(self, szereg: SzeregCzasowy) -> dict:
        pass


class DekompozytorAddytywny(AbstrakcyjnyAnalizatorSzeregu):
    """Rozkłada szereg czasowy na: Trend + Sezonowość + Reszty (szum)."""

    def analizuj(self, szereg: SzeregCzasowy) -> dict:
        oczyszczony = self._strategia_czyszczenia.wyczysc(szereg)
        wartosci = oczyszczony.pobierz_wartosci()
        etykiety = oczyszczony.pobierz_etykiety()
        n = len(wartosci)

        if n < self._okres_sezonowosci * 2:
            raise BledneParametryAnalizyError(
                f"Szereg ma tylko {n} punktów. Potrzeba min. {self._okres_sezonowosci * 2} do wykrycia sezonowości."
            )

        # 1. Wyznaczenie trendu wybraną strategią
        trend = self._strategia_trendu.oblicz_trend(wartosci)

        # 2. Usunięcie trendu z danych i obliczenie powtarzającej się sezonowości
        odtrendowane = [wartosci[i] - trend[i] for i in range(n)]
        wzorzec_sezonowy = []
        for k in range(self._okres_sezonowosci):
            wartosci_w_sezonie = [odtrendowane[i] for i in range(k, n, self._okres_sezonowosci)]
            wzorzec_sezonowy.append(sum(wartosci_w_sezonie) / len(wartosci_w_sezonie))

        # Wycentrowanie wzorca sezonowego wokół zera
        srednia_sezonu = sum(wzorzec_sezonowy) / len(wzorzec_sezonowy)
        wzorzec_sezonowy = [w - srednia_sezonu for w in wzorzec_sezonowy]

        sezonowosc = [wzorzec_sezonowy[i % self._okres_sezonowosci] for i in range(n)]
        reszty = [wartosci[i] - trend[i] - sezonowosc[i] for i in range(n)]

        # Ocena siły sezonowości
        wariancja_reszt = sum(r ** 2 for r in reszty) / n
        wariancja_odtrend = sum(d ** 2 for d in odtrendowane) / n
        sila_sezonowosci = max(0.0, 1.0 - (wariancja_reszt / wariancja_odtrend)) if wariancja_odtrend > 0 else 0.0

        return {
            "nazwa_szeregu": oczyszczony.nazwa,
            "metoda_czyszczenia": self._strategia_czyszczenia.pobierz_nazwe(),
            "metoda_trendu": self._strategia_trendu.pobierz_nazwe(),
            "okres_sezonowosci": self._okres_sezonowosci,
            "czy_wykryto_sezonowosc": sila_sezonowosci > 0.25,
            "sila_sezonowosci": round(sila_sezonowosci, 3),
            "etykiety": etykiety,
            "oryginalne": [round(v, 2) for v in wartosci],
            "trend": [round(t, 2) for t in trend],
            "sezonowosc": [round(s, 2) for s in sezonowosc],
            "reszty": [round(r, 2) for r in reszty]
        }

    def analizuj_wiele_rownolegle(self, szeregi: list[SzeregCzasowy]) -> list[dict]:
        """Wielowątkowa analiza wielu serii danych jednocześnie (punkty dodatkowe)."""
        with ThreadPoolExecutor(max_workers=4) as executor:
            wyniki = list(executor.map(self.analizuj, szeregi))
        return wyniki