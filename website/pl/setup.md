# Instalacja Case Studio

Case Studio działa lokalnie na Twoim komputerze. Na stronie projektu znajdziesz instrukcję i gotowe pliki do wydruku obudowy w domyślnych wymiarach.

## Docker Compose

Zainstaluj Docker Engine z Compose v2 lub Docker Desktop w trybie kontenerów linuksowych. Pobierz projekt z GitHuba przez **Code → Download ZIP** lub sklonuj repozytorium. Otwórz terminal w katalogu zawierającym plik `compose.yaml`.

```sh
docker compose up --build -d
```

Otwórz [Case Studio](http://127.0.0.1:18769). Przy pierwszym uruchomieniu Docker pobierze slicery i pozostałe narzędzia dla Linuksa na amd64. Komputery z procesorem ARM potrzebują emulacji amd64.

Polecenie `docker compose ps` pokazuje stan usługi, a `docker compose logs -f studio` wyświetla jej dziennik. Jeśli port 18769 jest zajęty, dodaj `FM1_PORT=18770` do lokalnego pliku `.env`, uruchom Compose ponownie i otwórz [port 18770](http://127.0.0.1:18770).

Zapisz profil i pobrane pliki przed zatrzymaniem usługi poleceniem `docker compose down`.

## Python i OpenSCAD

Zainstaluj Python 3.10 lub nowszy oraz OpenSCAD 2021.01 lub nowszy. Dodaj `openscad` do zmiennej PATH i uruchom poniższe polecenie w głównym katalogu projektu.

```sh
python3 server.py
```

Otwórz [Case Studio](http://127.0.0.1:18769), aby generować pliki uniwersalne. W systemie Windows użyj `py -3` zamiast `python3`. Wersja dockerowa zawiera slicery i profile potrzebne do eksportu projektów dla konkretnych drukarek.
