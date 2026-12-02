import logging


def konfiguruj_logger():
    logging.basicConfig(
        filename="bledy_aplikacji.log",
        level=logging.ERROR,
        format="[%(asctime)s] %(levelname)s: %(message)s",
        encoding="utf-8"
    )


def zapisz_blad(wiadomosc: str, wyjatek: Exception = None):
    logging.error(wiadomosc, exc_info=wyjatek)