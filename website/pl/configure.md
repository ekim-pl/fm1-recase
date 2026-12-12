# Konfiguracja obudowy

1. Otwórz **Dimensions** w Case Studio. Dopasuj wymiary obudowy, nóżek, akumulatora, głośnika, elektroniki lub złączy do swojego FM-1.
2. Kliknij **Rebuild preview**, aby odświeżyć model. Wybierz widok złożony, rozstrzelony, wnętrza, tylnych złączy lub spodu. Przeciągnij model lub użyj klawiszy strzałek. Interaktywny podgląd wymaga WebGL 2. Ilustracje referencyjne pokazują model w domyślnych wymiarach.
3. Zapisz profil w formacie JSON, aby później wrócić do wariantu. Możesz wczytać profil pełny lub częściowy. Brakujące pola przyjmą wartości domyślne. Interfejs może wyświetlać cale, a profile i szablony zapisują pomiary w milimetrach.
4. Otwórz **Print files**. Opcja **Run interference check** sprawdza kolizje obudowy, nóżek i uproszczonych brył płytki PCB, akumulatora i głośnika. Generowanie wariantu i sprawdzanie kolizji mogą potrwać kilka minut.

Domyślne wymiary korpusu to 161,5 × 96,5 × 18,7 mm bez pokręteł i nóżek. Gdy klawiatura jest skierowana w Twoją stronę, oś X biegnie od środka w prawo, oś Y od frontu do złączy, a oś Z od dolnej krawędzi korpusu w górę.

## Generowanie w terminalu

```sh
python3 generate.py --profile export/profile.json --set dish=0.65 --out variant --check
```

Użyj `--set KEY=JSON`, aby nadpisać wartość z profilu, oraz `--openscad`, aby w razie potrzeby wskazać pełną ścieżkę do programu. Zapisuj warianty w osobnym katalogu, aby zachować domyślne pliki w `export/`.
