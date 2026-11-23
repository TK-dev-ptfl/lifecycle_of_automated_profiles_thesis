# Content- and social-level behaviour distinguishing human from automated accounts (incl. LLM-generated content)

Verification legend: **[V]** = authors/venue/year (and DOI where given) confirmed in this session from the publisher, arXiv, dblp or ACL Anthology record. **[V-abs]** = confirmed, but the numbers come from the abstract or a secondary summary, not the full text. **[U]** = not verified in this session (comes from prior knowledge); check before citing.

---

## Q1. Action mix and participation inequality (90-9-1 vs measured lurker ratios; Reddit vote/comment/post ratios)

### Takeaway
The "90-9-1" rule is a heuristic from the grey literature. Where it has been measured, participation is very unequal: in four health forums under 25% of members ever posted and "superusers" wrote about 75% of content, and on Reddit the top 1% of commenters wrote about 25% of comments. No peer-reviewed study I found gives a full lurker : voter : commenter : poster split for Reddit, because vote-level data is not public.

### Cited Findings
- **Nielsen (2006), "Participation Inequality"** (Nielsen Norman Group web article, grey literature) is the origin of the 90-9-1 framing: 90% lurk, 9% contribute occasionally, 1% account for most contributions. **[U]**: the URL was not fetched in this session. Wikipedia's "1% rule" page summarises the heuristic and its lineage — [Wikipedia: 1% rule](https://en.wikipedia.org/wiki/1%25_rule)
- **van Mierlo (2014)**, "The 1% rule in four digital health social networks: an observational study", *JMIR* 16(2):e33, DOI 10.2196/jmir.2966, PMID 24496109 **[V]**. Data: four moderated health forums (AlcoholHelpCenter, DepressionCenter, PanicCenter, StopSmokingCenter), 63,990 actors, 578,349 posts. Under 25% of actors posted at least once. Weighted share of content: lurkers 1.3%, contributors 24.0%, superusers 74.7%. The author concludes the 1% rule held in all four networks — [JMIR](https://jmir.org/2014/2/e33); [PubMed](https://pubmed.ncbi.nlm.nih.gov/24496109/)
- A computational test of the 1% rule on Reddit and Twitter (eScholarship PDF) found that in January 2015 the most active 1% of Reddit users wrote about 25% of all comments. **[U]**: I did not confirm the authors or venue; the summary describes it as a 2023 paper — [eScholarship PDF](https://escholarship.org/content/qt69z1n0dv/qt69z1n0dv.pdf)
- **Oswald, Schulz & Lorenz-Spreen (2025)**, "Disentangling participation in online political discussions with a collective field experiment", *Science Advances* 11, eady8022 (10 Dec 2025) **[V-abs]**. Design: 520 US participants in six private Reddit communities discussing 20 political issues over 4 weeks. Findings:
  - Lurking (posting nothing) was most common among participants who saw the discussions as toxic, disrespectful or unconstructive. Among those who did post, the same perceptions predicted posting more.
  - Paying $2 per day with at least one serious comment (capped at $40) narrowed the participation gap. A civility-norm treatment had no detectable effect. Participation inequality stayed high either way.
  - Upvotes were associated with more activity the next day.
  - Sources: [TU Dresden record](https://fis.tu-dresden.de/portal/en/publications/disentangling-participation-in-online-political-discussions-with-a-collective-field-experiment(ba3ca217-1b83-4718-bc80-39ef4e11a8c7).html); [MPIB summary](https://www.mpib-berlin.mpg.de/other-highlights/online-discussions); [PsyPost](https://www.psypost.org/how-online-toxicity-silences-the-majority-and-fuels-power-users/)
- Social Media Lab (Ryerson/TMU) blog analysis: about 250k posts and comments from 13 "ask" subreddits in 2015. Active users both posted and commented, with a slight preference for commenting. This is grey literature — [Social Media Lab](https://socialmedialab.ca/2016/10/12/examining-posting-vs-commenting-behaviour-on-reddit/)
- **Singer et al. (2014)**, "Evolution of Reddit: From the Front Page of the Internet to a Self-referential Community?" (WWW'14 companion; arXiv 1402.1386). It describes how submissions shifted over time toward self-posts and community-referential content. **[V-abs]**: the venue comes from prior knowledge, the arXiv listing was seen in search — [arXiv](https://arxiv.org/pdf/1402.1386)

### Inferences
- A realistic Reddit persona should do far more passive actions (reading, scrolling, voting) than writing actions, and far more comments than posts. The literature supports the inequality and the order (read > vote > comment > post), but not a precise ratio. Any specific ratio such as 40:30:25:5 is anecdotal.
- Activity is heavy-tailed. A synthetic population where every account has similar activity levels would be an obvious population-level signal; a power-law-like spread is more realistic.
- Transferability: van Mierlo measured moderated health forums, and the Science Advances study used recruited, paid participants in private subreddits. Both point in the same direction as Reddit, but their absolute numbers should not be applied to Reddit directly.

### Gaps
- No peer-reviewed measurement of Reddit's voting-to-commenting-to-posting ratio per user was found. Reddit does not expose per-user votes, and vote counts are fuzzed or restricted for third parties.
- No measured read-to-act ratio (pageviews or dwell time per action) on Reddit was found in open literature.
- Nielsen 2006 was not fetched directly in this session.

---

## Q2. Community choice: how users pick and spread across subreddits; newcomer behaviour

### Takeaway
On Reddit, users who spread across many communities stay active longer. Whether a user becomes loyal to a community shows up in their first interactions. Large community-embedding studies show that newcomers can shift a platform's overall structure, for example driving 2016 political polarisation.

### Cited Findings
- **Tan & Lee (2015)**, "All Who Wander: On the Prevalence and Characteristics of Multi-community Engagement", *WWW 2015*, pp. 1056–1066; arXiv 1503.01180 **[V]** (dblp). Data: Reddit and DBLP. Findings:
  - Users keep exploring new communities over their lifetime and do not settle into a fixed set.
  - Users who spread across more communities stay active longer.
  - Multi-community features improve prediction of future activity beyond a baseline that uses time gaps between posts.
  - Sources: [dblp](https://dblp.org/rec/conf/www/TanL15.html); [arXiv](https://arxiv.org/abs/1503.01180v2); [summary](https://liner.com/review/all-who-wander-on-prevalence-and-characteristics-multicommunity-engagement)
- **Hamilton, Zhang, Danescu-Niculescu-Mizil, Jurafsky & Leskovec (2017)**, "Loyalty in Online Communities", *ICWSM* 11(1):540–543, DOI 10.1609/icwsm.v11i1.14972 **[V]**. Reddit data. Findings:
  - Loyalty shows up in consistent behaviours across a wide range of communities.
  - Loyal communities have denser user–user interaction networks and lower rates of triadic closure.
  - A user's propensity to become loyal is visible from their first interactions with a community.
  - Sources: [AAAI OJS](https://ojs.aaai.org/index.php/ICWSM/article/view/14972); [arXiv](https://arxiv.org/pdf/1703.03386)
- **Waller & Anderson (2021)**, "Quantifying social organization and political polarization in online platforms", *Nature* 600:264–268, DOI 10.1038/s41586-021-04167-x **[V]**. The preprint was titled "Community embeddings reveal large-scale cultural organization of online platforms". Findings:
  - Embeddings of 10,000 subreddits were built from 5.1 billion comments posted 2005–2018. Communities are positioned by who comments in them, which is a co-membership signal.
  - Reddit polarised sharply around the 2016 US election.
  - The platform-level shift was 2.17 times what it would have been without new users. Newcomers were a minority but drove most of the polarisation.
  - Sources: [RePEc/Nature](https://ideas.repec.org/a/nat/nature/v600y2021i7888d10.1038_s41586-021-04167-x.html); [arXiv](https://arxiv.org/abs/2010.00590v3); [U Toronto news](https://web.cs.toronto.edu/news-events/news/political-polarization-reddit)
- The earlier **Waller & Anderson (2019)** paper, "Generalists and Specialists: Using Community Embeddings to Quantify Activity Diversity in Online Platforms" (*WWW 2019*, DOI 10.1145/3308558.3313729), defines a user's generalist–specialist score from the spread of their comments in community-embedding space and links it to user outcomes. **[U]**: the DOI appeared in a search result (unpaywall link) but I did not confirm the title or findings in this session — [unpaywall](https://unpaywall.org/10.1145%2F3308558.3313729)

### Inferences
- Human users have coherent portfolios of subreddits: communities that are close in embedding space, with gradual exploration over time. A bot fleet that picks subreddits at random, or where every account has the same portfolio, would be detectable with exactly the embedding methods Waller & Anderson use.
- Because loyalty is visible from early interactions, a new account's first few contributions in a community carry a lot of information. Newcomer behaviour is a strong signal for detection, and an important target when designing a realistic bot.
- Transferability: all three core studies use Reddit, so this section applies directly.

### Gaps
- I did not retrieve specific measured values for the typical number of subreddits per user, or for exploration rates per month, from the full texts.
- The Waller & Anderson 2019 generalist–specialist findings are unverified, as noted above.

---

## Q3. Feature-based social bot detection: Botometer lineage, Cresci, deep models, TwiBot benchmarks, generalisation

### Takeaway
Classic detectors such as BotOrNot/Botometer and Cresci's work use more than a thousand features covering profile metadata, friends, network, timing, content and sentiment. They report very high in-sample scores (AUC above 0.95). Independent benchmark work shows these scores mostly reflect how each dataset was collected: shallow rules match state-of-the-art models, and models do not transfer between datasets. Almost all of this evidence comes from Twitter.

### Cited Findings
- **Davis, Varol, Ferrara, Flammini & Menczer (2016)**, "BotOrNot: A System to Evaluate Social Bots", *WWW '16 Companion*, pp. 273–274, DOI 10.1145/2872518.2889302. **[U]**: from prior knowledge, not re-checked in this session. It introduced a public random-forest system with more than 1,000 features in six classes: network, user, friends, temporal, content and sentiment.
- **Varol, Ferrara, Davis, Menczer & Flammini (2017)**, "Online Human-Bot Interactions: Detection, Estimation, and Characterization", *ICWSM* 11:280–289 **[V]**. Findings:
  - Uses more than a thousand features from friends, tweet content and sentiment, network patterns and activity time series.
  - Estimates that 9–15% of active Twitter accounts are bots.
  - Simple bots tend to interact with more human-like bots.
  - Clustering finds bot subclasses such as spammers, self-promoters and accounts that post from connected apps.
  - The exact figure of "1,150 features" was not confirmed.
  - Source: [AAAI OJS](https://ojs.aaai.org/index.php/ICWSM/article/view/14871)
- **Yang, Varol, Hui & Menczer (2020)**, "Scalable and Generalizable Social Bot Detection through Data Selection", *AAAI* 34(01):1096–1103, DOI 10.1609/aaai.v34i01.5460 **[V]**. Findings:
  - The model uses only minimal account metadata, which lets it run on the full public tweet stream.
  - Training on a carefully selected subset of datasets generalises better than training on all the data.
  - It is a random forest, with SHAP used for interpretability.
  - Third-party accuracy figures (TwiBot-20 81.6, TwiBot-22 62.3, Cresci-15 77.1) are unverified.
  - Source: [AAAI OJS](https://ojs.aaai.org/index.php/AAAI/article/view/5460)
- **Sayyadiharikandeh, Varol, Yang, Flammini & Menczer (2020)**, "Detection of Novel Social Bots by Ensembles of Specialized Classifiers" (CIKM 2020), is the paper behind Botometer v4. **[U]**: not verified in this session.
- **Cresci, Di Pietro, Petrocchi, Spognardi & Tesconi (2015)**, "Fame for sale: Efficient detection of fake Twitter followers", *Decision Support Systems* 80:56–71, DOI 10.1016/j.dss.2015.09.003 **[V]**. Findings:
  - Built a baseline dataset of known humans and fake followers.
  - Most detection rules circulated by the media performed poorly.
  - Academic spambot features worked well.
  - Proposed a lightweight classifier that ranks features by how costly they are to crawl.
  - Accuracy above 95% is reported only by a third party and is unverified.
  - Sources: [arXiv](https://arxiv.org/abs/1509.04098v2); [dblp](https://dblp1.uni-trier.de/rec/journals/dss/CresciPPST15.html)
- **Cresci, Di Pietro, Petrocchi, Spognardi & Tesconi (2017)**, "The Paradigm-Shift of Social Spambots: Evidence, Theories, and Tools for the Arms Race", *WWW '17 Companion* (Web Science track, Perth); arXiv 1701.03017 **[V]**. Findings:
  - A newer generation of "social spambots" mimic humans.
  - Established techniques, Twitter's own enforcement, and human crowd annotators largely failed to detect them.
  - Specific human-accuracy percentages were not confirmed from the full text.
  - Sources: [arXiv](https://arxiv.org/abs/1701.03017?context=cs); [UniPi record](https://arpi.unipi.it/handle/11568/1054010)
- **Kudugunta & Ferrara (2018)**, "Deep neural networks for bot detection", *Information Sciences* 467:312–322, DOI 10.1016/j.ins.2018.08.019 **[V-abs]**. Findings:
  - A contextual LSTM takes tweet text plus user-metadata features as auxiliary input.
  - It reaches AUC above 96% from a single tweet and above 99% at account level.
  - It uses SMOTE-style oversampling from about 3k labelled examples.
  - Source: [arXiv](https://arxiv.org/abs/1802.04289v2)
- **Feng et al. (2022)**, "TwiBot-22: Towards Graph-Based Twitter Bot Detection", *NeurIPS 2022 Datasets & Benchmarks* **[V]**. It is a heterogeneous graph with 4 entity types and 14 relation types. The authors re-implemented 35 baselines on 9 datasets. Its predecessor, **TwiBot-20** (Feng et al., CIKM 2021), is **[U]**.
  - The finding usually cited from it, that graph-based methods do best and that performance drops across datasets, is **not confirmed** from the full text in this session.
  - Sources: [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2022/hash/e4fd610b1d77699a02df07ae97de992a-Abstract-Datasets_and_Benchmarks.html); [arXiv](https://arxiv.org/abs/2206.04564)
- **Hays, Schutzman, Raghavan, Walk & Zimmer (2023)**, "Simplistic Collection and Labeling Practices Limit the Utility of Benchmark Datasets for Twitter Bot Detection", *WWW '23*, pp. 3660–3669 **[V]**. Findings:
  - Shallow decision trees on a few features reach near-state-of-the-art accuracy on most benchmark datasets.
  - Datasets, even when pooled, do not generalise to out-of-sample datasets.
  - Predictions depend on each dataset's collection and labelling procedure rather than on fundamental differences between bots and humans.
  - Sources: [arXiv](https://arxiv.org/pdf/2301.07015); [MIT DSpace](https://dspace.mit.edu/handle/1721.1/172762)

### Inferences
- The feature families that recur across detectors are:
  - profile and metadata: account age, profile completeness, default image, username entropy or digits, follower/friend ratios
  - temporal: inter-event times and circadian rhythm
  - content: lexical, sentiment, URL and hashtag rates
  - network: reciprocity and interaction graph
- For Reddit, the analogues are account age and karma, the post/comment mix, the subreddit portfolio, timing, and reply-graph structure. Follower graphs matter much less on Reddit.
- Hays et al. matter for any thesis evaluation: a "human-like" score from one Twitter-trained detector is weak evidence. Evaluating against several detectors or feature families, plus a Reddit-native baseline, is more defensible.
- Transferability: almost all of this is Twitter/X. Reddit has no public follower graph and its own anti-spam signals are proprietary, so the feature transfer is partial.

### Gaps
- Botometer v4 (CIKM 2020) and BotOrNot (WWW 2016) were not re-verified in this session.
- I did not extract cross-dataset numbers from TwiBot-20/22.
- I found no peer-reviewed open Reddit-specific bot-detection benchmark comparable to TwiBot in this session.
- I did not find specific measured values for username patterns (e.g., the share of bot usernames with digit suffixes).

---

## Q4. Linguistic style features (stylometry, persona consistency, sentiment, lexical diversity)

### Takeaway
Detectors routinely include content and sentiment features (Botometer's content and sentiment classes, Kudugunta & Ferrara's tweet-text LSTM). Humans judge whether text is human-written using cues such as first-person pronouns, contractions and family topics. LLM text can produce these cues just as easily, and it can be tuned to be rated "more human than human".

### Cited Findings
- Varol et al. (2017) include tweet content and sentiment among the feature classes, alongside friends, network and timing — [AAAI OJS](https://ojs.aaai.org/index.php/ICWSM/article/view/14871)
- Kudugunta & Ferrara (2018) show that tweet text alone, combined with metadata, separates bots from humans at tweet level (AUC > 0.96) on their Twitter datasets — [arXiv](https://arxiv.org/abs/1802.04289v2)
- **Jakesch, Hancock & Naaman (2023)**, "Human heuristics for AI-generated language are flawed", *PNAS* (March 2023); arXiv 2206.07271 **[V-abs]**. Findings:
  - Across 6 experiments with N = 4,600, people could not detect AI-written self-presentations in professional, hospitality and dating contexts. Accuracy was near chance.
  - People used first-person pronouns, contractions and family topics as cues of human authorship.
  - AI can be tuned to exploit these cues so that its text is rated more human than real human text.
  - Sources: [arXiv](https://arxiv.org/abs/2206.07271v4); [NSF PAR](https://par.nsf.gov/servlets/purl/10463192); [Cornell CIS](https://cis.cornell.edu/node/2510)
- Persona consistency: the fox8 botnet was identifiable partly through self-revealing LLM artefacts (see Q5), which shows that inconsistent or leaky personas are a detection vector — [JQD:DM](https://journalqd.org/article/view/5848)

### Inferences
- Standard style features include lexical diversity (type–token ratio), sentiment variance, readability, punctuation and emoji rates, and stylometric consistency across posts by the same account. A persona that drifts in style, or that is identical across accounts, is detectable.
- Human-judged "humanness" is a poor ground truth (Jakesch). Thesis evaluation should not rely on human raters alone.

### Gaps
- I found no verified paper that reports specific lexical-diversity or sentiment values separating Reddit bots from humans.
- Stylometric persona-consistency detection for LLM bots (e.g., authorship-verification approaches) was not searched in depth.

---

## Q5. LLM-generated content: LLM botnets, detectability of LLM text, LLM bots on Reddit/Twitter, Zurich/CMV incident

### Takeaway
Detecting LLM text is fragile. Zero-shot and watermark detectors work in controlled settings but are beaten by paraphrasing, and theory says the best possible detector approaches chance as models improve. In the wild, the fox8 LLM botnet was caught through coordination patterns and self-revealing phrases, not by LLM-text classifiers. LLMs can also be used to make bots evade graph and text detectors, and LLM-based detectors are the more robust counter. On Reddit, the 2025 Zurich r/changemyview experiment showed undisclosed LLM accounts going unnoticed for months while scoring well above the human persuasion baseline. It ended in a ban, a threatened lawsuit, and the results being withdrawn.

### Cited Findings
- **Yang & Menczer (2024)**, "Anatomy of an AI-powered malicious social botnet", *Journal of Quantitative Description: Digital Media* (ICWSM 2024 special issue), DOI 10.51685/jqd.2024.icwsm.7; arXiv 2307.16336 (July 2023) **[V]**. Findings:
  - The "fox8" network had 1,140 Twitter accounts apparently using ChatGPT.
  - The accounts formed a dense cluster of fake personas that shared stolen images, replied to and retweeted each other, and promoted suspicious sites.
  - They were identifiable by coordination patterns, and in the preprint by self-revealing phrases such as "as an AI language model".
  - State-of-the-art LLM-content classifiers could not reliably separate them from human accounts.
  - Sources: [JQD:DM](https://journalqd.org/article/view/5848); [arXiv/ar5iv](https://ar5iv.labs.arxiv.org/html/2307.16336)
- **Gehrmann, Strobelt & Rush (2019)**, "GLTR: Statistical Detection and Visualization of Generated Text", *ACL 2019 System Demonstrations* (P19-3019) **[V]**. Showing token-rank statistics raised untrained human detection of generated text from 54% to over 72% — [ACL Anthology](https://aclanthology.org/P19-3019/)
- **Mitchell, Lee, Khazatsky, Manning & Finn (2023)**, "DetectGPT: Zero-Shot Machine-Generated Text Detection using Probability Curvature", *ICML 2023* (oral); arXiv 2301.11305 **[V]**. It is zero-shot and uses probability curvature. On fake news from GPT-NeoX-20B it raised AUROC from 0.81 (best zero-shot baseline) to 0.95. That figure is for this setting only, not across models — [arXiv](https://arxiv.org/abs/2301.11305); [ICML](https://icml.cc/virtual/2023/oral/25525)
- **Kirchenbauer, Geiping, Wen, Katz, Miers & Goldstein (2023)**, "A Watermark for Large Language Models", *ICML 2023* (Outstanding Paper) **[V-abs]**; the author list beyond Kirchenbauer comes from prior knowledge. Method:
  - At each generation step the vocabulary is split pseudo-randomly into green and red lists, and the model is softly biased toward green tokens.
  - Detection uses a one-proportion z-test on the green-token count.
  - The text must come from a cooperating, watermarking provider, so this does not apply to open-weight models used by adversaries.
  - Sources: [arXiv](https://arxiv.org/pdf/2301.10226v3.pdf); [ICLR 2024 slides citing award](https://iclr.cc/media/iclr-2024/Slides/18588_RThjGlq.pdf)
- **Sadasivan, Kumar, Balasubramanian, Wang & Feizi**, "Can AI-Generated Text be Reliably Detected?", arXiv 2303.11156 (v4 Jan 2025) **[V-abs]**. It is a preprint; I could not confirm a peer-reviewed venue (TMLR is claimed elsewhere, unconfirmed). Findings:
  - Recursive paraphrasing cut watermark detection from 99.3% to 9.7% TPR at 1% FPR, with only small quality loss.
  - It also attacks neural, zero-shot and retrieval detectors.
  - Theoretical result: the best detector's AUROC is bounded by the total-variation distance between the human and machine text distributions.
  - Source: [arXiv](https://arxiv.org/abs/2303.11156v4)
- **Feng, Wan, Wang, Tan, Luo & Tsvetkov (2024)**, "What Does the Bot Say? Opportunities and Risks of Large Language Models in Social Media Bot Detection", *ACL 2024* (long), pp. 3580–3601 **[V]**. Findings:
  - Instruction-tuning an LLM on only 1,000 labelled examples beat state-of-the-art detectors by up to 9.1%.
  - LLM-guided edits to a bot's text and network, such as choosing whom to unfollow so the bot "appears more human", cut existing detectors' performance by up to 29.6%.
  - LLM-based detectors were more robust to LLM-designed bots.
  - Sources: [ACL Anthology](https://aclanthology.org/2024.acl-long.196); [arXiv](https://arxiv.org/abs/2402.00371v2)
- **Jakesch et al. (2023, PNAS)**: humans cannot tell LLM self-presentations apart from human ones (see Q4) — [arXiv](https://arxiv.org/abs/2206.07271v4)
- **University of Zurich / r/changemyview (CMV) experiment, 2024–2025** (news and grey literature only; the work was never peer-reviewed or published):
  - **What was done:** Between about November 2024 and March 2025, researchers ran undisclosed LLM-driven accounts on r/changemyview. Reported scale differs between sources: "over 1,000 posts", 1,061 discussions, or about 1,700–1,783 comments — [Decrypt](https://decrypt.co/316976/secret-reddit-experiment-using-ai-personas-sparks-ethics-scandal-in-academia?amp=1); [Dataconomy](https://dataconomy.com/2025/04/29/the-reddit-experiment-that-exposed-ai-quiet-power-to-persuade)
  - **Personas:** Fabricated identities included a rape survivor, a trauma counsellor, and a "Black man opposed to Black Lives Matter". Some conditions personalised replies using inferred attributes of the original poster — [Decrypt](https://decrypt.co/316976/secret-reddit-experiment-using-ai-personas-sparks-ethics-scandal-in-academia?amp=1); [Live Science](https://www.livescience.com/technology/artificial-intelligence/ai-researchers-ran-a-secret-experiment-on-reddit-users-to-see-if-they-could-change-their-minds-and-the-results-are-creepy)
  - **Reported results:** The draft extended abstract reportedly gives persuasion rates 3–6 times the human baseline of about 3%, and coverage cites 137 deltas. The draft is hosted by Retraction Watch, but I could not extract its text in this session, so these numbers come from secondary coverage — [Retraction Watch-hosted draft](https://retractionwatch.com/wp-content/uploads/2025/04/ExtendedAbstract-Zurich-AI-Reddit.pdf); [Dataconomy](https://dataconomy.com/2025/04/29/the-reddit-experiment-that-exposed-ai-quiet-power-to-persuade)
  - **Detection:** The accounts were not flagged by the community during the study. The moderators were told only afterwards, by the researchers — [Live Science](https://www.livescience.com/technology/artificial-intelligence/ai-researchers-ran-a-secret-experiment-on-reddit-users-to-see-if-they-could-change-their-minds-and-the-results-are-creepy)
  - **Ethics and consequences:**
    - The Faculty of Arts and Social Sciences ethics committee had called the study "exceptionally challenging" and advised better justification and informing participants. The advice was not binding.
    - Reddit's chief legal officer Ben Lee called it "deeply wrong on both a moral and legal level" and said Reddit would pursue formal legal action. Reddit banned the accounts.
    - The CMV moderators filed a complaint.
    - UZH said it would investigate and review its assessment processes, and the researchers decided not to publish.
    - Sources: [Decrypt](https://decrypt.co/316976/secret-reddit-experiment-using-ai-personas-sparks-ethics-scandal-in-academia?amp=1); [Live Science](https://www.livescience.com/technology/artificial-intelligence/ai-researchers-ran-a-secret-experiment-on-reddit-users-to-see-if-they-could-change-their-minds-and-the-results-are-creepy)

### Inferences
- For the thesis, content-level LLM detection is the weakest link for a defender. Behavioural and coordination signals (Yang & Menczer) and population-level structure (Q1–Q2) carry more weight. A study of human-like automated profiles should therefore treat action mix, timing, community portfolio and cross-account coordination as the main dimensions to evaluate, not just text.
- The Zurich case is the closest Reddit-specific precedent. It shows that LLM accounts can go unnoticed on Reddit for months, and that deploying undisclosed bots on live communities without consent has severe ethical, legal and platform consequences. That supports the thesis's consented, separate Social Lab design over live-Reddit deployment.
- Transferability: fox8, TwiBot and Feng et al. are Twitter. Zurich/CMV is Reddit. DetectGPT, GLTR, watermarking and Sadasivan are platform-agnostic text studies, usually run on longer passages than typical Reddit comments, and detection is harder on short text.

### Gaps
- I could not read the Zurich draft directly, so the per-condition persuasion rates (generic, personalised, community-aligned) and the models used are unverified. Scale figures conflict between sources (about 1,000 vs about 1,700 comments).
- No 404 Media primary article was retrieved.
- I found no peer-reviewed 2024–2026 study of detecting LLM bots on Reddit specifically in the searches done. Searching ICWSM 2025/2026 and CSCW for "LLM bots Reddit detection" is recommended.
- Reddit's own enforcement statistics for AI-generated accounts were not searched.
- Agent-based LLM social simulations (e.g., generative-agent social networks) were not covered within this search budget.
