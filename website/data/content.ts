// Všetok obsah stránky je tu, natvrdo. Na úpravu textov netreba meniť komponenty.

export const REPO = "https://github.com/TK-dev-ptfl/lifecycle_of_automated_profiles_thesis";
const tree = (p: string) => `${REPO}/tree/main/${p}`;

export const meta = {
  title: "Životný cyklus automatizovaných účtov na sociálnych sieťach",
  eyebrow: "Diplomová práca · FMFI UK · Aplikovaná informatika",
  lead:
    "Ako blízko sa automatizované ovládanie prehliadača dostane k ľudskému správaniu a čo ho prezrádza? " +
    "Práca hľadá všeobecne použiteľný postup zľudšťovania správania a každú jeho zmenu meria proti " +
    "ľudským dátam a nezávislým detektorom.",
  author: "doplniť", // TODO
  supervisor: "doplniť", // TODO
};

export const nav = [
  ["projekt", "Projekt"],
  ["priebeh", "Priebeh"],
  ["vysledky", "Výsledky"],
  ["ukazka", "Ukážka"],
  ["materialy", "Materiály"],
  ["literatura", "Literatúra"],
  ["kod", "Kód a knižnice"],
  ["spustenie", "Spustenie"],
] as const;

export const levels = [
  ["Jednotková", "jeden úkon proti ľudským záznamom"],
  ["Úlohy", "rovnaká úloha pre človeka aj bota na tej istej stránke"],
  ["Integračná", "celé sedenie, viac detektorov naraz"],
  ["End-to-end", "dosiahnutie cieľa na neznámej stránke"],
] as const;

// Dátumy podľa git histórie, kalendára v README a výskumného denníka (backend/research/human_behaviour/LOG.md).
export const timeline: { month: string; title: string; items: string[]; done: boolean }[] = [
  {
    month: "marec 2026",
    title: "Rešerš problematiky",
    items: [
      "Prehľad literatúry o sociálnych botoch, ich detekcii a o tom, ako platformy obmedzujú automatizované účty.",
      "Výber Redditu ako prvej platformy: otvorené API, možnosť testovať v súkromnom subreddite a karma ako merateľná miera dôveryhodnosti účtu.",
    ],
    done: true,
  },
  {
    month: "apríl 2026",
    title: "Návrh testovacieho prostredia",
    items: [
      "Návrh architektúry: hierarchia úloha – algoritmus – metóda komunikácie a podporné služby (identity, e-maily, proxy).",
      "Otestovanie hlavných knižníc (Playwright, praw) a príprava sandboxu.",
      "Služby pre e-maily, proxy a správu identít.",
      "Manuálne pipeline: vytvorenie a overenie e-mailovej schránky a registrácia účtu na Reddite.",
    ],
    done: true,
  },
  {
    month: "máj 2026",
    title: "Dashboard a prvé kapitoly",
    items: [
      "Serverová časť (FastAPI, SQLAlchemy) a webové rozhranie (React) na správu identít, e-mailov, proxy, flotily a úloh.",
      "Manuálne zahrievanie účtov (warm-up pipeline).",
      "Text kapitol Teoretické základy a Návrh testovacieho prostredia, prvá verzia prezentácie.",
    ],
    done: true,
  },
  {
    month: "september 2026",
    title: "Automatizácia e-mailových schránok a proxy",
    items: [
      "Automatizované vytváranie schránok na Tuta s manuálnou bránou pre CAPTCHA.",
      "Dávkové spracovanie a plánovač, ktorý naraz spúšťa najviac 7 pipeline.",
      "Platené proxy Webshare s pravidlom jeden účet – jedna IP adresa; test dostupnosti a vyraďovanie nefunkčných proxy.",
      "Pracovníci na pozadí, ktorí priebežne dopĺňajú zásobník proxy.",
    ],
    done: true,
  },
  {
    month: "október 2026",
    title: "Správanie, konzistentná identita a bod obratu",
    items: [
      "Behaviorálna vrstva: pohyb myši, písanie, skrolovanie a profil správania pre každú persónu (pokusy 0 a 1 generátora pohybu).",
      "Automatizovaná registrácia na Reddite po overenie e-mailu (kroky 1–7).",
      "Testovacia stránka s kontrolami správania a detektormi (CreepJS, rebrowser, reCAPTCHA v3) a robotická kontrola ako negatívny príklad.",
      "Deterministický odtlačok prehliadača a trvalý profil prehliadača pre každú persónu.",
      "Klasifikátor pohybov myši (náhodný les) trénovaný na verejných dátach ľudí a cudzích botov.",
      "Bod obratu: registrácia neprechádzala ani s vyriešenou infraštruktúrou – prekážkou bolo správanie. Práca sa zamerala na systematické zľudšťovanie správania.",
      "Social Lab: samostatná študijná stránka na zber ľudských dát so súhlasom účastníkov a so šifrovaným ukladaním.",
    ],
    done: true,
  },
  {
    month: "november 2026",
    title: "Rešerš ľudského správania a návrh výskumu",
    items: [
      "Systematická rešerš (PRISMA 2020, Kitchenham, Wohlin): sedem vrstiev, ktoré detektory sledujú, približne 40 nameraných ľudských hodnôt a zoznam toho, čo literatúra nepozná.",
      "Model správania postavený na publikovaných hodnotách; každá hodnota má uvedený zdroj (pokus 2: sigma-lognormálny model pohybu).",
      "Ručné vytváranie účtov, kontrola persóny pred každou reláciou, stále zapnuté proxy a poloha IP adresy (MaxMind).",
      "Návrh výskumu na štyroch úrovniach: jednotky, úlohy, integrácia a end-to-end.",
    ],
    done: true,
  },
  {
    month: "december 2026",
    title: "Prvé výsledky a text práce",
    items: [
      "Jednotkový test U1: tri pokusy generátora pohybu proti 1 500 ľudským pohybom. Uznanie za človeka stúplo zo 4 % na 99 %, AUC kleslo z 0,999 na 0,961.",
      "Spúšťanie úloh podľa denného rytmu persóny, sledovanie stavu účtov a export záznamov do CSV.",
      "Predregistrácia pilotného experimentu: prežijú plne pripravené persóny vytvorenie účtu na Reddite?",
      "Text práce: úvod, abstrakt, metodika, návrh a implementácia, výskum (U1); prečistený zoznam literatúry.",
      "Webová stránka projektu s ukážkami.",
    ],
    done: true,
  },
  {
    month: "ďalej",
    title: "Plán",
    items: [
      "Pokus 3 generátora pohybu: zakrivenie dráhy podľa ľudí.",
      "Ďalšie jednotky: klik, písanie, skrolovanie a čítanie (U2–U5).",
      "Testy úloh, integračné a end-to-end testy.",
      "Zber ľudských dát cez Social Lab.",
      "Kapitoly Diskusia a Záver.",
    ],
    done: false,
  },
];

export const u1 = {
  head: ["Generátor", "Uznaný za človeka", "AUC", "Priamosť", "Vrchol rýchlosti"],
  rows: [
    { cells: ["ľudia (referencia)", "100 %", "0,5", "0,84", "0,23"], kind: "ref" },
    { cells: ["priamka (Playwright)", "0 %", "1,000", "1,00", "–"] },
    { cells: ["BeCAPTCHA, metóda 1", "0 %", "1,000", "0,99", "–"] },
    { cells: ["WindMouse", "29 %", "0,991", "0,98", "–"] },
    { cells: ["pokus 0: Bézierova krivka", "4 %", "0,999", "0,98", "0,50"] },
    { cells: ["pokus 1: Fitts + minimálne trhnutie", "87 %", "0,964", "0,96", "0,44"] },
    { cells: ["pokus 2: sigma-lognormálny model", "99 %", "0,961", "0,94", "0,28"], kind: "best" },
  ] as { cells: string[]; kind?: "ref" | "best" }[],
};

export const u1Figures = [
  {
    file: "/screens/u1_drahy.svg",
    caption: "Normalizované dráhy pohybov (40 na panel): ľudia vs. pokusy 0–2. Pokusy sa postupne odkláňajú od priamky, ľudské dráhy sú však stále krivšie.",
  },
  {
    file: "/screens/u1_vrchol.svg",
    caption: "Poloha vrcholu rýchlosti v rámci pohybu. Človek zrýchli skoro a dlho dobieha (≈ 0,23); pokus 0 má vrchol v strede, pokus 2 sa ľuďom približuje.",
  },
  {
    file: "/screens/u1_tabulka.png",
    caption: "Súhrn pokusov U1: rozhodnutie pred testom, výsledok a interpretácia.",
  },
];

// Videoukážky (zmenšené verzie v public/video/).
export const videos = [
  {
    file: "identity",
    title: "Identity",
    text: "Vygenerovanie novej persóny: krajina sa odvodí z dostupných proxy, k persóne vznikne odtlačok prehliadača (OS, rozlíšenie, WebGL, User-Agent) a profil správania (rýchlosť písania a skrolovania, aktívne hodiny, záujmy). Identita sa zaradí do frontu a plánovač pre ňu spustí pipeline.",
  },
  {
    file: "email-proxy",
    title: "Proxy a e-mailové schránky",
    text: "Zásobník proxy s typom, krajinou, poskytovateľom a stavom; každú proxy možno otestovať, použité adresy sa znova nepoužijú. Prehľad e-mailových schránok podľa poskytovateľa a toho, či sú priradené botom.",
  },
  {
    file: "pipeline",
    title: "Pipeline vytvárania schránky",
    text: "Plánovač naraz spúšťa najviac 7 pipeline. Pri každej identite je vidno aktuálny krok (klik na registráciu, odoslanie, manuálna CAPTCHA), pridelenú proxy aj chybu, ak krok zlyhá. Obnovovač proxy na pozadí dopĺňa zásobník.",
  },
  {
    file: "social-lab",
    title: "Social Lab – zber ľudských dát",
    text: "Študijná stránka so súhlasom účastníka: vysvetlenie, čo sa zaznamenáva (pohyb myši, skrolovanie, časovanie klávesov – nie obsah textu), potom prezeranie vymyslenej siete Hearth a niekoľko krátkych úloh. Dáta slúžia ako ľudská referencia pre testy.",
  },
];

// PDF patria do public/materialy/. Odkazy #page=N otvoria PDF na danej strane.
const PDF = "/materialy/diplomovka.pdf";
export const materials: { title: string; text: string; links: [string, string][] }[] = [
  {
    title: "Celá práca (PDF)",
    text: "Aktuálna verzia textu diplomovej práce",
    links: [["otvoriť PDF", PDF]],
  },
  {
    title: "1. Súvislá kapitola",
    text: "Kapitola 1: Teoretické základy a súvisiace práce",
    links: [["kapitola 1 v PDF", `${PDF}#page=21`]],
  },
  {
    title: "2. Úvodné strany",
    text: "Titulná strana, čestné vyhlásenie, abstrakt SK/EN, obsah",
    links: [["úvodné strany v PDF", `${PDF}#page=1`]],
  },
  {
    title: "3. Názvy kapitol",
    text: "Úvod · Teoretické základy a súvisiace práce · Cieľ práce · Metodika · Návrh a implementácia testovacieho prostredia · Výskum a výsledky · Diskusia · Záver · Príloha A: Používateľská príručka",
    links: [["obsah v PDF", `${PDF}#page=11`]],
  },
  {
    title: "4. Zoznam literatúry",
    text: "Zoznam literatúry práce",
    links: [["literatúra v PDF", `${PDF}#page=57`], ["zoznam na tejto stránke", "#literatura"]],
  },
  {
    title: "5. Vlastná práca",
    text: "Metodika, návrh a implementácia testovacieho prostredia, výskum a výsledky",
    links: [
      ["metodika", `${PDF}#page=33`],
      ["návrh a implementácia", `${PDF}#page=37`],
      ["výskum a výsledky", `${PDF}#page=49`],
      ["videoukážky", "#ukazka"],
    ],
  },
  {
    title: "Prezentácia",
    text: "Projektový seminár 2",
    links: [["PDF", "/materialy/prezentacia.pdf"]],
  },
];

export const codeParts: [string, string][] = [
  ["serverová časť, REST API", "backend/app"],
  ["algoritmus správania (profil, primitívy, ciele, odtlačok)", "backend/app/behaviour"],
  ["pipeline (e-mail, vytvorenie účtu)", "backend/app/pipelines"],
  ["výskum správania: testy, výsledky, denník iterácií", "backend/research/human_behaviour"],
  ["testovacie prostredie a klasifikátor", "backend/tests/behaviour/test_env"],
  ["webové rozhranie", "frontend"],
  ["Social Lab (zber ľudských dát)", "social-lab"],
];

export const codeLink = (path: string) => tree(path);

export const libraries: { names: [string, string][]; use: string }[] = [
  { names: [["FastAPI", "https://fastapi.tiangolo.com/"], ["SQLAlchemy", "https://www.sqlalchemy.org/"]], use: "serverová časť a databáza" },
  { names: [["React", "https://react.dev/"], ["TanStack Query", "https://tanstack.com/query"]], use: "webové rozhranie" },
  { names: [["Playwright", "https://playwright.dev/python/"]], use: "ovládanie prehliadača Chrome a Edge" },
  { names: [["playwright-stealth", "https://pypi.org/project/playwright-stealth/"]], use: "potlačenie stôp automatizácie pri registrácii schránok" },
  { names: [["websockets", "https://websockets.readthedocs.io/"]], use: "protokol DevTools pre úpravu odtlačku vo workeroch" },
  { names: [["maxminddb", "https://pypi.org/project/maxminddb/"]], use: "poloha IP adresy (GeoLite2)" },
  { names: [["scikit-learn", "https://scikit-learn.org/"], ["NumPy", "https://numpy.org/"]], use: "klasifikátor správania" },
  {
    names: [
      ["CreepJS", "https://github.com/abrahamjuliot/creepjs"],
      ["rebrowser bot detector", "https://github.com/rebrowser/rebrowser-bot-detector"],
      ["BotD", "https://github.com/fingerprintjs/BotD"],
      ["reCAPTCHA v3", "https://developers.google.com/recaptcha/docs/v3"],
    ],
    use: "detektory na overovanie",
  },
];

export const run: { title: string; code: string; note?: string }[] = [
  {
    title: "Inštalácia",
    code: [
      `git clone ${REPO}.git`,
      "cd lifecycle_of_automated_profiles_thesis\\backend",
      "python -m venv .venv",
      ".venv\\Scripts\\python.exe -m pip install -r requirements.txt",
      "cd ..\\frontend",
      "npm install",
    ].join("\n"),
  },
  {
    title: "Testovacie prostredie (dva terminály)",
    code: [
      "cd backend;  .venv\\Scripts\\python.exe run.py",
      "cd frontend; npm run dev        # dashboard na http://localhost:5173",
    ].join("\n"),
  },
  {
    title: "Výskumný test U1 a grafy",
    code: [
      "cd backend",
      ".venv\\Scripts\\python.exe -m research.human_behaviour.run_all --only U1",
      ".venv\\Scripts\\python.exe -m research.human_behaviour.figures",
    ].join("\n"),
    note: "Prvý príkaz spustí jednotkový test U1 (pohyb myšou proti ľuďom), druhý vykreslí grafy. Výsledky sa uložia do backend/research/human_behaviour/results/. Prepínač --quick skráti beh.",
  },
  {
    title: "Testy kódu",
    code: ["cd backend;  .venv\\Scripts\\python.exe -m pytest -q", "cd frontend; npx vitest run"].join("\n"),
  },
  {
    title: "Social Lab (Node.js 22, bez závislostí)",
    code: ["cd social-lab", "npm test       # testy", "npm run dev    # http://127.0.0.1:8090"].join("\n"),
  },
];
