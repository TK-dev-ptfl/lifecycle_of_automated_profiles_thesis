# Reddit enforcement, account trust and research on bots/inauthentic accounts on Reddit

Research date: 2026-11-16. Tool-call budget was limited (~17 calls). Several official Reddit pages (redditinc.com, support.reddithelp.com) **blocked automated fetching (HTTP 403 / fetch refused)**, so some official figures are taken from a third-party aggregator of Reddit's transparency reports (redditwatch.org) or from press coverage, and are labelled that way. Every figure marked [AGGREGATOR] or [GREY] should be checked against the primary report before it goes into the thesis.

Source-quality labels:
- [OFFICIAL]: Reddit Inc. document, or a direct quote from a Reddit official carried by reputable press.
- [PEER]: peer-reviewed venue.
- [PREPRINT]: arXiv, not peer-reviewed.
- [PRESS]: reputable news outlet.
- [AGGREGATOR]: third-party compilation of official figures.
- [GREY]: marketing blogs, vendor guides, forum lore. Treat as weak evidence only.

---

## 1. Reddit's official enforcement mechanisms and numbers (transparency reports, admin vs. moderator removals, ban evasion)

### Takeaway
Reddit's transparency reports show that **spam and "content manipulation" dominate admin (platform-level) enforcement**. Admins accounted for 99.76% of admin removals in 2020 and 91.8% in 2021, and spam was 54% of admin removals in H2 2025. Most non-spam removals are done by volunteer moderators, and a large and growing share of those are automated by AutoModerator (58.9% of moderator removals in 2021, about 69% in 2022). Account sanctions run at roughly 2.6–4.4 million per half-year in 2023–2025. Reddit does not report a permanent/temporary split, and it has never published a standalone ban-evasion count. In H2 2024 it reclassified ban-evasion actions out of "spam".

### Cited Findings
**Admin vs. moderator removals and the spam share**
- 2019 [AGGREGATOR, from the official 2019 report]: admins removed 53,047,580 items, including spam and scaled manipulation. Only 222,309 of these were Content Policy removals excluding spam/manipulation. Moderators removed 84,140,588 items. — [Reddit Watch](https://redditwatch.org/transparency-reports); primary: [Reddit Transparency Report 2019](https://redditinc.com/policies/transparency-report-2019)
- 2019 [AGGREGATOR]: 7,586,136 accounts were suspended for content manipulation, against 55,994 for other Content Policy violations. — [Reddit Watch](https://redditwatch.org/transparency-reports)
- 2020 [PRESS]: of the roughly 85 million items removed by Reddit admins, 99.76% were spam or "content manipulation" such as brigading and astroturfing. — [TechCrunch, 16 Feb 2021](https://techcrunch.com/2021/02/16/reddits-transparency-report-shows-a-big-spam-problem-and-relatively-few-government-requests/amp/). Axios reported that Reddit removed about 6% of the content on the platform in 2020. — [Axios](https://axios.com/2021/02/16/reddit-content-removal-2020)
- 2020 [AGGREGATOR]: moderators removed 148,137,254 items, AutoMod included. — [Reddit Watch](https://redditwatch.org/transparency-reports); primary: [2020 report](https://redditinc.com/policies/transparency-report-2020)
- 2021 [AGGREGATOR]: admins made 37% of all removals. 91.8% of admin removals were content manipulation and 8.2% were Content Policy removals. Moderators removed 175,860,440 items, 58.9% of them proactive AutoModerator removals. Content manipulation and spam made up 87% of all account sanctions. — [Reddit Watch](https://redditwatch.org/transparency-reports); primary: [2021 report](https://redditinc.com/policies/transparency-report-2021-2)
- 2022 [AGGREGATOR]: 316,781,583 posts, comments and PMs were removed in total. Admins accounted for 39% and moderators for 58%. About 69% of moderator removals were proactive AutoMod removals. There were 6,195,381 account suspensions/bans. — [Reddit Watch](https://redditwatch.org/transparency-reports); primary: [2022 report](https://redditinc.com/policies/2022-transparency-report)
- H1 2024 [OFFICIAL PDF, read only as a fragmented search snippet]: about 3.1% of all content created was removed. Excluding spam and other content manipulation, moderators performed 77.5% of removals. A "31.7%" share of admin removals is attributed to "other Content Policy violations", and the text is too fragmented to confirm what the 66.5% figure refers to. A third-party guide says spam/content manipulation made up 58.7% of account violations. — [Reddit Transparency Report Jan–Jun 2024 (PDF)](https://40687240.fs1.hubspotusercontent-na1.net/hubfs/40687240/Reddit%20Inc/Content/Transparency%20Reports/RTR%20H1%202024/Reddit%20Transparency%20Report%20_%20January%20to%20June%202024%20PDF.pdf) (the full PDF exceeded the fetch size limit, so these figures are unverified in full text); [upvotegg (GREY)](https://upvotegg.com/blog/reddit-account-banned)
- H1 2025 [search snippet citing the official report, unverified in full text]: admins removed 55.1 million posts and comments, 40.9 million of them for spam. 430,544 subreddits were removed, 316,399 of them for spam. — summarised via [Statista (search result)](https://www.statista.com/statistics/1255249/reddit-content-removed-by-violation)
- H2 2025 [AGGREGATOR]: admins removed 54,399,238 posts and comments, with spam at 54% of admin removals. — [Reddit Watch](https://redditwatch.org/transparency-reports); primary: [H2 2025 report](https://redditinc.com/policies/transparency-report-july-to-december-2025-reddit)
- The H1 2025 snippet (about 74% spam) and the H2 2025 aggregator figure (54% spam) differ a lot. The cause may be a change in definitions, such as the ban-evasion reclassification below or a different denominator. **Unresolved, check the primary reports.**

**Account sanctions over time [AGGREGATOR]** (these count sanctions, not distinct accounts, and exclude warnings) — [Reddit Watch](https://redditwatch.org/transparency-reports)

| Period | Temp + permanent suspensions/bans | Warnings |
|---|---|---|
| 2022 (full year) | 6,195,381 | n/a |
| H1 2023 | 3,578,733 | n/a |
| H2 2023 | 3,930,885 | 331,072 |
| H1 2024 | 4,410,615 | 821,332 |
| H2 2024 | 4,101,197 | 798,681 (ban-evasion actions reclassified out of spam) |
| H1 2025 | 2,613,473 | 1,055,711 |
| H2 2025 | 3,181,420 | 1,097,979 |

- No period reports a permanent vs. temporary split, and there is no separate ban-evasion count. The only ban-evasion item in the reports is the H2 2024 reclassification note. — [Reddit Watch](https://redditwatch.org/transparency-reports)
- Spam was 70.8–76.7% of admin **community** (subreddit) bans in H1 2024–H2 2025. — [Reddit Watch](https://redditwatch.org/transparency-reports)
- The 2020 report listed ban evasion among the top reasons subreddits were banned, for example "r/bannedsub starts r/bannedsub2". — [TechCrunch](https://techcrunch.com/2021/02/16/reddits-transparency-report-shows-a-big-spam-problem-and-relatively-few-government-requests/amp/)

**State-sponsored / IRA accounts**
- [PRESS/OFFICIAL] In April 2018 Reddit said it had identified and banned 944 "suspicious" accounts believed to be linked to Russia's Internet Research Agency. Most had little or no engagement from users. — [TechCrunch, 11 Apr 2018](https://techcrunch.com/2018/04/11/reddit-bans-944-accounts-linked-to-russian-internet-research-agency)

**Bot volume, 2026**
- [GREY/secondary] A March 2026 report claims Reddit removes on average about 100,000 spam/bot accounts per day and is introducing mandatory human-verification challenges for accounts that trip behavioural or technical flags. This comes from a secondary aggregator, and I did not find the primary Reddit post. — [mexc.com news](https://www.mexc.com/news/981442)

### Inferences
- For an account-lifecycle thesis, the main fact is that **spam/content manipulation is enforced centrally by admins, mostly through proactive automated detection**, while community-norm enforcement is decentralised to moderators and AutoMod. An automated account therefore faces two independent filter layers.
- Sanctions of about 3–4 million per half-year against a user base of hundreds of millions mean sanction rates per account are low overall. Reddit publishes nothing per cohort, such as by account age, so new-account sanction rates cannot be derived from the reports.

### Gaps
- I could not fetch the redditinc.com primary pages, which were blocked. Exact 2023–2025 admin-removal spam percentages and proactive-detection shares need manual verification.
- Reddit does not publish ban-evasion counts, a permanent/temporary split, or sanction rates by account age.
- I did not retrieve the r/redditsecurity quarterly posts (e.g. "Q? Safety & Security Report"). The search engine did not index them.

---

## 2. Account-trust tooling: Contributor Quality Score, Reputation filter, Crowd Control, Ban Evasion filter, safety filters, shadowbans/suspensions, AutoMod gates

### Takeaway
Reddit offers moderators several opt-in trust filters: Crowd Control, the Ban Evasion filter, the Reputation filter, and Mature/Harassment safety filters. The Contributor Quality Score (CQS) is an account-level trust tier that AutoModerator can read. Official documentation was **not retrievable** (403). Most publicly available detail about CQS comes from grey literature, which agrees on five tiers (lowest, low, moderate, high, highest) and on vague inputs such as account age, verification, behaviour and IP/network signals. Reddit has not published a formula.

### Cited Findings
- [GREY] CQS has five tiers, "Lowest", "Low", "Moderate", "High" and "Highest". It is described as a trust rating separate from karma. — [Postpone blog](https://www.postpone.app/blog/understanding-reddits-contributor-quality-score); [upvotegg](https://upvotegg.com/blog/reddit-cqs)
- [GREY] Commonly cited CQS inputs are account age, email verification, IP stability/account security, karma quality, behaviour and engagement. Verified email is reportedly the one lever Reddit explicitly confirms. Suspensions, warnings and removals slow recovery. Accounts in the lowest tier can be filtered "regardless of karma". Moderators and AutoMod see the tier, not a number. — [Postpone](https://www.postpone.app/blog/understanding-reddits-contributor-quality-score); [signals.sh](https://signals.sh/blog/contributor-quality-score-reddit-how-to-increase); [upvote.net](https://upvote.net/blog/reddit-cqs)
- [GREY] Sources disagree on the starting tier for new accounts. Some say "Medium", others "Moderate", and one source calls Reddit's own explanation "maddeningly vague". — [redaccs.com (account-selling site, strong conflict of interest)](https://redaccs.com/reddit-cqs-guide/); [signals.sh](https://signals.sh/blog/contributor-quality-score-reddit-how-to-increase)
- Official help article (URL known, **fetch blocked, content unverified**): "What is the Contributor Quality Score?" — [Reddit Help](https://support.reddithelp.com/hc/en-us/articles/19023371170196-What-is-the-Contributor-Quality-Score)
- [GREY] The Reputation filter is opt-in for moderators and quietly sends posts from low-CQS accounts to the mod queue. Crowd Control holds or collapses content from users who are not yet trusted members of a given community. The Ban Evasion filter flags content from accounts linked to previously banned users, at a confidence level the moderator chooses, using multiple account signals. Reddit Premium does not bypass these filters. — [mediafa.st](https://www.mediafa.st/reddit-ban-prevention)
- [GREY/forum FAQ] Sitewide shadowbans exist. Removal limited to some communities usually comes from subreddit spam filters or AutoMod rules instead. AutoModerator can reproduce a shadowban-like effect for one user inside a single subreddit. Account status is checked or appealed at reddit.com/appeal. — [r/NewToReddit wiki mirror](https://lr.us.psf.lt/r/NewToReddit/wiki/common-questions/shadowbans); [r/ShadowBan 2018 guide (mirror)](https://lr.us.psf.lt/r/ShadowBan/comments/8a2gpk/an_unofficial_guide_on_how_to_avoid_being); [Postpone help](https://help.postpone.app/platforms/reddit/spam-suspensions-and-shadowbans)
- [GREY] The reported escalation path is: content removal, then warning, then temporary suspension (about 3–7 days), then permanent suspension, with steps skipped for severe violations. These durations are **unverified against an official source**. — [Postpone help](https://help.postpone.app/en/scheduling-posts/spam-suspensions-and-shadowbans-on-reddit)
- Users anecdotally report false-positive ban-evasion suspensions, such as an alt account used because the app switched accounts incorrectly, and difficult appeals. — [Blind (anecdote)](https://www.teamblind.com/post/permabanned-from-reddit-auiowp3b)
- [GREY] Some subreddits gate posting on minimum karma "to prevent spam". There is no universal threshold, because each subreddit configures AutoMod `account_age` and `karma` checks itself. — [nerdbot](https://nerdbot.com/2023/12/28/from-karma-to-cash-the-economics-of-buying-and-selling-reddit-accounts/); search synthesis, no single authoritative source

**API / bot rules**
- [GREY, conflicting details] Reddit introduced a "Responsible Builder Policy" around November 2025, reportedly announced in r/redditdev. It ends self-service Data API keys and requires pre-approval for API access. Bots, AI agents and "non-human operated accounts" must reportedly register for an App label and use a separate account. Commercial use and AI-training use need written approval. One source claims new requests close 31 Oct 2026 and the public Data API closes March 2027, which is **unverified**. — [reduck.ai](https://reduck.ai/use-cases/reddit-bot-rules-ai-agents); [molehill.io](https://molehill.io/blog/reddit_killed_self-service_api_keys_your_options_for_automated_reddit_integration); [redditapis.com](https://www.redditapis.com/blogs/reddit-data-api-2026)

### Inferences
- CQS is the closest public analogue to a platform-wide "trust score" that the thesis's lifecycle model could reference. Its inputs (age, verification, network/IP consistency, enforcement history) match typical account-trust features. Because Reddit exposes only the tier and AutoMod can read it, a single platform score can propagate into many per-community gates.
- Reddit's own bot policy requires disclosed, labelled bot accounts. Undisclosed automated accounts are outside the policy by definition, which matters for ethics/IRB framing.

### Gaps
- No official, fetched text for CQS, the Reputation filter, Crowd Control, the Ban Evasion filter (I believe it was announced in r/modnews in 2022, but **launch date unverified**), or the Responsible Builder Policy. Retrieve these manually from support.reddithelp.com, r/modnews, r/redditdev and redditinc.com.
- No documented official public list of CAPTCHA/human-verification triggers.
- Vote-manipulation detection: I found no official technical description beyond its inclusion in "content manipulation" counts.

---

## 3. Academic studies of bots, trolls, moderation and newcomers on Reddit

### Takeaway
Peer-reviewed work on Reddit **bots specifically** is thin compared with Twitter. Key items are Hurtado, Ray & Marculescu (2019 workshop paper, network-based bot detection on r/The_Donald) and Saeed et al.'s TrollMagnifier (arXiv 2021, trained on 335 Reddit-disclosed Russian troll accounts, found 1,248 more). Moderation research is strong. Jhaver et al. (TOCHI 2019; CSCW 2019 ×2) and Chandrasekharan et al. (CSCW 2018; Crossmod CSCW 2019) cover AutoModerator, removal transparency and norms. The 2025 University of Zurich r/changemyview experiment is a documented case of undisclosed LLM accounts being detected only through disclosure, after which Reddit banned the accounts.

### Cited Findings
**Bot / troll detection**
- Hurtado, Ray & Marculescu, "Bot Detection in Reddit Political Discussion", SocialSense'19 workshop (Montréal, 2019), DOI 10.1145/3313294.3313386 [PEER workshop]. The authors built post-to-post and user-to-user co-comment networks on r/The_Donald. A fully connected group of accounts whose names contained "bot" showed bot-like behaviour. The method is unsupervised and has no labelled ground truth. — [ACM DL PDF](https://dl.acm.org/doi/pdf/10.1145/3313294.3313386); [Semantic Scholar](https://www.semanticscholar.org/paper/Bot-Detection-in-Reddit-Political-Discussion-Hurtado-Ray/ca170f8442dd4ca0413568123563194be0d0e3b8); a 2026 follow-up calls it the first Reddit-specific bot-detection study: [EACL 2026 SRW, Polish Reddit bots](https://aclanthology.org/2026.eacl-srw.65.pdf)
- Saeed, Ali, Blackburn, De Cristofaro, Zannettou & Stringhini, "TROLLMAGNIFIER: Detecting State-Sponsored Troll Accounts on Reddit", arXiv:2112.00443 (Dec 2021). The detector was trained on 335 known Russian troll accounts identified by Reddit. It flagged 1,248 potential trolls, which the authors say expands Reddit's known set by over 300%. 66% of detected accounts show signs of "malicious instrumentation". — [arXiv](https://arxiv.org/abs/2112.00443). The arXiv page lists no peer-reviewed venue. I believe it appeared at IEEE S&P 2022, but **this is unverified**. The 335 trained accounts are fewer than the 944 Reddit announced in 2018, presumably the subset with usable activity data, **unverified**.
- A 2023 "Behaviour and Bot Analysis on Online Social Networks: Twitter, Parler, and Reddit" exists on ResearchGate. Its venue and authors are **unverified**. — [ResearchGate](https://www.researchgate.net/publication/372981439_Behaviour_and_Bot_Analysis_on_Online_Social_Networks_Twitter_Parler_and_Reddit)

**Moderation / AutoModerator**
- Jhaver, Birman, Gilbert & Bruckman, "Human-Machine Collaboration for Content Regulation: The Case of Reddit Automoderator", ACM TOCHI 26(5), Art. 31, 2019, DOI 10.1145/3338243 [PEER]. The authors moderated on Reddit for over a year and interviewed 16 moderators. They call for audit tools, shared tool repositories and a better human/machine division of labour. A related Georgia Tech write-up reports that about 22% of all Reddit submissions from March to October 2018 were removed. — [Medium (author summary)](https://medium.com/acm-cscw/human-machine-collaboration-for-content-regulation-the-case-of-reddit-automoderator-b6f4408cdaef); [MIT Tech Review](https://www.technologyreview.com/2019/10/30/75229/reddits-automoderator-automod-catches-more-than-any-human-could-but-its-still-imperfect/)
- Jhaver, Appling, Gilbert & Bruckman, "'Did You Suspect the Post Would be Removed?': Understanding User Reactions to Content Removals on Reddit", PACM HCI 3(CSCW), 2019, DOI 10.1145/3359294 [PEER]. The authors surveyed 907 users with removed posts. 41.8% had not noticed the removal until they were surveyed. Asked about posting again in that subreddit, 13.3% said "very unlikely" and 21.1% "unlikely". — [ACM DL](https://dl.acm.org/doi/10.1145/3359294); [PDF](http://eegilbert.org/papers/cscw19-jhaver-reactions.pdf)
- Jhaver, Bruckman & Gilbert, "Does Transparency in Moderation Really Matter?", PACM HCI 3(CSCW) Art. 150, 2019, DOI 10.1145/3359252 [PEER]. Users with prior removals who received removal explanations had lower odds of future removals. — [ACM DL PDF](https://dl.acm.org/doi/pdf/10.1145/3359252)
- Chandrasekharan, Samory, Jhaver, Charvat, Bruckman, Lampe, Eisenstein & Gilbert, "The Internet's Hidden Rules: An Empirical Study of Reddit Norm Violations at Micro, Meso, and Macro Scales", PACM HCI 2(CSCW) Art. 32, Nov 2018 [PEER]. The study analysed 2.8M moderator-removed comments from 100 top subreddits over 10 months, and found macro, meso and micro norms, with 8 macro norms. — [Illinois Experts](https://experts.illinois.edu/en/publications/the-internets-hidden-rules-an-empirical-study-of-reddit-norm-viol/)
- Chandrasekharan, Gandhi, Mustelier & Gilbert, "Crossmod: A Cross-Community Learning-based System to Assist Reddit Moderators", PACM HCI 3(CSCW), 2019, pp. 1–30 [PEER]. I verified the bibliographic entry only via a secondary bibliography. — [arXiv 2509.02926 bibliography](https://arxiv.org/pdf/2509.02926)
- CivilServant's r/science experiment (Matias) found that posting the rules increased newcomer participation, and with it the absolute number of newcomer comments removed. — [CivilServant / Citizens & Technology Lab](https://citizensandtech.org/2022/08/harassment-prevention-across-communities/) (I only saw a search summary. The original is J. N. Matias, PNAS 2019 "Preventing harassment and increasing group participation through social norms in 2,190 online science discussions", **venue from memory, unverified here**.)
- "Throwaway Accounts and Moderation on Reddit", arXiv:2501.17430 (2025) [PREPRINT], is relevant to short-lived accounts. **Content not read.** — [arXiv](https://arxiv.org/pdf/2501.17430)

**University of Zurich r/changemyview LLM experiment (2025)**
- [PRESS] Moderators disclosed in April 2025 that University of Zurich researchers had run an unauthorised experiment with undisclosed AI-generated comments on r/changemyview. The bots left more than 1,000 comments. Personas included a rape victim, a trauma counsellor, a Black man opposed to BLM, a gay Catholic, a nonbinary person and a Hispanic man. A separate model inferred commenters' demographics (age, gender, ethnicity, location, political orientation) from their post histories. The researchers said a human reviewed each comment before posting. — [NBC News, 29 Apr 2025](https://www.nbcnews.com/tech/tech-news/reddiit-researchers-ai-bots-rcna203597)
- [PRESS/OFFICIAL quote] Reddit's Chief Legal Officer Ben Lee called it "improper and highly unethical" and "deeply wrong on both a moral and legal level". Reddit said neither it nor the moderators knew in advance, banned the accounts, and announced "formal legal demands" to the university and the research team. — [NBC News](https://www.nbcnews.com/tech/tech-news/reddiit-researchers-ai-bots-rcna203597); [Washington Post, 30 Apr 2025](https://www.washingtonpost.com/technology/2025/04/30/reddit-ai-bot-university-zurich/)
- [PRESS] Ethics: the faculty ethics committee had made recommendations, to inform participants and follow platform rules, which were not legally binding and which the researchers did not heed. The principal investigator received a formal warning, and the committee announced a "stricter review process" with prior coordination with communities. The researchers decided not to publish, and the university withheld their identities. — [Retraction Watch, 29 Apr 2025](https://retractionwatch.com/2025/04/29/ethics-committee-ai-llm-reddit-changemyview-university-zurich/); [NBC News](https://www.nbcnews.com/tech/tech-news/reddiit-researchers-ai-bots-rcna203597)
- Wikipedia states that Reddit "initiated formal legal action". I found **no evidence of a filed lawsuit or a court outcome**. One low-quality source claims proceedings were still pending in June 2026, which is **unverified**. — [Wikipedia: r/changemyview](https://en.wikipedia.org/wiki/R/changemyview); [based.info (low quality)](https://based.info/secret-ai-bot-experiment-on-reddit-exposes-detection-failures-and-governance-gaps/)
- [PREPRINT] Jaidka & Ahmed, "How Far Did They Go? The Persuasive Tactics of Covert LLM Agents in a Discontinued Field Experiment", arXiv:2606.05256 (June 2026, rev. Sept 2026), content-analyses the comment archive that the moderators released with Reddit's authorisation. Identity targeting or adoption appears in more than two-thirds of comments. Authority claims and alignment moves appear in nearly all of them. Compared with human counter-arguments, the agents used denser authority claims and more external citations. — [arXiv](https://arxiv.org/abs/2606.05256)

**Account markets / karma farming**
- I found **no peer-reviewed measurement study of the Reddit account market**. The closest academic analogue covers general black-hat marketplaces and Twitter account and follower markets. — [arXiv 1505.01637](https://arxiv.org/pdf/1505.01637)
- [GREY] Account-trading blogs say karma and account age are the main price drivers. One "value calculator" claims grey-market quotes of $40–50 for a couple of thousand karma in 2025, which is unverified. Many search results are seller spam, and those sources have a strong conflict of interest. — [nerdbot](https://nerdbot.com/2023/12/28/from-karma-to-cash-the-economics-of-buying-and-selling-reddit-accounts/); [mediafa.st](https://www.mediafa.st/reddit-account-value-calculator)

### Inferences
- Detection of the Zurich accounts came from **self-disclosure, not platform detection**. More than 1,000 comments over the experiment's run went unnoticed by both moderators and Reddit. This is a useful real-world data point that human-reviewed LLM accounts can operate undetected in a high-scrutiny subreddit. It is one case, not a measured detection rate.
- Jhaver et al.'s finding that 41.8% of users did not notice removals is relevant to automated-account lifecycles. Silent removals (filters, shadowbans) can leave an operator unaware of enforcement, which complicates measuring "survival" from the account's own point of view.

### Gaps
- Not verified: Ma et al. on Reddit bots and any "Saeed et al." work other than TrollMagnifier, along with a peer-reviewed vote-manipulation study on Reddit. Searches did not surface them within budget.
- No dedicated peer-reviewed study of the 2018 IRA Reddit account list was found other than TrollMagnifier.
- I did not locate peer-reviewed newcomer-retention work on first-post removal. Candidates to check manually: Matias (PNAS 2019), and Reddit newcomer studies at ICWSM/CSCW, e.g. on "first post" and "newcomer socialisation".

---

## 4. Signals widely reported to trigger Reddit spam filters, and measured survival/ban rates

### Takeaway
Grey literature consistently names new accounts, low or negative karma, link posting (especially repeated same-domain links), posting velocity, lack of email verification, and unstable or VPN/datacenter IPs as spam-filter triggers. Reddit does not confirm a list. **I found no published, measured survival or ban rate for new or automated Reddit accounts**, either from Reddit or in the academic literature.

### Cited Findings
- [GREY] Account age and global link karma are reportedly weighed in spam evaluation, and newer accounts are flagged more easily. — [Postpone help](https://help.postpone.app/platforms/reddit/spam-suspensions-and-shadowbans)
- [GREY] Email verification and IP stability/security are cited as CQS inputs. Verified email is described as a lever that Reddit confirms. — [Postpone blog](https://www.postpone.app/blog/understanding-reddits-contributor-quality-score); [signals.sh](https://signals.sh/blog/contributor-quality-score-reddit-how-to-increase)
- [GREY] Subreddits filter posts and comments from users with low comment karma. Moderators must be contacted to clear them. — [r/ShadowBan guide (mirror)](https://lr.us.psf.lt/r/ShadowBan/comments/8a2gpk/an_unofficial_guide_on_how_to_avoid_being)
- [GREY/secondary] Reddit reportedly plans human-verification challenges for accounts that trip "behavioural or technical flags". — [mexc.com news](https://www.mexc.com/news/981442)
- [OFFICIAL, aggregate only] Transparency reports give sanction totals (section 1) but no rates per new account or cohort survival. — [Reddit Watch](https://redditwatch.org/transparency-reports)
- [PRESS/OFFICIAL] The 944 IRA accounts mostly had "little to no" engagement before they were banned. Ban timing relative to account creation was not reported. — [TechCrunch](https://techcrunch.com/2018/04/11/reddit-bans-944-accounts-linked-to-russian-internet-research-agency)

### Inferences
- The thesis's account-lifecycle measurements, such as time to first filter, shadowban or suspension, would be close to novel for Reddit. Literature offers only qualitative trigger lists and aggregate sanction counts.
- The reported triggers (age, karma, verification, IP reputation, link/domain repetition, velocity) can serve as candidate covariates. They should be described as "practitioner-reported", not "documented by Reddit".

### Gaps
- No primary Reddit documentation of specific filter thresholds, rate limits, or VPN/datacenter IP handling was retrieved.
- No measured survival or ban rates for new or automated Reddit accounts were found. Phone verification was not covered by any source I retrieved.
- Vote-manipulation detection, such as rapid voting or vote rings, is undocumented beyond inclusion in "content manipulation" totals. No peer-reviewed Reddit-specific vote-manipulation measurement was located in budget.
