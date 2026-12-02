class BlednySzeregCzasowyError(Exception):
    """Własny wyjątek rzucany, gdy plik z szeregiem czasowym jest pusty lub ma zły format."""
    pass


class BledneParametryAnalizyError(Exception):
    """Własny wyjątek rzucany, gdy użytkownik poda np. ujemny okres sezonowości."""
    pass