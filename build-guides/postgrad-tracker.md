# Build guide: Postgraduate student tracker

The same idea as the [FYP tracker](fyp-tracker.md), for PhD and MSc students. The difference is the source: postgraduate students have an official record from the university system (at USM, the SMU-P record from the student management system) with candidature dates and progress report history. Claude reads that record for the facts and the student's own files for the latest work.

The page shows:

* one card per student: programme, stage, registration date, maximum candidature date, time remaining, last progress report and its result, whose turn it is
* a candidature timeline for all students, with today marked
* your to-do list and the students' to-do list
* the full progress report history
* recent files across all folders
* warnings: candidature ending soon, a progress report overdue, a title that does not match the registered title

## What you need

* **Full version:** a paid Claude plan with Google Drive (or Dropbox) connected.
* **One folder per student**, each holding a PDF of their official student record, downloaded from the university system:

```
POSTGRADUATE STUDENTS/
  Student A (PhD)/
    SMU-P Student A.pdf          (official record: candidature dates, reports)
    proposal, chapters, data
  Student B (MSc)/
  ...
```

* Download a fresh copy of each official record before each refresh, since Claude cannot log in to the university system for you.

## Step 1. The build prompt

```
Build me a private tracker page for my postgraduate students (PhD and MSc).

Each student has a subfolder in my Google Drive folder "[POSTGRADUATE STUDENTS]". In each subfolder there is a PDF of their official student record, named "[SMU-P ...]". It has their programme, registration date, maximum candidature date, registered thesis title, and the history of supervisor progress reports.

For each student:
- read the official record for the facts: programme, mode, registration date, maximum candidature date, registered title, every progress report with its semester and result
- read their other files for the current stage: proposal, data collection, analysis, writing, submitted, viva, corrections
- work out time used and time remaining in the candidature
- decide whose turn it is (mine or theirs) and a status (on track, check, behind) with a one-line reason

Build:
1. Summary tiles: students near the end of candidature (under 6 months), progress reports due, my open items.
2. One card per student.
3. A candidature timeline: one bar per student from registration to maximum date, with today marked.
4. Two to-do lists: mine and the students'.
5. A table of all progress reports by student and semester.
6. A list of recent files.

Rules:
- Dates and report results come only from the official record. Never estimate them.
- If the registered title does not match the title in their latest proposal or draft, flag it.
- If the maximum candidature date has passed and the student is still active, flag it.
- If you cannot tell something from the files, mark it "Confirm".
- First names only on the page. Keep it private.

Before you build, ask me up to five questions.
```

## Step 2. Follow-up prompts

```
[Student A]'s viva is on [date, time, place]. Add it to their card and add a to-do item for me to read the thesis by [date].
```

```
Search my email for anything from the graduate school about [Student B] in the last month, and add any dates or actions to the tracker.
```

```
Add a "co-supervisor" line to each card, taken from the official record.
```

```
Colour the timeline bars by stage and add a legend that also says the stage in words.
```

## Step 3. Keep it up to date

As a scheduled task, or whenever you download new records:

```
Refresh my postgraduate tracker [paste the tracker's link].
For every student folder in "[POSTGRADUATE STUDENTS]": read the latest official record and any files added since the last refresh.
Update the facts from the record, and the stage, status and notes from the files.
Flag anything new: a report result below satisfactory, candidature ending within 6 months, a title mismatch, a missing record.
Do not remove anything I added by hand.
Send me a short summary of what changed and what needs my attention.
```

Once a semester is enough for the official records. Monthly is enough for the rest.

## Free-account version

```
Build a one-page tracker for my postgraduate students. For each student show: programme (PhD or MSc), registration date, maximum candidature date, months remaining, stage, last progress report result, whose turn it is, and a short note. Add a timeline with one bar per student from registration to maximum date, and today marked. Add my to-do list and the students' to-do list. I will type the data in myself. Use initials, not names. Ask me up to five questions before you build.
```

## Before you rely on it

* Compare every candidature date on the page with the official record, once, by hand.
* Treat any flag as a prompt to check, not a fact.

## Privacy

Official student records hold personal details. Keep the folders and the tracker private. Never upload the records to a shared or public place, and never use a real student's record as a demo.
