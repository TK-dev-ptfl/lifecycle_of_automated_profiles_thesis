import { literature, type BibEntry } from "@/data/literature";
import {
  REPO, meta, nav, levels, timeline, u1, u1Figures, videos, PDF, SLIDES_PDF, BIB,
  codeParts, codeLink, libraries, run,
} from "@/data/content";

type Row = { cells: string[]; kind?: "ref" | "best" };

function Bib({ items }: { items: BibEntry[] }) {
  return (
    <ul className="bib">
      {items.map((e) => (
        <li key={e.key}>
          <span className="bib-n" title={e.n ? `Číslo v zozname literatúry práce` : "V práci zatiaľ necitované"}>
            {e.n ? `[${e.n}]` : "[–]"}
          </span>
          {e.authors && <>{e.authors.replace(/\.$/, "")}. </>}
          {e.year && <>({e.year}). </>}
          {e.url ? (
            <a href={e.url} target="_blank" rel="noopener noreferrer"><i>{e.title}</i></a>
          ) : (
            <i>{e.title}</i>
          )}.
          {e.venue && <> {e.venue}</>}
          {e.details && <>, {e.details}</>}
          {(e.venue || e.details) && "."}
          {e.note && <> {e.note}.</>}
          {e.url && (
            <>
              {" "}
              <a className="bib-link" href={e.url} target="_blank" rel="noopener noreferrer">
                {e.url.startsWith("https://doi.org/") ? `DOI: ${e.url.slice(16)}`
                  : e.url.startsWith("https://arxiv.org/abs/") ? `arXiv: ${e.url.slice(22)}`
                  : e.url.replace(/^https?:\/\//, "")}
              </a>
            </>
          )}
        </li>
      ))}
    </ul>
  );
}

function Table({ head, rows }: { head: string[]; rows: Row[] }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>{head.map((h) => <th key={h}>{h}</th>)}</tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.cells[0]} className={r.kind ?? ""}>
              {r.cells.map((c, k) => <td key={k}>{c}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default function Home() {
  return (
    <>
      <header className="hero">
        <div className="wrap">
          <p className="eyebrow">{meta.eyebrow}</p>
          <h1>{meta.title}</h1>
          <p className="lead">{meta.lead}</p>
          <p className="meta">
            Autor: <span className="todo">{meta.author}</span> · Školiteľ:{" "}
            <span className="todo">{meta.supervisor}</span>
          </p>
          <nav className="toc">
            {nav.map(([id, label]) => <a key={id} href={`#${id}`}>{label}</a>)}
          </nav>
        </div>
      </header>

      <main className="wrap">
        <section id="projekt">
          <h2>O projekte</h2>
          <p>
            Pôvodným cieľom bolo porovnávať behy automatizovaných účtov na Reddite v rôznych
            štádiách ich životného cyklu, so skupinami účtov líšiacimi sa jediným parametrom
            (napr. dĺžkou zahrievania). Počas implementácie sa ukázalo, že infraštruktúra
            (e-mail, proxy, odtlačok prehliadača) je zvládnuteľná, no ovládanie prehliadača
            algoritmom bolo príliš robotické a platforma ho odhalila už pri registrácii.
          </p>
          <p>
            Práca sa preto zamerala na samotné správanie. Princíp zmeny jediného parametra
            zostal, uplatňuje sa však na <strong>jednotky ľudského správania</strong> (pohyb
            myši, klik, písanie, skrolovanie, čítanie) na štyroch úrovniach testovania:
          </p>
          <div className="levels">
            {levels.map(([t, d]) => (
              <div key={t}><b>{t}</b><span>{d}</span></div>
            ))}
          </div>
          <p>
            Každú iteráciu algoritmu hodnotia tri druhy posudzovateľov: porovnanie s ľudskými
            rozdeleniami, klasifikátor (náhodný les) trénovaný na ľuďoch a cudzích botoch
            a produkčné detektory (reCAPTCHA v3, CreepJS, BotD, rebrowser). Hlavnou mierou je{" "}
            <abbr title="plocha pod ROC krivkou; 0,5 = bot je nerozlíšiteľný od človeka">AUC</abbr>,
            cieľom je hodnota 0,5.
          </p>
        </section>

        <section id="priebeh">
          <h2>Priebežný progres</h2>
          <ol className="timeline">
            {timeline.map((s) => (
              <li key={s.month} className={s.done ? "done" : "next"}>
                <span className="month">{s.month}</span>
                <b>{s.title}</b>
                <ul>
                  {s.items.map((it) => <li key={it}>{it}</li>)}
                </ul>
              </li>
            ))}
          </ol>
        </section>

        <section id="vysledky">
          <h2>Doterajšie výsledky</h2>
          <h3>U1: pohyb myšou proti ľuďom</h3>
          <p>
            1 500 pohybov 20 používateľov datasetu SapiMouse, ktorých klasifikátor pri trénovaní
            nevidel. AUC 0,5 = nerozlíšiteľné.
          </p>
          <Table head={u1.head} rows={u1.rows} />
          <p className="note">
            Každý pokus sa priblížil ľuďom. Pokus 2 takmer vždy prejde prahom klasifikátora, no
            AUC 0,96 znamená, že pri priamom porovnaní ho klasifikátor od ľudí stále odlíši –
            dráhy sú priamejšie ako ľudské (0,94 vs. 0,84). To je cieľ ďalšej iterácie.
          </p>
          <div className="figures">
            {u1Figures.map((f) => (
              <figure key={f.file}>
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={f.file} alt={f.caption} loading="lazy" />
                <figcaption>{f.caption}</figcaption>
              </figure>
            ))}
          </div>
        </section>

        <section id="ukazka">
          <h2>Ukážka aplikácie</h2>
          <div className="videos">
            {videos.map((v) => (
              <figure key={v.file}>
                <video
                  controls
                  muted
                  playsInline
                  preload="none"
                  poster={`/video/${v.file}-poster.jpg`}
                  src={`/video/${v.file}.mp4`}
                />
                <figcaption>
                  <b>{v.title}</b>
                  {v.text}
                </figcaption>
              </figure>
            ))}
          </div>
        </section>

        <section id="materialy">
          <h2>Materiály</h2>
          <p>
            <a className="btn" href={PDF}>Diplomová práca (PDF)</a>{" "}
            <a className="btn" href={SLIDES_PDF}>Prezentácia – Projektový seminár 2 (PDF)</a>{" "}
            <a className="btn" href={BIB}>Literatúra (BibTeX)</a>
          </p>
        </section>

        <section id="literatura">
          <h2>Zoznam literatúry</h2>
          <p>
            Zdroje práce rozdelené podľa toho, ako ich práca používa. Číslo v zátvorke zodpovedá
            zoznamu literatúry v{" "}
            <a href={`${PDF}#page=53`}>PDF práce</a>, [–] označuje zdroj, ktorý v práci zatiaľ nie je
            citovaný. Názov aj odkaz za záznamom vedú na originál (DOI, arXiv alebo web).
            Celý zoznam v BibTeX: <a href={BIB}>literatura.bib</a>.
          </p>
          {literature.map((g) => (
            <div key={g.id}>
              <h3>{g.id}. {g.title} ({g.items.length})</h3>
              <Bib items={g.items} />
            </div>
          ))}
        </section>

        <section id="kod">
          <h2>Zdrojový kód a knižnice</h2>
          <p><a className="btn" href={REPO}>Repozitár na GitHube</a></p>
          <div className="table-wrap">
            <table className="left">
              <thead><tr><th>Časť</th><th>Priečinok</th></tr></thead>
              <tbody>
                {codeParts.map(([label, path]) => (
                  <tr key={path}>
                    <td>{label}</td>
                    <td><a href={codeLink(path)}>{path}</a></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <h3>Použité knižnice a nástroje</h3>
          <ul className="libs">
            {libraries.map((l) => (
              <li key={l.use}>
                {l.names.map(([n, href], k) => (
                  <span key={n}>
                    {k > 0 && (k === l.names.length - 1 ? " a " : ", ")}
                    <a href={href}>{n}</a>
                  </span>
                ))}{" "}
                – {l.use}
              </li>
            ))}
          </ul>
        </section>

        <section id="spustenie">
          <h2>Spustenie</h2>
          <p>
            Požiadavky: Python 3.13, Node.js 22, Google Chrome alebo Microsoft Edge. Príkazy pre
            Windows (PowerShell) z koreňa repozitára.
          </p>
          {run.map((r) => (
            <div key={r.title}>
              <h3>{r.title}</h3>
              <pre><code>{r.code}</code></pre>
              {r.note && <p className="note">{r.note}</p>}
            </div>
          ))}
        </section>
      </main>

      <footer>
        <div className="wrap">
          <p>
            Fakulta matematiky, fyziky a informatiky Univerzity Komenského v Bratislave ·
            Projektový seminár 2
          </p>
        </div>
      </footer>
    </>
  );
}
