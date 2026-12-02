from pliki.rejestr_bledow import konfiguruj_logger
from interfejs.okno_aplikacji import OknoAplikacji

if __name__ == "__main__":
    konfiguruj_logger()
    aplikacja = OknoAplikacji()
    aplikacja.mainloop()