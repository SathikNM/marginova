# Marginova website

A plain HTML site. It needs no server and no installation. Open `index.html` to see it.

## Before you publish
1. Open `assets/js/config.js` and add your email, phone, WhatsApp, location and LinkedIn. Every page updates. Until an email address is set, the contact form tells visitors it is not connected.
2. `inbox` in the same file is the address of the private admin inbox, a Google Apps Script in the owner's Google account. Contact messages, report downloads, course sign-ups and visit counts go there, and only the owner can open the admin page. The script's source is in `_build/admin`. It also emails learners (`courseEmails`, on a 10-minute trigger in the live script) from hello@marginovaai.com, which the owner's Gmail has under "Send mail as": a welcome after sign-up, a reminder every three days when a course stands still (at most five for each course), and best wishes when it is finished. At most 15 emails go out in an hour (`anHour`), because the mailbox allows 20 until its first paid renewal on 31 January 2027. The timing is in `MAIL` at the top of that part. `emails.html` stops them. The build writes the course names into `Code.gs`, so paste that file into the live script after you add or rename a course; until then, a new course gets a general text. `admin/` is the owner's installable phone app: it holds no data and only opens that page. The build does not touch it. `assets/js/signal.js` sends the counts. `assets/js/signup.js` keeps each course closed until the learner has sent their name, email, country, university and faculty; its lists of countries and faculties are at the top of the file. Without an inbox, courses stay open. If you clear it, all of these stop. Without an inbox you can use a form service: create a form at a form service such as Formspree and paste its address into `formEndpoint`. It receives the emails visitors leave before they download a report, and contact messages too. **On the published site, report downloads stay closed until this is set.** When you open the site from your own computer, they work without it so you can preview them. Name the service in the privacy page.
   The email step is a polite request, not a lock. On a plain website, anyone who is sent the direct address of a file can open it.
3. Once you have a domain, set `siteUrl` and run `node _build/build.mjs`. This adds the sitemap and the search and sharing tags.

The profit check-up (`checkup.html`) and the company challenge (`challenge.html`) run in the visitor's browser and send nothing. The "Ask Marginova" button searches the site's own text in the browser. It is not connected to an AI service and costs nothing to run.

The free agents (`agents.html`, and one `agent-ID.html` page for each) also run in the browser, on formulas and rules. They send nothing, need no account and cost nothing. The page says so. A live AI service can be added later, but it needs a paid account and a small server to keep its key private.

## Competitions, winners, build labs and live cohorts
The words and data are in `_build/student.mjs`, and the pages are built by `_build/student-pages.mjs`.
- **Open a competition:** put the case file in `downloads/competitions`, fill in `file`, `opens`, `closes` and `results`, and paste your entry form address into `entryForm` in `assets/js/config.js`. The page then opens and closes by its dates. The build stops if a part is missing. The answer key and the case stay out of this public repository until the opening day.
- **Add a winner:** add one line to `winners`, after the student agrees to be named.
- **Set a live cohort date:** fill in `start`, `time` and `join` for that cohort. The menu then shows how many are open.
- **Build labs are off the site.** Set `showLabs` to `true` in `_build/student.mjs` to bring the pages back, then add links to them in `_build/build.mjs`. To add a lab, copy an entry in `labs`. `_build/practice.py` makes the Excel files for labs and newer projects, and prints the numbers that the pages must show.

## Finance jobs
`jobs.html` shows open remote finance jobs from the [Himalayas API](https://himalayas.app/api). The page is in `_build/jobs/page.mjs` and the browser part in `assets/js/jobs.js`. GitHub runs `_build/jobs/fetch.mjs` every day at 03:17 UTC (`.github/workflows/jobs.yml`) and saves `assets/data/jobs.json`, so no build is needed. If fewer than 40 jobs come back, the run fails and the old list stays. To run it at once, open Actions on GitHub, choose "Update finance jobs" and press Run workflow. [Their terms](https://himalayas.app/terms#api) need the apply links unchanged and a visible link to Himalayas, and do not allow JobPosting data or passing the jobs to other job boards.

## Path quiz, weekly challenge, leaderboard, job kit and ambassadors
The words and data are in `_build/learner.mjs`, the pages in `_build/learner-pages.mjs` and the browser part in `assets/js/community.js`.
- **WhatsApp group:** paste the invite link into `community` in `assets/js/config.js`. Every group button appears then. Without a link they stay hidden.
- **Weekly challenge:** a new problem opens each Monday from `weeklyStart`, without a build. Add more to the end of `weekly`. Answers arrive in the admin inbox as enquiries.
- **Best weekly answers:** add one line to `weeklyBest`, after the student agrees to be named.
- **Ambassadors:** approve an application in the admin page (Enquiries or Ambassadors tab). The script then emails the dashboard link. Someone who ticked the consent box on the application joins the list in the course sign-up form at once, and anyone else joins it when they sign the agreement. `ambassador-dashboard.html` and `assets/js/ambassador.js` are the dashboard, and `_build/admin/Ambassadors.gs` is the other side: the emailed sign-in codes, the agreement text, the signatures and the PDF. `Brand.gs`, made by `_build/admin/brand.py`, holds the logo and fonts of the PDF. `Code.gs`, `Ambassadors.gs`, `Friends.gs`, `Stories.gs`, `Brand.gs` and `Admin.html` are files of one live script, so paste them all, and update both deployments. Never change an agreement version that somebody has signed: add a new version and set `AGREEMENT` to it. An ambassador's link ends in `?amb=` and their id, which chooses them in the sign-up form and counts visits.
- **Learner stories:** a learner sends one on `stories.html` and agrees to be shown. You approve it in the Stories tab of the admin page, and it then appears on `stories.html`, with the newest three on the home page. Both sections stay hidden while there is no approved story. `assets/js/stories.js` is the browser part and `_build/admin/Stories.gs` the other side. Never write a sample story.
- **Invite a friend:** `_build/invite.mjs` is the page, `assets/js/invite.js` the browser part and `_build/admin/Friends.gs` the counting. A learner's link ends in `?friend=` and a code made from their key. The newest link wins, so a `?friend=` link and an ambassador's `?amb=` link never both count. The badge, `assets/img/friends.svg`, is made by `_build/badge.py`. Its words, `NEED` in `invite.mjs` and `FRIENDS.badge` in `Friends.gs` all say three.
- **Leaderboard:** the inbox script sends university totals only (`board_` in `_build/admin/Code.gs`), for universities with three or more learners. To join two spellings, add a row to the Universities tab of the sheet: the name as typed, then the name to show. An empty second cell hides the name.
- **CV template:** `_build/cv-template.py` makes it.

## Monthly live class
The words, the date and the page are in `_build/live-class.mjs`.
- **Set a date:** fill in `date`, `time` (Riyadh time) and `join`, the meeting link, then run the build. The page shows the time where the visitor is, and the Join button appears 15 minutes before. The link is public, so use the meeting's waiting room.
- **After a class:** paste the video link into `recording`, and add the next class to the end of the list.
- **Who is coming:** registrations arrive in the admin inbox as enquiries that start with "Live class". Nothing is emailed to them automatically.
- The teacher's answer file stays out of this public repository until the class is over.

## Publish with GitHub Pages
1. Create a repository on GitHub and push this folder to the `main` branch.
2. In the repository, open Settings, then Pages.
3. Under "Build and deployment", choose "Deploy from a branch", then `main` and `/ (root)`.

## Change the content
- `_build/content.mjs`: services, articles, the report library, practice questions and course dates
- `_build/articles/`: the other 92 articles, one text file per topic. To add one, copy a block that starts with `===` and change it. Each `sum` line is a calculation that the build checks against the text, and the build stops if a figure is wrong. Then run `node _build/make-thumbs.mjs` for its picture and the build again. The first 8 articles are in `_build/content.mjs`
- `_build/ai.mjs`: the AI agents, readiness questions, prompts and short projects
- `assets/js/agents.js`: the free agents that visitors use. Copy an `add(...)` block to add one, then run the build so it joins the list and the search
- `assets/js/home.js`: the AI course row and "find the mistake" on the home page (its lines are in `_build/build.mjs`)
- `assets/js/talker.js`: the speaking robot at the top of the home page: its words on screen, their timing, and when it speaks or pauses. The film is `assets/films/robot-speaks.mp4` (and `-small` for phones). It is made from `_build/robot/speaking`: `hero.js` holds the scenes, `rig.js` the robot, `music.py` the music and sounds (it needs `voice.wav` from the promo source files)
- **To bring back the silent robot with the profit bridge:** change `heroRobot` from `'speaking'` to `'bridge'` in `_build/build.mjs`, then run the build
- `_build/robot/robot.js`: that silent 3D robot. After a change, run `npm install` and `npm run build` in `_build/robot`. That writes `assets/js/robot.js`. Open `index.html?poster=9.2` to see one still moment, which is how `assets/img/robot.webp` was made. It is drawn with three.js (MIT licence)
- `assets/js/agent-run.js`: the page that runs them, with the chat window
- `assets/js/chat.js`: works out the chat answers from the result, the visitor's figures and the site's pages
- `assets/js/chat-know.js`: finance questions and answers for the chat. Copy a line to teach it a new one
- `_build/resources.mjs`: checklists and glossary terms
- `_build/certificates.mjs`: the skills line on each course certificate. `assets/js/award.js` draws the badge and certificate in the visitor's browser and works for every course the build knows. Set `signImage` and `signTitle` in `assets/js/config.js` to change the signature. `_build/badge.py` made the medal, `assets/img/medal.svg`
- `_build/videos.mjs`: the video list. To add your own recording, put the `.mp4` and a `.jpg` cover in `videos/`, or paste a YouTube link into `youtube`. `_build/render-videos.mjs` made the three animated ones
- `_build/course-claude.mjs`: the Claude for FP&A course: slides, narration, tasks and questions. `_build/course-prompts.mjs` holds its prompts and `_build/answers` the answers Claude gave. `live(...)` replays a prompt and its answer, and `calc(...)` lists what to do in the spreadsheet recording. The files are in `downloads/claude-fpa` (made by `_build/course-files.py`) and are open to everyone, without the email step
- `downloads/`: the report files. To add one, put it here and add an entry to `reports` in `_build/content.mjs`
- `_build/workbooks.py`: the source of the Excel reports
- `_build/boardpack/`: the sample board pack. `model.py` holds every number of the made-up company, `pack.py` writes the pages and `workbook.py` the Excel file. After a change, run `bash _build/boardpack/publish.sh` and then the build. It needs Playwright, openpyxl, LibreOffice, Pillow and Poppler, and it stops if a page overflows or if the Excel file and the pack disagree
- `_build/boardpack/page.mjs`: the free board pack maker (`board-pack-maker.html`). Visitors type numbers or upload our Excel file, and the pack is made in their browser. `assets/js/board-pack.js` is the table, the Excel file and the buttons, and `assets/js/pack/engine.js` works out and draws the pages. Nothing a visitor types may be sent anywhere, because the page promises that. `python3 _build/boardpack/maker.py` makes the Excel template, the sample company and the fonts in `assets/js/pack`. It needs openpyxl, fonttools and brotli. A change to the template's layout stops older downloads from uploading. `jspdf.js` and `fflate.js` there are libraries under the MIT licence
- `_build/packs`: the 50 report packs (`report-packs.html` and `pack-NAME.html`). Each pack is one function in `packs_01_cash.py` to `packs_08_industry.py`: it writes an Excel file with formulas, LibreOffice works them out, and the pages read their figures from the result, so the PDF and the Excel file always agree. `lib.py` has the tables and charts, `make.py` makes and checks the packs (it stops when a check in the Excel file fails or a page is too full), and `publish.sh NAME` puts the files of one pack on the site. With no name, it makes all 50. `pages.mjs` writes the web pages. Then run the build Visitors can change each pack on its own page: `tojs.py` and `web.py` turn the same Python into JavaScript (`assets/js/packs`), `runtime.js` works out the formulas in the browser, and `assets/js/report-pack.js` is the table, the Excel download and upload, the words and the PDF. Nothing a visitor types is sent anywhere. Words inside `title(sample, other)` and `live(...)` stay true for other numbers; all other comments belong to the sample and leave the PDF when the numbers change. After a change run `publish.sh`, then `recheck.sh` (same pages, formulas and values as Python and LibreOffice) and `test_changed.py` (150 workbooks with other numbers and names).
- `_build/learn.mjs`: the starter courses, learning paths and the first ten practice projects
- `_build/projects/`: the other practice projects, in Python. Run `python3 _build/projects/make.py [ids]` to rebuild the working and completed files. It needs openpyxl and LibreOffice, checks each main number a second way and writes `made.json`
- `_build/project-pages.mjs`: the projects page, the page of each project, and the guidance for the older projects
- `_build/covers.mjs`: draws the light cover pictures for the recorded lessons
- `assets/js/learn.js`: remembers finished steps and filters the course cards
- `favicon.png` and `favicon.ico`: the logo in browser tabs and Google results. Google does not list SVG among the formats it accepts. Keep these file names, because Google wants an address that does not change
- `_build/seo.mjs`: what search engines and AI assistants read: page titles and descriptions, structured data, the sitemap and `llms.txt`. New courses, lessons, agents and articles are covered on their own. `_build/dates.json` records when each page first appeared and last changed; the build updates it, so commit it with the pages. Keep `googleda29511838085f38.html` (it proves to Google that you own the site) and the `.txt` file with the long name (the same for Bing)
- `_build/build.mjs`: all other pages, the header, the footer and the sample report figures
- `_build/robots.mjs`: puts the 10 robots on the pages (courses, projects, contact, certificate, paths, calculators, check-up, company challenge, agents and services). Their pictures are in `assets/img/robots`, made by `_build/robot/web-robots.py`
- `_build/visuals.mjs`: the small illustrations and the home page bridge
- `assets/css/site.css`: colours, type and layout

After changing a file in `_build`, run `node _build/build.mjs` (needs Node.js 18 or later). It rewrites the HTML pages, so make lasting text changes in `_build`, not in the HTML files.

## Record the course again
The lessons are in `videos/claude-fpa`. After changing words or slides in `_build/course-claude.mjs`:
1. `node _build/render-course.mjs script OUT` writes the narration script and the list of spreadsheet scenes.
2. `python _build/course-voice.py OUT/script.json OUT MODELDIR 3` records lesson 3. The voice is Kokoro (Apache 2.0 licence). The course uses `bm_george`. Set `VOICE=bf_emma` or `VOICE=am_michael` for another one.
3. `python3 _build/course-screens.py OUT downloads/claude-fpa` records the spreadsheet scenes in LibreOffice (Linux). Add scene keys such as `3-2` to record only those.
4. `CHROME=/path/to/chrome node _build/render-course.mjs video OUT 3` films it. Copy the `.mp4`, `.vtt` and `.jpg` to `videos/claude-fpa`, update `_build/course-times.json` if the length changed, then run the build.

To use your own voice, record one sound file for each sentence group and write the same timing file as `course-voice.py`.

## Figures and fonts
All company figures on the site are illustrative. Outfit and Figtree are used under the SIL Open Font License, included in `assets/fonts`.

## Recorded FP&A courses

Each course has three source files in `_build/recorded/`: `KEY.mjs` (what every lesson shows and says), `KEY.py` (builds the practice workbooks) and an entry in `index.mjs`. `times.json` holds the lesson lengths in seconds. The videos are in `videos/KEY/` and the workbooks in `downloads/KEY/`.

To record a course, run these with `COURSE=KEY` set and a work folder `OUT`:

1. `python3 _build/recorded/KEY.py downloads/KEY` builds the workbooks.
2. `node _build/render-course.mjs script OUT` writes the script and the list of screen scenes.
3. `python _build/course-voice.py OUT/script.json OUT MODELS` records the voice.
4. `python3 _build/course-screens.py OUT downloads/KEY` records the spreadsheet work in LibreOffice. It hands database scenes to `sql-screens.py` (DB Browser for SQLite) and notebook scenes to `py-screens.mjs` (JupyterLab).
5. `node _build/render-course.mjs video OUT` makes the videos, captions and posters.

The Board Reporting course also has `board-pack.py`, which builds the PowerPoint file. Its lesson pictures are in `_build/recorded/board/`.

`powerquery.py` and `sheets.py` build the practice files for two courses that wait for screen clips. They also print the numbers that the clips must show.

`powerbi.py` builds the practice files for a Power BI course that is not on the site yet. It also prints the numbers that the dashboard must show.

The `group` in `KEY.mjs` puts the course on the Courses page: `skills`, `tools`, `modelling` or `career`. Shared workbook styles are in `book.py`. The Claude answers that a lesson replays are in `_build/answers/`.

Copy the videos to `videos/KEY/`, add the course to `index.mjs`, then run `node _build/build.mjs`.

Most course videos are in the second repository, `marginova-videos`, in `KEY/`, so that this site stays under GitHub's 1 GB limit. `_build/recorded/second.json` lists those courses. Put new videos there and add the key to that list. `second-tamil.json` lists the ones that also have Tamil videos there (`KEY-01-ta.mp4` and so on).
