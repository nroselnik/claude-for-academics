# Build guide: FYP student tracker

A private page that shows, for each final year project student:

* project title, stage and status (on track, check, behind)
* whose turn it is: yours or the student's
* the latest file they gave you and when
* a short note on what happened last
* your to-do list and their to-do list, with due dates
* the course deadlines on a timeline

Claude keeps it up to date by reading each student's folder and reviewing new files.

You can see a demo with fictional students in the workshop slides ("A student progress tracker").

## What you need

* **Full version:** a paid Claude plan, with Google Drive (or Dropbox) connected in Settings, Connectors.
* **A folder layout like this:**

```
FYP 2027/
  Course schedule.pdf            (the course planning schedule with deadlines)
  Student A - short title/
    proposal, drafts, data, anything the student shares
  Student B - short title/
  ...
```

* **Free version:** no folder needed. You type or paste the details yourself (see the end of this guide).

## Step 1. The build prompt

```
Build me a private tracker page for my final year project students.

The students' work is in my Google Drive folder "[FYP 2027]". Each student has a subfolder with their name. The course schedule with all deadlines is the file "[Course schedule.pdf]" in the same folder.

For each student, read their folder and work out:
- project title (use the latest proposal or draft)
- stage: proposal, data collection, analysis, thesis writing or submitted
- whose turn it is: mine (I owe them feedback) or theirs (they owe me work)
- status: on track, check, or behind, with a one-line reason
- the most recent file and its date
- a two or three sentence note on where they are

Then build:
1. Summary tiles at the top: next course deadline, my open items, overdue items.
2. One card per student with the details above.
3. Two to-do lists: my tasks and the students' tasks. Each item has the student, the task, the due date, the status (open, done, confirm) and where it came from (file name or schedule).
4. A timeline of the course deadlines from the schedule, with today marked.
5. A list of the most recent files across all folders.

Rules:
- Only state what the files show. If you cannot tell from the files, mark the item "Confirm" and say why.
- Never invent dates, marks or comments.
- Use first names only on the page.
- Keep the page private.

Before you build, ask me up to five questions about anything unclear.
```

## Step 2. Follow-up prompts

Use these one at a time after the first version.

```
Review [Student A]'s latest file and add your comments as my to-do items, with the page or section each comment refers to.
```

```
[Student B] submitted the revised proposal by email on [date]. Mark the proposal step done and move the ball to me.
```

```
Add a column to the students' to-do list showing how many days each item is overdue, and sort by it.
```

```
Show the course deadlines for the next 30 days as a list at the top, above the student cards.
```

```
Some cards say "check" but don't say why. Make every non-green status show its reason in one line.
```

## Step 3. Keep it up to date

Ask Claude to refresh it on a schedule. If your Claude has scheduled tasks, use this as the task's instruction:

```
Refresh my FYP tracker [paste the tracker's link].
Read every student subfolder in my Google Drive folder "[FYP 2027]".
For each student: find files added or changed since the last refresh, read them, and update the stage, whose turn it is, status, latest file and note.
Add new to-do items from anything the student asked for or that I need to review. Mark items done only when a file shows they are done; otherwise mark them "Confirm".
Do not remove anything I added by hand.
At the end, send me a short summary: what changed for each student and anything that needs my attention this week.
```

A good rhythm is every second Monday morning, or the day after each supervision meeting.

## Free-account version

No connectors needed. You paste the details; Claude builds the page.

```
Build a one-page tracker for my [4] final year project students. For each student show: project title, stage, whose turn it is (mine or the student's), next due date and a short note. Add a to-do list split into my tasks and their tasks, with due dates and status, and highlight overdue items. I will type the data in myself. Use initials, not full names. Ask me up to five questions before you build.
```

Then paste an update after each meeting:

```
Update the tracker: [Student initials] sent chapter 2 on [date]; I need to comment by [date]. [Other initials] has not started fieldwork; mark as behind.
```

## Before you rely on it

* Open each student's card and compare it with their folder for the first two refreshes.
* Check every date on the timeline against the official schedule.
* Watch the "Confirm" items. They are where Claude is unsure, and that is where mistakes hide.

## Privacy

Student progress and comments are student records. Keep the tracker private, keep its link to yourself, and do not show the real one in a presentation. For a demo, ask Claude to make a copy with fictional students.
