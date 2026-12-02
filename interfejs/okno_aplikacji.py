import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pliki.menedzer_plikow import MenedzerPlikow
from pliki.rejestr_bledow import zapisz_blad
from strategie.czyszczenie import UsunBrakiStrategia, InterpolacjaLiniowaStrategia
from strategie.trend import TrendSredniaRuchoma, TrendRegresjaLiniowa
from silnik.analizator import DekompozytorAddytywny


class OknoAplikacji(tk.Tk):
    # Paleta kolorów (Nowoczesny jasny motyw)
    BG_MAIN = "#F4F6F9"
    BG_CARD = "#FFFFFF"
    PRIMARY = "#2563EB"
    PRIMARY_HOVER = "#1D4ED8"
    TEXT_DARK = "#1E293B"
    TEXT_MUTED = "#64748B"
    BORDER = "#E2E8F0"

    # Kolory wykresu
    COLOR_ORIG = "#2563EB"   # Niebieski
    COLOR_TREND = "#EF4444"  # Czerwony
    COLOR_SEAS = "#10B981"   # Szmaragdowy

    def __init__(self):
        super().__init__()
        self.title("Analizator Szeregów Czasowych - PO")
        self.geometry("960x700")
        self.minsize(820, 600)
        self.configure(bg=self.BG_MAIN)

        self.sciezka_pliku = "przykladowe_dane.csv"
        self.ostatnie_dane_wykresu = None  # Do przerysowania przy zmianie rozmiaru okna

        self._konfiguruj_style()
        self._zbuduj_interfejs()

    def _konfiguruj_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        # Ogólne ramki i etykiety
        style.configure("TFrame", background=self.BG_MAIN)
        style.configure("Card.TFrame", background=self.BG_CARD, relief="flat")
        style.configure(
            "Header.TLabel",
            background=self.BG_MAIN,
            foreground=self.TEXT_DARK,
            font=("Segoe UI", 16, "bold"),
        )
        style.configure(
            "SubHeader.TLabel",
            background=self.BG_CARD,
            foreground=self.TEXT_DARK,
            font=("Segoe UI", 11, "bold"),
        )
        style.configure(
            "Card.TLabel",
            background=self.BG_CARD,
            foreground=self.TEXT_DARK,
            font=("Segoe UI", 10),
        )
        style.configure(
            "File.TLabel",
            background=self.BG_CARD,
            foreground=self.PRIMARY,
            font=("Segoe UI", 9, "bold"),
        )

        # Przycisk główny
        style.configure(
            "Primary.TButton",
            background=self.PRIMARY,
            foreground="white",
            font=("Segoe UI", 10, "bold"),
            borderwidth=0,
            padding=(15, 8),
        )
        style.map(
            "Primary.TButton",
            background=[("active", self.PRIMARY_HOVER), ("pressed", self.PRIMARY_HOVER)],
        )

        # Przycisk pomocniczy
        style.configure(
            "Secondary.TButton",
            background="#E2E8F0",
            foreground=self.TEXT_DARK,
            font=("Segoe UI", 9),
            borderwidth=0,
            padding=(10, 5),
        )
        style.map("Secondary.TButton", background=[("active", "#CBD5E1")])

        # Pola wyboru i wpisu
        style.configure("TCombobox", padding=5, font=("Segoe UI", 10))
        style.configure("TEntry", padding=5, font=("Segoe UI", 10))

    def _zbuduj_interfejs(self):
        # Główny kontener z marginesami
        main_container = ttk.Frame(self, padding=20)
        main_container.pack(fill="both", expand=True)

        # Nagłówek aplikacji
        header_frame = ttk.Frame(main_container)
        header_frame.pack(fill="x", pady=(0, 15))
        ttk.Label(
            header_frame,
            text="Analizator i Dekompozytor Szeregów Czasowych",
            style="Header.TLabel",
        ).pack(side="left")

        # Górna sekcja: 2 kolumny (Parametry po lewej, Raport po prawej)
        top_section = ttk.Frame(main_container)
        top_section.pack(fill="x", pady=(0, 15))
        top_section.columnconfigure(0, weight=1)
        top_section.columnconfigure(1, weight=1)

        # --- LEWA KARTA: Parametry analizy ---
        card_params = ttk.Frame(top_section, style="Card.TFrame", padding=15)
        card_params.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        card_params.columnconfigure(1, weight=1)

        ttk.Label(card_params, text="Parametry analizy", style="SubHeader.TLabel").grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(0, 12)
        )

        # Wybór pliku
        ttk.Label(card_params, text="Plik danych:", style="Card.TLabel").grid(
            row=1, column=0, sticky="w", pady=6
        )
        self.etykieta_pliku = ttk.Label(
            card_params, text=self.sciezka_pliku, style="File.TLabel"
        )
        self.etykieta_pliku.grid(row=1, column=1, sticky="w", padx=8)
        ttk.Button(
            card_params,
            text="Przeglądaj...",
            style="Secondary.TButton",
            command=self._wybierz_plik,
        ).grid(row=1, column=2, sticky="e")

        # Strategia czyszczenia
        ttk.Label(card_params, text="Czyszczenie braków:", style="Card.TLabel").grid(
            row=2, column=0, sticky="w", pady=6
        )
        self.combo_czyszczenie = ttk.Combobox(
            card_params,
            values=["Interpolacja liniowa", "Usuń braki"],
            state="readonly",
        )
        self.combo_czyszczenie.current(0)
        self.combo_czyszczenie.grid(row=2, column=1, columnspan=2, sticky="ew", padx=(8, 0))

        # Strategia trendu
        ttk.Label(card_params, text="Metoda trendu:", style="Card.TLabel").grid(
            row=3, column=0, sticky="w", pady=6
        )
        self.combo_trend = ttk.Combobox(
            card_params,
            values=["Średnia ruchoma", "Regresja liniowa"],
            state="readonly",
        )
        self.combo_trend.current(0)
        self.combo_trend.grid(row=3, column=1, columnspan=2, sticky="ew", padx=(8, 0))

        # Okres sezonowości
        ttk.Label(card_params, text="Okres sezonowości:", style="Card.TLabel").grid(
            row=4, column=0, sticky="w", pady=6
        )
        self.pole_okres = ttk.Entry(card_params, width=12)
        self.pole_okres.insert(0, "4")
        self.pole_okres.grid(row=4, column=1, sticky="w", padx=(8, 0))

        # Przycisk startu
        ttk.Button(
            card_params,
            text="▶  Uruchom analizę i zapisz JSON",
            style="Primary.TButton",
            command=self._uruchom_analize,
        ).grid(row=5, column=0, columnspan=3, sticky="ew", pady=(15, 0))

        # --- PRAWA KARTA: Podsumowanie i raport ---
        card_report = ttk.Frame(top_section, style="Card.TFrame", padding=15)
        card_report.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        ttk.Label(card_report, text="Raport z dekompozycji", style="SubHeader.TLabel").pack(
            anchor="w", pady=(0, 10)
        )

        self.pole_raportu = tk.Text(
            card_report,
            height=10,
            wrap="word",
            font=("Consolas", 9),
            bg="#F8FAFC",
            fg=self.TEXT_DARK,
            relief="flat",
            padx=10,
            pady=10,
            highlightthickness=1,
            highlightbackground=self.BORDER,
        )
        self.pole_raportu.pack(fill="both", expand=True)
        self.pole_raportu.insert(
            tk.END, "Wybierz plik oraz parametry, a następnie kliknij 'Uruchom analizę'."
        )

        # --- DOLNA KARTA: Wykres ---
        card_chart = ttk.Frame(main_container, style="Card.TFrame", padding=15)
        card_chart.pack(fill="both", expand=True)

        ttk.Label(card_chart, text="Wizualizacja składowych szeregu", style="SubHeader.TLabel").pack(
            anchor="w", pady=(0, 8)
        )

        self.wykres = tk.Canvas(
            card_chart,
            bg=self.BG_CARD,
            highlightthickness=1,
            highlightbackground=self.BORDER,
        )
        self.wykres.pack(fill="both", expand=True)
        self.wykres.bind("<Configure>", self._on_resize)

    def _on_resize(self, event):
        if self.ostatnie_dane_wykresu:
            self._rysuj_wykres(*self.ostatnie_dane_wykresu)

    def _wybierz_plik(self):
        sciezka = filedialog.askopenfilename(filetypes=[("Pliki danych", "*.csv *.json")])
        if sciezka:
            self.sciezka_pliku = sciezka
            # Skrócenie długiej ścieżki w etykiecie dla estetyki
            nazwa = sciezka.split("/")[-1].split("\\")[-1]
            self.etykieta_pliku.config(text=nazwa)

    def _uruchom_analize(self):
        try:
            okres = int(self.pole_okres.get())
            szeregi = MenedzerPlikow.wczytaj_szeregi(self.sciezka_pliku)

            czyszczenie = (
                InterpolacjaLiniowaStrategia()
                if self.combo_czyszczenie.get() == "Interpolacja liniowa"
                else UsunBrakiStrategia()
            )
            trend = (
                TrendSredniaRuchoma(okno=okres)
                if self.combo_trend.get() == "Średnia ruchoma"
                else TrendRegresjaLiniowa()
            )

            analizator = DekompozytorAddytywny(czyszczenie, trend, okres)
            wyniki = analizator.analizuj_wiele_rownolegle(szeregi)

            MenedzerPlikow.eksportuj_wyniki_json("wynik_szeregu.json", wyniki)

            pierwszy = wyniki[2]
            self.pole_raportu.delete("1.0", tk.END)
            self.pole_raportu.insert(
                tk.END,
                f"✓ Przeanalizowano serii: {len(wyniki)} (zapisano: wynik_szeregu.json)\n"
                f"• Główny szereg: {pierwszy['nazwa_szeregu']}\n"
                f"• Sezonowość: {'TAK' if pierwszy['czy_wykryto_sezonowosc'] else 'NIE'} "
                f"(siła: {pierwszy['sila_sezonowosci']})\n"
                f"{'-'*45}\n"
                f"Trend:\n{pierwszy['trend']}\n\n"
                f"Sezonowość:\n{pierwszy['sezonowosc']}\n",
            )

            self.ostatnie_dane_wykresu = (
                pierwszy["oryginalne"],
                pierwszy["trend"],
                pierwszy["sezonowosc"],
            )
            self._rysuj_wykres(*self.ostatnie_dane_wykresu)

        except Exception as e:
            zapisz_blad("Błąd podczas analizy szeregu czasowego", e)
            messagebox.showerror(
                "Błąd", f"Wystąpił błąd: {e}\nSzczegóły zapisano w bledy_aplikacji.log"
            )

    def _rysuj_wykres(self, oryginalne: list[float], trend: list[float], sezonowosc: list[float]):
        self.wykres.delete("all")
        szer = self.wykres.winfo_width()
        wys = self.wykres.winfo_height()
        if szer < 100 or wys < 100:
            return

        margines_lewy = 55
        margines_prawy = 25
        margines_gora = 40
        margines_dol = 30

        wszystkie = oryginalne + trend + sezonowosc
        min_w, max_w = min(wszystkie), max(wszystkie)
        zakres = max_w - min_w if max_w != min_w else 1.0
        n = len(oryginalne)

        obszar_szer = szer - margines_lewy - margines_prawy
        obszar_wys = wys - margines_gora - margines_dol

        # Siatka pozioma i wartości osi Y (5 poziomów)
        for i in range(5):
            ulamek = i / 4
            y = margines_gora + ulamek * obszar_wys
            wartosc = max_w - ulamek * zakres

            self.wykres.create_line(
                margines_lewy, y, szer - margines_prawy, y, fill="#F1F5F9", dash=(4, 4)
            )
            self.wykres.create_text(
                margines_lewy - 8,
                y,
                text=f"{wartosc:.1f}",
                anchor="e",
                fill=self.TEXT_MUTED,
                font=("Segoe UI", 8),
            )

        # Osie główne
        self.wykres.create_line(
            margines_lewy, wys - margines_dol, szer - margines_prawy, wys - margines_dol, fill="#CBD5E1"
        )
        self.wykres.create_line(
            margines_lewy, margines_gora, margines_lewy, wys - margines_dol, fill="#CBD5E1"
        )

        # Nowoczesna legenda u góry
        legenda = [
            ("Dane oryginalne", self.COLOR_ORIG),
            ("Trend", self.COLOR_TREND),
            ("Sezonowość", self.COLOR_SEAS),
        ]
        x_leg = margines_lewy
        for tekst, kolor in legenda:
            self.wykres.create_oval(x_leg, 13, x_leg + 10, 23, fill=kolor, outline="")
            self.wykres.create_text(
                x_leg + 16, 18, text=tekst, anchor="w", fill=self.TEXT_DARK, font=("Segoe UI", 9, "bold")
            )
            x_leg += 140

        def przelicz_punkty(dane):
            punkty = []
            for i, val in enumerate(dane):
                x = margines_lewy + i * (obszar_szer / max(1, n - 1))
                y = wys - margines_dol - ((val - min_w) / zakres) * obszar_wys
                punkty.append((x, y))
            return punkty

        if n >= 2:
            serie = [
                (oryginalne, self.COLOR_ORIG, 2.5),
                (trend, self.COLOR_TREND, 2.5),
                (sezonowosc, self.COLOR_SEAS, 2.0),
            ]
            for dane, kolor, grubosc in serie:
                pkt = przelicz_punkty(dane)
                plaskie = [coord for pair in pkt for coord in pair]
                self.wykres.create_line(plaskie, fill=kolor, width=grubosc, smooth=True)

                # Punkty na wykresie (jeśli nie ma ich zbyt wiele)
                if n <= 40:
                    for x, y in pkt:
                        self.wykres.create_oval(
                            x - 3, y - 3, x + 3, y + 3, fill=kolor, outline="white", width=1
                        )