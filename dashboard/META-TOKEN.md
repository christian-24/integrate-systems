# Token Meta dla analizy na serwerze (Shield & Silent)

Panel sam czyta reklamy, posty, skrzynkę i leady Shield & Silent 3 razy dziennie (8:00, 14:00, 20:00) i robi z nich
raport. Potrzebuje do tego jednego tokenu użytkownika systemowego z Business Managera. Panel tylko czyta: niczego nie
wysyła klientom i niczego nie zmienia w reklamach (kod: `dashboard/meta_odczyt.py`).

Czas: ok. 15 minut. Hasła nigdzie nie wpisujesz poza zwykłym logowaniem do Facebooka, jeśli strona o nie poprosi.

## 1. Użytkownik systemowy

1. Otwórz https://business.facebook.com/settings/system-users (Ustawienia firmy → Użytkownicy → Użytkownicy systemowi).
   Wybierz firmę, do której należy konto reklamowe Shield & Silent.
2. „Dodaj”. Nazwa np. `panel-odczyt`. Rola: **Pracownik**.
   Dlaczego Pracownik: widzi tylko zasoby, które mu przypiszesz (niżej), i tylko z uprawnieniami, które zaznaczysz.
   Administrator dostałby pełny dostęp do wszystkich zasobów firmy, a panel go nie potrzebuje.
   Jeśli Meta nie pozwoli wygenerować tokenu Pracownikowi (zdarza się przy niektórych ustawieniach firmy), wtedy
   Administrator, ale nadal z przypisaniem tylko zasobów niżej.

## 2. Zasoby (tylko do odczytu)

Przy użytkowniku `panel-odczyt` → „Przypisz zasoby” (albo „Dodaj zasoby”):

| Zasób | Co zaznaczyć | Czego nie zaznaczać |
|---|---|---|
| Konto reklamowe `act_1384744111805763` | tylko „Wyświetlanie wydajności” (w nowszym widoku: „Wyświetl wyniki”) | zarządzanie kampaniami, zarządzanie kontem |
| Strona Facebook Shield & Silent | statystyki (Insights), wiadomości (do odczytu skrzynki), leady (Centrum kontaktów) | tworzenie treści, reklamy, pełna kontrola |
| Konto Instagram Shield & Silent | statystyki, wiadomości | tworzenie treści, pełna kontrola |

Nazwy pól w Business Managerze zmieniają się co jakiś czas. Zasada: same wyświetlanie i statystyki, do tego wiadomości
i leady strony. Uprawnienie „wiadomości” technicznie pozwala też odpisywać, ale panel ma klienta, który przepuszcza
wyłącznie odczyt (test `testy/test_meta_odczyt.py`).

## 3. Aplikacja

Token generuje się dla aplikacji. Użyj tej samej aplikacji, której panel używa do publikacji na Facebooku.
Jej numer jest w panelu: Marketing → Kanały publikacji → Facebook, pole **App ID** (w kodzie `appId` w
`facebook.json` albo w danych aplikacji logowania Meta, `aplikacje-logowania.json`).

1. Ustawienia firmy → Konta → Aplikacje: ta aplikacja musi być na liście. Jeśli jej nie ma: „Dodaj” → „Połącz
   identyfikator aplikacji” i wpisz App ID.
2. Przy użytkowniku `panel-odczyt` → „Przypisz zasoby” → Aplikacje → ta aplikacja (wystarczy dostęp do tworzenia
   tokenów, bez zarządzania aplikacją, jeśli taki wybór się pojawi).

## 4. Token

1. Przy użytkowniku `panel-odczyt` → „Wygeneruj nowy token”.
2. Aplikacja: ta z kroku 3.
3. Wygaśnięcie tokenu: **Nigdy**.
4. Uprawnienia, zaznacz tylko te:
   - `ads_read`
   - `read_insights`
   - `pages_read_engagement`
   - `instagram_basic`
   - `instagram_manage_insights`
   - `leads_retrieval`
   - `pages_messaging` (panel używa go wyłącznie do odczytu listy rozmów)
   - `pages_show_list` (jeśli jest na liście: bez niego token może nie widzieć strony)
   Nie zaznaczaj `ads_management`, `pages_manage_posts`, `pages_manage_ads`, `instagram_content_publish`,
   `instagram_manage_messages` ani `business_management`.
5. „Wygeneruj”. Skopiuj token od razu: Meta pokaże go tylko raz. Nie wysyłaj go mailem ani w czacie.

## 5. Gdzie wkleić

W panelu: **Marketing → Kanały publikacji → Konto reklamowe Meta**.

1. Pole „Token”: wklej token. „Rodzaj tokenu”: **użytkownik systemowy (nie wygasa)**.
2. „Połącz konto reklamowe”. Panel sprawdza token jednym odczytem listy kont reklamowych i pokazuje konta.
3. Przy koncie `act_1384744111805763` wybierz projekt **Shield & Silent**.

Panel zapisuje token w pliku `meta-reklamy.json` w katalogu `PANEL_PUBLIKACJA_DIR` (na serwerze katalog użytkownika
`panel`, plik 0600). To ten sam token, którego panel używa do porannego odczytu wyników reklam (6:00): nowy token
zastępuje poprzedni. Token nie trafia do `/api/data`, do repozytorium ani do agenta, który pisze raport.

Pierwszy raport pojawi się o najbliższej porze (8:00, 14:00 albo 20:00). Gdy w tej porze przyszedł już raport z Maca,
panel ją pomija.

## Do sprawdzenia w Meta for Developers

Nie wszystko da się sprawdzić z zewnątrz. Przed wygenerowaniem tokenu zajrzyj do https://developers.facebook.com/apps
→ ta aplikacja → **Przegląd aplikacji → Uprawnienia i funkcje** (App Review → Permissions and Features):

- Przy każdym uprawnieniu z listy jest poziom dostępu: Standardowy albo Zaawansowany (Advanced Access). Dla zasobów
  należących do tej samej firmy co aplikacja zwykle wystarcza dostęp standardowy, ale Meta tego nie gwarantuje
  dla każdego uprawnienia. Jeśli uprawnienia nie da się zaznaczyć przy generowaniu tokenu, poproś tam o dostęp.
- `pages_messaging` i `leads_retrieval` to uprawnienia, przy których Meta najczęściej wymaga przeglądu aplikacji
  i weryfikacji firmy (Advanced Access), zwłaszcza dla wiadomości od osób bez roli w aplikacji. Trzeba sprawdzić
  na tej stronie. Bez nich panel czyta reklamy i posty, a w raporcie pisze, że skrzynki albo leadów nie odczytał.
- Rozmowy z Instagrama (Direct) wymagają osobnego uprawnienia `instagram_manage_messages`, którego tu celowo nie ma.
  Bez niego panel czyta tylko Messengera, a w raporcie zaznacza brak skrzynki Instagrama.
- Aplikacja w trybie deweloperskim działa tylko dla osób z rolą w aplikacji. Jeśli odczyt skrzynki albo leadów zwraca
  błąd uprawnień, sprawdź, czy aplikacja jest w trybie „Na żywo” (Live).

## Gdy coś nie działa

- Panel pisze „Token nie widzi żadnego konta reklamowego”: konto reklamowe nie jest przypisane użytkownikowi
  systemowemu (krok 2) albo token wygenerowano bez `ads_read`.
- W raporcie „Token nie widzi strony Facebook projektu”: strona nie jest przypisana użytkownikowi systemowemu albo
  zabrakło `pages_show_list` / `pages_read_engagement`.
- Odłączenie: Marketing → Kanały publikacji → Konto reklamowe Meta → „Odłącz”. Token unieważnisz w Business Managerze
  przy użytkowniku systemowym („Odwołaj tokeny”).
