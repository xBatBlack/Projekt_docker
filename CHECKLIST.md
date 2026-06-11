# Wymaganie 9: Dokumentacja i szybka weryfikacja - README.md lub CHECKLIST.md zawiera diagram architektury, opis usług, instrukcję uruchomienia, komendy testowe i oczekiwane wyniki.

## 1. Architektura i Usługi
Architektura opiera się na 4 głównych usługach uruchamianych w dwóch oddzielnych sieciach dla bezpieczeństwa.
* **proxy (Nginx):** Reverse proxy wystawiające aplikację na porcie `8080` (sieć `external_net`).
* **api (FastAPI):** Aplikacja backendowa z tagiem `taskcloud_api:1.0.0` (komunikuje się z `external_net` i `internal_net`).
* **db (PostgreSQL):** Baza danych, port schowany przed hostem. Trzyma dane na nazwanym wolumenie `pg_data`.
* **cache (Redis):** Cache przyśpieszający odczyty.
* **db_viewer (Adminer):** Usługa pomocnicza dostępna z profilem `dev` na porcie `8081`.

## 2. Zrealizowane Wymagania
* [x] **3. Docker Compose:** 4 usługi zdefiniowane w pliku.
* [x] **4. Dockerfile i obrazy:** Użycie multi-stage build, bez konta root, dodano `.dockerignore`.
* [x] **5. Sieci, reverse proxy i izolacja:** Dwie sieci (wewnętrzna i zewnętrzna), Nginx na froncie, baza ukryta.
* [x] **6. Wolumeny:** Baza na `named volume`, nginx na `bind mount`.
* [x] **7. Konfiguracja i sekrety:** `.env.example`, zmienne + Docker secrets dla hasła bazy.
* [x] **8. Healthchecki i zależności:** Blokada startu API do czasu podniesienia bazy i Redis.
* [x] **9. Dokumentacja i weryfikacja:** Poniższa instrukcja od zera.
* [x] **10. Tagowanie obrazów:** Aplikacja ma tag `taskcloud_api:1.0.0`.
* [x] **11. Limity zasobów:** Zdefiniowane w Compose.
* [x] **12. Rotacja logów:** Ustawiono `max-size` i `max-file`.
* [x] **13. Graceful shutdown:** Przechwytywanie sygnału w aplikacji i `stop_grace_period`.
* [x] **14. Profile środowisk:** Adminer uruchamiany w profilu `dev`.
* [x] **15. Minimalna funkcjonalność:** CRUD dla zadań i `/health`.
* [x] **16. Trwałość danych:** Restart testowany w kroku 4.
* [x] **17. Dodatkowy komponent:** Redis (Cache) przyspieszający odczyt.

## 3. Instrukcja uruchomienia
1. Upewnij się, że masz skopiowany plik `.env.example` do pliku `.env`.
2. Zweryfikuj konfigurację Compose:
   `docker compose config`
3. Uruchom projekt:
   `docker compose up -d`
   `docker compose up -d --build` (jeśli zmodyfikowaliśmy program)
4. Poczekaj na healthchecki i sprawdź status usług:
   `docker compose ps`

## 4. Komendy testowe i weryfikacja

**Test 1: Endpoint Health:**
```bash
curl -X GET http://localhost:8080/health
```

**Dodanie nowego zadania:**
```bash
curl -X POST -H "Content-Type: application/json" -d '{"title":"costam"}' http://localhost:8080/tasks
```

**Wyświetlenie wszystkich zadań:**
```bash
curl -X GET http://localhost:8080/tasks
```