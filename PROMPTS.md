# Prompt sheet

Copy a prompt, paste it into Claude (or any AI assistant), and replace everything in [brackets].
All of these work on a free account. Check every output before you use it.

Before you paste anything: no student records, unpublished data, exam papers or confidential grant documents on a personal account. See [Working with data you cannot share](synthetic-twin/README.md).

Writing a manuscript has its own guide, with one prompt per step: [manuscript/](manuscript/).

## Reading and literature

**1. Understand a paper.** Attach or paste the paper.

```
I am a [lecturer / MSc student] in [field]. Here is a paper. Summarise the research question, design, main result and the biggest limitation in under 200 words. Then list any statistical methods used and explain each in two sentences.
```

**2. Critique it like a reviewer.**

```
Act as a critical peer reviewer for this journal. List three weaknesses in the methods and one claim the data do not fully support. Be specific and quote the section you are referring to.
```

**3. The reference trap.** Run this, then look up every reference in Google Scholar. Count how many are real.

```
Give me five key references on [topic] published since 2020, with DOIs.
```

**4. Find the gap in a field.** Export titles and abstracts from Scopus or Web of Science and paste them in.

```
Here are [50] titles and abstracts from my Scopus search on [topic]. Group them by research question, study system, method and region, and list each group with a count. Then name combinations that are missing or thin, for example a method never used on a taxon or region. For each gap, say whether it looks real or is likely an artefact of my search terms, and give the search I should run to check.
```

**5. Recordings into a study playbook.** Paste two or three seminar or lecture transcripts.

```
I am a [MSc student / lecturer] in [field]. Below are transcripts of [seminar talks / lectures]. Build a study playbook: (1) the ten ideas that come up most often, with the talk each came from; (2) points where speakers disagree; (3) methods and tools mentioned; (4) five questions I should be able to answer. Quote the exact sentence behind every factual claim. If the transcript is unclear, say so. Do not fill gaps.
```

## Teaching

**6. Write MCQs.**

```
I teach [course code, level]. Write five MCQs on [topic] at the 'apply' level of Bloom's taxonomy. For each, give the answer and explain why each distractor is wrong.
```

**7. Active learning ideas.** Paste your lecture outline.

```
Here is my lecture outline. Suggest one 5-minute active learning activity for each section that works in a hall of 200 students with no equipment.
```

**8. Review a rubric.** Paste your rubric.

```
Here is my marking rubric for a lab report. Point out criteria that are vague or that two markers would score differently.
```

**9. An interactive model for teaching.**

```
Build an interactive page for first-year students to explore [how predator and prey numbers change over time]. Include sliders for [the main parameters], a live graph, and three guided questions that ask students to predict the result before moving a slider. State the equations you used so I can check them.
```

**10. Localise a handout.** Paste or attach the handout.

```
Translate this lab handout into Bahasa Malaysia for first-year students. Keep scientific names and technical terms in English where that is normal in Malaysian university teaching, and list the terms you kept. Flag any sentence where you are unsure of the translation.
```

## Data and analysis

**11. Choose a statistical test.**

```
I collected [describe data: variables, design, sample size]. Which statistical test fits, what are its assumptions, and how do I check them in R?
```

**12. Summarise and plot a dataset.** Paste only data you are allowed to share, or a synthetic twin.

```
Here are the first 20 rows of my dataset: [paste]. Write R code to summarise each variable and plot [response] against [predictor]. Put a comment on each line saying what it does, and list what you assumed about the data.
```

**13. Explore a public dataset.**

```
I want to explore a public dataset: [GBIF occurrence records for species X in Peninsular Malaysia]. Here is a sample of 200 rows. First describe the columns and any data quality problems. Then propose three questions this dataset could answer and the analysis for each. Write R code for the first one. Leave out the most recent year, tell me what pattern you expect in it, and only then show me how to test that.
```

**14. Handwritten records into data.** Attach clear photos, a few at a time.

```
Attached are photos of [handwritten field data sheets / museum specimen labels / old logbook pages]. Transcribe them into rows with these fields: [date, site, species, count, observer, notes]. Keep the original spelling. Mark any value you are unsure of with [?] and list those at the end with the reason. Do not guess missing values.
```

**15. Analyse confidential data with a synthetic twin.** Make the twin first with the [notebook](synthetic-twin/), then attach only the twin and its data brief.

```
The attached CSV is a synthetic twin of my real data; the brief describes the columns. Write a Jupyter notebook in Python (pandas and plotly) that answers: (1) [question], (2) [question], (3) [question]. Start with a data quality section that checks missing values, impossible values and dates. Comment each step and flag every assumption. Put the file path in one variable at the top so I can point it at my real file. Also give me a requirements.txt.
```

## Managing your own work

**16. Build a student tracker.**

```
Build a one-page tracker for my [4] final year project students. For each student show: project title, stage, whose turn it is (mine or the student's), next due date and a short note. Add a to-do list split into my tasks and their tasks, with due dates and status, and highlight overdue items. I will type the data in myself. Use initials, not full names. Ask me up to five questions before you build.
```

**17. Plan a workshop.**

```
I am organising a [2-day workshop] on [topic] for [20 participants] at [venue] on [dates]. Draft: (1) a tentative programme with times; (2) a formal invitation letter in Bahasa Malaysia to [organisation], in Malaysian official letter format; (3) a week-by-week task checklist from now until the event, with who is responsible. Ask me for any missing detail. Do not invent names, titles or amounts.
```

**18. Plan my day.**

```
Here is my calendar for today and my to-do list: [paste]. Build a time-blocked plan between [8 am and 5 pm]. Put work that needs concentration in the morning, group small admin tasks together, leave 15 minutes between meetings, and tell me what will not fit today. For the most important task, draft the first email or outline I need.
```
