# Writing a manuscript with Claude

You do the science. Claude helps you write it up.

Slides: [`../slides/03_Writing_a_Manuscript_with_Claude.pdf`](../slides/03_Writing_a_Manuscript_with_Claude.pdf)

## The rule

Claude writes only from material you give it, or that it finds with a search tool and links to. It is not a source of facts.

**Hand over:** structure and outlines, first drafts from your own notes and results, cutting and tightening, journal formatting, a hard review before the real one.

**Keep:** the question, the data and the analysis decisions, which papers you cite and why, every number and its interpretation, the final wording.

## The six steps

Work in this order. Methods and results come before the introduction, because they sit closest to your data and leave the least room for invention.

### 1. Start from the journal

Paste the journal's author guidelines.

```
I am preparing a manuscript for [journal]. Here are its author guidelines: [paste]. Turn them into a checklist I can tick: article type, word limits per section, abstract format, figure and table limits, reference style, data availability and AI disclosure rules. Then tell me which three rules people most often break.
```

Check the word limits and the AI policy against the journal's own page.

### 2. Outline from your results

Give your real results: tables, figure captions, test statistics.

```
Here are my main results: [paste key tables, figure descriptions and statistics]. My research question was [question]. (1) Write the main finding in one sentence a non-specialist would understand. (2) Propose an outline for a [journal] research article built around that finding, with the figures in order. (3) Suggest five titles. Do not add any result I did not give you.
```

If the finding will not fit in one sentence, the paper is usually not ready yet.

### 3. Methods and results from what you did

Give your protocols, field notes, analysis code and output tables.

```
Write the Methods section from my field notes and analysis code below. Past tense, passive where natural, enough detail to repeat the study. Put anything you had to guess in [square brackets]. Then write the Results from these tables and figures: report each finding with its statistic, in the order of the figures, and no interpretation.

Notes: [paste]
Code: [paste]
Tables: [paste]
```

Check every number against your own output, and resolve every [bracket]. For confidential data, share only summary tables, or use the [synthetic twin](../synthetic-twin/).

### 4. Introduction and discussion from your papers

Give the papers you want to cite, or connect PubMed so Claude searches and links real papers.

```
Below are the abstracts and key findings of the [12] papers I want to cite, each with its reference. Using only these papers, draft an Introduction that moves from the broad problem to the gap my study fills, in [4] paragraphs. Cite with (Author Year) only from this list. If a claim needs a paper that is not here, write [CITATION NEEDED] instead of inventing one.
```

For the discussion:

```
Here are my main results and the papers below. Draft a Discussion in [5] paragraphs: (1) the main finding in one paragraph; (2) how it agrees or disagrees with each relevant paper, citing only this list; (3) limitations of my design, stated plainly; (4) what should be done next. Do not claim more than the data show. Mark any claim that needs a source I have not given you with [CITATION NEEDED].
```

Open every cited paper. Does it say what the sentence claims?

### 5. Edit like a reviewer

```
Act as a critical reviewer for [journal]. Read my manuscript and give: (1) the three biggest weaknesses a reviewer would raise; (2) every claim the data do not support, with the sentence quoted; (3) paragraphs that can be cut by a third without losing content. Do not rewrite anything yet.
```

Fix the substance yourself. Then:

```
Edit this section for clarity and length: short sentences, active voice where natural, no change to meaning, numbers or citations. Show me what you changed.
```

Abstract and title last, from the final text:

```
From the final manuscript below, write a [250]-word abstract in [the journal's format] and three titles under [15] words. Use only results that appear in the text.
```

### 6. Check and disclose

* Open every reference. It must exist and say what your sentence claims.
* Check every number against your own output, not against the draft.
* Disclose AI use as the journal and your university require. AI tools are not authors.
* Keep unpublished data off personal accounts.

A disclosure statement can be short:

> Claude (Anthropic) was used to edit language and to draft parts of the Methods from the authors' notes. The authors checked all content and take full responsibility for it.

## After review: responding to reviewers

```
Here is the decision letter with the reviewers' comments: [paste]. Make a point-by-point response table: each comment quoted, a polite reply, and the change made with its location in the manuscript. Where I need new analysis or text, leave [placeholder] for me to fill. Do not agree to anything I have not said I will do.
```

## Claude Science

Claude Science is Anthropic's research workbench: a desktop app (macOS and Linux, public beta) that writes and runs Python or R on your machine, connects to scientific databases, keeps the code behind every figure, drafts methods and results from the analysis that actually ran, and has a reviewer agent that checks citations and calculations. It uses the same Claude models, not a special one. It is available on the Pro, Max, Team and Enterprise plans. It suits data-heavy papers; for a mainly written paper, ordinary Claude is enough.

### Demo you can repeat

Use [`../practice-data/practice_turtle_nests.csv`](../practice-data/practice_turtle_nests.csv) (fictional). Start a new project, attach the file, then:

```
This is a fictional sea turtle nesting dataset. Calculate hatching success per nest as hatchlings emerged divided by clutch size. Compare hatching success between species and between beaches using an appropriate model for proportions. Check the model's assumptions and tell me which model you chose and why.
```

```
Make one publication-quality figure of hatching success by species and beach. Then: use a colour-blind-safe palette, label the y axis 'Hatching success (proportion)', and size it for a single journal column, 85 mm wide.
```

```
Write the statistical analysis paragraph for the Methods and one Results paragraph, from the analysis you just ran. Report exact test statistics, degrees of freedom and P values. No interpretation.
```

```
Show me the code and output behind each number in the Results paragraph.
```

Then read the reviewer agent's notes. Every number should trace back to code. That makes it checkable; it does not mean you can skip checking it.
