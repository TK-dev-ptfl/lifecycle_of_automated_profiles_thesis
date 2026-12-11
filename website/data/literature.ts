// Vygenerované skriptom website/scripts/bib2ts.py z website/public/bib/literatura.bib. Neupravovať ručne.

export type BibEntry = { key: string; n: number | null; authors: string; year: string; title: string; venue: string; note: string; details: string; url: string };
export type BibGroup = { id: string; title: string; items: BibEntry[] };

export const literature: BibGroup[] = [
  {
    "id": "A",
    "title": "Prieskum literatúry a súčasný stav problematiky",
    "items": [
      {
        "key": "nwala2023bloc",
        "n": 4,
        "authors": "Isuru Ariyarathne et al.",
        "year": "2026",
        "title": "Behavior Change as a Signal for Identifying Social Media Manipulation",
        "venue": "arXiv preprint arXiv:2603.03128",
        "note": "Prijaté na ACM Web Science Conference 2026",
        "details": "",
        "url": "https://arxiv.org/abs/2603.03128"
      },
      {
        "key": "jarad2026tls",
        "n": 8,
        "authors": "Ghalia Jarad a Kemal Bıçakçı",
        "year": "2026",
        "title": "When Handshakes Tell the Truth: Detecting Web Bad Bots via TLS Fingerprints",
        "venue": "arXiv preprint arXiv:2602.09606",
        "note": "",
        "details": "",
        "url": "https://arxiv.org/abs/2602.09606"
      },
      {
        "key": "venugopalan2024fpinconsistent",
        "n": 9,
        "authors": "Hari Venugopalan et al.",
        "year": "2025",
        "title": "FP-Inconsistent: Measurement and Analysis of Fingerprint Inconsistencies in Evasive Bot Traffic",
        "venue": "arXiv preprint arXiv:2406.07647",
        "note": "",
        "details": "",
        "url": "https://arxiv.org/abs/2406.07647"
      },
      {
        "key": "nilforushan2026darkagent",
        "n": null,
        "authors": "Parsa Nilforushan et al.",
        "year": "2026",
        "title": "Are Web Agents Still Detectable? Stress-Testing Bot Defenses with Coordinated Evasion",
        "venue": "arXiv preprint arXiv:2611.31962",
        "note": "",
        "details": "",
        "url": "https://arxiv.org/abs/2611.31962"
      },
      {
        "key": "dealcala2023becaptchatype",
        "n": null,
        "authors": "Daniel DeAlcala et al.",
        "year": "2023",
        "title": "BeCAPTCHA-Type: Biometric Keystroke Data Generation for Improved Bot Detection",
        "venue": "Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition Workshops (CVPRW)",
        "note": "",
        "details": "",
        "url": "https://arxiv.org/abs/2207.13394"
      },
      {
        "key": "khan2024mousesurvey",
        "n": null,
        "authors": "Simon Khan et al.",
        "year": "2024",
        "title": "Mouse Dynamics Behavioral Biometrics: A Survey",
        "venue": "ACM Computing Surveys",
        "note": "",
        "details": "56(6), s. 1–33",
        "url": "https://doi.org/10.1145/3640311"
      }
    ]
  },
  {
    "id": "B",
    "title": "Práce použité na citáciu údajov a tvrdení",
    "items": [
      {
        "key": "varol2017humanbots",
        "n": 1,
        "authors": "Onur Varol et al.",
        "year": "2017",
        "title": "Online Human-Bot Interactions: Detection, Estimation, and Characterization",
        "venue": "Proceedings of the International AAAI Conference on Web and Social Media (ICWSM)",
        "note": "",
        "details": "11(1), s. 280–289",
        "url": "https://doi.org/10.1609/icwsm.v11i1.14871"
      },
      {
        "key": "rossetti2023bots",
        "n": 2,
        "authors": "Michael Rossetti a Tauhid Zaman",
        "year": "2023",
        "title": "Bots, Disinformation, and the First Impeachment of U.S. President Donald Trump",
        "venue": "PLOS ONE",
        "note": "",
        "details": "18(5), s. e0283971",
        "url": "https://doi.org/10.1371/journal.pone.0283971"
      },
      {
        "key": "feng2024llmbots",
        "n": 3,
        "authors": "Shangbin Feng et al.",
        "year": "2024",
        "title": "What Does the Bot Say? Opportunities and Risks of Large Language Models in Social Media Bot Detection",
        "venue": "Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)",
        "note": "",
        "details": "s. 3580–3601",
        "url": "https://doi.org/10.18653/v1/2024.acl-long.196"
      },
      {
        "key": "hao2024undbot",
        "n": 5,
        "authors": "Hao Peng et al.",
        "year": "2024",
        "title": "Unsupervised Social Bot Detection via Structural Information Theory",
        "venue": "ACM Transactions on Information Systems",
        "note": "",
        "details": "42(6), s. 148:1–148:42",
        "url": "https://doi.org/10.1145/3660522"
      },
      {
        "key": "reddit2023sec",
        "n": 6,
        "authors": "Reddit, Inc.",
        "year": "2024",
        "title": "Response to SEC Staff Letter dated February 16, 2024: Amendment No. 9 to Draft Registration Statement on Form S-1 (CORRESP, February 22, 2024)",
        "venue": "U.S. Securities and Exchange Commission, EDGAR",
        "note": "",
        "details": "",
        "url": "https://www.sec.gov/Archives/edgar/data/1713445/000162828024006299/filename1.htm"
      },
      {
        "key": "radivojevic2024llms",
        "n": 7,
        "authors": "Kristina Radivojevic, Nicholas Clark a Paul Brenner",
        "year": "2024",
        "title": "LLMs Among Us: Generative AI Participating in Digital Discourse",
        "venue": "arXiv preprint arXiv:2402.07940",
        "note": "",
        "details": "",
        "url": "https://arxiv.org/abs/2402.07940"
      },
      {
        "key": "le2022socialbots",
        "n": 10,
        "authors": "Thai Le, Long Tran-Thanh a Dongwon Lee",
        "year": "2022",
        "title": "Socialbots on Fire: Modeling Adversarial Behaviors of Socialbots via Multi-Agent Hierarchical Reinforcement Learning",
        "venue": "Proceedings of the ACM Web Conference 2022 (WWW '22)",
        "note": "",
        "details": "s. 545–554",
        "url": "https://doi.org/10.1145/3485447.3512215"
      },
      {
        "key": "gdpr_botdetection",
        "n": 11,
        "authors": "Javier Martínez Llamas et al.",
        "year": "2025",
        "title": "Balancing Security and Privacy: Web Bot Detection, Privacy Challenges, and Regulatory Compliance under the GDPR and AI Act",
        "venue": "Open Research Europe",
        "note": "",
        "details": "5, s. 76",
        "url": "https://doi.org/10.12688/openreseurope.19347.1"
      },
      {
        "key": "antal2021sapimouse",
        "n": 12,
        "authors": "Margit Antal, Norbert Fejér a Krisztián Buza",
        "year": "2021",
        "title": "SapiMouse: Mouse Dynamics-based User Authentication Using Deep Feature Learning",
        "venue": "2021 IEEE 15th International Symposium on Applied Computational Intelligence and Informatics (SACI)",
        "note": "",
        "details": "s. 61–66",
        "url": "https://doi.org/10.1109/SACI51354.2021.9465583"
      },
      {
        "key": "breiman2001rf",
        "n": 13,
        "authors": "Leo Breiman",
        "year": "2001",
        "title": "Random Forests",
        "venue": "Machine Learning",
        "note": "",
        "details": "45(1), s. 5–32",
        "url": "https://doi.org/10.1023/A:1010933404324"
      },
      {
        "key": "iliou2021webbots",
        "n": 14,
        "authors": "Christos Iliou et al.",
        "year": "2021",
        "title": "Detection of Advanced Web Bots by Combining Web Logs with Mouse Behavioural Biometrics",
        "venue": "Digital Threats: Research and Practice",
        "note": "",
        "details": "2(3), s. 24:1–24:26",
        "url": "https://doi.org/10.1145/3447815"
      },
      {
        "key": "acien2022becaptcha",
        "n": 15,
        "authors": "Alejandro Acien et al.",
        "year": "2022",
        "title": "BeCAPTCHA-Mouse: Synthetic Mouse Trajectories and Improved Bot Detection",
        "venue": "Pattern Recognition",
        "note": "",
        "details": "127, s. 108643",
        "url": "https://doi.org/10.1016/j.patcog.2022.108643"
      },
      {
        "key": "killourhy2009keystroke",
        "n": 19,
        "authors": "Kevin S. Killourhy a Roy A. Maxion",
        "year": "2009",
        "title": "Comparing Anomaly-Detection Algorithms for Keystroke Dynamics",
        "venue": "2009 IEEE/IFIP International Conference on Dependable Systems & Networks (DSN)",
        "note": "",
        "details": "s. 125–134",
        "url": "https://doi.org/10.1109/DSN.2009.5270346"
      },
      {
        "key": "dhakal2018typing",
        "n": 20,
        "authors": "Vivek Dhakal et al.",
        "year": "2018",
        "title": "Observations on Typing from 136 Million Keystrokes",
        "venue": "Proceedings of the 2018 CHI Conference on Human Factors in Computing Systems (CHI '18)",
        "note": "",
        "details": "s. 646:1–646:12",
        "url": "https://doi.org/10.1145/3173574.3174220"
      },
      {
        "key": "laperdrix2020survey",
        "n": 25,
        "authors": "Pierre Laperdrix et al.",
        "year": "2020",
        "title": "Browser Fingerprinting: A Survey",
        "venue": "ACM Transactions on the Web",
        "note": "",
        "details": "14(2), s. 8:1–8:33",
        "url": "https://doi.org/10.1145/3386040"
      },
      {
        "key": "hays2023simplistic",
        "n": 26,
        "authors": "Chris Hays et al.",
        "year": "2023",
        "title": "Simplistic Collection and Labeling Practices Limit the Utility of Benchmark Datasets for Twitter Bot Detection",
        "venue": "Proceedings of the ACM Web Conference 2023 (WWW '23)",
        "note": "",
        "details": "s. 3660–3669",
        "url": "https://doi.org/10.1145/3543507.3583214"
      },
      {
        "key": "hanley1982auc",
        "n": 27,
        "authors": "James A. Hanley a Barbara J. McNeil",
        "year": "1982",
        "title": "The Meaning and Use of the Area under a Receiver Operating Characteristic (ROC) Curve",
        "venue": "Radiology",
        "note": "",
        "details": "143(1), s. 29–36",
        "url": "https://doi.org/10.1148/radiology.143.1.7063747"
      },
      {
        "key": "fitts1954information",
        "n": 28,
        "authors": "Paul M. Fitts",
        "year": "1954",
        "title": "The Information Capacity of the Human Motor System in Controlling the Amplitude of Movement",
        "venue": "Journal of Experimental Psychology",
        "note": "",
        "details": "47(6), s. 381–391",
        "url": "https://doi.org/10.1037/h0055392"
      },
      {
        "key": "flash1985coordination",
        "n": 29,
        "authors": "Tamar Flash a Neville Hogan",
        "year": "1985",
        "title": "The Coordination of Arm Movements: An Experimentally Confirmed Mathematical Model",
        "venue": "Journal of Neuroscience",
        "note": "",
        "details": "5(7), s. 1688–1703",
        "url": "https://doi.org/10.1523/JNEUROSCI.05-07-01688.1985"
      },
      {
        "key": "plamondon1995kinematic",
        "n": 30,
        "authors": "Réjean Plamondon",
        "year": "1995",
        "title": "A Kinematic Theory of Rapid Human Movements. Part I: Movement Representation and Generation",
        "venue": "Biological Cybernetics",
        "note": "",
        "details": "72(4), s. 295–307",
        "url": "https://doi.org/10.1007/BF00202785"
      },
      {
        "key": "phillips2000mouse",
        "n": 31,
        "authors": "James G. Phillips a Thomas J. Triggs",
        "year": "2000",
        "title": "Cursor Control Device Characteristics",
        "venue": "Australasian Journal of Information Systems",
        "note": "",
        "details": "7(2), s. 115–120",
        "url": "https://doi.org/10.3127/ajis.v7i2.269"
      }
    ]
  },
  {
    "id": "C",
    "title": "Knižnice a nástroje",
    "items": [
      {
        "key": "google_recaptcha_v3",
        "n": 16,
        "authors": "Google",
        "year": "2026",
        "title": "reCAPTCHA v3 Documentation",
        "venue": "",
        "note": "",
        "details": "",
        "url": "https://developers.google.com/recaptcha/docs/v3"
      },
      {
        "key": "creepjs",
        "n": 17,
        "authors": "Abraham Juliot",
        "year": "2026",
        "title": "CreepJS",
        "venue": "commit 10aa6724",
        "note": "",
        "details": "",
        "url": "https://github.com/abrahamjuliot/creepjs"
      },
      {
        "key": "fingerprintjs_botd",
        "n": 18,
        "authors": "FingerprintJS",
        "year": "2026",
        "title": "BotD: Bot Detection Library, version 2.0.0",
        "venue": "",
        "note": "",
        "details": "",
        "url": "https://github.com/fingerprintjs/BotD"
      },
      {
        "key": "playwright",
        "n": 21,
        "authors": "Microsoft",
        "year": "2026",
        "title": "Playwright for Python, version 1.62",
        "venue": "",
        "note": "",
        "details": "",
        "url": "https://playwright.dev/python/"
      },
      {
        "key": "pedregosa2011sklearn",
        "n": 22,
        "authors": "Fabian Pedregosa et al.",
        "year": "2011",
        "title": "Scikit-learn: Machine Learning in Python",
        "venue": "Journal of Machine Learning Research",
        "note": "",
        "details": "12(85), s. 2825–2830",
        "url": "https://jmlr.org/papers/v12/pedregosa11a.html"
      },
      {
        "key": "rebrowser_botdetector",
        "n": 23,
        "authors": "rebrowser",
        "year": "2026",
        "title": "rebrowser-bot-detector",
        "venue": "",
        "note": "",
        "details": "",
        "url": "https://github.com/rebrowser/rebrowser-bot-detector"
      },
      {
        "key": "ip_api",
        "n": 24,
        "authors": "ip-api.com",
        "year": "2026",
        "title": "IP Geolocation API, free endpoint (non-commercial use)",
        "venue": "",
        "note": "",
        "details": "",
        "url": "https://ip-api.com/docs"
      }
    ]
  }
];
