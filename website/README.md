# Webstránka projektu

Next.js (App Router, statický export) bez backendu. Celý obsah je natvrdo
v `data/content.ts`.

```
website/
  app/                 layout, stránka, globals.css
  components/          Slideshow (animovaná ukážka aplikácie)
  data/content.ts      všetok obsah: texty, priebeh, výsledky, odkazy, knižnice
  public/screens/      screenshoty pre ukážku (názvy sú v content.ts → slides)
  public/materialy/    diplomovka.pdf, prezentacia.pdf
  capture_screens.py   nasníma screenshoty dashboardu
```

## Lokálne

```
cd website
npm install
npm run dev      # http://localhost:3000
npm run build    # statický export do out/
```

## Vercel

Import repozitára, **Root Directory = `website`**. Framework (Next.js) sa
rozpozná sám, ďalšie nastavenia ani premenné prostredia nie sú potrebné.

## Čo treba doplniť

1. **Meno autora a školiteľa** v `data/content.ts` (hľadaj `doplniť`).
2. **Screenshoty** do `public/screens/`. Pri spustenom backende a dashboarde:
   ```
   backend\.venv\Scripts\python.exe website\capture_screens.py --blur
   ```
   Každý screenshot pred zverejnením skontroluj (heslá, proxy, e-maily,
   mená účtov). Chýbajúci screenshot sa zobrazí ako zástupná snímka.
3. **PDF** do `public/materialy/`: `diplomovka.pdf` (export z Overleafu)
   a `prezentacia.pdf`.
4. Odkazy na GitHub fungujú, až keď sú súbory commitnuté a pushnuté
   (napr. priečinok `latex/` zatiaľ v repozitári nie je).
