# Review Protocol: Systematic Literature Review on Human-like vs Bot-like Behaviour of Automated Social-Media Accounts and Platform Detection

Scope: a reproducible SLR protocol for a master's thesis on the lifecycle of automated Reddit profiles, plus a set of verified surveys to start snowballing from. Verification status: "verified" means the bibliographic metadata was confirmed in this session against a publisher, DBLP, repository or arXiv record. "UNVERIFIED" means it is cited from memory and must be checked before use.

## 1. Which SLR guidelines are standard in CS/SE/security, and what are their key steps?

### Takeaway
The standard combination in CS/SE is: Kitchenham & Charters (2007) for the overall planning-conducting-reporting process, Wohlin (2014) for snowballing as a search strategy, PRISMA 2020 (with PRISMA-S for search reporting) for the reporting checklist and flow diagram, and Garousi et al. (2019) when grey literature such as vendor whitepapers is included. A hybrid of database search and backward/forward snowballing from seed surveys is the right fit for this topic, because the field is split across security, HCI, biometrics and social computing venues.

### Cited Findings
**Kitchenham & Charters 2007**
- Citation: B. Kitchenham and S. Charters, "Guidelines for performing Systematic Literature Reviews in Software Engineering," Version 2.3, EBSE Technical Report EBSE-2007-01, Keele University and University of Durham, 9 July 2007. — [Aalto course copy](https://mycourses.aalto.fi/mod/resource/view.php?id=803110); [Kitchenham 2007 (madeyski mirror)](https://madeyski.e-informatyka.pl/download/Kitchenham07Protocol.pdf)
- The guidelines adapt three existing evidence-based-medicine guidelines, including the Cochrane approach, to SE. They are organised into three phases: planning, conducting and reporting. — [search summary of EBSE report copies](https://mycourses.aalto.fi/mod/resource/view.php?id=803110); [Durham EBSE bibliography](https://ebse.webspace.durham.ac.uk/ebse-bibliography/lessons-from-applying-the-systematic-literature-review-process-within-the-software-engineering-domain/)
- The procedural steps are listed below. — [secondary study note on Kitchenham 2007](https://pumacp.github.io/puma-vault/20---Literature/20.1-Papers/Research-Methods/LN-Kitchenham-2007-SLR)
  - Planning: (1) establish that a review is needed; (2) state the research questions in PICO(C) form; (3) write and evaluate a review protocol before searching. The protocol is the key rigour mechanism.
  - Conducting: (4) build boolean search strings and run them in several databases; (5) select primary studies through staged screening (title, then abstract, then full text) against inclusion/exclusion criteria; (6) assess study quality; (7) extract data with a structured form; (8) synthesise the data.
  - Reporting: narrative or tabular synthesis, a flow diagram with counts at each stage, and evidence tables per study.
  - Quality is judged on internal, construct and external validity. The report gives checklists but no fixed scoring scheme.
- Orabi et al. (2020), a social-bot SLR, explicitly followed Kitchenham & Charters. This is a domain precedent you can cite. — [DataLearner abstract/highlights page](https://datalearner.com/academic/journal-papers/0306-4573/volumes-and-issues/272/paper-detail/93117)

**Wohlin 2014 (snowballing)**
- Citation: C. Wohlin, "Guidelines for snowballing in systematic literature studies and a replication in software engineering," in Proc. 18th Int. Conf. on Evaluation and Assessment in Software Engineering (EASE '14), London, 13–14 May 2014, Article 38, pp. 1–10. DOI: 10.1145/2601248.2601268. — [OpenAlex record](https://api.openalex.org/works/doi:10.1145%2F2601248.2601268); [Lund University record](https://lup.lub.lu.se/record/4245403)
- The paper gives guidelines for snowballing and evaluates them by replicating a published SLR. It defines two iteration processes: backward snowballing (reference lists) and forward snowballing (citing papers). — [OpenAlex](https://api.openalex.org/works/doi:10.1145%2F2601248.2601268); [USP copy of paper](https://edisciplinas.usp.br/mod/resource/view.php?id=5020143)
- The procedure as described in the paper (taken from the full text; check against the PDF before quoting): (a) build a tentative start set of relevant, diverse papers (several venues and authors), found for example with Google Scholar; (b) backward snowballing: screen each reference by title, then the citing context, then the abstract, then the full text; (c) forward snowballing: screen papers that cite each start-set paper, using Google Scholar; (d) iterate on newly included papers until no new papers are found; (e) optionally contact authors. — [USP copy of paper](https://edisciplinas.usp.br/mod/resource/view.php?id=5020143)

**PRISMA 2020 and PRISMA-S**
- Citation: M. J. Page, J. E. McKenzie, P. M. Bossuyt, et al., "The PRISMA 2020 statement: an updated guideline for reporting systematic reviews," BMJ 2021;372:n71, 29 March 2021. DOI: 10.1136/bmj.n71. Open access, CC BY 4.0. — [White Rose eprint](https://eprints.whiterose.ac.uk/173303); [PMC copy](https://pmc.ncbi.nlm.nih.gov/articles/8005924)
- PRISMA 2020 has a 27-item checklist, an expanded checklist, an abstract checklist, and revised flow diagrams for new and updated reviews. It replaces PRISMA 2009. It was designed mainly for health-intervention reviews, but CS reviews widely use it as a reporting standard. — [White Rose eprint](https://eprints.whiterose.ac.uk/173303)
- Citation: M. L. Rethlefsen, S. Kirtley, S. Waffenschmidt, et al., "PRISMA-S: an extension to the PRISMA Statement for Reporting Literature Searches in Systematic Reviews," Systematic Reviews 10, 39 (2021). DOI: 10.1186/s13643-020-01542-z. It has 16 items covering how to report each search reproducibly (database, platform, full strings, dates, limits, deduplication). — [DOAJ record](https://doaj.org/article/e08dfa358f564d67a4e13a1e86c69662); [Adelaide repository](https://digital.library.adelaide.edu.au/items/7ae9b795-a6e3-42cb-9977-61205035f14d)

**Grey literature: Garousi et al. 2019 (multivocal literature review)**
- Citation: V. Garousi, M. Felderer, M. V. Mäntylä, "Guidelines for including grey literature and conducting multivocal literature reviews in software engineering," Information and Software Technology 106 (2019) 101–121. arXiv:1707.02553. — [arXiv](https://arxiv.org/pdf/1707.02553); [CVTI SR record](https://ersearch2.cvtisr.sk/vufind/SummonRecord/FETCH-LOGICAL-c498t-f583635ac513641481c6e8065103ab1ff2fc0e2c1aeaae77c90baff0e3d2a2413?lng=en)
- An MLR extends Kitchenham & Charters to grey literature such as blogs and white papers. Its search process and source-quality assessment differ from those of a standard SLR. — [arXiv](https://arxiv.org/pdf/1707.02553)

### Inferences
- Recommended design is a hybrid:
  1. Database search per layer (Section 3).
  2. Wohlin backward and forward snowballing from the seed surveys (Section 5) and from all included primary studies, iterated to saturation.
  3. A separate, clearly labelled grey-literature stream (vendor and Reddit sources) assessed with Garousi's source-quality criteria.
  4. Reporting with the PRISMA 2020 checklist and flow diagram, plus PRISMA-S for the search log.
- Use the PRISMA 2020 flow-diagram variant that has two columns: "identification via databases and registers" and "identification via other methods". Snowballing and grey literature go in the second column.
- Phrasing for the thesis: "We follow Kitchenham & Charters (2007) for the review process, complemented by Wohlin (2014) snowballing, and report according to PRISMA 2020 (Page et al., 2021) and PRISMA-S (Rethlefsen et al., 2021). Grey literature is handled following Garousi et al. (2019)."

### Gaps
- I did not read the Kitchenham PDF itself in this session. The step list comes from a secondary study note and the report's known structure. Check the section numbering (e.g. protocol evaluation, PICOC) against the PDF before quoting.
- Petersen, Vakkalanka & Kuzniarz (2015), "Guidelines for conducting systematic mapping studies in software engineering: An update," IST 64:1–18, DOI 10.1016/j.infsof.2015.03.007: UNVERIFIED (from memory). It is useful if part of the review is run as a mapping study.

## 2. Review research questions (RQs)

### Takeaway
Six RQs, one per behaviour layer plus enforcement, give an extraction form that maps directly onto the thesis's automation-lifecycle model. Each RQ asks (a) which features separate humans from bots, (b) what human reference values are reported, and (c) which detectors and evasions are documented.

### Cited Findings
- Precedent for organising by detection approach: Ferrara et al. (2016) group social-bot detection into graph/network-based, crowdsourcing, feature-based supervised learning, and hybrid systems. — [ISI publication page](https://www.isi.edu/results/publications/12737/the-rise-of-social-bots/); [CACM PDF copy](https://web.engr.oregonstate.edu/~tadepall/dpd/p96-ferrara.pdf)
- Precedent for combining layers: Iliou et al. (2021) combine web-server-log (session/navigation) features with mouse-movement biometrics. They evaluate against "moderate" bots (browser fingerprint spoofing) and "advanced" bots (human-like mouse behaviour), and find the combination more robust than either layer alone. — [Bournemouth eprint](https://eprints.bournemouth.ac.uk/36055/); [staff profile abstract](https://qastaffprofiles.bournemouth.ac.uk/display/journal-article/340073)

### Proposed RQs (protocol content, author's proposal)
- **RQ1 – Input micro-behaviour.** Which mouse, keystroke, scroll and touch features (e.g. trajectory curvature, velocity/acceleration profiles, pause distributions, dwell/flight times, scroll cadence) distinguish human from automated input? What human reference distributions are reported? Which synthesis methods (Bezier curves, GAN/RNN-generated trajectories, replayed human traces) evade which detectors?
- **RQ2 – Session and navigation behaviour.** Which session-level and clickstream features (inter-request timing, page-visit sequences, dwell time, resource loading such as CSS/JS/images, referrers, navigation entropy) distinguish human from bot sessions, and how robust are they to mimicry?
- **RQ3 – Account-level temporal behaviour.** Which account-level timing patterns (circadian and weekly rhythms, inter-event time distributions, burstiness, account age and warm-up, activity growth across the account lifecycle) characterise humans vs automated accounts?
- **RQ4 – Content and social behaviour, and coordination.** Which content features (linguistic style, duplication, LLM-generated text, topical diversity), interaction features (reply/vote patterns, karma accumulation) and group-level coordination signals (co-activity, synchronised posting, shared URLs, network structure) are used to detect individual bots and coordinated inauthentic behaviour?
- **RQ5 – Browser and environment fingerprinting.** Which browser, device and network attributes (navigator properties, canvas/WebGL/audio, fonts, TLS/HTTP2 fingerprints, headless/automation artefacts such as `navigator.webdriver` and CDP traces, IP reputation and geolocation consistency, proxies) are used to detect automation? How effective are anti-detect browsers and fingerprint-spoofing tools against them?
- **RQ6 – Platform enforcement (Reddit-specific).** What do academic and platform sources (Reddit transparency reports, r/RedditSafety, moderator tooling such as AutoModerator, shadowbans, karma/age gates) report about how Reddit detects and sanctions spam, automated and ban-evading accounts? Which signals are known to trigger enforcement?
- Optional RQ0 (mapping): How is the literature distributed across layers, platforms, years, datasets and venues? This RQ supports the PRISMA bibliometric overview.

### Inferences
- RQ1 and RQ5 are mostly web-security and biometrics literature. RQ3 and RQ4 are social-computing literature. RQ6 will rely mainly on grey literature. Each RQ therefore needs its own search string (Section 3).
- PICOC framing for the thesis protocol:
  - Population: automated or bot-driven accounts and sessions on social media and web platforms.
  - Intervention: behavioural or environmental features and humanisation techniques.
  - Comparison: genuine human users.
  - Outcome: detection accuracy, separability, human reference values, evasion success.
  - Context: online social networks and web platforms, with Reddit as the focus.

### Gaps
- No existing survey covers all six layers together. This is a gap the thesis can claim, but the claim should be confirmed after the snowballing step.

## 3. Boolean search strings per layer and database adaptations; venues to hand-search

### Takeaway
Use one core "automation" block, ANDed with a layer-specific feature block and a "detection/human-likeness" block. Adapt the syntax per database and log every run (date, field codes, filters, hit count) as PRISMA-S requires.

### Cited Findings
- PRISMA-S requires full search strings for each database, the platform used, dates, limits/filters and the deduplication method to be reported so the search can be reproduced. — [DOAJ record of PRISMA-S](https://doaj.org/article/e08dfa358f564d67a4e13a1e86c69662)
- Wohlin recommends Google Scholar for forward snowballing because it is broad and indexes citing papers. — [USP copy of Wohlin 2014](https://edisciplinas.usp.br/mod/resource/view.php?id=5020143)
- Prior reviews found the social-bot literature is dominated by Twitter. Orabi et al. note most work focuses on Twitter and supervised learning, and Hayawi et al. say most deep-learning models are confined to Twitter. This justifies adding explicit Reddit terms. — [British Library record (Orabi)](https://eld.bl.uk/catalog/100149713551_0x000001); [Springer (Hayawi)](https://link.springer.com/10.1007/s00521-023-08352-z)

### Search strings (author's proposal; generic syntax, adapt per database)
Block A (automation): `(bot OR bots OR "social bot*" OR "web bot*" OR "web robot*" OR crawler* OR "automated account*" OR "fake account*" OR sybil* OR "headless browser*" OR "browser automation" OR "sockpuppet*" OR "inauthentic")`

Block D (detection/human-likeness): `(detect* OR classif* OR distinguish* OR "human-like" OR humanlike OR mimic* OR evasion OR evad* OR "adversarial")`

Layer blocks (combine each as A AND L AND D):
- L1 micro-behaviour: `("mouse dynamics" OR "mouse movement*" OR "cursor movement*" OR "keystroke dynamics" OR "typing behavio*" OR "scroll*" OR "touch dynamics" OR "behavio* biometric*")`
- L2 session/navigation: `("clickstream" OR "web log*" OR "session*" OR "navigation pattern*" OR "browsing behavio*" OR "request pattern*")`
- L3 account timing: `("temporal pattern*" OR "inter-arrival" OR "inter-event time*" OR "circadian" OR "activity pattern*" OR "posting time*" OR burst*)`
- L4 content/social/coordination: `("coordinated" OR "coordinated inauthentic behavio*" OR "astroturf*" OR "spambot*" OR "content similarity" OR "LLM-generated" OR "social graph" OR "retweet network")`
- L5 fingerprinting: `("browser fingerprint*" OR "device fingerprint*" OR "TLS fingerprint*" OR "canvas fingerprint*" OR "anti-detect" OR "webdriver" OR "Selenium" OR "Puppeteer" OR "Playwright" OR CAPTCHA)`
- L6 Reddit: `(Reddit OR subreddit* OR "r/") AND (bot* OR spam* OR "ban evasion" OR moderat* OR "shadowban*" OR karma OR "vote manipulation")`. For this layer, drop Block A.

Database adaptations:
- **IEEE Xplore**: Command Search with `"All Metadata":` or `"Abstract":` field codes. A single query is limited in the number of wildcards, so split per layer. Filter years 2010–2026.
- **ACM DL**: Advanced search, `Abstract:(...)` and `Title:(...)` field syntax. Search "The ACM Guide to Computing Literature" (wider) rather than only the ACM Full-Text collection, and record which one you used.
- **Scopus**: `TITLE-ABS-KEY((A) AND (L) AND (D)) AND PUBYEAR > 2009 AND PUBYEAR < 2027 AND (LIMIT-TO(SUBJAREA,"COMP"))`. Scopus supports `W/n` proximity, e.g. `bot W/3 detect*`.
- **Web of Science**: `TS=((A) AND (L) AND (D))`, timespan 2010–2026, Core Collection. `NEAR/n` is available.
- **arXiv**: The API/advanced search supports `abs:` and `ti:` with AND/OR but no truncation-heavy strings. Use simplified versions (e.g. `abs:"mouse dynamics" AND abs:bot`) and categories cs.CR, cs.SI, cs.HC, cs.LG.
- **Google Scholar**: No full boolean or truncation, and a 256-character limit. Use short queries (e.g. `"social bot" "mouse dynamics"`) and screen only the first N results (e.g. 200, sorted by relevance; state N in the protocol). Its main use is forward snowballing.
- **DBLP**: Title-only, prefix matching (e.g. `bot detect`, `mouse dynamic`). Use it to enumerate titles from target venues and to verify metadata.

### Hand-search venues (proceedings/issues 2010–2026)
- Security: USENIX Security, IEEE S&P, ACM CCS, NDSS (including the MADWeb workshop), RAID, ACSAC, ACM AsiaCCS, Computers & Security, IEEE TIFS, IEEE TDSC, ACM DTRAP (Iliou et al. 2021 appeared there).
- Web/measurement: WWW/TheWebConf, IMC, PETS (fingerprinting), ACM TWEB.
- Social computing/HCI: ICWSM, CSCW (PACM HCI), CHI, ACM Web Science, Social Network Analysis and Mining, Online Social Networks and Media.
- Data mining/ML/biometrics: KDD, CIKM, Pattern Recognition, IEEE T-BIOM / IJCB, Information Processing & Management (Orabi et al. 2020), Expert Systems with Applications (Latah 2020).

### Inferences
- Pilot each string on a "gold set" of 10–15 known-relevant papers, such as the seed surveys plus Iliou et al. 2021. Report recall on the gold set as a search-validation measure. Refine the strings until all gold papers are retrieved.
- "Bot" is ambiguous (chatbots, robotics, botnets). Add `NOT (chatbot* OR "conversational agent*" OR robotic* OR botnet*)` only after the pilot shows it does not drop relevant papers. Botnets in particular can overlap with coordination.

### Gaps
- Exact current field-code limits per database (e.g. the IEEE Xplore wildcard cap) were not re-verified in this session. Check the database help pages at search time.

## 4. Inclusion/exclusion criteria, quality assessment and data-extraction form

### Takeaway
Include peer-reviewed work from 2010–2026 plus pre-2010 seminal works reached by snowballing. Treat arXiv preprints and vendor/platform grey literature as a separately tagged, quality-scored stream. Score quality with a short checklist adapted from Kitchenham (internal, construct and external validity) and Garousi (source authority for grey literature).

### Cited Findings
- Kitchenham's quality assessment targets internal, construct and external validity. — [study note on Kitchenham 2007](https://pumacp.github.io/puma-vault/20---Literature/20.1-Papers/Research-Methods/LN-Kitchenham-2007-SLR)
- Garousi et al. note that the source-quality assessment for grey literature has to differ from that used in SLRs. — [arXiv 1707.02553](https://arxiv.org/pdf/1707.02553)
- Platform grey literature example: Reddit's transparency reports split admin removals into spam and other content manipulation. Spam was about 78.6% of admin removals in one 2023 report and 66.5% in Jan–Jun 2024, and Reddit says most spam is removed with "scaled backend tooling". These figures were seen only through mirrors of r/RedditSafety posts; verify them on redditinc.com. — [mirror of r/RedditSafety Jan–Jun 2024 post](https://lr.in.psf.lt/r/RedditSafety/comments/1g54omb/reddit_transparency_report_janjun_2024); [mirror, Jan–Jun 2023](https://reddit.birdcat.cafe/r/RedditSafety/comments/16zu72c/reddit_transparency_report_janjun_2023/k3gzpy1/?context=3)

### Inclusion criteria (proposal)
- IC1: Primary studies, surveys or datasets that measure, model, detect or synthesise behaviour of automated accounts or sessions in at least one of layers L1–L6.
- IC2: Published 2010–2026, or earlier if they are seminal (cited by at least 2 included surveys, or reached by snowballing and foundational).
- IC3: Peer-reviewed journal, conference or workshop paper, or a preprint or grey-literature item that meets the grey-literature quality threshold (see QA-G).
- IC4: Written in English. Slovak or Czech items may be included if relevant, and the decision must be documented.
- IC5: Reports enough methodological detail to extract at least a feature and a dataset or measurement.

### Exclusion criteria (proposal)
- EC1: Chatbots or conversational agents studied only for dialogue quality, physical robots, or botnets studied only at the malware/C2 level with no account or session behaviour.
- EC2: Abstract-only, posters without a paper, theses when the peer-reviewed version exists, or duplicates (keep the most complete version).
- EC3: Purely about CAPTCHA design with no behavioural or automation signal. Behavioural CAPTCHAs such as reCAPTCHA v3 risk scores stay in.
- EC4: Full text not accessible after reasonable effort (record these).
- EC5: Vendor marketing without any technical substance (no described signal, method or data).

### Grey-literature stream (tagged "GL")
- Vendor engineering blogs and whitepapers (Cloudflare, DataDome, Akamai, HUMAN/PerimeterX, Imperva), Reddit transparency reports and r/RedditSafety posts, Reddit Help/Mod docs, Reddit API terms, and open-source anti-detect or automation tool documentation.
- These are used for RQ5 and RQ6 and for triangulation, never as the sole basis for a quantitative claim.

### Quality assessment checklist (peer-reviewed; score each 0 / 0.5 / 1)
- Q1: Are the aims and threat model (bot sophistication level) clearly stated?
- Q2: Is the dataset described (source, size, collection period, labelling method), and is ground truth credible (not only heuristic labels)?
- Q3: Is a human baseline collected under realistic conditions, with participant numbers and demographics?
- Q4: Are features defined precisely enough to reimplement?
- Q5: Is the evaluation sound (train/test split by user, cross-validation, appropriate metrics such as EER/AUC/F1, class balance stated)?
- Q6: Is evasive or adversarial robustness tested (mimicry or advanced bots)?
- Q7: Is the work reproducible (code or data available)?
- Q8: Are threats to validity and limitations discussed?
- Q9: Is generalisability beyond one platform or time period addressed?
- Threshold, e.g. ≥4.5/9 for inclusion in the quantitative synthesis. Lower-scoring studies are kept in the mapping only.

### Grey-literature checklist (QA-G, adapted from Garousi et al. 2019)
- Authority of the producer (platform operator or established vendor vs anonymous source).
- Methodology stated (data volume, period).
- Objectivity and conflict of interest (vendor selling the product).
- Date, with currency within the last 3 years for fingerprinting and anti-bot claims.
- Novelty versus peer-reviewed sources.
- Whether the claim can be corroborated by an independent source.

### Data-extraction form fields
- Bibliographic: ID, citation, year, venue, venue type (journal/conf/workshop/preprint/GL), DOI/URL, search source (DB name, snowball iteration B/F#, hand-search).
- Context: platform(s), with a Reddit yes/no flag; bot type (spam, social bot, crawler, scalper, CIB, LLM agent); automation stack (Selenium, Puppeteer, Playwright, API, mobile emulator).
- Layer(s): L1–L6 (multi-select).
- Feature: name, definition and formula, granularity (event, session, account, group).
- Measurement: instrument (JS event listener, server log, platform API, network capture), sampling rate, collection environment.
- Reported human values: mean, SD, median, distribution type and parameters (e.g. log-normal pause times), population size, device type. This field feeds the thesis's behaviour-model calibration.
- Reported bot values, and the effect size or separability (e.g. KS statistic, feature importance).
- Dataset: name, public yes/no, size (humans/bots), labelling method, link.
- Detector: method (rules, ML model, GNN, LLM-based), features used, performance (accuracy, F1, AUC, EER, FPR), deployment (research or production).
- Evasion insight: humanisation technique tested; which features remained discriminative; reported detection of evasive bots.
- Lifecycle relevance: account creation, warm-up, active, suspended/banned, and any enforcement signal.
- Quality score (Q1–Q9 or QA-G), extractor initials, notes.

### Inferences
- The "reported human values" field is the most valuable for the thesis because it supports parameterising behaviour models. Extract them in a separate sheet with units.
- Use two screeners, or one screener plus a 10–20% re-screen by a supervisor or colleague, and report Cohen's kappa. This is a common SE-SLR practice. Kitchenham recommends multiple reviewers, but for a master's thesis a documented single-reviewer process with a validation sample is usually accepted. Confirm with your supervisor.

### Gaps
- I did not fetch the official Reddit Transparency Center (fetch blocked). Its exact URLs and current figures must be checked directly.
- No specific vendor whitepapers (Cloudflare/DataDome/Akamai) were verified in this session. They are listed as sources to search, not as citations.

## 5. Seed surveys for snowballing (verified metadata)

### Takeaway
Ten surveys cover social-bot detection, web-robot detection, behavioural biometrics, browser fingerprinting and coordinated behaviour. They form a diverse start set across venues, as Wohlin recommends. All but one were verified for authors, venue and year, and the DOI was verified where noted.

### Cited Findings
**Social-bot detection**
1. E. Ferrara, O. Varol, C. Davis, F. Menczer, A. Flammini, "The Rise of Social Bots," Communications of the ACM 59(7):96–104, July 2016. DOI 10.1145/2818717. arXiv:1407.5225. Reviews detection approaches (graph-based, crowdsourcing, feature-based, hybrid). — [ISI](https://www.isi.edu/results/publications/12737/the-rise-of-social-bots/); [BibSonomy](https://bibsonomy.org/bibtex/228a52313ead6c3b9ce73e7d14bf80255/flint63)
2. S. Cresci, "A Decade of Social Bot Detection," Communications of the ACM 63(10):72–83, 2020. DOI 10.1145/3409116. arXiv:2007.03604. Covers trends, major results and challenges of the first decade, and is the key source on the "arms race" and evolving bots. — [OpenAlex](https://api.openalex.org/works/doi:10.1145%2F3409116); [arXiv](https://arxiv.org/abs/2007.03604v2)
3. M. Orabi, D. Mouheb, Z. Al Aghbari, I. Kamel, "Detection of Bots in Social Media: A Systematic Review," Information Processing & Management 57(4):102250, 2020. DOI 10.1016/j.ipm.2020.102250. Covers 2010–2019, follows Kitchenham & Charters, and finds a Twitter and supervised-learning bias. — [British Library](https://eld.bl.uk/catalog/100149713551_0x000001); [DBLP](https://dblp1.uni-trier.de/rec/journals/ipm/OrabiMAK20.html)
4. M. Latah, "Detection of malicious social bots: A survey and a refined taxonomy," Expert Systems with Applications 151:113383, 2020. DOI 10.1016/j.eswa.2020.113383. Preprint: "The Art of Social Bots: A Review and a Refined Taxonomy," arXiv:1905.03240. — [Özyeğin repository](https://eresearch.ozyegin.edu.tr/handle/10679/7111); [arXiv](https://arxiv.org/pdf/1905.03240)
5. K. Hayawi, S. Saha, M. M. Masud, S. S. Mathew, M. Kaosar, "Social media bot detection with deep learning methods: a systematic review," Neural Computing and Applications 35(12):8903–8918, 2023. DOI 10.1007/s00521-023-08352-z. Open access. — [Springer](https://link.springer.com/10.1007/s00521-023-08352-z); [DBLP](https://dblp.org/rec/journals/nca/HayawiSMMK23)
6. (optional) S. Aljabri et al., "Machine learning-based social media bot detection: a comprehensive literature review," Social Network Analysis and Mining, 2023. DOI 10.1007/s13278-022-01020-5. The first author's full name and the volume were not verified. — [Springer Professional listing](https://www.springerprofessional.de/en/machine-learning-based-social-media-bot-detection-a-comprehensiv/23894642)

**Coordinated behaviour**
7. L. Mannocci et al., "Detection and Characterization of Coordinated Online Behavior: A Survey," arXiv:2408.01257 (Aug 2024). Reviews 84 papers from 2014–2024 and frames coordination along authenticity, harmfulness, orchestration and time-variance. Peer-reviewed venue NOT verified (flag). — [arXiv](https://arxiv.org/abs/2408.01257)

**Web-robot detection**
8. D. Doran, S. S. Gokhale, "Web robot detection techniques: overview and limitations," Data Mining and Knowledge Discovery 22(1–2):183–210, 2011. DOI 10.1007/s10618-010-0180-z. Classifies detection into four categories by detection philosophy and argues no single technique works well in practice. — [Wright State CORE Scholar](https://corescholar.libraries.wright.edu/cse/251); [DBLP](https://dblp.uni-trier.de/rec/journals/datamine/DoranG11.html)
9. (optional, recent) Llamas et al., "Balancing Security and Privacy: Web Bot Detection, Privacy Challenges, and Regulatory Compliance under the GDPR and AI Act." Gives a data-driven taxonomy of web-bot detection and evasion. Venue, year (around 2025) and authors not verified. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11962364/)

**Behavioural biometrics**
10. S. Khan, C. Devlen, M. Manno, D. Hou, "Mouse Dynamics Behavioral Biometrics: A Survey," ACM Computing Surveys 56(6), 2024. DOI 10.1145/3640311. arXiv:2208.09061. Covers literature from 1897 to 2023, raw-attribute taxonomies, features, public datasets and algorithms. — [NSF PAR](https://par.nsf.gov/biblio/10519795); [arXiv](https://arxiv.org/abs/2208.09061v1)
11. P. S. Teh, A. B. J. Teoh, S. Yue, "A Survey of Keystroke Dynamics Biometrics," The Scientific World Journal, 2013 (Hindawi, 24 pp.). Article number and DOI not verified. — [DOAJ-indexed record](https://library.kab.ac.ug/Record/doaj-art-b2efe8e740eb4855a930d80d5a19c546)
12. S. P. Banerjee, D. L. Woodard, "Biometric Authentication and Identification Using Keystroke Dynamics: A Survey," Journal of Pattern Recognition Research 7:116–139, 2012. — [CAS library record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........2ba9a6fbc35c1235d1471e24b3fc089a)

**Browser fingerprinting**
13. P. Laperdrix, N. Bielova, B. Baudry, G. Avoine, "Browser Fingerprinting: A Survey," ACM Transactions on the Web 14(2): Article 8, 1–33, 2020. arXiv:1905.01051. DBLP confirms the volume, issue and article number. DOI 10.1145/3386040 is from memory and was not shown in any source; verify it. — [DBLP](https://dblp.dagstuhl.de/rec/journals/tweb/LaperdrixBBA20.html); [HAL](https://hal.archives-ouvertes.fr/hal-02864872)

**Key bridging primary study (also a good start-set member)**
14. C. Iliou, T. Kostoulas, T. Tsikrika, V. Katos, S. Vrochidis, I. Kompatsiaris, "Detection of Advanced Web Bots by Combining Web Logs with Mouse Behavioural Biometrics," Digital Threats: Research and Practice 2(3): Article 24, 2021. DOI 10.1145/3447815. Open access, with a public dataset of humans, moderate bots and advanced bots. — [Bournemouth eprint](https://eprints.bournemouth.ac.uk/36055/); [dataset](https://bordar.bournemouth.ac.uk/272/)

### Inferences
- Minimal start set covering all layers: #2 Cresci, #3 Orabi, #7 Mannocci, #8 Doran & Gokhale, #10 Khan et al., #13 Laperdrix et al., #14 Iliou et al. Expand with the others in the first iteration.
- Known gaps in the start set are Reddit-specific and LLM-era bots (2023–2026). Run forward snowballing on Cresci 2020 and Hayawi 2023 and filter for "Reddit" and "LLM" to reach them.

### Gaps (UNVERIFIED citations, recalled from memory; check before use)
- Laperdrix et al. TWEB DOI 10.1145/3386040: likely correct but not confirmed in any source seen.
- Varol, Ferrara, Davis, Menczer, Flammini, "Online Human-Bot Interactions: Detection, Estimation, and Characterization," ICWSM 2017 (Botometer). Primary study, not a survey.
- Cresci et al., "The Paradigm-Shift of Social Spambots," WWW 2017 Companion. Primary study.
- Vastel, Rudametkin, Rouvoy, Blanc, "FP-Crawlers: Studying the Resilience of Browser Fingerprinting to Block Crawlers," MADWeb@NDSS 2020.
- de-Lima-Santos & Ceron (2023), systematic review on coordinated behaviour. Only seen via a secondary summary; exact title and venue not verified. — [MediaWell (via search summary)](https://mediawell.ssrc.org/?p=517091)
- Chissingui et al. (2022), "Bot detection algorithms: a systematic literature review," Revista Cubana de Ciencias Informáticas 16(4). Seen only via a search summary. It is a low-impact venue but useful as a taxonomy aggregator.

## 6. How to report the SLR (PRISMA flow, tools)

### Takeaway
Report with the PRISMA 2020 checklist and its "new review with databases, registers and other sources" flow diagram, the PRISMA-S search log, and a supplementary spreadsheet of extracted data. Use Zotero for references and deduplication, and Rayyan or Parsifal for screening.

### Cited Findings
- The PRISMA 2020 flow diagrams were revised for original and updated reviews and are part of the statement's 27-item checklist package. — [White Rose eprint](https://eprints.whiterose.ac.uk/173303)
- PRISMA-S's 16 items make the search component reproducible. — [DOAJ](https://doaj.org/article/e08dfa358f564d67a4e13a1e86c69662)
- Kitchenham's reporting phase expects a flow diagram with counts at each stage and evidence tables per study. — [study note](https://pumacp.github.io/puma-vault/20---Literature/20.1-Papers/Research-Methods/LN-Kitchenham-2007-SLR)

### Inferences (practical reporting recipe)
- Flow-diagram boxes to fill:
  - Identification: records per database (IEEE n, ACM n, Scopus n, WoS n, arXiv n) and per other method (snowballing B/F per iteration, hand-search, grey literature).
  - Duplicates removed.
  - Records screened by title/abstract, and records excluded.
  - Reports sought for retrieval, and reports not retrieved.
  - Reports assessed in full text, with exclusion counts per EC code.
  - Studies included, split into peer-reviewed and GL, with counts per layer.
- Tooling:
  - Zotero: collections per source and snowball iteration, with tags for IC/EC codes and layers. The Better BibTeX plugin exports citation keys for LaTeX.
  - Rayyan (free, web-based): blind dual screening with conflict resolution.
  - Parsifal (parsif.al): built for SE SLRs following Kitchenham, with PICOC, a search-string builder, quality-assessment checklists and an extraction form.
  - A shared spreadsheet (or the thesis repo's docs/) for the extraction form and the human-values sheet.
- Register the protocol and freeze it before screening. For example, commit this file with a date and tag in the thesis git repository, or post it on OSF. Then report deviations from the protocol in the thesis, as PRISMA 2020 asks for registration and protocol information.
- Report inter-rater agreement (kappa) on the validation sample, and the number of snowballing iterations until saturation.

### Gaps
- Rayyan reference (Ouzzani, Hammady, Fedorowicz, Elmagarmid, "Rayyan—a web and mobile app for systematic reviews," Systematic Reviews 5:210, 2016, DOI 10.1186/s13643-016-0384-4) is UNVERIFIED (from memory).
- Parsifal's feature list is from memory and was not verified in this session. Check parsif.al before describing it in the thesis.
- The exact PRISMA 2020 checklist item numbers for registration and protocol (item 24) were not re-verified. Check them against the BMJ paper.
