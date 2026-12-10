# Životný cyklus automatizovaných účtov na sociálnych sieťach

Diplomová práca · FMFI UK · Aplikovaná informatika

Ako blízko sa automatizované ovládanie prehliadača dostane k ľudskému správaniu a čo ho
prezrádza? Projekt hľadá všeobecne použiteľný postup zľudšťovania správania a každú jeho
zmenu meria proti ľudským dátam a nezávislým detektorom.

---

## O projekte

**Pôvodný plán.** Práca mala skúmať životný cyklus automatizovaných účtov na Reddite
od vytvorenia cez zahrievanie až po vykonávanie úloh. Skupiny účtov sa mali líšiť jediným
parametrom (napr. dĺžkou zahrievania) a porovnávať sa podľa toho, ako dlho vydržia.

**Zmena smeru.** Počas implementácie sa podarilo vyriešiť infraštruktúru: e-mailové
schránky, proxy a konzistentnú identitu prehliadača. Registráciu však zastavilo samotné
ovládanie prehliadača, ktoré pôsobilo roboticky. Bez ľudsky pôsobiaceho správania nemožno
účet ani založiť, preto sa práca zamerala na systematické zľudšťovanie správania.

**Prístup.** Správanie sa rozkladá na jednotky (pohyb myši, klik, písanie, skrolovanie,
čítanie) a testuje na štyroch úrovniach:

| Úroveň | Čo sa testuje |
| --- | --- |
| Jednotková | jeden úkon proti ľudským záznamom |
| Úlohy | rovnaká úloha pre človeka aj bota na tej istej stránke |
| Integračná | celé sedenie, viac detektorov naraz |
| End-to-end | dosiahnutie cieľa na neznámej stránke |

Každá zmena sa opiera o literatúru a posudzujú ju ľudské dáta, klasifikátor, ktorý nikdy
nevidel testovaný generátor, a produkčné detektory spúšťané na vlastných stránkach.

---

## Priebeh práce

| Obdobie | Čo sa robilo |
| --- | --- |
| **marec 2026** | Rešerš problematiky: sociálne boty, ich detekcia a obmedzenia platforiem. Výber Redditu ako prvej platformy. |
| **apríl 2026** | Návrh testovacieho prostredia: hierarchia úloha – algoritmus – metóda komunikácie, služby pre identity, e-maily a proxy, manuálne pipeline. |
| **máj 2026** | Serverová časť a webové rozhranie (dashboard),  prvé kapitoly textu. |
| **september 2026** | Automatizované vytváranie e-mailových schránok s manuálnou bránou pre CAPTCHA, plánovač, platené proxy s pravidlom jeden účet – jedna IP adresa. |
| **október 2026** | Behaviorálna vrstva (myš, písanie, skrolovanie, profil persóny), automatizovaná registrácia, konzistentný odtlačok prehliadača, testovacia stránka s detektormi, klasifikátor pohybov myši. Bod obratu: prekážkou je správanie. Vznik Social Lab. |
| **november 2026** | Systematický prieskum ľudského správania, návrh výskumu na štyroch úrovniach. |
| **december 2026** | Prvý jednotkový test (pohyb myšou) v niekoľkých iteráciách, spúšťanie úloh a monitoring účtov, text práce, web projektu. |

---

## Spustenie

Požiadavky: Python 3.13, Node.js 22, Google Chrome alebo Microsoft Edge. Príkazy pre
Windows (PowerShell) z koreňa repozitára.

```powershell
# inštalácia
cd backend; python -m venv .venv; .venv\Scripts\python.exe -m pip install -r requirements.txt
cd ..\frontend; npm install

# testovacie prostredie (dva terminály)
cd backend;  .venv\Scripts\python.exe run.py
cd frontend; npm run dev        # dashboard na http://localhost:5173
```


---

