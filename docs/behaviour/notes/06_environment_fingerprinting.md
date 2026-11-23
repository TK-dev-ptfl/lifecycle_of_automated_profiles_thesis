# Environment-level bot detection: browser fingerprinting, automation-framework detection, IP/proxy reputation

Researcher notes, compiled 2026-11-16. Verification legend: **[V]** = author/venue confirmed from a publisher, DBLP or author page during this session; **[V-partial]** = confirmed from secondary index or abstract only; **[UNVERIFIED]** = from prior knowledge, not checked this session (listed in Gaps, not used as evidence). Vendor and blog material is marked **(grey literature)**.

Corrections to the assignment brief, found while verifying:
- "Web Runner 2049" (Azad et al.) is **DIMVA 2020** (LNCS 12223, pp. 135–159, doi:10.1007/978-3-030-52683-2_7), **not USENIX Security**.
- "I'm Not a Human: Breaking the Google reCAPTCHA" (Sivakorn, Polakis, Keromytis) is a **Black Hat Asia 2016** paper. The EuroS&P 2016 paper by the same authors is "I Am Robot: (Deep) Learning to Break Semantic Image CAPTCHAs" (doi:10.1109/EuroSP.2016.37).
- FP-Stalker (Vastel et al. 2018) appeared at **IEEE S&P 2018**, not USENIX Security, from prior knowledge [UNVERIFIED]. FP-Scanner is the USENIX Security 2018 paper.

---

## 1. Browser fingerprinting: which signals are collected, and how identifying are they?

### Takeaway
A fingerprint is many weakly identifying attributes (UA, screen, fonts, canvas, WebGL, audio, timezone, language, hardware concurrency, plugins) plus network-layer TLS/HTTP fingerprints. Uniqueness estimates have dropped over time, from more than 80% in early opt-in studies to 33.6% on a 2M general-audience sample. Anti-fraud and bot detection, not ad tracking, is now the main use of these techniques. Hardware-level GPU fingerprints such as DrawnApart can tell apart devices that are otherwise identical.

### Cited Findings
- **Gómez-Boix, Laperdrix & Baudry, "Hiding in the Crowd", WWW 2018, pp. 309–318, doi:10.1145/3178876.3186097 [V].** The study covers 2,067,942 fingerprints from a top-15 French website. Only 33.6% were unique, compared with more than 80% in earlier studies. Mobile fingerprints were 18.5% unique, against 81% in AmIUnique (Laperdrix et al. 2016). Non-unique fingerprints are fragile: if one feature changes, the fingerprint is likely to become unique. — [DBLP](https://dblp.uni-trier.de/rec/conf/www/Gomez-BoixLB18.html); [paper PDF](https://www.doc.ic.ac.uk/~maffeis/331/docs/EffectivenessOfFingerprinting.pdf)
- **Englehardt & Narayanan, "Online Tracking: A 1-million-site Measurement and Analysis", ACM CCS 2016, doi:10.1145/2976749.2978313 [V].** Canvas fingerprinting appeared on 14,371 sites (about 1.5% of the top 1M), from about 400 script domains. The authors note that canvas use "has shifted from behavioral tracking to fraud detection". The paper was the first to measure AudioContext fingerprinting: an oscillator signal is hashed into an identifier, in two AudioNode configurations. It also first measured canvas-font enumeration and WebRTC local-IP discovery. — [Princeton PDF](https://www.cs.princeton.edu/~arvindn/publications/OpenWPM_1_million_site_tracking_measurement.pdf); [Princeton record](https://collaborate.princeton.edu/en/publications/online-tracking-a-1-million-site-measurement-and-analysis/)
- **Laor, Mehanna, Durey, Dyadyuk, Laperdrix, Maurice, Oren, Rouvoy, Rudametkin, Yarom, "DrawnApart", NDSS 2022 [V-partial] (arXiv:2201.09956).** The method times WebGL rendering tasks that target individual GPU execution units. The result separates devices that are identical in hardware and software (Intel, Apple, Nvidia, Samsung), and adding it raised median tracking duration by up to 66.66%. An extended version (TOPS) also checks the claimed GPU renderer string, so it can detect spoofing. — [NDSS page](https://ndss-symposium.org/ndss-paper/drawnapart-a-deep-learning-enhanced-gpu-fingerprinting-technique); [arXiv](https://www.arxiv.org/abs/2201.09956); [TOPS version](https://orenlab.cis.bgu.ac.il/p/DrawnApart-TOPS)
- **TLS fingerprints (grey literature / standards practice).** JA3 hashes the ClientHello fields in the order they appear. Chrome started randomising extension order to reduce fingerprinting surface, which made JA3 unstable. JA4 (FoxIO, 2023, by JA3 author John Althouse) sorts extensions before hashing and outputs a readable string. JA4 itself is BSD-3, while the other JA4+ methods (JA4H for HTTP, JA4T for TCP, JA4L for latency, and so on) use the FoxIO License 1.1. — [Scrapfly JA3/JA4 guide (grey)](https://scrapfly.io/blog/posts/ja3-ja4-tls-fingerprinting-guide-to-detection-and-evasion); [Zeek package listing for JA4+](https://packages.bro.org/packages/view/65d88958-d5f0-11ee-8674-0a598146b5c6)
- **Cloudflare (vendor docs, grey).** Cloudflare exposes JA3/JA4 fingerprints to customers for bot rules. Its docs describe them as a way to profile specific SSL/TLS clients across different destination IPs, ports and X.509 certificates. — [Cloudflare docs: JA3/JA4 fingerprint](https://developers.cloudflare.com/bots/concepts/ja3-ja4-fingerprint/)
- Vendor sources describe TLS fingerprinting as one input to a layered model, not a verdict on its own. A real browser's JA4 changes about once a year when its TLS library updates. — [Scrapfly (grey)](https://scrapfly.io/blog/posts/ja3-ja4-tls-fingerprinting-guide-to-detection-and-evasion)

### Inferences
- For a persona system, the TLS/HTTP/2 fingerprint has to match the claimed browser and version. A real Chromium binary gives a matching fingerprint for free. An HTTP library behind a spoofed UA gives a mismatch that is visible before any JavaScript runs.
- Uniqueness falls in large general populations (Gómez-Boix). For bots this means a common, internally consistent configuration blends in better than a randomised one, because randomised values tend to be unique and implausible.
- GPU timing fingerprints (DrawnApart) can link personas that share one physical GPU, whatever WebGL vendor/renderer strings are spoofed. This is a host-level leak.

### Gaps
- I could not fetch the primary texts of the foundational papers. Their citations below come from prior knowledge and need checking before the thesis cites them:
  - Eckersley, "How Unique Is Your Web Browser?", PETS 2010, LNCS 6205: 470,161 fingerprints, 83.6% unique, 94.2% unique with Flash/Java [UNVERIFIED]
  - Laperdrix, Rudametkin, Baudry, "Beauty and the Beast: Diverting modern web browsers to build unique browser fingerprints", IEEE S&P 2016: AmIUnique, about 118,934 fingerprints, 89.4% unique, 81% mobile [UNVERIFIED, though the 81% mobile figure is corroborated by Gómez-Boix above]
  - Mowery & Shacham, "Pixel Perfect: Fingerprinting Canvas in HTML5", W2SP 2012 [UNVERIFIED]
  - Laperdrix, Bielova, Baudry, Avoine, "Browser Fingerprinting: A Survey", ACM TWEB 14(2), 2020, doi:10.1145/3386040 [UNVERIFIED]
  - Vastel, Laperdrix, Rudametkin, Rouvoy, "FP-STALKER: Tracking Browser Fingerprint Evolutions", IEEE S&P 2018 [UNVERIFIED]
- I did not retrieve the AudioContext prevalence numbers from Englehardt & Narayanan; the paper describes the use as rare.
- I found no peer-reviewed paper on HTTP/2 fingerprinting (SETTINGS frame, WINDOW_UPDATE, pseudo-header order) this session. The likely source is the Akamai white paper by Shuster, "Passive Fingerprinting of HTTP/2 Clients" (Black Hat EU 2017) [UNVERIFIED].
- I found no peer-reviewed paper on font fingerprinting this session (candidates: Fifield & Egelman, FC 2015, on font metrics [UNVERIFIED]).

---

## 2. How do detectors identify automation frameworks (Selenium, Puppeteer, Playwright, headless Chrome)?

### Takeaway
The academic work agrees on three points. Automation frameworks have distinctive fingerprint surfaces. Fingerprinting blocks naive crawlers quickly. Fingerprinting alone fails against an adversary who knows which attributes are collected. Detection is moving from static JS properties (navigator.webdriver, headless UA) towards protocol side-channels (CDP Runtime.enable) and cross-layer consistency. Some of those side-channels are being closed by browser vendors: the V8 error-preview CDP trick stopped working in May 2025.

### Cited Findings
- **Jonker, Krumnow & Vlot, "Fingerprint surface-based detection of web bot detectors", ESORICS 2019, LNCS 11736, pp. 586–605, doi:10.1007/978-3-030-29962-0_28 [V].** The authors define the "fingerprint surface" of a bot: the attributes that differ from regular browsers. They characterise 14 web bots and frameworks, most of which are uniquely identifiable with well-known fingerprinting techniques. A scan of the Alexa Top 1M found that 12.8% of sites show signs of bot detection. — [OU research portal](https://research.ou.nl/en/publications/fingerprint-surface-based-detection-of-web-bot-detectors/); [PDF](https://cs.ou.nl/members/hugo/papers/ESORICS19.pdf); [project page](https://bkrumnow.github.io/fpbotdetection)
- Follow-up work by Krumnow, Jonker & Karsch finds that OpenWPM, the research crawler, is itself detected on about 14% of front pages. — [arXiv 2205.08890](https://arxiv.org/pdf/2205.08890)
- **Vastel, Rudametkin, Rouvoy & Blanc, "FP-Crawlers: Studying the Resilience of Browser Fingerprinting to Block Crawlers", MADWeb'20 (NDSS 2020 workshop) [V].** A crawl of the Alexa top 10K found 291 sites that block crawlers. The authors reverse-engineered the crawler-detection checks used by the major fingerprinters. Fingerprinting is effective and fast against crawlers but "can be bypassed with little effort by an adversary with knowledge on the fingerprints collected." — [NDSS PDF](https://ndss-symposium.org/wp-content/uploads/2020/02/23010.pdf); [HAL](https://hal.archives-ouvertes.fr/hal-02441653v1)
- **Azad, Starov, Laperdrix & Nikiforakis, "Web Runner 2049: Evaluating Third-Party Anti-bot Services", DIMVA 2020 [V].** The paper is the first analysis of 15 commercial anti-bot services, covering their client-side JS and their resistance to scraping, credential brute-forcing and account hijacking. A later study reports that 14 of the 15 used fingerprinting. The authors conclude that "the majority of protected websites are prone to bot attacks and the existing anti-bot solutions cannot substantially limit the ability of determined attackers." — [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC7338186); [HAL](https://hal.archives-ouvertes.fr/hal-02612454)
- **Venugopalan, Munir, Ahmed, Wang, King & Shafiq (UC Davis), "FP-Inconsistent: Measurement and Analysis of Fingerprint Inconsistencies in Evasive Bot Traffic", arXiv:2406.07647 (v3, 21 Sep 2025; earlier title "...Detecting Evasive Bots using Browser Fingerprint Inconsistencies") [V-partial: preprint, no venue on arXiv page].** The authors ran a honey site protected by DataDome and BotD and bought traffic from 20 commercial bot services sold as "realistic and undetectable". Before their rules, DataDome detected 55.44% and BotD 47.07% (Section 5 figures). The inconsistency rules raised detection to 76.88% and 70.86%, which cuts evasion by 48.11% (DataDome) and 44.95% (BotD). True-negative rate on real users was 96.84%. 82.54% of bot requests came from ASNs on flagged lists. The authors argue that evasion tends to create new inconsistencies. **Internal inconsistency in the paper:** the abstract swaps the DataDome and BotD evasion percentages compared with Section 5. — [arXiv v3 HTML](https://arxiv.org/html/2406.07647v3); [arXiv PDF](https://arxiv.org/pdf/2406.07647)
- **Fayolle, Bouhenniche, Pélissier, Laperdrix, Maurice & Rudametkin, "On the Internet, Nobody Knows You're an LLM Bot: Unmasking Web Agents with Multi-Layer Fingerprinting", arXiv:2606.30119, June 2026 [V-partial: preprint].** Six LLM-based web agents visited honeysites protected by robots.txt, CAPTCHAs, proof-of-work and Cloudflare's free tier. Some agents bypassed all the protections. All six could still be told apart from humans and from each other using combined network, HTTP and browser fingerprints. **Stealth and anti-detection techniques often made the agents more detectable, not less.** — [arXiv](https://arxiv.org/abs/2606.30119)
- **CDP "Runtime.enable" leak (grey literature).** Puppeteer, Playwright and similar tools call the CDP `Runtime.enable` method by default. The classic detection logs an `Error` with a custom `stack` getter through `console.debug`. When the Runtime domain is enabled, Chrome serialises the object over CDP, which calls the getter and reveals the automation even if `navigator.webdriver` is hidden and the UA is spoofed. — [Castle blog, A. Vastel, 28 Aug 2025 (grey)](https://blog.castle.io/why-a-classic-cdp-bot-detection-signal-suddenly-stopped-working-and-nobody-noticed/)
- **The leak is now closed in V8 (grey literature).** Two V8 commits, "Avoid error side effects in DevTools" (7 May 2025) and "Apply getter guard throughout error preview" (9 May 2025), stopped error previews from running user-defined getters, so this signal no longer works. Castle says it still detects CDP automation through other JS signals, "red pills" for VMs, headless browsers and fake hardware, proxy detection, and time-series analysis. — [Castle blog (grey)](https://blog.castle.io/why-a-classic-cdp-bot-detection-signal-suddenly-stopped-working-and-nobody-noticed/); see also [DataDome threat research (grey)](https://datadome.co/threat-research/how-browser-vendors-are-quietly-making-automation-harder-to-detect/)
- **Evasion tooling (grey).** rebrowser-patches and Patchright patch Puppeteer and Playwright at source level to avoid the automatic `Runtime.enable` (Chrome only). Sources argue that in-page JS stealth patches (puppeteer-extra-plugin-stealth) cannot close protocol-level leaks. CDP-specific vectors do not apply to WebDriver BiDi sessions. — [rebrowser-patches mirror](https://uithub.com/rebrowser/rebrowser-patches); [Obsidian wiki on CDP detection (grey)](https://publish.obsidian.md/twsc-public/Web+Scraping/Wiki/concepts/cdp-detection)

### Inferences
- Across FP-Scanner, FP-Inconsistent and the 2026 LLM-agent paper, the same pattern holds. Spoofing attributes one by one, which is what stealth plugins do, tends to raise detectability, because each change creates a cross-attribute or cross-layer contradiction. Running an unmodified, headed, real-browser profile with automation hidden at the protocol layer is the more defensible design.
- Static automation tells (`navigator.webdriver`, `HeadlessChrome` in the UA, missing plugins or chrome.runtime) are now baseline checks. New Chrome headless mode reduces many of them, but I found no peer-reviewed confirmation of that this session. Protocol side-channels are an arms race that browser vendors partly decide (the V8 change in May 2025).

### Gaps
- I did not verify these this session:
  - Li, Azad, Rahmati & Nikiforakis, "Good Bot, Bad Bot: Characterizing Automated Browsing Activity", IEEE S&P 2021 (honeysite study of bot fingerprints and behaviour) [UNVERIFIED]
  - Iliou et al., "Detection of advanced web bots by combining web logs with mouse behavioural biometrics", ACM DTRAP 2021 [UNVERIFIED]
  - Vlot's MSc thesis (Open Universiteit, about 2018) [UNVERIFIED]
- I found no peer-reviewed 2023–2026 paper specifically on Playwright/Puppeteer stealth-plugin detection other than FP-Inconsistent and Fayolle et al. 2026. Most current knowledge is vendor blogs.
- I did not obtain primary vendor documentation (DataDome, Akamai, Kasada, HUMAN, hCaptcha) listing their collected signals. The vendors generally do not publish exhaustive lists.

---

## 3. CAPTCHA and risk scoring (reCAPTCHA v3, CAPTCHA evasion, human solve times)

### Takeaway
reCAPTCHA v3 gives an invisible 0.0–1.0 risk score per action. Google does not disclose the signals and recommends a default threshold of 0.5, tuned on the site's own traffic. Empirical work shows bots now beat humans on accuracy and speed for most CAPTCHA types. CAPTCHAs therefore act mainly as a risk-engine gate, and the environment signals in sections 1–2 and 4 matter more than the puzzle.

### Cited Findings
- **Google reCAPTCHA v3 docs (vendor, grey).** The score runs from 0.0 to 1.0: "1.0 is very likely a good interaction, 0.0 is very likely a bot". "By default, you can use a threshold of 0.5". Actions tag each execution for context-aware risk analysis. The system works "best when it has the most context about interactions with your site" and learns from production traffic. Tokens expire after 2 minutes. Recommended responses to low scores are 2FA or email verification, moderation queues and limits on friend requests. — [developers.google.com/recaptcha/docs/v3](https://developers.google.com/recaptcha/docs/v3)
- **Searles, Nakatsuka, Ozturk, Paverd, Tsudik & Enkoji, "An Empirical Study & Evaluation of Modern CAPTCHAs", USENIX Security 2023, pp. 3081–3097, arXiv:2307.12108 [V; full author list from prior knowledge].** 1,000 MTurk participants each solved 10 CAPTCHA types. Humans are slower than bots. Bots solved distorted-text CAPTCHAs with almost 100% accuracy, while humans scored 50–84% and some tests took humans up to 15 s. — [USENIX page](https://www.usenix.org/conference/usenixsecurity23/presentation/searles); [PDF](https://www.usenix.net/system/files/usenixsecurity23-searles.pdf); [TechXplore summary (press)](https://techxplore.com/news/2023-08-bots-captcha-humans.pdf)
- **Sivakorn, Polakis & Keromytis, "I'm Not a Human: Breaking the Google reCAPTCHA", Black Hat Asia 2016 [V].** The paper studied how reCAPTCHA's risk-analysis engine weighs browser and user information, including cookie and account history, and showed it could be manipulated. Human solving services averaged 22.5 s. — [Black Hat white paper](https://www.blackhat.com/docs/asia-16/materials/asia-16-Sivakorn-Im-Not-a-Human-Breaking-the-Google-reCAPTCHA-wp.pdf)
- **Same authors, "I Am Robot: (Deep) Learning to Break Semantic Image CAPTCHAs", IEEE EuroS&P 2016, doi:10.1109/EuroSP.2016.37 [V-partial].** — [Columbia PDF](https://www.cs.columbia.edu/~angelos/Papers/2016/recaptcha.pdf)

### Inferences
- Human solve times (Searles et al.) give an empirical baseline. A persona that solves challenges much faster or more consistently than the human distribution is itself anomalous.
- reCAPTCHA v3 scores depend on context and history, as Sivakorn et al. showed for cookie and account reputation. Account age and browsing history are therefore part of environment reputation.

### Gaps
- I did not retrieve Searles et al.'s per-type solve-time tables.
- I did not verify Searles, Prapty & Tsudik on reCAPTCHA v2 (NDSS 2025 / USEC) [UNVERIFIED]. The search showed a related USEC 2025 PDF but I did not open it: [usec25-21](https://ndss-symposium.org/wp-content/uploads/usec25-21.pdf).
- I found no peer-reviewed study that lists reCAPTCHA v3 input signals; Google does not publish them.

---

## 4. IP reputation and proxies (residential vs datacenter, geolocation consistency, WebRTC)

### Takeaway
Residential proxy (RESIP) networks are large, often run on compromised or PUP-infected hosts, and are heavily abused, so their addresses already carry reputation. Datacenter ASNs are flagged by list. Residential proxies can be detected through cross-layer RTT differences: about 50 ms is a common threshold. Mismatches between IP geolocation and browser timezone or language are among the most frequent tells seen on real evasive-bot traffic.

### Cited Findings
- **Mi, Feng, Liao, Liu, Wang, Qian, Li, Alrwais, Sun & Liu, "Resident Evil: Understanding Residential IP Proxy as a Dark Service", IEEE S&P 2019, pp. 1185–1201 [V].** An infiltration framework found about 6M RESIP IPs in 230+ countries and 52K+ ISPs. Cross-matching with PUP logs linked RESIP hosts to illegal promotion, fast-fluxing, phishing and malware hosting. Many proxies run on likely compromised hosts, including IoT devices. The authors also found rebranding and reselling between providers. — [IEEE Xplore](https://ieeexplore.ieee.org/document/8835239); [author page](https://cse.buffalo.edu/faculty/xmi/publication/resi_sp/); [DBLP](https://dblp1.uni-trier.de/rec/conf/sp/MiFLL0QLASL19.html)
- **Ramesh, Winter, Korman & Ensafi, "CalcuLatency: Leveraging Cross-Layer Network Latency Measurements to Detect Proxy-Enabled Abuse", USENIX Security 2024, pp. 2263–2280 [V].** Application-layer RTT (WebSocket) covers the whole path from browser to server, while network-layer RTT (TCP handshake, ICMP/0trace) only reaches the proxy. The authors flag proxying when the difference exceeds 50 ms; 98.8% of direct connections stayed below that. — [USENIX page](https://www.usenix.org/conference/usenixsecurity24/presentation/ramesh); [PDF](https://usenix.org/system/files/usenixsecurity24-ramesh.pdf)
- **Chiapponi, Dacier & Thonnard, "The Impact of the Client Environment on Residential IP Proxies Detection", IMC 2023 poster [V-partial].** A server-side TLS-minus-TCP RTT difference over 50 ms marked RESIP requests in a 4-month campaign. The poster also examines how client VPN, browser and network affect the signal. — [EURECOM PDF](https://www.eurecom.fr/publication/7445/download/sec-publi-7445_1.pdf)
- **Ali et al., "Beyond RTT", NDSS 2026 [V-partial].** Simple traffic-scheduling attacks lower the recall of RTT-based detection from 99% to much less. The authors propose correlation-based features in two tiers. — [NDSS PDF](https://www.ndss-symposium.org/wp-content/uploads/2026-f2086-paper.pdf)
- **FP-Inconsistent (see §2).** For a bot service advertising Canadian traffic, 92.44% of requests geolocated to Canada by IP but only 76.52% by timezone. For a "Europe" service the figures were 99.83% and 56%. An IP that shows a growing number of UTC offsets over time is a temporal tell. Tor Browser, which fixes its timezone to UTC, was flagged in every case. — [arXiv v3](https://arxiv.org/html/2406.07647v3)
- **Englehardt & Narayanan 2016** measured WebRTC being used to discover local IPs. This channel can expose the real address behind a proxy unless WebRTC is constrained. — [Princeton PDF](https://www.cs.princeton.edu/~arvindn/publications/OpenWPM_1_million_site_tracking_measurement.pdf)

### Inferences
- Even a residential IP is not "clean". RESIP pools are measured, resold and correlated with abuse (Mi et al.). Reputation therefore follows IP history and how many accounts are seen behind the same IP or subnet.
- Timezone, language and locale have to follow the exit IP's geolocation. This is cheap to get right and is one of the most common real-world failures (FP-Inconsistent).
- RTT-based detection can unmask a proxy even when the browser environment is perfect. The persona's network path is part of its fingerprint.

### Gaps
- I did not verify Mi et al. 2021. A likely candidate is Mi et al., "Your Phone is My Proxy: Detecting and Understanding Mobile Proxy Networks", NDSS 2021 [UNVERIFIED venue and year].
- I found no peer-reviewed quantitative study of account-to-IP sharing thresholds used by platforms. This information is proprietary.

---

## 5. Which inconsistencies are most diagnostic, and what host-level leaks remain when many personas share one machine?

### Takeaway
The best-supported diagnostic inconsistencies are those that cross layers or contradict hardware reality:
- UA vs platform, OS or fonts (FP-Scanner)
- UA device vs touch points or screen resolution
- IP geolocation vs timezone
- the same cookie or IP reporting different platform, core count or timezone over time (FP-Inconsistent)
- GPU-renderer claims vs measured GPU behaviour (DrawnApart TOPS)
- TLS/HTTP fingerprint vs claimed browser (JA4)

When many personas run on one host, the shared physical layer still leaks: GPU timing, hardware concurrency and memory, fonts, the TLS stack, and the network path or RTT.

### Cited Findings
- **Vastel, Laperdrix, Rudametkin & Rouvoy, "FP-Scanner: The Privacy Implications of Browser Fingerprint Inconsistencies", USENIX Security 2018, pp. 135–150 [V].** The test suite detects fingerprint countermeasures (UA spoofers, canvas noisers, and others) from the inconsistencies they introduce. It checks screen resolution, fonts, platform, HTTP headers and more, and can recover original values such as the real OS and browser. The authors argue that countermeasures can make users more trackable. — [USENIX](https://www.usenix.org/conference/usenixsecurity18/presentation/vastel); [PDF](https://www.usenix.net/system/files/conference/usenixsecurity18/sec18-vastel.pdf); [HAL](https://hal.archives-ouvertes.fr/hal-01820197)
- **FP-Inconsistent: spatial pairs.** UA device vs maximum touch points: real iPhones report 5, bot "iPhones" reported implausible values. UA device vs screen resolution: 9 of the top 10 iPhone resolutions with the highest DataDome evasion "do not exist in the real world". Also IP geolocation vs timezone. **Temporal pairs:** platform per cookie, hardwareConcurrency per cookie (4 cores, then 6), and timezone per IP. Known false-positive source: Brave varies hardwareConcurrency and deviceMemory within a cookie. — [arXiv v3](https://arxiv.org/html/2406.07647v3)
- **DrawnApart (TOPS extension)** verifies the WebGL renderer string against measured GPU behaviour, which detects spoofing of the GPU vs UA/renderer claim. The same measurement links separate browser contexts on one physical GPU. — [TOPS PDF](https://orenlab.cis.bgu.ac.il/p/DrawnApart-TOPS.pdf); [AmIUnique blog explainer](https://blog.amiunique.org/an-explicative-article-on-drawnapart-a-gpu-fingerprinting-technique/)
- **Fayolle et al. 2026.** Anti-detection techniques often increased the detectability of LLM web agents. — [arXiv](https://arxiv.org/abs/2606.30119)
- **Castle (grey).** Production detection combines "red pills" for VMs, headless browsers and fake hardware with proxy detection and **time-series analysis to catch large-scale activity**. Shared infrastructure appears in aggregate, not only per request. — [Castle blog](https://blog.castle.io/why-a-classic-cdp-bot-detection-signal-suddenly-stopped-working-and-nobody-noticed/)

### Inferences
Ranking of diagnosticity, synthesised from the cited studies (my judgement, not a ranking any source gives):
1. **Cross-layer contradictions**: TLS/HTTP fingerprint vs UA, and network RTT vs claimed direct connection. JS spoofing cannot fix these.
2. **Hardware-reality contradictions**: GPU renderer vs measured GPU, UA device vs touch points, screen, cores or memory, and fonts vs OS.
3. **Geo/locale contradictions**: IP vs timezone and language.
4. **Temporal instability**: the same cookie or IP with changing hardware attributes. Per-session randomisation produces exactly this.
5. **Context contradictions: worker vs main thread.** Spoofing applied only to the main window (navigator.userAgent, hardwareConcurrency, WebGL in OffscreenCanvas) is commonly checked against a Web Worker's view. Screen vs window/outer dimensions is another such check (headless defaults often report outerWidth/outerHeight = 0 or window == screen). These are widely discussed in practitioner sources, but I found **no peer-reviewed source this session that quantifies them**. Treat as practitioner knowledge.

Host-level leaks that remain when many personas share one machine:
- GPU micro-timing (DrawnApart)
- identical installed-font sets
- identical hardwareConcurrency, deviceMemory, screen and colour depth unless varied, and varying them creates hardware-reality contradictions
- shared TLS stack and JA4
- clock skew and the system timezone, if not overridden per context
- shared exit IP, or one subnet or ASN, plus RTT signatures
- audio-stack output (identical AudioContext hashes)
- aggregate time-series correlation of activity

### Gaps
- I found no peer-reviewed measurement that directly quantifies linkability of multiple browser personas on one host. DrawnApart is the closest.
- I found no peer-reviewed source on worker vs main-thread or screen vs window inconsistency rates.
- I could not compare the diagnostic power of the individual inconsistencies across studies; FP-Inconsistent reports combined-rule gains, not per-rule bot prevalence in the sections I read.
