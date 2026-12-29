# Netflix Content Strategy Analytics — Business Findings Report

**Dataset:** Netflix Movies & TV Shows (Kaggle / Shivam Bansal)
**Coverage:** ~8,807 titles as of September 2021 (snapshot, not live)
**Analysis tools:** Python 3.12 (pandas 3.1), SQLite, Power BI

---

## Dataset Limitations (read first)

| Limitation | Impact |
|-----------|--------|
| Snapshot frozen at Sept 2021 | Does not reflect current catalogue; titles may have been removed |
| `country` = producing country | Cannot infer viewer geography or licensing territory |
| `listed_in` = Netflix genre tags | Not MPAA/BBFC categories; one title can carry 2–4 tags |
| Director/cast missing ~30%/9% | Person-level analyses are incomplete |
| No viewing, revenue, or demand data | All "opportunity" findings are hypotheses only |
| 2021 data covers Jan–Sept only | 2021 title counts must not be compared directly to full years |

---

## Finding 1: The catalogue is 70% Movies, with TV accelerating

**Business question:** What is the content mix and how has it evolved?

**Measured result:**
- 8,807 total titles: 6,131 Movies (69.6%) and 2,676 TV Shows (30.4%)
- TV Show additions grew from 176 in 2016 (41% of that year's additions) to 595 in 2020 (32% of that year — a larger absolute number despite lower share)
- Peak addition year was 2019 with 2,016 titles; 2020 saw a slight drop to 1,879, likely reflecting COVID production shutdowns

**Interpretation:**
Netflix's catalogue skews heavily toward movies by count, but the TV addition rate has held steady and grown in absolute terms. The 2019–2020 comparison is the clearest signal of external disruption (COVID) in the data.

**Possible action:**
Investigate whether the 2020 dip is a one-time shock or a strategic pivot — the 2021 partial-year data (1,498 titles in nine months) suggests a rebound.

**Limitation:** We see additions, not removals. The active catalogue mix may differ significantly from the cumulative addition mix.

---

## Finding 2: Sourcing is heavily concentrated in five countries

**Business question:** How concentrated is Netflix's content supply chain?

**Measured result:**
- 831 titles (9.4%) have no country recorded — excluded from this analysis
- Of the 7,976 titles with known country, the top 5 producing countries supply **80.0%**:
  - United States: 46.3%
  - India: 13.1%
  - United Kingdom: 10.1%
  - Canada: 5.6%
  - France: 4.9%
- 122 distinct producing countries appear in total; the bottom 100 supply the remaining 20%

**Interpretation:**
The catalogue is heavily US-led. India's 13% share reflects strong Bollywood and regional language content. UK and Canada are well-represented for English-language markets. The long tail of 100+ countries each contributing <2% represents genuine geographic diversity but very thin coverage.

**Possible action:**
Evaluate whether the 20% from 100 countries represents meaningful diversity or whether a few Southeast Asian, MENA, and Latin American markets warrant targeted expansion. This requires audience demand data and market research not present in this dataset.

**Limitation:** High country concentration in this dataset does not necessarily mean Netflix lacks a diversification strategy — it could reflect historical licensing patterns rather than current originals investment.

---

## Finding 3: International Movies and Dramas dominate genre tags

**Business question:** Which genres dominate the catalogue?

**Measured result (distinct title counts, multi-genre titles counted once per genre):**

| Genre | Titles | % of Catalogue |
|-------|--------|----------------|
| International Movies | 2,752 | 31.2% |
| Dramas | 2,427 | 27.6% |
| Comedies | 1,674 | 19.0% |
| International TV Shows | 1,351 | 15.3% |
| Documentaries | 869 | 9.9% |
| Action & Adventure | 859 | 9.8% |
| TV Dramas | 763 | 8.7% |
| Independent Movies | 756 | 8.6% |

Genre percentages sum to >100% because titles carry multiple tags.

**Interpretation:**
"International Movies" is the largest single tag, reflecting Netflix's global licencing push. Combined Drama (Dramas + TV Dramas) would account for ~36% of all titles — the single largest thematic area. Children & Family Movies (7.3%) and Anime (not shown, ~5%) are smaller but distinct audience clusters.

**Limitation:** "International" is a Netflix-relative tag (non-US content to a presumed US audience). Its dominance partly reflects data labelling rather than genre substance.

---

## Finding 4: Genre composition shifted between 2016 and 2020

**Business question:** Which genres grew or shrank as a share of annual additions?

**Measured result** (share of titles added that year):

| Genre | Share 2016 | Share 2020 | Change (pp) |
|-------|-----------|-----------|-------------|
| International Movies | 20.7% | 36.1% | +15.4 |
| TV Dramas | 7.7% | 14.9% | +7.2 |
| Docuseries | 2.6% | 7.4% | +4.8 |
| International TV Shows | 10.3% | 17.9% | +7.6 |
| Dramas | 25.3% | 27.1% | +1.8 |
| Comedies | 23.3% | 15.6% | −7.7 |
| Stand-Up Comedy | 4.4% | 2.5% | −1.9 |
| Children & Family Movies | 10.5% | 6.2% | −4.3 |

**Interpretation:**
International Movies, TV Dramas, Docuseries, and International TV Shows all grew substantially as a share of annual additions from 2016 to 2020. Comedies and Children & Family content shrank in relative share. This aligns with Netflix's publicly discussed push into non-English originals and prestige drama.

**Possible action:**
If the trend continued post-2021, the International and Drama segments would warrant the deepest sourcing investment. The Docuseries growth (+4.8 pp) is notable given the category's relatively low production cost per title.

**Limitation:** Share changes reflect what was added, not what was watched. A genre could grow in share because production elsewhere is easier or cheaper, not because audience demand is higher.

---

## Finding 5: Movies average 5.3 years from release to Netflix addition

**Business question:** How quickly does content reach Netflix after original release?

**Measured result** (excluding 14 negative-lag data errors and 10 missing-date rows):

| Content Type | Avg Release-to-Add Lag | Min | Max |
|-------------|----------------------|-----|-----|
| Movie | 5.3 years | 0 | 50 |
| TV Show | 2.2 years | 0 | 50 |

By genre (movies, top 5 longest):
- Classic & Cult TV: ~12 years (expected — legacy licensed content)
- Documentaries: ~3.1 years
- Dramas: ~5.8 years
- Action & Adventure: ~6.2 years
- Horror Movies: ~4.9 years

**Interpretation:**
TV Shows arrive significantly faster on average (2.2 vs 5.3 years). Movies have a longer tail because Netflix's catalogue includes decades of licensed library content. The metric cannot distinguish between a title acquired as a new original (0-year lag) vs a licensed library title acquired 20 years after release. Both show up in the data.

**Possible action:**
Segment by year_added to check whether recent years show a decreasing lag — which would suggest a shift toward originals and fresh acquisitions — vs stable lag, which would suggest continued library licensing dominance.

**Limitation:** "Release-to-add lag" is a catalogue timing metric only. It does not reflect when Netflix signed a licensing deal, negotiated a price, or began producing an original.

---

## Finding 6: 50% of movies run 90–119 minutes; 67% of TV shows have 1 season

**Business question:** What do content length and season patterns reveal?

**Measured result:**

Movies by duration:
| Bucket | Count | % |
|--------|-------|---|
| Under 60 min | 458 | 7.5% |
| 60–89 min | 1,383 | 22.6% |
| 90–119 min | 3,092 | 50.4% |
| 120–149 min | 936 | 15.3% |
| 150+ min | 262 | 4.3% |

TV Shows by season count:
| Seasons | Shows | % |
|---------|-------|---|
| 1 | 1,793 | 67.0% |
| 2 | 425 | 15.9% |
| 3 | 199 | 7.4% |
| 4+ | 259 | 9.7% |

**Interpretation:**
The 90–119 minute bucket contains half of all movies — standard theatrical runtime. The 7.5% under-60-minute bucket is likely dominated by stand-up specials and short documentaries. TV Shows are dominated by single seasons, which could reflect: (a) Netflix's deliberate limited-series strategy, (b) cancellations after poor performance, or (c) ongoing shows that only had one season at the time of the snapshot. The data alone cannot distinguish these cases.

**Limitation:** A TV show with 1 season in September 2021 may have been renewed since. Treat the season count as "seasons as of snapshot date."

---

## Summary of Hypotheses to Investigate

| # | Hypothesis | Evidence Strength | Data Needed to Test |
|---|-----------|------------------|---------------------|
| 1 | International content is the primary growth lever | Strong (clear share trend) | Viewership by region |
| 2 | TV Drama is gaining ground vs Comedies | Moderate (consistent 2016–2020) | Subscriber engagement by genre |
| 3 | Indian documentary content is underrepresented | Weak (single country gap) | Demand signals from Indian subscribers |
| 4 | Sourcing from SE Asia, MENA is underdeveloped | Moderate (country concentration data) | Market entry feasibility, audience data |
| 5 | Originals pipeline is reducing release-to-add lag | Speculative (not testable with this data) | Year-of-deal vs year-of-release data |
