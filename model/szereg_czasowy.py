class PunktCzasowy:
    def __init__(self, znacznik_czasu: str, wartosc: float | None):
        self._znacznik_czasu = znacznik_czasu
        self._wartosc = wartosc

    @property
    def znacznik_czasu(self) -> str:
        return self._znacznik_czasu

    @property
    def wartosc(self) -> float | None:
        return self._wartosc

    @wartosc.setter
    def wartosc(self, nowa_wartosc: float):
        self._wartosc = nowa_wartosc


class SzeregCzasowy:
    def __init__(self, nazwa: str, punkty: list[PunktCzasowy]):
        self._nazwa = nazwa
        self._punkty = punkty

    @property
    def nazwa(self) -> str:
        return self._nazwa

    @property
    def punkty(self) -> list[PunktCzasowy]:
        return list(self._punkty)

    def pobierz_wartosci(self) -> list[float]:
        return [p.wartosc for p in self._punkty if p.wartosc is not None]

    def pobierz_etykiety(self) -> list[str]:
        return [p.znacznik_czasu for p in self._punkty]