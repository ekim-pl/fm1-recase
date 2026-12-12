# Druk i montaż

## Domyślne pliki

- [Uniwersalny projekt 3MF](../assets/downloads/FM1.3mf) zawiera wszystkie siedem części.
- Z plików STL wydrukuj jedną [górną pokrywę](../assets/downloads/top.stl), jedną [podstawę](../assets/downloads/base.stl), jedną [tylną wkładkę](../assets/downloads/ports.stl) i cztery [nóżki](../assets/downloads/foot.stl).
- [Szablon A4](../assets/downloads/FM1.svg) pokazuje otwory w panelu i środki otworów na śruby w skali 1:1.
- [Profil JSON](../assets/downloads/profile.json) zawiera wymiary użyte do wygenerowania tych plików.

## Sprawdź dopasowanie i przygotuj druk

1. Wydrukuj szablon w **skali 100%** i zmierz podziałkę 50 mm. Porównaj otwory w panelu i położenie sześciu śrub ze swoim egzemplarzem.
2. Najpierw wydrukuj tylną wkładkę i sprawdź otwory na złącza oraz włącznik.
3. Sprawdź rozmieszczenie części i podpory w slicerze. Domyślny układ zajmuje około 161,5 × 220,6 mm bez marginesów. Zwróć uwagę na podpory pod zagłębieniem w podstawie i kratką głośnika oraz na mosty przy zagłębieniu pod szybkę i tylnych prowadnicach.
4. Przed zamknięciem obudowy sprawdź, ile miejsca pozostaje wokół głośnika i akumulatora. Szczegóły wymiarów płytki PCB, śrub, akumulatora, głośnika i nóżek znajdziesz w [angielskiej instrukcji pomiarów i dopasowania](https://github.com/ekim-pl/fm1-recase/blob/main/FIT.md).

## Eksport własnego projektu

Wybierz **Universal**, aby pobrać uniwersalny plik 3MF, lub wskaż drukarkę i materiał, aby otrzymać projekt na dwa stoły robocze. Na pierwszym znajdziesz pokrywę i podstawę, a na drugim tylną wkładkę i cztery nóżki.

- **OrcaSlicer** obsługuje Generic Marlin, Anycubic Kobra S1, Snapmaker U1 i Snapmaker Artisan.
- **Snapmaker Orca** obsługuje Snapmaker U1 i Snapmaker Artisan.
- **Anycubic Slicer Next** obsługuje Anycubic Kobra S1.

Profile obsługują PLA i PETG przy dyszy 0,4 mm. Otwórz projekt 3MF w odpowiednim slicerze, sprawdź podgląd warstw i wygeneruj G-code. Aby zachować możliwość odtworzenia wariantu, pobierz ZIP z kodem CAD, profilem, szablonem i plikami do druku.
