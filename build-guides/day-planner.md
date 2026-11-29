# Build guide: Day planner agent

A private to-do page where each task gets its own Claude agent. You type "Reply to the graduate school about Student A's viva date" and press **Get it done**. The agent looks in the places you allow (email, Drive, notes), works out the steps, prepares a draft, and waits under **Needs your okay**. You read it, take the last step yourself, and tick it off.

An agent here means three things: an instruction, a set of tools it may use, and a point where it stops for a human.

The page has:

* a box to add tasks, one per line
* **Get it done**: each queued task gets its own agent
* **Needs your okay**: each task's steps, its draft, and any question it needs answered
* the full list, with status (queued, working, needs you, done)
* settings: which sources agents may use, and standing instructions
* a month calendar with your appointments, public holidays and school holidays
* small stats: tasks done this week, time saved (estimated)

## What you need

* A paid Claude plan with the apps you want agents to use connected in Settings, Connectors: for example Gmail, Google Drive, Google Calendar, Notion.
* A clear idea of the jobs you would hand over. Good first tasks: finding a document, drafting a reply, collecting dates from emails, preparing a form you then submit yourself.

## Step 1. The build prompt

```
Build me a private page called "[Daybook]": a to-do list where Claude does the groundwork on each task.

How it works:
- I type tasks into a box, one per line. Each line becomes a task.
- When I press "Get it done", each queued task gets its own Claude agent.
- The agent reads the task, searches the sources I allow (Gmail, Google Drive, Google Calendar, [Notion]) for what it needs, and writes: the steps it took, what it found with links, and a draft (email, reply, form answers or a short document).
- If it is missing one fact it cannot find, it asks me one question and waits. I answer in the page and it continues.
- When it is ready, the task moves to "Needs your okay". I read it, take the last step myself and tick it done.

Hard rules for every agent:
- Never send an email. Save emails as drafts in my mail account, or show them on the page.
- Never delete, move or share any file.
- Save a new file only after I press an approve button on that task.
- Say where every fact came from. If it is not sure, say so.

Also add:
- A settings panel: tick boxes for which sources agents may use, and a text box for standing instructions (for example "Emails to university offices are in formal Malay"). Every agent follows these.
- A month calendar showing my [work] calendar appointments, Malaysian public holidays and [Penang] state holidays, and school holidays. Clicking a day shows that day's appointments and tasks due.
- Tiles at the top: done today, done this week, tasks waiting for me.
- The list and settings must still be there when I open the page again.

Before you build, ask me up to five questions.
```

## Step 2. Follow-up prompts

```
Add a "Where to look" field to each task, so I can tell the agent "check the email from [person] last week" before it starts.
```

```
When an agent finishes, show its draft in an editable box so I can fix it before I copy it.
```

```
Add a button on each finished task to create a calendar event from the date it found. Ask me to confirm before it is added.
```

```
Some agents are reading too many emails. Limit each search to the last [60] days unless the task says otherwise.
```

```
Add a "Sync from Notion" button that imports open to-do items from my Notion page "[page name]".
```

## Step 3. A simpler scheduled agent: a morning digest

A planner you open yourself is one kind of agent. A scheduled task is another: it runs on its own every morning. If your Claude has scheduled tasks, try this one:

```
Every weekday at 7.00 am Malaysia time:
1. Read my calendar for today and tomorrow.
2. Check my email from the last 24 hours for anything that needs a reply from me, a deadline, or a meeting change. Skip newsletters.
3. Send me one short message: today's meetings with times, the three emails most likely to need action with one line each, and any deadline in the next 7 days.
Do not reply to, move or delete anything. Plain text, no tables.
```

Or a news watch on your own field:

```
Every morning, search the web for news from the last 24 hours on [sea turtle conservation in Malaysia] and [conservation technology]. Search in English and Malay. Send me a short digest: headline, one line, link. Skip anything older than 48 hours, and say "nothing new" if there is nothing. Do not invent items.
```

## Free-account version

A free account cannot read your email or run on a schedule, but it can still plan your day from what you paste:

```
Here is my calendar for today and my to-do list: [paste]. Build a time-blocked plan between [8 am and 5 pm]. Put work that needs concentration in the morning, group small admin tasks together, leave 15 minutes between meetings, and tell me what will not fit today. For the most important task, draft the first email or outline I need.
```

## Before you rely on it

* Start with harmless tasks for a week. Read every step the agent took, not just the draft.
* Check that drafts really stay drafts: look in your mail account's Drafts folder.
* If an agent states a fact without a link, treat it as unchecked.

## Privacy

The page shows your real tasks, calendar and email subjects. Keep it private. For a presentation, record a short screen video using a harmless task, or turn off the email and file sources first.
