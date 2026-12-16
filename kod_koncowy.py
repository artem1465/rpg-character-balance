
import numpy as np
import csv


# ============================================================
# DANE POSTACI
# ============================================================

nazwy = np.array([
    "Wojownik",
    "Mag",
    "Łucznik",
    "Paladyn",
    "Łotrzyk",
    "Berserker",
    "Druid",
    "Strażnik"
])

# Kolumny: HP, atak, obrona, szybkość
statystyki = np.array([
    [120, 28, 18, 9],
    [75, 44, 6, 13],
    [95, 34, 10, 17],
    [140, 25, 22, 7],
    [80, 39, 8, 21],
    [110, 42, 7, 12],
    [105, 26, 15, 14],
    [155, 18, 26, 5]
], dtype=float)

WAGI = np.array([0.20, 0.40, 0.25, 0.15])


# ============================================================
# WALIDACJA DANYCH
# ============================================================

def waliduj_dane(nazwy, statystyki):
    """Sprawdza poprawność danych przed obliczeniami."""

    nazwy = np.asarray(nazwy)

    if nazwy.ndim != 1:
        raise ValueError(
            "Nazwy muszą być tablicą jednowymiarową."
        )

    try:
        statystyki = np.asarray(
            statystyki,
            dtype=float
        )
    except (TypeError, ValueError) as error:
        raise ValueError(
            "Statystyki muszą być liczbami."
        ) from error

    if statystyki.ndim != 2:
        raise ValueError(
            "Statystyki muszą być tablicą dwuwymiarową."
        )

    if len(nazwy) != statystyki.shape[0]:
        raise ValueError(
            "Liczba nazw musi odpowiadać liczbie wierszy."
        )

    if statystyki.shape[1] != 4:
        raise ValueError(
            "Wymagane są dokładnie cztery kolumny."
        )

    if len(nazwy) < 2:
        raise ValueError(
            "Wymagane są co najmniej dwie postacie."
        )

    if not np.all(np.isin(nazwy, nazwy)):
        raise ValueError(
            "Niepoprawne nazwy postaci."
        )

    if len(np.unique(nazwy)) != len(nazwy):
        raise ValueError(
            "Nazwy postaci muszą być unikatowe."
        )

    if not np.all(np.isfinite(statystyki)):
        raise ValueError(
            "Statystyki muszą być skończonymi liczbami."
        )

    if np.any(statystyki < 0):
        raise ValueError(
            "Statystyki nie mogą być ujemne."
        )


# ============================================================
# NORMALIZACJA MIN-MAX
# ============================================================

def normalizuj_min_max(dane):
    """Normalizuje każdą kolumnę niezależnie."""

    dane = np.asarray(dane, dtype=float)

    if dane.ndim != 2:
        raise ValueError(
            "Dane muszą być tablicą dwuwymiarową."
        )

    if dane.shape[0] == 0:
        raise ValueError(
            "Dane nie mogą być puste."
        )

    if not np.all(np.isfinite(dane)):
        raise ValueError(
            "Dane muszą być skończonymi liczbami."
        )

    minimum = np.min(dane, axis=0)
    zakres = np.max(dane, axis=0) - minimum

    # Kolumny o zakresie zero otrzymują same zera.
    return np.divide(
        dane - minimum,
        zakres,
        out=np.zeros_like(dane),
        where=zakres != 0
    )


# ============================================================
# OBLICZANIE WYNIKÓW
# ============================================================

def oblicz_wyniki(dane_znormalizowane, wagi=WAGI):
    """Oblicza wyniki siły postaci metodą wektorową."""

    dane_znormalizowane = np.asarray(
        dane_znormalizowane,
        dtype=float
    )

    wagi = np.asarray(wagi, dtype=float)

    if dane_znormalizowane.ndim != 2:
        raise ValueError(
            "Dane muszą być tablicą dwuwymiarową."
        )

    if dane_znormalizowane.shape[1] != 4:
        raise ValueError(
            "Dane muszą mieć dokładnie cztery kolumny."
        )

    if wagi.shape != (4,):
        raise ValueError(
            "Wagi muszą zawierać cztery wartości."
        )

    if not np.all(np.isfinite(dane_znormalizowane)):
        raise ValueError(
            "Dane muszą być skończone."
        )

    if not np.all(np.isfinite(wagi)):
        raise ValueError(
            "Wagi muszą być skończone."
        )

    return dane_znormalizowane @ wagi


# ============================================================
# PRZYPISYWANIE RÓL
# ============================================================

def przypisz_role(statystyki):
    """Przypisuje role z zachowaniem priorytetu reguł."""

    hp = statystyki[:, 0]
    atak = statystyki[:, 1]
    obrona = statystyki[:, 2]
    szybkosc = statystyki[:, 3]

    role = np.full(
        len(statystyki),
        "Wszechstronny",
        dtype="<U20"
    )

    # Pierwszeństwo: Szturmowiec.
    szturmowiec = (
        (atak >= 35)
        & (szybkosc >= 12)
    )

    # Obrońca tylko wtedy, gdy nie jest Szturmowcem.
    obronca = (
        (hp >= 120)
        & (obrona >= 18)
        & ~szturmowiec
    )

    role[obronca] = "Obrońca"
    role[szturmowiec] = "Szturmowiec"

    return role


# ============================================================
# FILTROWANIE POSTACI
# ============================================================

def filtruj_postacie(statystyki, wyniki):
    """Wybiera postacie spełniające wszystkie warunki."""

    return (
        (statystyki[:, 0] >= 100)
        & (statystyki[:, 3] >= 10)
        & (wyniki >= 0.45)
    )


# ============================================================
# STATYSTYKI GRUPY
# ============================================================

def oblicz_statystyki_grupy(statystyki):
    """Oblicza minimum, średnią i maksimum kolumn."""

    return {
        "minimum": np.min(statystyki, axis=0),
        "średnia": np.mean(statystyki, axis=0),
        "maksimum": np.max(statystyki, axis=0)
    }


# ============================================================
# MACIERZ POJEDYNKÓW
# ============================================================

def oblicz_macierz_pojedynkow(wyniki):
    """Oblicza macierz prawdopodobieństw pojedynków."""

    wyniki = np.asarray(wyniki, dtype=float)

    if wyniki.ndim != 1:
        raise ValueError(
            "Wyniki muszą być tablicą jednowymiarową."
        )

    if len(wyniki) < 2:
        raise ValueError(
            "Potrzebne są co najmniej dwie postacie."
        )

    if not np.all(np.isfinite(wyniki)):
        raise ValueError(
            "Wyniki muszą być skończone."
        )

    roznice = (
        wyniki[:, np.newaxis]
        - wyniki[np.newaxis, :]
    )

    macierz = 1 / (
        1 + np.exp(-8 * roznice)
    )

    # Szansa pojedynku postaci z samą sobą wynosi 50%.
    np.fill_diagonal(macierz, 0.5)

    return macierz


# ============================================================
# ŚREDNIA SZANSA WYGRANEJ
# ============================================================

def oblicz_srednie_szanse(macierz):
    """Oblicza średnią szansę bez uwzględniania własnej walki."""

    macierz = np.asarray(macierz, dtype=float)

    if macierz.ndim != 2:
        raise ValueError(
            "Macierz musi być dwuwymiarowa."
        )

    if macierz.shape[0] != macierz.shape[1]:
        raise ValueError(
            "Macierz musi być kwadratowa."
        )

    liczba_postaci = macierz.shape[0]

    if liczba_postaci < 2:
        raise ValueError(
            "Potrzebne są co najmniej dwie postacie."
        )

    return (
        np.sum(macierz, axis=1)
        - np.diag(macierz)
    ) / (liczba_postaci - 1)


# ============================================================
# TEST NORMALIZACJI
# ============================================================

def test_normalizacji():
    """Sprawdza normalizację i kolumny stałe."""

    dane_testowe = np.array([
        [1, 5, 7, 10],
        [3, 5, 9, 10]
    ], dtype=float)

    oczekiwany_wynik = np.array([
        [0, 0, 0, 0],
        [1, 0, 1, 0]
    ], dtype=float)

    wynik = normalizuj_min_max(dane_testowe)

    assert np.allclose(
        wynik,
        oczekiwany_wynik
    ), "Niepoprawna normalizacja."

    assert np.all(
        np.isfinite(wynik)
    ), "Normalizacja zwróciła niepoprawne wartości."

    assert np.all(
        wynik[:, 1] == 0
    ), "Kolumna stała nie została wyzerowana."

    assert np.all(
        wynik[:, 3] == 0
    ), "Kolumna stała nie została wyzerowana."


# ============================================================
# TEST MACIERZY POJEDYNKÓW
# ============================================================

def test_macierzy_pojedynkow():
    """Sprawdza przekątną i wzajemne prawdopodobieństwa."""

    wyniki_testowe = np.array([
        0.2,
        0.5,
        0.8
    ])

    macierz = oblicz_macierz_pojedynkow(
        wyniki_testowe
    )

    assert np.all(
        np.diag(macierz) == 0.5
    ), "Przekątna macierzy musi wynosić 0.5."

    assert np.allclose(
        macierz + macierz.T,
        np.ones_like(macierz)
    ), "Wzajemne prawdopodobieństwa są niepoprawne."

    assert np.all(
        np.isfinite(macierz)
    ), "Macierz zawiera niepoprawne wartości."

    assert np.all(
        (macierz >= 0) & (macierz <= 1)
    ), "Prawdopodobieństwa muszą należeć do zakresu 0–1."


# ============================================================
# TEST RÓL
# ============================================================

def test_przypisywania_rol():
    """Sprawdza priorytet reguł przypisywania ról."""

    dane_testowe = np.array([
        [130, 40, 20, 15],  # Szturmowiec i Obrońca
        [130, 20, 20, 5],   # Obrońca
        [90, 20, 10, 10]    # Wszechstronny
    ], dtype=float)

    role = przypisz_role(dane_testowe)

    assert role[0] == "Szturmowiec", (
        "Szturmowiec powinien mieć pierwszeństwo."
    )

    assert role[1] == "Obrońca", (
        "Niepoprawnie przypisano rolę Obrońcy."
    )

    assert role[2] == "Wszechstronny", (
        "Niepoprawnie przypisano rolę Wszechstronnego."
    )


# ============================================================
# EKSPORT RANKINGU DO CSV
# ============================================================

def eksportuj_ranking(
    nazwy,
    role,
    wyniki,
    srednie_szanse,
    ranking
):
    """Zapisuje ranking do CSV i sprawdza poprawność pliku."""

    nazwa_pliku = "raport_postaci.csv"

    naglowki = [
        "Miejsce",
        "Postać",
        "Rola",
        "Siła",
        "Średnia szansa wygranej"
    ]

    # Zapis pliku z kodowaniem UTF-8 BOM.
    with open(
        nazwa_pliku,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as plik:

        writer = csv.writer(
            plik,
            delimiter=";"
        )

        writer.writerow(naglowki)

        for miejsce, indeks in enumerate(
            ranking,
            start=1
        ):
            writer.writerow([
                miejsce,
                nazwy[indeks],
                role[indeks],
                f"{wyniki[indeks]:.4f}",
                f"{srednie_szanse[indeks]:.2%}"
            ])

    print(f"\nZapisano raport: {nazwa_pliku}")

    # Sprawdzenie obecności BOM.
    with open(nazwa_pliku, "rb") as plik:
        zawartosc_binarna = plik.read()

    assert zawartosc_binarna.startswith(
        b"\xef\xbb\xbf"
    ), "Brak BOM w pliku CSV."

    # Odczyt CSV.
    with open(
        nazwa_pliku,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as plik:

        reader = csv.DictReader(
            plik,
            delimiter=";"
        )

        assert reader.fieldnames == naglowki, (
            "Niepoprawne nagłówki CSV."
        )

        rekordy = list(reader)

    # Sprawdzenie liczby rekordów.
    assert len(rekordy) == len(nazwy), (
        "Niepoprawna liczba rekordów w CSV."
    )

    # Sprawdzenie kolejności rankingu.
    oczekiwane_nazwy = nazwy[ranking]

    zapisane_nazwy = np.array([
        rekord["Postać"]
        for rekord in rekordy
    ])

    assert np.array_equal(
        zapisane_nazwy,
        oczekiwane_nazwy
    ), "Kolejność rankingu w CSV jest niepoprawna."

    # Sprawdzenie numeracji miejsc.
    oczekiwane_miejsca = [
        str(i)
        for i in range(1, len(nazwy) + 1)
    ]

    zapisane_miejsca = [
        rekord["Miejsce"]
        for rekord in rekordy
    ]

    assert zapisane_miejsca == oczekiwane_miejsca, (
        "Niepoprawna numeracja rankingu."
    )

    # Sprawdzenie ról i formatowania wyników.
    for rekord, indeks in zip(rekordy, ranking):

        assert rekord["Rola"] == role[indeks], (
            "Niepoprawna rola w CSV."
        )

        oczekiwana_sila = f"{wyniki[indeks]:.4f}"

        oczekiwana_szansa = (
            f"{srednie_szanse[indeks]:.2%}"
        )

        assert rekord["Siła"] == oczekiwana_sila, (
            "Niepoprawny format lub wartość siły."
        )

        assert (
            rekord["Średnia szansa wygranej"]
            == oczekiwana_szansa
        ), "Niepoprawny format lub wartość szansy."

    print("Test CSV: OK")
    print("Nagłówki: OK")
    print("Kodowanie UTF-8 BOM: OK")
    print("Separator średnik: OK")
    print("Kolejność rankingu: OK")
    print("Formatowanie liczb: OK")

    return nazwa_pliku


# ============================================================
# WALIDACJA PRZED OBLICZENIAMI
# ============================================================

waliduj_dane(
    nazwy,
    statystyki
)


# ============================================================
# GŁÓWNY PROGRAM
# ============================================================

if __name__ == "__main__":

    # Testy automatyczne.
    test_normalizacji()
    test_macierzy_pojedynkow()
    test_przypisywania_rol()

    print("Test normalizacji: OK")
    print("Test macierzy pojedynków: OK")
    print("Test przypisywania ról: OK")

    # --------------------------------------------------------
    # NORMALIZACJA I OBLICZANIE WYNIKÓW
    # --------------------------------------------------------

    statystyki_znormalizowane = normalizuj_min_max(
        statystyki
    )

    wyniki = oblicz_wyniki(
        statystyki_znormalizowane
    )

    # --------------------------------------------------------
    # ROLE
    # --------------------------------------------------------

    role = przypisz_role(statystyki)

    # --------------------------------------------------------
    # STABILNY RANKING MALEJĄCY
    # --------------------------------------------------------

    ranking = np.argsort(
        -wyniki,
        kind="stable"
    )

    print("\n=== RANKING POSTACI ===")

    for miejsce, indeks in enumerate(
        ranking,
        start=1
    ):
        print(
            f"{miejsce}. {nazwy[indeks]} | "
            f"{role[indeks]} | "
            f"Wynik: {wyniki[indeks]:.4f}"
        )

    # --------------------------------------------------------
    # FILTROWANIE
    # --------------------------------------------------------

    print("\n=== FILTROWANIE POSTACI ===")

    maska = filtruj_postacie(
        statystyki,
        wyniki
    )

    if np.any(maska):
        for nazwa in nazwy[maska]:
            print(nazwa)
    else:
        print(
            "Brak postaci spełniających wszystkie warunki."
        )

    print(
        f"Liczba znalezionych postaci: {np.sum(maska)}"
    )

    # --------------------------------------------------------
    # STATYSTYKI GRUPY
    # --------------------------------------------------------

    print("\n=== STATYSTYKI GRUPY ===")

    statystyki_grupy = oblicz_statystyki_grupy(
        statystyki
    )

    kolumny = [
        "HP",
        "Atak",
        "Obrona",
        "Szybkość"
    ]

    for nazwa_statystyki, wartosci in (
        statystyki_grupy.items()
    ):
        print(f"\n{nazwa_statystyki.upper()}:")

        for kolumna, wartosc in zip(
            kolumny,
            wartosci
        ):
            print(
                f"{kolumna}: {wartosc:.2f}"
            )

    # --------------------------------------------------------
    # MACIERZ POJEDYNKÓW
    # --------------------------------------------------------

    print("\n=== MACIERZ SZANS POJEDYNKÓW ===")

    macierz = oblicz_macierz_pojedynkow(
        wyniki
    )

    print("      ", end="")

    for nazwa in nazwy:
        print(
            f"{nazwa[:8]:>10}",
            end=""
        )

    print()

    for nazwa, wiersz in zip(
        nazwy,
        macierz
    ):
        print(
            f"{nazwa[:8]:<8}",
            end=""
        )

        for szansa in wiersz:
            print(
                f"{szansa:10.3f}",
                end=""
            )

        print()

    # --------------------------------------------------------
    # ŚREDNIA SZANSA WYGRANEJ
    # --------------------------------------------------------

    print("\n=== ŚREDNIA SZANSA WYGRANEJ ===")

    srednie_szanse = oblicz_srednie_szanse(
        macierz
    )

    ranking_szans = np.argsort(
        -srednie_szanse,
        kind="stable"
    )

    for indeks in ranking_szans:
        print(
            f"{nazwy[indeks]}: "
            f"{srednie_szanse[indeks]:.2%}"
        )

    # --------------------------------------------------------
    # EKSPORT I KONTROLA CSV
    # --------------------------------------------------------

    eksportuj_ranking(
        nazwy,
        role,
        wyniki,
        srednie_szanse,
        ranking
    )

    # --------------------------------------------------------
    # PODSUMOWANIE
    # --------------------------------------------------------

    print(
        f"\nŚredni wynik siły: {np.mean(wyniki):.4f}"
    )

    print(
        "\nProgram zakończył wykonywanie."
    )
