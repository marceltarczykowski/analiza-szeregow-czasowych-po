from abc import ABC, abstractmethod


class StrategiaTrendu(ABC):
    @abstractmethod
    def oblicz_trend(self, wartosci: list[float]) -> list[float]:
        pass

    @abstractmethod
    def pobierz_nazwe(self) -> str:
        pass


class TrendSredniaRuchoma(StrategiaTrendu):
    """Wygładza szereg czasowy przy użyciu prostej średniej ruchomej."""

    def __init__(self, okno: int = 3):
        self._okno = max(2, okno)

    def oblicz_trend(self, wartosci: list[float]) -> list[float]:
        n = len(wartosci)
        trend = []
        polowa = self._okno // 2
        for i in range(n):
            start = max(0, i - polowa)
            koniec = min(n, i + polowa + 1)
            fragment = wartosci[start:koniec]
            trend.append(sum(fragment) / len(fragment))
        return trend

    def pobierz_nazwe(self) -> str:
        return f"Średnia ruchoma (okno={self._okno})"


class TrendRegresjaLiniowa(StrategiaTrendu):
    """Wyznacza liniowy trend metodą najmniejszych kwadratów (y = a*x + b)."""

    def oblicz_trend(self, wartosci: list[float]) -> list[float]:
        n = len(wartosci)
        x = list(range(n))
        srednia_x = sum(x) / n
        srednia_y = sum(wartosci) / n

        licznik = sum((x[i] - srednia_x) * (wartosci[i] - srednia_y) for i in range(n))
        mianownik = sum((x[i] - srednia_x) ** 2 for i in range(n))

        a = licznik / mianownik if mianownik != 0 else 0.0
        b = srednia_y - a * srednia_x

        return [a * i + b for i in range(n)]

    def pobierz_nazwe(self) -> str:
        return "Regresja liniowa (y = ax + b)"