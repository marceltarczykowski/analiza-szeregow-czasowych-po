from abc import ABC, abstractmethod
from model.szereg_czasowy import PunktCzasowy, SzeregCzasowy
from wyjatki.bledy_szeregu import BlednySzeregCzasowyError


class StrategiaCzyszczenia(ABC):
    @abstractmethod
    def wyczysc(self, szereg: SzeregCzasowy) -> SzeregCzasowy:
        pass

    @abstractmethod
    def pobierz_nazwe(self) -> str:
        pass


class UsunBrakiStrategia(StrategiaCzyszczenia):
    """Usuwa punkty, w których brakuje wartości (None / puste pole)."""

    def wyczysc(self, szereg: SzeregCzasowy) -> SzeregCzasowy:
        czyste_punkty = [
            PunktCzasowy(p.znacznik_czasu, p.wartosc)
            for p in szereg.punkty
            if p.wartosc is not None
        ]
        if len(czyste_punkty) < 3:
            raise BlednySzeregCzasowyError("Po usunięciu braków zostało za mało punktów do analizy (min. 3).")
        return SzeregCzasowy(szereg.nazwa, czyste_punkty)

    def pobierz_nazwe(self) -> str:
        return "Usuwanie brakujących wartości"


class InterpolacjaLiniowaStrategia(StrategiaCzyszczenia):
    """Uzupełnia brakujące wartości średnią z sąsiednich punktów."""

    def wyczysc(self, szereg: SzeregCzasowy) -> SzeregCzasowy:
        punkty = [PunktCzasowy(p.znacznik_czasu, p.wartosc) for p in szereg.punkty]
        n = len(punkty)
        if n < 3:
            raise BlednySzeregCzasowyError("Szereg jest za krótki do interpolacji.")

        for i in range(n):
            if punkty[i].wartosc is None:
                lewa = next((punkty[j].wartosc for j in range(i - 1, -1, -1) if punkty[j].wartosc is not None), None)
                prawa = next((punkty[j].wartosc for j in range(i + 1, n) if punkty[j].wartosc is not None), None)

                if lewa is not None and prawa is not None:
                    punkty[i].wartosc = (lewa + prawa) / 2.0
                elif lewa is not None:
                    punkty[i].wartosc = lewa
                elif prawa is not None:
                    punkty[i].wartosc = prawa
                else:
                    raise BlednySzeregCzasowyError("Wszystkie wartości w pliku są puste!")

        return SzeregCzasowy(szereg.nazwa, punkty)

    def pobierz_nazwe(self) -> str:
        return "Interpolacja liniowa braków"