# Build guides

Step-by-step prompts to build the three tools shown in the workshop. You describe what you want in plain language, and Claude writes the code and builds the page. This is sometimes called "vibe coding".

* [FYP student tracker](fyp-tracker.md): one page that shows where every final year project student stands.
* [Postgraduate student tracker](postgrad-tracker.md): the same idea for PhD and MSc students, built from their official progress records.
* [Day planner agent](day-planner.md): a to-do page where Claude works on each task, prepares drafts and waits for your okay.

## How to use these guides

1. Read the "What you need" section first. The full versions need a paid Claude plan with your apps connected (Google Drive, Gmail and so on). Each guide also has a free-account version.
2. Paste the **build prompt** into a new chat. Replace everything in [brackets].
3. Claude will ask a few questions. Answer them.
4. Look at what it builds, then use the **follow-up prompts** to change one thing at a time.
5. Check it against reality before you rely on it. A tracker that is wrong is worse than no tracker.

## Rules that apply to all three

* **Start small.** One student, one folder or one task first. Add the rest once it works.
* **Ask for questions first.** Every build prompt ends with "ask me before you build". Answering five questions saves an hour of rework.
* **Change one thing per message.** "Make the cards smaller" works. "Redo the whole layout and add three features" usually breaks something.
* **Keep people's data private.** These tools hold student records, emails and calendars. Keep the page private, do not share its link, and do not put the same data on a public site or repository.
* **The AI prepares, you decide.** Trackers mark what they cannot confirm. Agents save drafts, they do not send.
