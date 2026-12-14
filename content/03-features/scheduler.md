---
title: Routines and the inbox
slug: scheduler
category: Features
order: 5
icon: Clock
summary: Have NOVA do something on a schedule, described in plain words. Every result arrives in your inbox.
---

A routine is something you ask NOVA to do **at a set time, without you
being there**: summarise your email every morning, list tomorrow's meetings
every evening, remind you of something on the last day of the month. Its
results arrive in the **Inbox**.

Routines were called *automations* in earlier versions. The interface now says
**Routines** (*Rutinas* in Spanish), and `/automations` takes you to
`/routines`. The API and the code still use the old names
(`/api/v1/scheduler/…`, `create_automation`), so scripts keep working.

## What it is

Two things, nothing more:

- **A prompt** — what you would type in a chat. *"Summarise the emails that
  arrived in the last 24 hours."*
- **A schedule** — when to run it. *Every day at 08:00.*

When the time comes, NOVA sends the prompt through the same agent as a chat
message, with the same tools and the same memory. The whole answer goes to the
[Inbox](#the-inbox), and the run is recorded in the routine's history.

## Why you no longer write cron

Older versions asked for the schedule as a cron expression or as raw trigger
settings. Nobody who wants "every Friday at nine" should have to learn that.

A schedule is now one of five plain shapes:

| Shape | What you choose | Reads as |
|-------|-----------------|----------|
| **Once** | A date and a time | "Once, on 31 January 2027 at 18:30" |
| **Daily** | A time | "Every day at 08:00" |
| **Weekly** | A time and one or more days | "Every Friday at 09:00", "Every weekday at 08:00" |
| **Monthly** | A time and a day of the month | "On the 15th of every month at 09:00" |
| **Every so often** | A number of minutes | "Every 30 minutes", "Every 2 hours" |

NOVA always shows the schedule back to you as a sentence, together with the
date and time of the next run, so you can see it understood you.

## Create a routine

Open **Routines** in the sidebar. There are three ways to start there, and a
fourth from any chat.

### 1. Start from a template

Templates are ready-made routines. Pick one, adjust the time if you like
and confirm. Nothing is created until you confirm.

| Template | Schedule | Needs |
|----------|----------|-------|
| Daily email summary (Gmail) | Every day at 08:00 | Google connected |
| Daily email summary (Outlook) | Every day at 08:00 | Microsoft connected |
| Tomorrow's agenda (Google Calendar) | Every day at 20:00 | Google connected |
| Tomorrow's agenda (Outlook) | Every day at 20:00 | Microsoft connected |
| Weekly review | Every Friday at 17:00 | Nothing |
| Month-end reminder | On the last day of every month at 09:00 | Nothing |

Templates that need a service only work once you have signed in to it — see
[Connected services](/docs/connections).

### 2. Say it in a sentence

Type what you want, the way you would say it:

> Every Friday at 9 check the invoices

> Tomorrow at 18:30 remind me to call Ana

> Cada lunes a las 9 resúmeme el correo

NOVA reads the schedule out of the sentence and shows you what it understood:
a name, the prompt and the schedule in words. **You confirm before anything is
created.**

How it reads the sentence:

- Common English and Spanish phrasings are recognised by fixed rules. That is
  instant, gives the same answer every time and works even when no model is
  running.
- Only when the rules cannot decide is your model asked. Its answer is checked
  before you see it: the schedule must be one of the five shapes and lie in
  the future, and the prompt may only use words you wrote. If the model adds
  anything of its own, NOVA keeps your sentence instead.
- If you name a day but no time ("every Friday…"), NOVA uses 09:00. "Every
  morning" means 09:00, "afternoon" 16:00, "evening" 19:00 and "night" 21:00.
- If the sentence only says *when* ("every weekday at 9"), NOVA fills in the
  schedule and asks you what it should do.
- If NOVA cannot tell *when*, it says so and suggests how to phrase it.
  Nothing is created.

### 3. Fill it in yourself

Give the routine a name, write the prompt and choose the schedule from the
five shapes above.

### 4. Ask NOVA in a chat

Say it in any chat: *"Every morning at 8, summarise my unread email."* NOVA
shows a card, **Create this routine?**, with what NOVA will do, when (the
schedule in words) and the time zone, and **Create** and **Cancel** buttons. Nothing is created
until you choose **Create**. You can also ask NOVA which routines you have.

A routine cannot create another routine, and neither can another agent that
sends NOVA a task: only you, in a chat or on the Routines page.

## Check it worked

1. The routine appears in the list with its schedule as a sentence and the
   date and time of its **next run**.
2. To test it without waiting, choose **Run now** on the routine. NOVA says
   the result will arrive in your Inbox. A routine that is already running
   cannot be started a second time until it finishes.
3. When it finishes, the **Inbox** in the sidebar shows an unread count. Open
   it: the result is there in full. The routine's history has the run too,
   marked as succeeded.

## Read the history

Every run is recorded: when it started, how long it took, whether it worked
and what came out. Newest first.

- **A run that worked** shows the answer, shortened to a line or two. The
  whole answer is in the [Inbox](#the-inbox).
- **A run that failed** shows the reason in plain words, with a hint about
  what to do. For example: *"NOVA could not reach the language model. Check
  that Ollama (or the provider chosen in Settings) is running and
  reachable."*
- **A run that was under way when NOVA was closed** is marked as failed, with
  the reason that NOVA was closed before it finished. It also appears in the
  Inbox, unread, but without a sound or a notification.

## The inbox

Every routine run that finishes — on schedule or with **Run now**, worked or
failed — lands in the **Inbox** (*Buzón*) in the sidebar. The sidebar shows how
many results you have not read yet.

- **The list** shows the newest results first, thirty at a time, with **Show
  older results** below. Unread results are in bold.
- **Open a result** to read the whole answer, formatted as in a chat. Opening
  it marks it as read. A failed run shows the reason in plain words instead.
- **Continue in a chat** opens a new chat with the result already in the
  message box, introduced as *"About the result of my routine …"*. Nothing is
  sent until you add your question and send it.
- **Go to the routine** opens it on the Routines page.
- **Delete** removes the result from the inbox only. The run stays in the
  routine's history.
- **Mark all as read** clears the count.

Results stay in the inbox until you delete them; there is no automatic clean
up. Deleting a routine removes its history and its results from the inbox
with it.

### Hear and see results arrive

While NOVA is open in your browser, a new result arrives at once — there is
no need to reload. Two switches in **Settings → General** decide how you are
told:

| Switch | Default | What it does |
|--------|---------|--------------|
| **Sound when results arrive** | On | A soft two-note chime. Browsers stay silent until you have clicked or typed in the page once. |
| **System notifications** | Off | A notification from your system with the routine's name and the start of its result, shown only when NOVA's tab is in the background. Clicking it opens the inbox. |

Turning on notifications asks the browser for permission. If the browser
blocks them, the switch says so: allow notifications in the site's settings
(the icon beside the address) and try again. Some browsers only allow them on
an `https` address or on `localhost`.

Both choices are kept in this browser only, so another browser or computer
has its own.

## Things to know

- **NOVA has to be running.** A routine only runs while NOVA is up.
  - If the computer was **asleep** when a run came due, NOVA runs it once when
    the computer wakes, as long as it is no more than 12 hours late. Several
    missed runs of the same routine count as one.
  - If NOVA itself was **stopped**, a run whose time passed is not made up
    afterwards; the routine waits for its next time. "Every so often"
    schedules start counting again from the moment NOVA starts.
- **Times are in your time zone.** By default that is the time zone of the
  computer NOVA runs on.
- **Short months are handled.** "The 31st" means the last day of every month.
  The 29th or 30th run on the last day of February instead.
- **Clock changes are handled.** On the night the clocks go back, a daily
  routine at 02:30 runs once, not twice.
- **A "once" routine must be in the future.** NOVA refuses a date that has
  already passed. After it has run, it stays in the list with no next run.
- **Pausing** a routine keeps it and its history but stops it running.
  **Deleting** it removes its history and its inbox results as well.
- **Routines cannot act behind your back.** Reading is fine. Anything that
  would send, create or delete on a connected service waits for your
  confirmation, exactly as in a chat, and shows up marked as coming from a
  routine. See [Connected services](/docs/connections).
- **Each run uses the model**, so on a local model a run takes as long as a
  chat answer would, and with a cloud model each run costs what a message
  costs.
- **Automations you made in an older version keep running** as routines,
  exactly as before.
  If their timing can be said as one of the five shapes, NOVA shows it that
  way; otherwise it is shown as a custom schedule.

## For developers

Routines are stored in SQLite (`data/nova_scheduler.db`, or
`SCHEDULER_DB_PATH`): the tasks in one table, the runs in another. The inbox
is not a table of its own: it is the finished runs, with each run's whole
answer (`result_text`) and whether it was read or removed from the inbox
(`read_at`, `inbox_hidden_at`). APScheduler does the timing, with the jobs
held in memory and added again from the database on every start.

The routines' endpoints are under `/api/v1/scheduler/`, the inbox's under
`/api/v1/inbox`. When a run finishes, NOVA publishes an `inbox` event on
`GET /api/v1/events`, a stream the interface keeps open to hear about new
results. See the [API reference](/docs/api).

| Module | Responsibility |
|--------|---------------|
| `scheduler/schedule.py` | The five shapes; translation to and from APScheduler triggers; the schedule as a sentence |
| `scheduler/phrases.py` | Reads a schedule out of an English or Spanish sentence, without a model |
| `scheduler/interpret.py` | Uses the rules first, then the model, and checks the model's answer |
| `scheduler/templates.py` | The ready-made routines |
| `scheduler/history.py` | Turns a stored run into a short result and a plain reason for failure |
| `scheduler/manager.py` | Starts the scheduler, schedules tasks, runs them (on time or on demand) and announces each result |
| `scheduler/store.py` | SQLite persistence for tasks, runs and the inbox |
| `api/routes_inbox.py` | The inbox endpoints and the live event stream |
| `api/events.py` | The in-process bus the event stream reads from |
| `agent/chat_tools.py` | The *Create this routine?* card in a chat |
