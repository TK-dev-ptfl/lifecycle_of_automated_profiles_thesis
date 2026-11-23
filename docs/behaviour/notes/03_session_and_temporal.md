# Human session/navigation behaviour and account-level temporal behaviour online, and how bot detection uses them

Verification legend: **[V]** = bibliographic details and the numbers quoted were checked this session against the primary source (full text or publisher/indexer page). **[V-meta]** = authors/venue/year/DOI checked, numbers only from the abstract or a secondary summary. **[UNVERIFIED]** = from prior knowledge only, not re-checked this session; the report writer should not quote numbers from these without checking.

Platform tag on each finding: (Twitter), (Reddit), (Renren), (Orkut), (Web logs), (Wikipedia), (Multi).

---

## Q1. Within-session behaviour: dwell time, reading speed, feed viewing, clickstreams, session length, web-robot detection

### Takeaway
Human page dwell times are heavy-tailed and best fit by a Weibull with "negative aging": the longer someone has stayed, the less likely they are to leave. This fits a "screen-and-glean" pattern: a quick screen, then either leave or read properly. Silent reading runs at about 238 wpm for non-fiction. Humans on social networks spend most clicks passively browsing; clickstream studies report 92% on Orkut and 76% photo-viewing on Renren. Sybils, by contrast, have short, few-click, fast-clicking, task-focused sessions, which a simple 12-feature SVM separates at about 99% accuracy.

### Cited Findings

**Dwell time (Web logs)**
- [V-meta] Liu, White & Dumais, "Understanding web browsing behaviors through Weibull analysis of dwell time", SIGIR 2010, DOI 10.1145/1835449.1835513. The Weibull fits real dwell-time data better than the alternatives tested. Browsing shows a significant "negative aging" effect (Weibull shape k < 1), which the authors read as an initial screening stage before a page is examined closely ("screen-and-glean"). Dwell-time distributions can be reasonably predicted from page features alone — [Microsoft Research publication page](https://www.microsoft.com/en-us/research/publication/understanding-web-browsing-behaviors-through-weibull-analysis-of-dwell-time/)
- The abstract gives no fitted parameter values. See Gaps for the commonly cited "~99% of pages have k<1" figure, which was not checked.

**Reading speed (lab, English)**
- [V-meta] Brysbaert, "How many words do we read per minute? A review and meta-analysis of reading rate", *Journal of Memory and Language* 109 (2019) 104047, DOI 10.1016/j.jml.2019.104047. The meta-analysis covers 190 studies with 18,573 participants. Adult silent reading averages **238 wpm for non-fiction** and **260 wpm for fiction**; oral reading averages **183 wpm**. Only participants under 60 reading for fun or comprehension were included. The paper finds no evidence for distinct "reading gears" apart from reading versus scanning — [Gwern mirror of paper](https://www.Gwern.net/doc/psychology/linguistics/2019-brysbaert.pdf); [BPS Research Digest summary](https://www.bps.org.uk/research-digest/most-comprehensive-review-date-finds-average-persons-reading-speed-slower)
- One secondary source cites the wrong journal ("Journal of Cognition") and another cites 232 studies. Both conflict with the abstract (JML, 190 studies). Use the JML citation — [BPS](https://www.bps.org.uk/research-digest/most-comprehensive-review-date-finds-average-persons-reading-speed-slower)

**OSN clickstreams: what humans actually do in a session**
- [V-meta] Benevenuto, Rodrigues, Cha & Almeida, "Characterizing user behavior in online social networks", ACM IMC 2009, DOI 10.1145/1644893.1644900. The data are clickstreams from a Brazilian social-network aggregator over 12 days (26 Mar – 6 Apr 2009) for 37,024 users of Orkut, MySpace, Hi5 and LinkedIn. **Browsing (silent activity, not visible in public data) is 92% of all Orkut user activities** — [paper PDF (author site)](https://homepages.dcc.ufmg.br/~fabricio/download/imc-benevenuto09.pdf); [KAIST record of journal version](https://dspace.kaist.ac.kr/handle/10203/104508) (Orkut)
- [V] Wang, Konolige, Wilson, Wang, Zheng & Zhao, "You Are How You Click: Clickstream Analysis for Sybil Detection", 22nd USENIX Security Symposium 2013. Ground-truth clickstreams cover 16,000 real and Sybil users on Renren, which had 220M users — [USENIX page](https://www.usenix.org/conference/usenixsecurity13/technical-sessions/presentation/wang); [PDF](https://files.usenix.org/s3fs-public/cdn/sec13-paper_wang_0.pdf) (Renren). All of the following are from the PDF full text:
  - A session ends after **20 minutes** with no request. Session duration runs from the first click to the last. The traces hold 113,595 Sybil sessions and 467,179 normal sessions.
  - **80% of Sybils log in once per day or less, versus 20% of normal users.**
  - **70% of Sybil sessions last under 100 s, versus 10% of normal sessions.** Most normal sessions last several minutes.
  - **Almost 60% of Sybil sessions contain one click; 60% of normal sessions contain 10 or more clicks.**
  - The average time between clicks is **an order of magnitude shorter** for Sybils: they "do not linger on pages".
  - Both Sybils and normal users show a clear diurnal pattern, with most sessions starting in daytime. The authors read this as evidence that many Sybils are operated by real people.
  - Normal users' clicks: **viewing photos 76%, albums 6%, sharing 4%**. Sybils' clicks: **friend requests 41%, photos 24%, profile browsing 16%**.
  - In a Markov-chain model of category transitions (with initial and final states), Sybils follow a "very regimented" set of paths. Normal users show more diverse transitions; photos is the most likely state after login and checking notifications is second. The authors note users "generate new content less than once per day". They also say a Markov model alone is easy to evade by shifting transition probabilities.
  - An SVM on 12 features (4 session features: clicks per session, session length, inter-click time, sessions per day; plus 8 click-category shares) reaches **98.9% accuracy, 0.8% FP and 0.13% FN**. Their unsupervised similarity-graph clustering reports **<1% FP and <4% FN**.
  - Platform limits drove Sybil behaviour: Renren caps actions at 50 friend requests per day and 100 profiles browsed per hour, so attackers log in, act and log out.

**Session segmentation and inter-activity time (Multi, Reddit)**
- [V-meta] Halfaker et al., "User Session Identification Based on Strong Regularities in Inter-activity Time", WWW 2015 (pp. 410–418), arXiv:1411.2878. Inter-activity times have a regular bimodal shape across many systems. That shape supports a **global inactivity threshold of about 1 hour** for most user-initiated actions — [arXiv](https://arxiv.org/pdf/1411.2878); [Webis anthology](https://ir.webis.de/anthology/2015.wwwconf_conference-2015.39/)
- [V] Singer, Ferrara, Kooti, Strohmaier & Lerman, "Evidence of Online Performance Deterioration in User Sessions on Reddit", *PLoS ONE* 11(8): e0161636 (2016), DOI 10.1371/journal.pone.0161636 (a correction was published as e0165852). The data are more than 55M comments from April 2015; the cleaned set has 40.06M comments from 2.67M users in 47,462 subreddits. The authors removed about 4.5M comments from bot-like or deleted accounts — [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC4999233/) (Reddit)
  - **Inter-comment times are bimodal on a log scale. A two-component log-normal mixture has component means of about 6.85 min and about 794 min (~13 h).** The valley between the peaks motivates a **60-minute** session cutoff; 30- and 90-minute cutoffs give similar results.
  - Population comment stats: text length mean 168 chars (median 86); score mean 6.05 (median 1); direct replies mean 0.61 (median 0).
  - **Within-session decline**: later comments in a session are shorter, less readable, score lower and get fewer replies. In sessions of 10 comments, score falls by about 0.3 points per comment. The effect disappears when comment order is randomized. Users who go on to have longer sessions write a better-than-average *first* comment.
  - The paper does not report the share of single-comment sessions or the mean session length (a gap).

**Session-level dynamics as a bot signal (Twitter)**
- [V] Pozzana & Ferrara, "Measuring Bot and Human Behavioral Dynamics", *Frontiers in Physics* 8:125 (2020), DOI 10.3389/fphy.2020.00125, arXiv:1802.04286 — [full text](https://www.frontiersin.org/journals/physics/articles/10.3389/fphy.2020.00125/full) (Twitter). All of the following are from the full text:
  - A session is a run of tweets with no gap of **60 min or more**.
  - The datasets are French Elections 2017 (16M tweets, 2M users; Botometer labels: top 5% of scores, threshold 0.53, = bot; score ≤ 0.4 = human) and a hand-labelled set from Cresci et al. (3.4M bot tweets and 8.4M human tweets).
  - Inter-tweet times are long-tailed for both groups, but **bots show pronounced peaks at regular intervals (10, 15, 30 min, etc.)**.
  - **Humans:** across a session, the retweet fraction rises (fastest over the first 2–3 posts), the reply fraction rises over the first 5–6 tweets then levels off at about 0.5, mentions per tweet rise over about 20 tweets, and in the French Elections data text gets shorter. **Bots show no such trends.**
  - Adding session features (session ID, position in session, session length) raises AUC from about 83% to **about 97%** for Decision Trees, Extra Trees and Random Forests, and from 80% to 84% for AdaBoost: "up to 14%".
  - The paper cites Kooti et al., who found no significant text-length change over short Twitter sessions. Kooti et al. was not separately verified here.

**Web-robot detection from server logs (Web logs)**: bibliographic only, see Gaps
- [UNVERIFIED] Tan & Kumar, "Discovery of web robot sessions based on their navigational patterns", *Data Mining and Knowledge Discovery* 6(1):9–35, 2002, DOI 10.1023/A:1013228602957. Session features include robots.txt access, HEAD requests, share of image/HTML requests, depth/breadth of navigation, and time between requests.
- [UNVERIFIED] Doran & Gokhale, "Web robot detection techniques: overview and limitations", *Data Mining and Knowledge Discovery* 22(1–2):183–210, 2011, DOI 10.1007/s10618-010-0180-z. This survey classifies detection methods as syntactic log analysis, traffic-pattern analysis, analytical learning and Turing-test systems.
- [UNVERIFIED] Stevanovic, An & Vlajic, "Feature evaluation for web crawler detection with data mining techniques", *Expert Systems with Applications* 39(10):8707–8717, 2012.

### Inferences
- For a Reddit agent, the most transferable reference values are Reddit's own: inter-comment log-normal modes at about 7 min and about 13 h, a 60-min session cutoff, and a within-session decline in comment length and quality (Singer et al. 2016). Renren and Orkut clickstream proportions are less transferable in their exact numbers, but two structural facts carry over well: passive viewing dominates (photos/browsing at 76–92% of clicks), and normal sessions run to minutes with 10 or more clicks.
- The Renren results show what a server-side detector sees: sessions under 100 s, one-click sessions, very short inter-click gaps, and narrow click-category mixes are all strong Sybil signals, even when the operator keeps a diurnal schedule. Reddit can see clickstreams and votes server-side (not only public comments). A behaviour model that only paces *posts* would therefore look like the 60% one-click Sybil sessions. Human-like sessions need several minutes of reading and scrolling around each write action.
- Dwell time per item can be taken from reading speed (238 wpm, so a 100-word comment takes about 25 s) plus a Weibull with k<1 for screen-and-skip behaviour. This is a modelling inference, not a measured Reddit value.
- Pozzana & Ferrara's within-session drift (more replies and retweets, shorter text as the session goes on) and Singer et al.'s Reddit decline in comment quality point the same way. Human sessions are *non-stationary*, and a bot that draws every action from the same distribution regardless of position in the session is detectable.

### Gaps
- No exact Weibull parameters (shape k, scale) from Liu et al. 2010 were confirmed. The full PDF was not parsed, and the commonly repeated "k<1 for ~99% of pages" is **[UNVERIFIED]**.
- Feed or social-media **viewport time per post** (e.g., Lagun & Lalmas WSDM 2016; Grusky et al. CHI 2017 on viewport time) and mobile scrolling speeds were not verified this session. No peer-reviewed Reddit-specific per-post dwell value was found.
- Benevenuto et al. session-length and inter-session distributions (beyond the 92% browsing share) were not extracted.
- The Tan & Kumar, Doran & Gokhale and Stevanovic feature lists and accuracies are from memory only and need checking.
- No Reddit data was found on the share of single-comment sessions or the distribution of session duration.

---

## Q2. Account-level timing: circadian/weekly rhythms, burstiness, memory, and timing-based bot detection

### Takeaway
Human inter-event times are heavy-tailed and bursty: high burstiness, near-zero memory. Activity follows circadian and weekly cycles: humans are more active on weekdays and in daytime, with a night-time trough. Timing-based detectors use (1) regularity: low entropy of inter-post delays (Chu et al.), timer-like peaks at 10/15/30 min (Pozzana & Ferrara), or non-uniform second-of-minute and minute-of-hour posting (Zhang & Paxson); (2) a flat day/week profile; and (3) cross-account synchrony (DeBot).

### Cited Findings

**Burstiness and memory measures (Multi)**
- [V] Goh & Barabási, "Burstiness and memory in complex systems", *EPL* 81 (2008) 48002, DOI 10.1209/0295-5075/81/48002; arXiv physics/0610233 — [arXiv](https://arxiv.org/abs/physics/0610233); [EPL](https://epljournal.edpsciences.org/10.1209/0295-5075/81/48002). The arXiv preprint text (read this session) defines:
  - burstiness Δ as a signed L1 distance between the inter-event distribution and a Poisson (exponential) reference, bounded in (−1, 1): 1 = most bursty, 0 = Poisson, −1 = regular;
  - memory μ as the correlation coefficient between consecutive inter-event times.
  - The published EPL version is widely cited with the simpler B = (σ_τ − m_τ)/(σ_τ + m_τ) and memory M. That form is standard in later work, but **this session did not check the EPL text directly; it rests on the citing literature, e.g. Gandica et al., per the search result** — [search context](https://arxiv.org/pdf/1601.00864.pdf).
  - **Values**: "human activity patterns cluster together in the high Δ, low μ region". The data are email, library loans, printing, call-centre records and web browsing. The paper gives **no numeric B/M values for human activities in the text**; they appear only in Fig. 3. Healthy heartbeats: Δ = −0.73(4), congestive heart failure: Δ = −0.82(6), with μ ≈ 0.97. Written texts: Δ ≈ μ ≈ 0. Earthquakes and precipitation lie near the diagonal — [ar5iv](https://ar5iv.labs.arxiv.org/html/physics/0610233)
- [UNVERIFIED] Barabási, "The origin of bursts and heavy tails in human dynamics", *Nature* 435:207–211 (2005), DOI 10.1038/nature03459. A priority-queue model gives P(τ) ~ τ^−α with α ≈ 1, fitted to email.
- [UNVERIFIED] Vázquez, Oliveira, Dezsö, Goh, Kondor & Barabási, "Modeling bursts and heavy tails in human dynamics", *Phys. Rev. E* 73:036127 (2006), DOI 10.1103/PhysRevE.73.036127. Two universality classes: α = 1 (email, web browsing) and α = 3/2 (letters of Darwin, Einstein).
- [UNVERIFIED] Kim & Jo, "Measuring burstiness for finite event sequences", *Phys. Rev. E* 94:032311 (2016) gives a finite-n correction to B. This matters for new accounts with few events.

**Entropy of inter-post times (Twitter)**
- [V] Chu, Gianvecchio, Wang & Jajodia, "Detecting Automation of Twitter Accounts: Are You a Human, Bot, or Cyborg?", *IEEE TDSC* 9(6) (2012), DOI 10.1109/TDSC.2012.75; extended from ACSAC 2010 "Who is tweeting on Twitter" — [author PDF](https://www.eecis.udel.edu/~hnw/paper/tdsc12b.pdf); [ACSAC'10 PDF](https://www.eecis.udel.edu/~hnw/paper/acsac10.pdf) (Twitter, 2009 data). From the full text:
  - The study measured over 500,000 accounts and more than 40M tweets, with a ground truth of 1,000 humans, 1,000 bots and 1,000 cyborgs.
  - Entropy component: the entropy rate of inter-tweet delays, estimated with **corrected conditional entropy (CCE)** and normalized as relative entropy (divided by the maximum in the ground truth). It runs only on accounts with **more than 100 tweets**. Low entropy means periodic or regular timing (automation); high entropy means human.
  - **Entropy alone gives 82.8% accuracy, the best single feature.** URL ratio gives 74.9%. The combined system's average true-positive rate is **96.0%**.
  - Bots post in bursts when active but "take long-term hibernation"; their mean and median inter-arrival times are the smallest of the three classes. Most humans post with gaps of hours or days and with a large standard deviation.
  - **Weekly**: humans are more active Monday–Friday and less on weekends; bots are roughly flat across days; cyborgs peak on Monday. **Hourly**: humans are more active in daytime, mostly overlapping office hours; bots are nearly flat with a small drop in deep night.
  - Population estimate: 53.2% human, 36.2% cyborg, 10.5% bot (about 5:4:1).
  - **The paper does not report absolute CCE values per class in the extracted text.** It reports relative entropy in figures and accuracy in tables.
- [V-meta] Zhang & Paxson, "Detecting and Analyzing Automated Activity on Twitter", PAM 2011, LNCS 6579, pp. 102–111, DOI 10.1007/978-3-642-19260-9_11. The method uses **only public tweet timestamps** and finds **16% of active accounts show a high degree of automation**. **11% of accounts that appear to post only via the browser are automated and spoof their source** — [Springer](https://link.springer.com/chapter/10.1007/978-3-642-19260-9_11); [dblp](https://dblp.uni-trier.de/rec/conf/pam/ZhangP11.html). The test itself is [UNVERIFIED from full text]: a Pearson χ² test of uniformity on the minute-of-hour and second-of-minute distributions (humans are roughly uniform; cron-like automation is not).

**Cross-account synchrony (Twitter)**
- [V-meta] Chavoshi, Hamooni & Mueen, "DeBot: Twitter Bot Detection via Warped Correlation", IEEE ICDM 2016, pp. 817–822, DOI 10.1109/ICDM.2016.0096. The premise is that "humans cannot be highly synchronous for a long duration". The method uses lag-sensitive hashing plus a warping-invariant correlation of activity time series and is unsupervised. It reports **94% precision** and detects bots faster than Twitter suspends them. A WWW 2017 companion paper reports about 700K bots detected by Feb 2017 — [dblp](https://dblp.org/rec/conf/icdm/ChavoshiHM16); [WWW'17 companion](https://archives.iw3c2.org/www2017/proceedings/companion/p1601.pdf)

**Feature-based detectors with temporal features (Twitter)**
- [UNVERIFIED] Varol, Ferrara, Davis, Menczer & Flammini, "Online Human-Bot Interactions: Detection, Estimation, and Characterization", ICWSM 2017. Botometer uses more than 1,000 features in six classes (user, friends, network, **temporal**, content, sentiment). Temporal features include tweet rate and inter-tweet time distribution statistics. The paper estimates 9–15% of active English-language Twitter accounts are bots.

**Circadian rhythms (Twitter)**
- [UNVERIFIED] Golder & Macy, "Diurnal and seasonal mood vary with work, sleep, and daylength across diverse cultures", *Science* 333(6051):1878–1881 (2011), DOI 10.1126/science.1202775. The data are about 509M tweets from about 2.4M users in 84 countries. Positive affect peaks in the morning and again near midnight, and the weekend morning peak comes about 2 h later.
- [UNVERIFIED] Grinberg, Naaman, Shaw & Lotan, "Extracting diurnal patterns of real world activity from social media", ICWSM 2013. Foursquare/Twitter keyword time series (e.g., coffee, food, alcohol) follow daily and weekly cycles.
- [UNVERIFIED] Leypunskiy et al., "Geographically resolved rhythms in Twitter use reveal social pressures on daily activity patterns", *Current Biology* 28(23):3763–3775 (2018). US Twitter activity troughs in the night; the timing is shaped by social schedules ("social jet lag") as well as sunlight.

### Inferences
- Detector features that must be passed, ranked by how widely they are used: (a) inter-event regularity (entropy or CCE, clock-aligned peaks, minute/second uniformity); (b) a flat 24h/7d profile; (c) burstiness B ≤ 0 (Poisson-like or periodic); (d) synchrony across a fleet of accounts (DeBot); (e) stationarity within sessions (Pozzana & Ferrara). A naive scheduler using fixed or uniform delays fails (a) and (c). A scheduler sharing one clock across accounts fails (d).
- Human-like targets: heavy-tailed, high-B inter-event times (bursts within sessions, long gaps between them). Reddit's own data give log-normal-like modes at about 7 min and about 13 h (Singer et al.). Memory should be near zero. There should be one daily sleep gap of several hours aligned to the persona's time zone, more activity on weekdays and in daytime (Chu et al.), and no clock-aligned peaks. Seconds-of-minute values should be uniform.
- Transfer: the Chu, Zhang–Paxson, DeBot and Pozzana results are all on Twitter. The mechanisms (timers, cron, shared schedulers) are platform-independent, so the *features* transfer to Reddit. Exact thresholds and class proportions do not. Twitter-era (2009–2017) bot populations were much less sophisticated than current LLM-driven agents.
- B and entropy estimates are unstable for new accounts with few events; Chu requires more than 100 tweets. Detectors therefore lean on timing more for established accounts, which makes timing realism matter most as an account ages.

### Gaps
- **No verified numeric B values for humans vs bots on social media were found** this session. Goh & Barabási give human B values only graphically. A Twitter or Reddit study reporting B for bots vs humans was not located. Candidates to check: Kim & Jo 2016 and the RTbust work (Mazza et al. 2019, WebSci).
- No verified absolute entropy (bits) values per class from Chu et al. They are given as relative entropy in figures only.
- Golder & Macy, Grinberg et al., Leypunskiy et al. and Varol et al. were not re-verified this session. Their bibliographic details are believed correct, but their numbers must be checked before quoting.
- **No peer-reviewed Reddit time-of-day or day-of-week activity study was verified.** Singer et al. explicitly did not analyse time of day.
- The Barabási 2005 and Vázquez 2006 exponents are from memory.

---

## Q3. Activity growth for new accounts (newcomer ramp-up) and sleep-gap detection

### Takeaway
Little verified quantitative evidence was gathered this session on how real newcomers ramp up activity. The Renren and Twitter studies give indirect signals: Sybils are short-lived, banned soon after a single session, or hibernate and then burst; bots are disproportionately recent registrations. Sleep-gap and diurnal-shape evidence comes mainly from Chu et al.'s hourly profiles.

### Cited Findings
- On Renren, many Sybils have only a single session and were banned shortly afterwards. A small share are very active, with more than 100 sessions — [Wang et al. 2013 PDF](https://files.usenix.org/s3fs-public/cdn/sec13-paper_wang_0.pdf) (Renren)
- On Twitter, 94.8% of ground-truth bots, 80.0% of humans and 71.1% of cyborgs were registered in 2009, and no bot or cyborg predated March 2007, so "old accounts are less likely to be bots". Bots alternate intense posting with "long-term hibernation" ("incubation" before activation) — [Chu et al. 2012 PDF](https://www.eecis.udel.edu/~hnw/paper/tdsc12b.pdf) (Twitter)
- Bot activity across hours is "nearly even except a little drop in the deep of night", while human activity concentrates in daytime. The missing human night trough (sleep gap) is therefore a discriminating signal — [Chu et al. 2012](https://www.eecis.udel.edu/~hnw/paper/tdsc12b.pdf) (Twitter)
- The second log-normal mode of Reddit inter-comment times, at about 794 min (~13 h), reflects daily routines, i.e. the gap between days' sessions — [Singer et al. 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4999233/) (Reddit)

### Inferences
- A new automated Reddit account that is immediately active at a steady rate, has no night trough, or goes dormant and then bursts matches the Sybil and bot patterns above. Gradual, irregular ramp-up with a persona-consistent sleep gap is the human-like profile. This is inferred, not measured.
- Account age is itself a feature (Chu et al.), so new accounts start under more suspicion, and conservative early behaviour matters most.

### Gaps
- **Newcomer socialization studies were not verified this session.** Candidates:
  - [UNVERIFIED] Panciera, Halfaker & Terveen, "Wikipedians are born, not made", ACM GROUP 2009: future power editors are more active from their first days (Wikipedia).
  - [UNVERIFIED] Halfaker, Geiger, Morgan & Riedl, "The rise and decline of an open collaboration system", *American Behavioral Scientist* 57(5), 2013 (Wikipedia newcomer retention).
  - [UNVERIFIED] Hamilton et al., "Loyalty in online communities", ICWSM 2017 (Reddit).
  - Reddit-specific work on first-post timing, early-life lurk-to-post transitions or karma thresholds.
- No study fitting a growth curve (e.g., actions per day vs account age) for genuine Reddit newcomers was found.
- No peer-reviewed sleep-gap *detection* method (e.g., an algorithm that infers a sleep window and flags its absence) was verified. Leypunskiy et al. 2018 (Current Biology) is the main candidate on Twitter-inferred sleep and activity rhythms.
