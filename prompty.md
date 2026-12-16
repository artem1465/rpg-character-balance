# Analiza zmian i prompty do przebudowy analizatora RPG

## Zauważone zmiany między wersją A i B

1. Lista słowników z danymi postaci została zastąpiona tablicą nazw oraz dwuwymiarową tablicą NumPy typu `float`. Wiersz oznacza postać, a cztery kolumny oznaczają HP, atak, obronę i szybkość.
2. Przed obliczeniami dane są walidowane: wymagane są cztery statystyki na postać, co najmniej dwie postacie, unikatowe nazwy oraz skończone, nieujemne wartości.
3. Statystyki są normalizowane osobno w każdej kolumnie metodą min-max. Dla kolumny stałej wynikiem jest wektor zer, bez dzielenia przez zero.
4. Siła jest liczona wektorowo jako iloczyn znormalizowanej macierzy i wag `[0.20, 0.40, 0.25, 0.15]`.
5. Postacie są sortowane malejąco po sile; sortowanie stabilne zachowuje kolejność wejściową przy remisie.
6. Role są przydzielane na podstawie progów statystyk: ofensywa ma pierwszeństwo przed obroną, a pozostałe postacie otrzymują rolę wszechstronną.
7. Filtr wybiera postacie z HP co najmniej 100, szybkością co najmniej 10 i siłą co najmniej 0.45.
8. Dla każdej kolumny drukowane są minimum, średnia i maksimum.
9. Szanse pojedynków tworzą macierz obliczaną wektorowo z różnic siły i funkcji logistycznej o współczynniku 8. Przekątna wynosi 0.5, a średnia szansa pomija walkę postaci z samą sobą.
10. Wynik jest eksportowany do CSV rozdzielanego średnikami, z nagłówkiem, numerem miejsca, nazwą, rolą, siłą i średnią szansą. Plik używa UTF-8 z BOM; wartości siły i szans są formatowane do czterech miejsc i procentów.
11. Program zawiera asercje sprawdzające normalizację kolumn stałych, zakresowych oraz symetrię macierzy pojedynków i jej przekątną.

## Prompty do nowej rozmowy

Do nowego czatu należy przekazać wyłącznie zawartość `01_kod_poczatkowy.py`, a następnie wysyłać poniższe polecenia po kolei. Nie dołączaj pliku docelowego ani jego fragmentów.

### Prompt 1 — struktura NumPy i walidacja

Przebuduj dane postaci na tablicę nazw NumPy oraz dwuwymiarową tablicę `float` z kolumnami HP, atak, obrona i szybkość. Dodaj funkcję walidującą zgodność liczby wierszy i nazw, dokładnie cztery kolumny, co najmniej dwie postacie, unikatowe nazwy oraz skończone, nieujemne statystyki. Nie zmieniaj wartości wejściowych. Błędne dane mają powodować czytelny `ValueError`. Na tym etapie zachowaj działający punkt wejścia programu.

### Prompt 2 — normalizacja i wynik ważony

Dodaj funkcję normalizującą każdą kolumnę niezależnie metodą min-max oraz funkcję obliczającą wynik wektorowo, jako iloczyn macierzy znormalizowanych danych i wag `[0.20, 0.40, 0.25, 0.15]`. Nie używaj pętli po postaciach do liczenia wyników. Dodaj test z dwiema różnymi wartościami i kolumną stałą; dla kolumny stałej wynik normalizacji ma wynosić zera, bez `NaN` i dzielenia przez zero.

### Prompt 3 — ranking, role i filtr

Dodaj ranking malejący po wyniku, używając stabilnego sortowania dla remisów. Przypisuj role według warunków: „Szturmowiec” dla ataku >= 35 i szybkości >= 12; w przeciwnym razie „Obrońca” dla HP >= 120 i obrony >= 18; w pozostałych przypadkach „Wszechstronny”. Dodaj filtr wymagający jednocześnie HP >= 100, szybkości >= 10 i wyniku >= 0.45. Wyświetl ranking z rolą oraz wynik filtrowania.

### Prompt 4 — statystyki i symulacja pojedynków

Dodaj statystyki grupy (minimum, średnia, maksimum) dla każdej z czterech kolumn. Oblicz macierz szans pojedynków wektorowo: dla każdej pary użyj `1 / (1 + exp(-8 * (siła_i - siła_j)))`; ustaw przekątną na 0.5. Średnią szansę postaci licz po przeciwnikach, nie wliczając walki z samą sobą. Dodaj testy potwierdzające przekątną 0.5 oraz relację `P(i,j) + P(j,i) == 1`.

### Prompt 5 — raport CSV i testy

Eksportuj ranking do `raport_postaci.csv` w UTF-8 z BOM i separatorem `;`. Dodaj nagłówki: Miejsce, Postać, Rola, Siła, Średnia szansa wygranej; siłę zapisuj do czterech miejsc po przecinku, a szansę jako procent z dwoma miejscami. Dodaj testy asercyjne normalizacji i macierzy pojedynków. Uruchom program i sprawdź, czy CSV da się odczytać z poprawnymi kolumnami i kolejnością rankingową.

### Prompt 6 — kontrola końcowa

Przejrzyj cały program pod kątem zgodności wymagań: walidacja danych przed obliczeniami, brak dzielenia przez zero w normalizacji, wektorowe obliczenie wyników i pojedynków, stabilny ranking, priorytet reguł ról, wykluczenie własnej walki ze średniej oraz poprawny CSV. Uruchom testy i program. Napraw wyłącznie wykryte niezgodności, zachowując wskazane wagi, progi i format wyjścia.

## Dwie korekty promptów po testowaniu przypadków brzegowych

Poniższe korekty wynikły z kontrolnych prób niepełnej specyfikacji i są sformułowane jako doprecyzowania do zastosowania w nowej rozmowie. To udokumentowane testy przypadków brzegowych, nie zapis odpowiedzi z osobnej rozmowy z modelem.

1. **Kolumna stała w normalizacji.** Niepełna wersja polecenia „użyj min-max” kończy się `ZeroDivisionError` dla wartości `[7, 7]`. Doprecyzowanie Promptu 2: „Gdy rozpiętość kolumny wynosi zero, wstaw w tej kolumnie same zera; nie zwracaj `NaN` ani nieskończoności”. Test końcowego programu potwierdza wynik `[0, 0]`.
2. **Średnia szansa pojedynku.** Niepełna wersja specyfikacji nie wykluczała własnej walki: dla sił `[0.1, 0.6, 0.9]` wiersz pierwszej postaci daje średnią `0.173215` po uwzględnieniu własnej walki, ale `0.009823` po jej wykluczeniu. Doprecyzowanie Promptu 4: „Sumę wiersza pomniejsz o przekątną 0.5 i dziel przez liczbę pozostałych postaci (`N - 1`), nie przez `N`”. Test końcowego programu sprawdza przekątną i symetrię.

## Weryfikacja wymagań

| Wymaganie | Działa? | Dowód / test |
|---|---|---|
| NumPy przechowuje nazwy i statystyki w tablicach | Tak | `NAZWY.shape == (8,)`, `STATYSTYKI.shape == (8, 4)` |
| Walidacja wymiarów, liczby postaci, nazw i wartości | Tak | `testy()` sprawdza za mało postaci, złą liczbę kolumn, duplikaty, wartość ujemną i `inf` |
| Normalizacja min-max i obsługa stałej kolumny | Tak | `testy()` sprawdza kolumny stałe (wynik `[0, 0]`) oraz zmienną (`[0, 1]`) |
| Ważony wynik i ranking | Tak | Ranking powstaje przez `np.argsort(-sila, kind="stable")`; wynik jest liczony jako `normalizuj(dane) @ WAGI` |
| Role z progami i priorytetem ofensywy | Tak | `okresl_role()` sprawdza ofensywę przed obroną |
| Filtrowanie postaci | Tak | Maska w `main()` łączy trzy wymagane warunki operatorem `&` |
| Statystyki kolumn | Tak | `main()` wypisuje min/średnią/max dla HP, ataku, obrony i szybkości |
| Macierz szans, przekątna i średnia bez własnej walki | Tak | `testy()` sprawdza przekątną 0.5 i `P + P.T == 1`; średnia dzieli przez `N - 1` |
| CSV zgodny z formatem | Tak | Program zapisuje 8 wierszy danych, separator `;`, BOM, 5 kolumn i kolejność rankingu |

## Uruchomienie

```bash
python kod_koncowy.py
```

Wymagana jest biblioteka NumPy. Program zapisuje `raport_postaci.csv` w bieżącym katalogu.
