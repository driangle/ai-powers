---
name: local-page
description: >-
  Build a local web page about whatever matters in the current session (a
  plan, an analysis, a decision, a report, a dataset, an explainer) as one
  self-contained HTML file that opens offline from disk. The page takes the
  form that suits the content: a static explainer, a dashboard with charts, a
  calculator or simulator, a checklist or tracker, a timeline, a comparison,
  or a mix. Use when the user asks for "a page", "a web version", "an HTML
  version of this", "make this interactive", "a dashboard for this",
  "something I can open in the browser", or invokes /local-page. Keeps the
  page on disk, keeps it current as the session goes on, and never publishes
  it unless asked.
---

# Local Page

Turn something from this session into a single HTML file the user can open in a browser, offline.

## 1. Settle the scope

Work out from the session what the page is about, who it is for, and what kind of page fits. If any of these is unclear, or there are several reasonable choices, ask the user one short question with the options you see before building. Otherwise go ahead.

## 2. Let the content pick the form

It might be a static explainer, a dashboard with charts, a calculator or simulator, a checklist or tracker, a timeline, a comparison, or a mix. Add a chart, diagram or control only where it makes something easier to understand or act on than prose would. Lead with what the reader needs most: the answer, the next step, the headline number.

Use the session's real figures and wording. Don't invent data to fill a section, and mark estimates and assumptions as such on the page.

## 3. Build it

- One self-contained `.html` file: inline CSS and JS, inline SVG or canvas for charts, no CDN, web fonts or network calls. It must work when opened from disk with no connection.
- Save it where the session's content lives (next to the plan or notes it comes from), or wherever the user says. Name it after the topic.
- If there is a related source document, link the page from it.
- Anything that should survive a reload (ticks, inputs) can go in `localStorage`, but the page must still work when storage is empty or blocked.

Keep the quality bar light:

- Easy to read: clear headings, short sections, plain words.
- Works at phone width (no sideways scroll) and in dark mode (`prefers-color-scheme`).
- Charts read without relying on color alone: direct labels, position or patterns, not just a color legend.
- If a dataviz or design skill is available, use it.

## 4. Look at it before handing it over

Open the file in a browser and look at it at desktop width, phone width and in dark mode. Try each control once. Fix what is broken or hard to read, then give the user the path and a line on what the page shows.

## 5. Keep it current

For the rest of the session, treat the page as a live view of its topic. When later work changes something the page shows (a figure, a decision, a step done, a new risk), update the page in the same turn: edit the file in place rather than rebuilding it, look at the changed part, and say in a line what changed. Leave it alone when the work doesn't touch what's on the page, and stop updating it if the user says not to.

## Privacy

These pages often hold personal data (money, health, family). Keep them local. Don't publish, upload or share the page anywhere (artifact, gist, hosting) unless the user asks.
