---
title: Automations
slug: scheduler
category: Features
order: 5
icon: Clock
summary: Have NOVA do something on a schedule - described in plain words, with a history of every run.
---

An automation is something you ask NOVA to do **at a set time, without you
being there**: summarise your inbox every morning, list tomorrow's meetings
every evening, remind you of something on the last day of the month.

## What it is

Two things, nothing more:

- **A prompt** — what you would type in a chat. *"Summarise the emails that
  arrived in the last 24 hours."*
- **A schedule** — when to run it. *Every day at 08:00.*

When the time comes, NOVA sends the prompt through the same agent as a chat
message, with the same tools and the same memory, and keeps the answer in the
automation's history.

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

## Create an automation

Open **Automations** in the sidebar. There are three ways to start.

### 1. Start from a template

Templates are ready-made automations. Pick one, adjust the time if you like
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
- If NOVA cannot tell *when*, or understood when but not *what*, it says so
  and suggests how to phrase it. Nothing is created.

### 3. Fill it in yourself

Give the automation a name, write the prompt and choose the schedule from the
five shapes above.

## Check it worked

1. The automation appears in the list with its schedule as a sentence and the
   date and time of its **next run**.
2. To test without waiting a day, create one with the shape **Once**, a couple
   of minutes from now, and a simple prompt such as *"What is today's date?"*
3. After that time, open the automation's history. There should be one run,
   marked as succeeded, with the answer.

## Read the history

Every run is recorded: when it started, how long it took, whether it worked
and what came out. Newest first.

- **A run that worked** shows the answer, shortened to a line or two. The
  longer text is kept too.
- **A run that failed** shows the reason in plain words, with a hint about
  what to do. For example: *"NOVA could not reach the language model. Check
  that Ollama (or the provider chosen in Settings) is running and
  reachable."*
- **A run that was under way when NOVA was closed** is marked as failed, with
  the reason that NOVA was closed before it finished.

## Things to know

- **NOVA has to be running.** An automation only runs while NOVA is up.
  - If the computer was **asleep** when a run came due, NOVA runs it once when
    the computer wakes, as long as it is no more than 12 hours late. Several
    missed runs of the same automation count as one.
  - If NOVA itself was **stopped**, a run whose time passed is not made up
    afterwards; the automation waits for its next time. "Every so often"
    schedules start counting again from the moment NOVA starts.
- **Times are in your time zone.** By default that is the time zone of the
  computer NOVA runs on.
- **Short months are handled.** "The 31st" means the last day of every month.
  The 29th or 30th run on the last day of February instead.
- **Clock changes are handled.** On the night the clocks go back, a daily
  automation at 02:30 runs once, not twice.
- **A "once" automation must be in the future.** NOVA refuses a date that has
  already passed. After it has run, it stays in the list with no next run.
- **Pausing** an automation keeps it and its history but stops it running.
- **Automations cannot act behind your back.** Reading is fine. Anything that
  would send, create or delete on a connected service waits for your
  confirmation, exactly as in a chat, and shows up marked as coming from an
  automation. See [Connected services](/docs/connections).
- **Each run uses the model**, so on a local model a run takes as long as a
  chat answer would, and with a cloud model each run costs what a message
  costs.
- **Automations you made in an older version keep running** exactly as before.
  If their timing can be said as one of the five shapes, NOVA shows it that
  way; otherwise it is shown as a custom schedule.

## For developers

Automations are stored in SQLite (`data/nova_scheduler.db`, or
`SCHEDULER_DB_PATH`): the tasks in one table, the runs in another. APScheduler
does the timing, with the jobs held in memory and added again from the
database on every start. The endpoints are under `/api/v1/scheduler/` — see
the [API reference](/docs/api).

| Module | Responsibility |
|--------|---------------|
| `scheduler/schedule.py` | The five shapes; translation to and from APScheduler triggers; the schedule as a sentence |
| `scheduler/phrases.py` | Reads a schedule out of an English or Spanish sentence, without a model |
| `scheduler/interpret.py` | Uses the rules first, then the model, and checks the model's answer |
| `scheduler/templates.py` | The ready-made automations |
| `scheduler/history.py` | Turns a stored run into a short result and a plain reason for failure |
| `scheduler/manager.py` | Starts the scheduler, schedules tasks and runs them |
| `scheduler/store.py` | SQLite persistence for tasks and runs |
