# Human input micro-behaviour: motor-control science and bot-detection signal

Scope: mouse pointing kinematics, keystroke dynamics, scrolling/touch, click behaviour, and generators built to evade detection, with the datasets behind them. Collected 2026-11-16.

Verification legend. **[V]** means the bibliographic data (authors/year/venue, plus DOI where given) and the quoted numbers were checked this session against the paper's full text, a publisher or index record, or the authors' page. **[V-cite]** means the citation was confirmed (for example via a reference list or index record) but the full text was not read, so the content described comes from secondary summaries. **[UNVERIFIED]** means it comes from background knowledge and was not confirmed this session. Check these items before you cite them in the thesis.

---

## 1. Motor-control foundations (Fitts, minimum-jerk, submovements, lognormal)

### Takeaway
A human mouse-pointing movement is not a single smooth stroke. It has a reaction time of roughly 240 ms, a movement time of roughly 650 ms for typical targets, peak velocity early in the movement (about 29% of MT, so about 71% of the time is spent decelerating), about 2.2 submovements, a small overshoot of a few mm, and an initial heading error of about 4 degrees (Phillips & Triggs, 2000; n = 12, Microsoft Mouse). Movement time grows with the index of difficulty (Fitts). The velocity profile is bell-shaped but asymmetric, which the sigma-lognormal model (Plamondon) captures better than symmetric minimum-jerk.

### Cited Findings
- **Fitts (1954)**, "The information capacity of the human motor system in controlling the amplitude of movement", *Journal of Experimental Psychology*, 47, 381-391. **[V-cite]**: confirmed in the reference list of Phillips & Triggs 2000. — [Phillips & Triggs 2000 (ref list)](https://distantreader.org/stacks/journals/ajis02/ajis02-269.htm)
- **Soukoreff & MacKenzie (2004)**, "Towards a standard for pointing device evaluation: Perspectives on 27 years of Fitts' law research in HCI", *Int. J. Human-Computer Studies* 61, 751-789. It reviews 24 published Fitts' law models of the mouse and 9 ISO 9241-9 studies. **[V-cite]** — [MacKenzie page](https://www.yorku.ca/mack/ijhcs2004.html)
- Benchmarks for ISO-conforming mouse throughput: values "rarely exceed 5 bps" (as cited from Soukoreff & MacKenzie 2004). A MacKenzie reanalysis gives about 4.32 bps for the mouse, described as typical. **[V-cite]**, taken from secondary sources. The range "3.7-4.9 bits/s" that is often quoted could NOT be confirmed. — [arXiv 0804.3103](https://arxiv.org/pdf/0804.3103); [MacKenzie CHI 2008](https://www.yorku.ca/mack/chi2008.html)
- **Shannon formulation** MT = a + b·log2(D/W + 1) and effective width We = 4.133·SDx (MacKenzie 1992, *Human-Computer Interaction* 7, 91-139). **[UNVERIFIED]**: standard formulation from background knowledge; I could not retrieve the PDF to confirm the citation details.
- **Phillips & Triggs (2000)**, "Cursor control device characteristics", *Australasian Journal of Information Systems* 7(2). Participants were 12 right-handed adults per device. The task was leftward, upward and rightward movements to large or small targets in near or far space, with cursor sampling every 5 ms. **[V]**, read from the full text. Mouse row of Table 1, mean (SE):
  - Fitts' law slope expressed as **10.8 bits/s**. Pen 6.94, Accupoint 5.72, Trackball 3.30.
  - Reaction time **239.7 ms (4.8)**
  - Movement time **643.2 ms (10.7)**
  - Overshoot **2.67 mm (0.41)**
  - Number of submovements **2.20 (0.05)**. Submovements were counted as zero-crossings in the velocity function.
  - Accelerative/decelerative impulses **7.85 per s**
  - Percent of time in deceleration **71.0% (0.52)**. This was measured from peak velocity to maximum displacement, so peak velocity occurs at roughly 29% of MT.
  - Angular error at peak velocity **4.3° (0.25)** from the direct path.
  - Pen comparison: 81.4% of time in deceleration and 0.67 mm overshoot.
  — [Phillips & Triggs 2000](https://distantreader.org/stacks/journals/ajis02/ajis02-269.htm)
- **Flash & Hogan (1985)**, "The coordination of arm movements: an experimentally confirmed mathematical model", *Journal of Neuroscience* 5, 1688-1703. The model minimises squared jerk (the third derivative of position) and predicts straight paths with bell-shaped speed profiles. **[V-cite]** — [ref via secondary source](https://homes.cs.washington.edu/%7Etodorov/papers/TodorovJNeurophys98.pdf). The closed form x(t) = x0 + D(10τ³ − 15τ⁴ + 6τ⁵), τ = t/T, gives a symmetric profile with peak velocity 1.875·D/T at τ = 0.5. That follows directly from the model's math. Note that it is *symmetric*, while measured mouse movements decelerate for about 71% of MT (Phillips & Triggs).
- **Meyer, Abrams, Kornblum, Wright & Smith (1988)**, "Optimality in human motor performance: Ideal control of rapid aimed movements", *Psychological Review* 95(3), 340-370. This is the stochastic optimized-submovement model: a primary submovement plus optional corrective submovements, with endpoint variability proportional to velocity. It accounts for the variability in the duration and endpoint of the primary submovement. **[V-cite]** — [record](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_proquest_miscellaneous_78357135); [secondary description](https://macsphere.mcmaster.ca/bitstream/11375/23249/1/chua_romeo_c_1992June_masters.pdf)
- **Submovement types**: overshoot submovements are more frequent at high average velocity and short durations. Slower conditions produce more submovements in total, and these are mostly post-peak trajectory corrections rather than discrete overshoots. Some authors argue that overshoot submovements are a by-product of rapid movement rather than a correction. **[V-cite]**: from the search summary of PMC5744918. The full text was blocked, so authors and year were not confirmed. — [PMC5744918](https://pmc.ncbi.nlm.nih.gov/articles/PMC5744918/)
- **Plamondon kinematic theory**: Plamondon proposed it in 1993 and 1995 (Biological Cybernetics, Parts I and II, 1995). Its core is the delta-lognormal law, in which the velocity profile is the difference of agonist and antagonist lognormal impulse responses. It makes predictions about speed/accuracy trade-offs (a power law), and Part III (1998) predicts the variability of kinematic variables. **[V-cite]** — [BBS target article summary](https://core-cms.cambridgecore.org/core/journals/behavioral-and-brain-sciences/issue/4BAA7AF85CF373B2664AA25A42A3D4A5?pageNum=4); [Part III DOI 10.1007/s004220050420](https://unpaywall.org/10.1007%2FS004220050420); [Part IV DOI 10.1007/s00422-003-0407-9](https://unpaywall.org/10.1007%2FS00422-003-0407-9)
- **Sigma-lognormal parameterisation** as used in bot detection: each stroke has velocity |v(t)| = D·lognormal(t; t0, μ, σ), and its direction moves from θs to θe. A movement is the sum of N strokes, giving 6 parameters per stroke (D, t0, μ, σ, θs, θe). **[V]**, from Acien et al. — [BeCAPTCHA-Mouse ar5iv](https://ar5iv.labs.arxiv.org/html/2005.00890)
- **Woodworth (1899)** two-component model, with an initial ballistic impulse and current-control homing. The usual citation is *Psychological Review Monograph Supplements* 3(3). **[UNVERIFIED]**: no source was retrieved this session.

### Inferences
- To parameterise a generator: sample RT of about 200-300 ms, set MT from Fitts' law (a, b fitted to the device), and use 2 (or 1-3) submovements in total. The primary submovement should cover about 90%+ of the distance with peak velocity at about 25-35% of its duration. Add an overshoot of about 0-5 mm on some trials, an initial heading error of a few degrees, then 1-2 corrective submovements. A single symmetric minimum-jerk curve is too clean, because it puts peak velocity at 50% of MT.
- Phillips & Triggs report "10.8 bits/s" as a slope-derived rate, not ISO throughput. It is not comparable to ISO throughput values of about 4-5 bps for the mouse, so do not mix the two metrics.

### Gaps
- Typical mouse intercept a (ms) and slope b (ms/bit) from the 24 models in Soukoreff & MacKenzie 2004. The PDF could not be fetched.
- Population-level straightness or curvature indices for natural web mouse movement. No peer-reviewed reference value was found this session. The Chu/Ahmed–Traore style "efficiency" (straight-line distance / path length) is used as a feature, but no human reference distribution was retrieved.
- Endpoint scatter is captured by We = 4.133·SD in principle, but no concrete mouse SD values were retrieved.

---

## 2. Mouse-dynamics bot detection and synthetic trajectories

### Takeaway
Detectors that look at a single trajectory using kinematic or global features (velocity, acceleration, angle, duration, efficiency) together with sigma-lognormal neuromotor features catch heuristic, function-based and GAN generators with 93-99% accuracy when they are trained on those generators. Fusing mouse dynamics with web-log behaviour caught all of Iliou et al.'s "advanced" bots: none bypassed both modules. Newer generators (SapiAgent autoencoders, DMTG diffusion) report lowering detector accuracy by a few points only. That evidence comes from the authors themselves, partly in preprints.

### Cited Findings
- **Chu, Gianvecchio, Koehl, Wang & Jajodia (2013)**, "Blog or block: Detecting blog bots through behavioral biometrics", *Computer Networks* 57(3), 634-646. The approach uses passive mouse and keystroke dynamics collected on a live blog/community site, with reported accuracy greater than 99% and negligible overhead. The accuracy figure is from an index abstract, so check it against the original. **[V-cite]**. DOI 10.1016/j.comnet.2012.10.005 is **[UNVERIFIED]**. — [PDF (author site)](https://www.eecis.udel.edu/~hnw/paper/comnet13.pdf); [dblp](https://dblp.dagstuhl.de/rec/html/journals/cn/ChuGKWJ13)
- Related earlier work: Gianvecchio et al., USENIX Security 2008, detected game bots via human observational proofs (HOPs) based on mouse and keyboard actions. **[V-cite]** — [USENIX](https://usenix.org/legacy/event/sec08/tech/full_papers/gianvecchio/gianvecchio_html)
- **Acien, Morales, Fierrez & Vera-Rodriguez**, "BeCAPTCHA-Mouse: Synthetic mouse trajectories and improved bot detection", *Pattern Recognition* 127 (2022), 108643, DOI 10.1016/j.patcog.2022.108643. Preprint arXiv:2005.00890. **[V]**
  - Human data comes from the Shen et al. database (58 users), with about 55K human trajectories and 10K synthetic ones (5K function-based, 5K GAN). The paper is internally inconsistent about benchmark size: it says 10,000 or 15,000 in different places.
  - The function-based generator uses linear, quadratic or exponential shapes with velocity profiles VP1 (constant), VP2 (initial acceleration) or VP3 (accelerate then decelerate). The GAN uses LSTM layers (128 and 64 units), sampled at 200 Hz.
  - Features: 37 sigma-lognormal "neuromotor" features plus 66 global features from Chu et al. (duration, distance, displacement, average angle, average velocity, move efficiency, and so on).
  - Random Forest accuracy on one trajectory: linear 98.7-99.9%, quadratic 94.7-99.0%, logarithmic 94.7-98.9%, GAN 98.0-99.8%. The abstract reports 93% on average for high-realism bots and a relative improvement of more than 36% when fused with SOTA features.
  - Benchmark: [GitHub BiDAlab/BeCAPTCHA-Mouse](https://github.com/BiDAlab/BeCAPTCHA-Mouse)
  — [ar5iv](https://ar5iv.labs.arxiv.org/html/2005.00890); [BL record](https://eld.bl.uk/catalog/100158910667_0x000001)
- **BeCAPTCHA-Type** (keystroke counterpart, synthetic keystroke generation), arXiv:2207.13394. **[V-cite]**. The venue was not verified. — [arXiv](https://arxiv.org/abs/2207.13394v3)
- **Iliou, Kostoulas, Tsikrika, Katos, Vrochidis & Kompatsiaris (2021)**, "Detection of advanced web bots by combining web logs with mouse behavioural biometrics", *Digital Threats: Research and Practice* (ACM), DOI 10.1145/3447815. Note that the venue is DTRAP, **not** ACM TOPS. **[V]**, from the full text.
  - Bot taxonomy: *simple* bots are scripts. *Moderate* bots have a browser fingerprint, random link selection and "direct" mouse movements. *Advanced* bots have a browser fingerprint, heuristic link selection and "advanced" movements that imitate reading by hovering left to right along roughly horizontal lines, with parameters content_length = 1500 and length_to_lines = 500.
  - Mouse movements are encoded as image-like matrices and classified by a CNN, with majority voting per session. Human data: phase 1 used the authors; phase 2 used 28 additional users (56 human sessions), evaluated user-independently.
  - Results: on D1 (humans vs moderate bots) the mouse module alone reached 100% accuracy from the first requests. The mouse module beats the web-log module, and "none of the web bots we tested were able to bypass both of them". The authors conclude that "simulating humanlike mouse movements is more difficult than simulating humanlike browsing."
  — [Zenodo PDF](https://zenodo.org/records/5549439/files/2021_DTRAP_Christos_Detection_Web_Bots_Logs_Mouse.pdf); [Bournemouth eprint](https://eprints.bournemouth.ac.uk/36055/)
- **Iliou et al. (2021)**, "Web Bot Detection Evasion Using Generative Adversarial Networks", IEEE CSR 2021. A GAN generates trajectory images so that bots can evade detection. **[V-cite]** — [IEEE](https://ieeexplore.ieee.org/document/9527915/keywords)
- **Antal & Egyed-Zsigmond (2019)**, "Intrusion detection using mouse dynamics", *IET Biometrics*. It uses the Balabit data, with a best AUC of 0.92 on test sessions. Drag-and-drop actions were the most discriminative even though they make up only about 10% of the data. **[V-cite]**. arXiv:1810.04668. — [ar5iv](https://ar5iv.labs.arxiv.org/html/1810.04668); [HAL](https://hal.archives-ouvertes.fr/hal-02179290)
- **SapiAgent**, Antal and colleagues, *IEEE Access* 2021. A deep-autoencoder bot that generates human-like mouse trajectories, trained and evaluated on SapiMouse (120 subjects). It is reported as more realistic than Bézier curves and conventional autoencoders. **[V-cite]**. The exact DOI and full author list are **[UNVERIFIED]**. — [record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsdoj,edsdoj.6857df127af459a9d7def2db945fbf3)
- **DMTG**, Liu, Cui, Ge & Zhan, arXiv:2410.18233 (Oct 2024). An entropy-controlled diffusion model (α-DDIM) trained on SapiMouse. It claims to reduce bot-detection accuracy by 4.75-9.73% compared with other generators (GAN, Ghost-cursor, SapiAgent baselines). **Preprint**. No peer-reviewed version was found this session. — [arXiv](https://arxiv.org/abs/2410.18233)
- Vendor and anti-bot claims (not peer-reviewed; for context only): bots show identical click durations and narrow pause clusters, while humans show irregular, long-tailed pauses. Mentions the DELBOT-Mouse dataset. — [bureau.id blog](https://bureau.id/blog/mouse-movement-behavioral-patterns-can-reliably-tell-bots-from-humans); [fraudblocker](https://fraudblocker.com/articles/mouse-movement-detection)

### Inferences
- Linear or constant-velocity movement is trivially detectable, with about 99-100% accuracy. Even curved paths with accelerate-decelerate profiles stay detectable at 95-99% when the detector has seen that generator family. This is a strong argument for generators grounded in neuromotor theory (sigma-lognormal with multiple strokes) over pure Bézier or WindMouse.
- Detection results are always conditional on the detector being trained on the generator in question. No paper found here measures transfer to an *unseen* generator family at scale. This weakens claims in both directions.
- Iliou's results suggest that consistency across modalities (mouse plus navigation plus timing) matters as much as per-trajectory realism.

### Gaps
- Wei et al. and Niu et al., the mouse bot-detection papers named in the brief, were not located or verified this session.
- No peer-reviewed, independent evaluation of WindMouse, ghost-cursor or Bézier generators against commercial detectors was found.

---

## 3. Keystroke dynamics

### Takeaway
In the Aalto 136M dataset (168,000 volunteers, transcription task), average speed is 51.56 WPM (SD ≈ 20) and the average keypress (hold) duration is 116 ms (SD ≈ 23). Hold duration is almost constant across skill levels, while IKI ranges from about 120 ms for fast typists to more than 480 ms for slow ones. Rollover (pressing the next key before the previous one is released) averages 25% of keystrokes and reaches 40-70% for fast typists, with an overlap of about 30 ms. Uncorrected error is about 1.2%, and KSPC is about 1.17, meaning roughly 17% of keystrokes are overhead from corrections.

### Cited Findings
- **Dhakal, Feit, Kristensson & Oulasvirta (2018)**, "Observations on Typing from 136 Million Keystrokes", CHI 2018, DOI 10.1145/3173574.3174220. Honourable Mention. **[V]**, from the full text.
  - Population: 168,000 volunteers on a typingmaster.com online test with physical keyboards, transcribing 15 English sentences each (Enron mobile and Gigaword corpora; 3 words to 70 characters). 12% of participants were removed by filtering (for example, IKI > 50 s).
  - WPM mean **51.56 (SD ≈ 20)**, with skewness 0.513. Trained typists are about 5 WPM faster than untrained ones. The fastest are around 120 WPM.
  - IKI: distribution skewness 1.98, kurtosis 7.1. Fast typists have a mean IKI of **120 ms (SD 11 ms)**; slow typists are **> 480 ms**, up to 900 ms, with SD > 120 ms.
  - Keypress duration mean **116.24 ms (SD ≈ 23)**. The fast/slow difference is only about 20 ms, and the trained/untrained difference about 3 ms.
  - Uncorrected error rate mean **1.167%**. Error corrections are 5.9% for trained and 6.5% for untrained typists (SD ≈ 4.5%), with some pressing Backspace/Delete up to 8× more. KSPC mean **1.173**.
  - Rollover ratio mean **25% (SD 17%)**. Fast typists use it for 40-70% of keystrokes, slow typists almost never. The typical overlap is **30 ms, up to 100 ms**.
  - The left hand is 7-15 ms slower than the right, which is at the edge of the instrument's 10-15 ms precision. Letter repetition is faster with less variance. Hand alternation is over 150 ms faster than same-hand bigrams for slow typists but 20-40 ms slower for fast typists.
  - Eight clusters of typists were found. Cluster IKI ranges from 245.8 ms (46.5 WPM) to 161.9 ms (68.4 WPM), with rollover ranging from 20% to 38%.
  — [PDF](https://www.pokristensson.com/pubs/DhakalEtAlCHI2018.pdf); [dataset page](https://userinterfaces.aalto.fi/136Mkeystrokes/)
- Earlier findings quoted in Dhakal et al.: professional typists of the past reached about 60-75 WPM with an average IKI of about 140 ms. Bigrams typed with different hands are 30-60 ms faster than same-hand bigrams and about 80 ms faster than same-finger bigrams (citing Salthouse 1984/1986). Multi-finger touch typing on a tabletop reaches about 30 WPM, against about 60 WPM on physical keyboards. — [Dhakal 2018 PDF](https://www.pokristensson.com/pubs/DhakalEtAlCHI2018.pdf)
- **Salthouse (1986)**, "Perceptual, cognitive, and motoric aspects of transcription typing", *Psychological Bulletin* 99(3), 303-319. It catalogues typing phenomena such as the word-initiation effect, alternate-hand advantage and the copy span. **[UNVERIFIED]** bibliographic details. The word-initiation effect, where the keystroke after a space is slower, is cited by Dhakal et al. — [Dhakal 2018](https://www.pokristensson.com/pubs/DhakalEtAlCHI2018.pdf)
- **Killourhy & Maxion (2009)**, "Comparing anomaly-detection algorithms for keystroke dynamics", DSN 2009, pp. 125-134. 51 subjects each typed the password `.tie5Roanl` 400 times (8 sessions × 50). 14 detectors were evaluated, and the best EERs were **9.6-10.2%**. The detector that reached 9.6% is commonly reported as scaled Manhattan, but that is **[UNVERIFIED]**. The dataset records hold (H), keydown-keydown (DD) and up-down (UD) times. **[V-cite]** — [paper PDF](https://www.cs.cmu.edu/~keystroke/KillourhyMaxion09.pdf); [benchmark dataset](https://roymaxion.github.io/projects/keystroke-benchmark/benchmark-data-set.html)

### Inferences
- For a generator, draw hold times from a narrow distribution around 100-130 ms that is independent of typing speed. Draw IKIs from a right-skewed distribution (lognormal or ex-Gaussian) whose mean is set by a persona speed of 30-80 WPM. Add bigram effects: same-finger is slower, cross-hand is faster for average typists, and repetitions are fast. Add longer pauses after spaces and punctuation. Allow 10-40% rollover for fluent personas, and include about 5-7% correction keystrokes (Backspace) with about 1% residual uncorrected errors.
- Constant hold times, zero rollover, or perfectly uniform IKIs are all outside the human distributions documented above.

### Gaps
- Distributions for pauses at word and sentence boundaries in free composition, as opposed to transcription, were not retrieved. The Aalto data is a transcription task. Composition-typing pauses are likely longer.
- The mobile counterpart (Palin et al. 2019, about 37,000 volunteers, mobile typing) was not verified this session.

---

## 4. Scrolling and touch

### Takeaway
Touch swipes are rich biometrics. Touchalytics uses about 30 features covering timing, geometry, velocity/acceleration percentiles, pressure and area, and reaches about 13% EER from a single stroke and 2-3% from about 11-12 strokes. On median, a human performs a scroll stroke every 3.9 s while reading text and every 1.0 s while browsing images. Peer-reviewed reference values for desktop mouse-wheel scrolling were not found.

### Cited Findings
- **Frank, Biedert, Ma, Martinovic & Song (2013)**, "Touchalytics: On the applicability of touchscreen input as a behavioral biometric for continuous authentication", *IEEE TIFS* 8(1), 136-148. Preprint arXiv:1207.6231. **[V]**, from the full text of the preprint. The DOI 10.1109/TIFS.2012.2225048 and the full author list are **[UNVERIFIED]**.
  - 41 users on Android 2.3 phones. The paper is inconsistent about the devices: it says 4 or 5.
  - Features (Table 1) include stroke duration, end-to-end distance, trajectory length, the ratio of end-to-end distance to trajectory length, 20/50/80th-percentile pairwise velocity and acceleration, the largest deviation from the end-to-end line, mean resultant length, median velocity at the last 3 points, median acceleration at the first 5 points, inter-stroke time, mid-stroke pressure and area, finger and phone orientation, and start/stop coordinates.
  - EER: about 13% for a single stroke. Multi-stroke EER converges to 2-3% at 11-12 strokes, inter-week 0-4%.
  - Human values: median time per stroke was **3.9 s while reading text** and **1.0 s while comparing images**. The median touch sampling interval was 17 ms.
  - Data: [mariofrank.net/touchalytics](http://www.mariofrank.net/touchalytics/index.html)
  — [ar5iv](https://ar5iv.arxiv.org/html/1207.6231); [Oxford record](https://cs.ox.ac.uk/publications/publication8017-abstract.html)
- In follow-up work, horizontal-stroke models generally outperform vertical ones, and single-stroke performance is weak, with the best results from three or more strokes. **[V-cite]** — [arXiv 2302.08498](https://arxiv.org/pdf/2302.08498v1.pdf)
- Windows mouse wheel: one notch = WHEEL_DELTA 120, and many browsers scroll about 100 px or 3 lines per notch. **[UNVERIFIED]**: platform convention from background knowledge, not a peer-reviewed measurement.

### Inferences
- A scroll generator should emit discrete notch events in bursts with irregular gaps, with reading-paced intervals of a few seconds between bursts on text pages and faster ones on image-heavy pages. On touch, strokes should have curved trajectories, accelerate-decelerate velocity, and non-zero pressure and area variation.

### Gaps
- No peer-reviewed reference distributions were found this session for wheel-notch inter-event times, scroll velocity, or reading-scroll dwell on desktop. This needs further search (e.g., the eye-tracking/scroll reading literature or the "scroll as implicit feedback" IR literature).

---

## 5. Click behaviour

### Takeaway
No peer-reviewed millisecond reference value for mouse click (press-release) duration or hover-before-click was verified this session. The vendor literature agrees qualitatively that human click durations are tens of milliseconds and *vary*, while bots show identical or near-zero durations.

### Cited Findings
- Vendor claim, not peer-reviewed: real presses last "tens of milliseconds", and identical intervals or same-millisecond pairs indicate automation. — [bureau.id](https://bureau.id/blog/mouse-movement-behavioral-patterns-can-reliably-tell-bots-from-humans)
- Vendor claim: humans vary in click duration, while bots often repeat the same value. — [fraudblocker](https://fraudblocker.com/articles/mouse-movement-detection)
- Keypress duration (the keyboard analogue) is about 116 ms on average (SD ≈ 23) across 168k typists **[V]**. This is a plausible but non-equivalent proxy. — [Dhakal 2018](https://www.pokristensson.com/pubs/DhakalEtAlCHI2018.pdf)
- Mouse reaction time before movement is about 240 ms, and after the last submovement the cursor settles over the target (Phillips & Triggs). **[V]** — [Phillips & Triggs 2000](https://distantreader.org/stacks/journals/ajis02/ajis02-269.htm)

### Inferences
- Until a peer-reviewed source is found, parameterise mouse click hold as a right-skewed distribution in roughly the 60-150 ms range, by analogy with keypress duration. Flag this as an assumption in the thesis. The double-click interval must fall below the OS threshold (500 ms default on Windows **[UNVERIFIED]**).

### Gaps
- Peer-reviewed click-duration, double-click interval and hover-dwell reference values. Candidate sources not checked: the Balabit or SapiMouse raw logs (which contain button state events, so these values could be *computed* directly) and Ahmed & Traore 2007 (IEEE TDSC) mouse-dynamics features.

---

## 6. Open datasets (names, size, links)

### Takeaway
Several public datasets exist. The Aalto 136M and CMU benchmark cover keystrokes. Balabit, SapiMouse and the BeCAPTCHA-Mouse benchmark cover mouse movement, and Touchalytics covers touch. SapiMouse and Balabit could also serve as sources from which to *measure* click and pause reference values.

### Cited Findings
- **Aalto 136M Keystrokes**: 168,000 participants, 136M keystrokes, with key down and up timestamps. — [userinterfaces.aalto.fi/136Mkeystrokes](https://userinterfaces.aalto.fi/136Mkeystrokes/) **[V]**
- **CMU Keystroke Benchmark (Killourhy & Maxion)**: 51 subjects × 400 repetitions of `.tie5Roanl`. — [benchmark page](https://roymaxion.github.io/projects/keystroke-benchmark/benchmark-data-set.html) **[V-cite]**
- **Balabit Mouse Dynamics Challenge (2016)**: described as the first public mouse-dynamics dataset, released for a competition, with training and test sessions for 10 users. The 10-user count is confirmed via a derivative Mendeley dataset. — [Balabit release post](https://medium.com/balabit-unsupervised/releasing-the-balabit-mouse-dynamics-challenge-data-set-a15a016fba6c); [Mendeley derivative](https://data.mendeley.com/datasets/9rv9s3v2br/1) **[V-cite]**
- **SapiMouse (2020)**: 120 subjects (92 male, 28 female) from Sapientia University, collected with a browser JavaScript logger (timestamp, button, state, x, y). Each subject did a 3-minute and a 1-minute session. — [dataset page](https://www.ms.sapientia.ro/~manyi/sapimouse/sapimouse.html); [GitHub](https://github.com/margitantal68/sapimouse) **[V-cite]**
- **BeCAPTCHA-Mouse Benchmark**: human trajectories from Shen et al. (58 users) plus synthetic trajectories. — [GitHub](https://github.com/BiDAlab/BeCAPTCHA-Mouse) **[V]**
- **Touchalytics**: 41 users, Android swipe data. — [mariofrank.net/touchalytics](http://www.mariofrank.net/touchalytics/index.html) **[V]**
- **ReMouse** (repeat sessions from the same users) and **DELBOT-Mouse** were mentioned in search results only. **[UNVERIFIED]**
- **DFL mouse dataset**: not found. **[UNVERIFIED]**: it may be the Antal "Dynamics of Free Living" or a similarly named set; this was not confirmed.

### Inferences
- The SapiMouse and Balabit raw logs give a defensible way to derive click-duration, pause and velocity reference distributions *empirically*, closing the gaps in sections 1 and 5 without relying on vendor claims.

### Gaps
- Licences and terms of use for each dataset were not checked.
- The DFL dataset, ReMouse and DELBOT-Mouse were not verified.
