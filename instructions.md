# How to change the website

This guide is for any club member who needs to update the site: team members, event photos, a new event, or the
"Next launch" card. A GitHub account (with access to this repository) and a web browser are enough; you do **not**
need to install anything.

The site is plain HTML, CSS and JavaScript. Almost every change is in one file, **`index.html`**, plus the photos in
`assets/img/`.

## Contents

1. [The rules](#1-the-rules)
2. [How a change goes live](#2-how-a-change-goes-live)
3. [Preparing a photo](#3-preparing-a-photo)
4. [Team members](#4-team-members)
5. [Event photos](#5-event-photos)
6. [A new event](#6-a-new-event)
7. [The Next launch card](#7-the-next-launch-card)
8. [Other text and links](#8-other-text-and-links)
9. [When the check fails](#9-when-the-check-fails)
10. [Working on your own computer (optional)](#10-working-on-your-own-computer-optional)
11. [For maintainers](#11-for-maintainers)

---

## 1. The rules

- **Never change `main` directly.** Every change goes on its own branch and through a pull request (section 2). A
  maintainer merges it, and the live site updates about a minute later.
- **One topic per pull request**, with a clear title: `Team: add Jane Doe`, `Team: remove Shiwani, new photo for
  Harshit Pargain`, `Events: photos for Hackathon 2027`.
- **Prepare every photo before you upload it** (section 3): WebP format, the right size, and no hidden camera data.
  Phone photos can carry the GPS location where they were taken. Once a file is uploaded, even to your own branch,
  anyone can download it from the history (this repository is public), even after you delete it. If you uploaded
  an unprepared photo by mistake, tell a maintainer straight away.
- **Ask before you publish a photo of someone.** Only use photos the people in them are happy to have online.
- **No passwords, keys or tokens, ever.** The check blocks the usual kinds.
- **Do not edit** `vercel.json` (the site's security settings), `.vercelignore`, `.github/`, `tools/` or `js/` unless a
  maintainer asked you to.
- **File names:** only lower-case English letters `a-z`, digits `0-9` and `-`, ending in a lower-case extension. No
  spaces, capitals, accents or other scripts. Example: `jane-doe.webp`, `hackathon-2027-3.webp`.
- **Special characters in text:** write `&` as `&amp;`. Example: `Community &amp; Social Media`.
- **Copy the templates in this guide with the copy button** at the top right of each grey box on GitHub, not through
  WhatsApp, Word or Google Docs: those turn `"` into `“ ”`, which breaks the line.

## 2. How a change goes live

```
branch -> edit -> pull request -> automatic check -> a maintainer reviews and merges -> live about a minute later
```

### On the GitHub website (no installs)

1. Open the repository on GitHub, signed in. (If you cannot see it, ask a maintainer to add you.)
2. **Start with the text change.** Open the file (usually `index.html`), click the pencil icon (**Edit this file**)
   and make your change. To find a spot, click anywhere inside the text first, then press `Ctrl+F` (`Cmd+F` on a Mac):
   the editor's own search box opens. Search, for example, for a name.
3. Click **Commit changes...**. In the box:
   - Write a short message, for example `Team: add Jane Doe`.
   - Choose **Create a new branch for this commit and start a pull request**. Give the branch a short name with no
     spaces, for example `team-jane-doe`.
   - Click **Propose changes**.
4. GitHub now shows **Open a pull request**. Describe what you changed in one or two lines and click
   **Create pull request**. If your change has photos, the check may turn red now because they are not uploaded yet:
   that is expected until step 5.
5. **Add your photos to the same branch** (if your change has photos). Click the **Code** tab at the top of the
   repository. In the branch menu above the file list (it shows `main`), pick your branch. Open the photo folder (for
   example `assets/img/team`), click **Add file -> Upload files**, drag the prepared photos in (or click **choose your
   files**), choose **Commit directly to the `your-branch-name` branch**, and click **Commit changes**. The pull request picks them up
   by itself.
   - **Deleting a file** works the same way: switch to your branch first, open the file, click the `...` menu at the
     top right -> **Delete file**, and commit directly to your branch.
   - **A change with only photos and no text** (for example a new photo with the same name as the old one): open the
     photo folder on `main`, click **Add file -> Upload files**, and in the commit box choose **Create a new branch
     for this commit and start a pull request**, give the branch a name and click **Propose changes**. Then continue
     at step 4.
6. Wait a minute and look at the bottom of the pull request:
   - **site-check** turns green (passed) or red (failed). If it is red, click **Details** and read section 9. Fix the
     file on your branch (pencil icon, **Commit directly to the `your-branch-name` branch**); the check runs again.
   - **Vercel** builds a preview of the whole site with your change and posts a link. Opening it needs a login to the
     club's Vercel account, so the maintainer looks at it for you.
7. Tell a maintainer that it is ready (in the club group, with the link). They review it, approve it and merge it.
   The live site updates about a minute after the merge.

To see your change before it is live, use section 10 (on your own computer). Otherwise the maintainer checks it.

### Undoing a change

Ask a maintainer. They open the merged pull request and click **Revert**, which makes a new pull request that undoes
it; merging that puts the old version back.

## 3. Preparing a photo

| Photo | Size in pixels | Format | File size | Folder |
|---|---|---|---|---|
| Team member | exactly **480 x 600** (portrait, 4:5) | `.webp` | about 20-30 KB | `assets/img/team/` |
| Event photo | longest side **1200** or less | `.webp` | at most **300 KB** | `assets/img/events/` |

Every photo must also be **stripped of metadata** (camera, date, GPS location). Pick **one** of these ways:

### A. In the browser, nothing to install: Squoosh

1. **Team photos only: crop first.** Crop the photo to a 4:5 portrait around the face with any editor: your phone's
   gallery (Edit -> Crop -> 4:5), Windows Photos (Edit image -> Crop -> aspect ratio 4:5) or macOS Preview.
2. Go to **https://squoosh.app** and open the photo. It stays on your computer; it is not uploaded anywhere.
3. On the right side:
   - **Resize**: on. Team photo: width **480**, height **600** (if "Maintain aspect ratio" changes the height, your
     crop was not 4:5; crop again). Event photo: keep "Maintain aspect ratio" on and set the longer side to **1200**
     (or leave the size if the photo is already smaller).
   - **Compress**: choose **WebP**, quality about **75**.
4. Check the file size at the bottom right (team: about 30 KB or less; event: under 300 KB). If it is bigger, lower
   the quality a little.
5. Download it and rename it (for example `jane-doe.webp`). Squoosh shows the final width and height: note them for
   event photos.

### B. With GIMP (free desktop program)

1. Team photo: **Rectangle Select** with **Fixed: Aspect ratio 4:5**, select around the face, **Image -> Crop to
   Selection**, then **Image -> Scale Image** to 480 x 600. Event photo: **Image -> Scale Image**, longer side 1200.
2. **File -> Export As...**, name it `something.webp`, **Export**. Set quality about 75 and **untick every
   metadata option** (Exif, XMP, IPTC, thumbnail, GPS, comment).

### C. One command, with ImageMagick

Open a terminal in the folder that holds your photo. Replace `photo.jpg` with your photo's file name, and the output
name (`jane-doe.webp`, `hackathon-2027-1.webp`) with the new name (sections 4 to 6). The finished file is written next
to it; upload that one. (ImageMagick 6, for example from Ubuntu's `apt`, calls the command
`convert` instead of `magick`.)

```sh
# team photo: crops to 4:5 around the centre (use -gravity north to keep more of the top), 480 x 600, no metadata.
# Keep the quotes around "480x600^": without them, Windows Command Prompt drops the ^ and the photo gets white bars.
magick photo.jpg -auto-orient -resize "480x600^" -gravity center -extent 480x600 -strip -quality 80 jane-doe.webp

# event photo: longer side at most 1200, no metadata
magick photo.jpg -auto-orient -resize "1200x1200>" -strip -quality 78 hackathon-2027-1.webp
```

If a team photo comes out over about 30 KB, run it again with `-quality 70`.

### Finding a photo's size in pixels

Event photo lines need the width and height of the **prepared** `.webp` file, not of the original phone photo.
Squoosh shows them after resizing. With ImageMagick: `magick identify -format "%w x %h\n" hackathon-2027-1.webp`
(ImageMagick 6: `identify -format ...`).
On a Mac: select the file and press `Cmd+I`. If you write the wrong numbers, the check tells you the right ones.

## 4. Team members

The team list is in `index.html`. Search for `Team cards`: under that comment, each line between `<ul class="faces">`
and `</ul>` is one person, in the order they appear on the site.

### Add a person

1. Prepare their photo (section 3): a 480 x 600 WebP named after them, for example `jane-doe.webp`. Keep it on your
   computer for now; you upload it in section 2, step 5.
2. Copy this line (copy button, top right of the box), paste it on its own line where the person should appear
   (between two existing team lines), and fill in the **four** capitalised parts:

```html
            <li data-reveal><a class="face" href="LINKEDIN-URL" target="_blank" rel="noopener noreferrer"><img src="assets/img/team/PHOTO-FILE.webp" width="480" height="600" loading="lazy" decoding="async" alt=""><b>FULL NAME</b><i>ROLE</i></a></li>
```

   - `LINKEDIN-URL`: their full profile address, starting with `https://`, for example
     `https://www.linkedin.com/in/jane-doe-123/`.
   - `PHOTO-FILE`: the photo's file name without `.webp`, for example `jane-doe`.
   - `FULL NAME` and `ROLE`: as they should appear on the site. Write `&` as `&amp;`.
   - Leave `alt=""` empty: the name is already written under the photo.
3. Change the count a few lines above: search for `people keep this running` and set the number to the new number
   of people.
4. Upload the photo to `assets/img/team/` on your branch (section 2, step 5).

### Remove a person

1. Delete their whole line: click just before `<li`, press `Shift+Down` to select the whole line, check that the
   selection ends after `</li>`, then press `Delete`.
2. Lower the number in `people keep this running`.
3. Delete their photo from `assets/img/team/` on your branch (section 2, step 5, "Deleting a file"). The photo's
   name is in their line after `src="assets/img/team/`.
4. Tell a maintainer, so they also remove the person's access to this repository if they had it.

### Change a role, name or photo

- **Role or name:** search for the person's name (for example `Tanya Chugh`), then edit the text between `<i>` and
  `</i>` (role) or `<b>` and `</b>` (name). Search for the name, not for a role that contains `&`: in the file it is
  written `&amp;`.
- **New photo:** prepare it first (section 3). In the person's line, note the file name after
  `src="assets/img/team/` (for example `harshit.webp`). Save your new photo with exactly that name, same capitals,
  and upload it to `assets/img/team/` (section 2, step 5, "A change with only photos"). GitHub replaces the old file,
  so `index.html` does not change.

## 5. Event photos

Each past event in `index.html` is an `<article class="event">` block (search for `Past events`). Its photos are the
`<figure class="print">` lines inside `<div class="rail" ...>`. They slide past in the order written.

### Add a photo to an event

1. Prepare it (section 3). Name it like that event's other photos (look at their `src="..."`), with the next unused
   number, for example `ideathon-6.webp`. Do not reuse the name of a photo you are deleting.
2. Copy this line and paste it on its own line inside that event's `<div class="rail" ...>`, next to the other
   `<figure` lines. Photos show in the order written: put it first to make it show first.

```html
            <figure class="print"><img src="assets/img/events/FILE-1.webp" width="WIDTH" height="HEIGHT" loading="lazy" decoding="async" alt="DESCRIPTION"></figure>
```

   - `FILE-1`: the file name without `.webp`.
   - `WIDTH` and `HEIGHT`: the prepared photo's size in pixels (section 3, "Finding a photo's size").
   - `DESCRIPTION`: one plain sentence about what the photo shows, for people who cannot see it. For example
     `The winning team holding their trophy`. Do not start with "Image of".
3. Upload the photo to `assets/img/events/` on your branch (section 2, step 5).

Clicking a photo on the site opens it large; nothing else is needed for that.

### Remove or reorder photos

- **Remove:** delete the whole `<figure ...></figure>` line, then delete the photo file (and its `-phone` copy, if
  it has one) on your branch (section 2, step 5, "Deleting a file"). Each event needs at least 3 photos.
- **Reorder:** move whole lines up or down.

### Optional: lighter photos on phones

Some photos also have a `-phone.webp` copy and `srcset` / `sizes` in their line, so phones download less. It is
optional; a plain line like the one above works everywhere. It needs the setup from section 10 plus ImageMagick: in
the project folder run `python3 tools/event_photos.py`. It makes a `-phone.webp` copy of each large photo and updates
the lines. Add those new `-phone.webp` files to your change too (`git add -A`), or GitHub's check fails with
"points to a file that does not exist".

## 6. A new event

New events go **on top** (newest first). In `index.html`, search for `Past events`, and paste this block on a new
line directly **under** that comment line, before the first `<article class="event">`. Never paste it between the
lines of another event.

```html
        <article class="event">
          <div class="wrap">
            <p class="tag" data-reveal data-crypt>EVENT NAME&nbsp;· SHORT DETAIL&nbsp;· DD Mon YYYY</p>
            <h2 class="huge" data-reveal data-beat=".02"><span class="sr-only">EVENT NAME: </span>Two words.<br><em>Third.</em></h2>
          </div>
          <div class="rail" tabindex="0" role="group" aria-label="EVENT NAME photos. Drag sideways or use the arrow keys">
            <figure class="print"><img src="assets/img/events/FILE-1.webp" width="WIDTH" height="HEIGHT" loading="lazy" decoding="async" alt="DESCRIPTION"></figure>
            <figure class="print"><img src="assets/img/events/FILE-2.webp" width="WIDTH" height="HEIGHT" loading="lazy" decoding="async" alt="DESCRIPTION"></figure>
            <figure class="print"><img src="assets/img/events/FILE-3.webp" width="WIDTH" height="HEIGHT" loading="lazy" decoding="async" alt="DESCRIPTION"></figure>
          </div>
          <p class="wrap tags" data-reveal><span class="tag">1st · WINNER</span><span class="tag">2nd · RUNNER-UP</span><span class="tag">3rd · THIRD</span></p>
        </article>

```

Fill in:

- **The small line** (`EVENT NAME · SHORT DETAIL · DD Mon YYYY`): write `&nbsp;` before every `·` and between a number
  and its word, so the parts do not break apart on phones (the date can keep plain spaces). Example:
  `Cloud Bootcamp 2027&nbsp;· 60&nbsp;students&nbsp;· 2&nbsp;days&nbsp;· 14 Feb 2027`.
- **The big line:** a short motto, like `Prompt. Build. Deploy.` `<br>` starts a new line and `<em>...</em>` makes the
  last part italic. Write the event name again in `<span class="sr-only">EVENT NAME: </span>`: it is not shown, but
  screen readers read it first.
- **The photos:** one `<figure ...>` line per photo (section 5), named after the event with a number, for example
  `cloud-bootcamp-2027-1.webp`, `cloud-bootcamp-2027-2.webp`. Use at least **3**; 5 or more looks best. (The strip
  repeats its photos to fill wide screens, so with fewer the same photo shows twice side by side.)
- **The last line** (winners): change the `<span class="tag">...</span>` parts, or delete the whole
  `<p class="wrap tags" ...>...</p>` line if there were no winners.
- The `aria-label`: put the event name in place of `EVENT NAME`.

Keep `data-reveal`, `data-crypt` and `data-beat` exactly as in the template: they run the animations.

## 7. The Next launch card

At the top of the events section is the **Next launch** card (search for `id="next"`). It has two blocks:

- `<div class="next-on" hidden>`: the upcoming event (hidden while nothing is planned).
- `<div class="next-off">`: "Next launch is being planned." with the WhatsApp and Meetup links (shown now).

**Important:** the site shows the `next-on` block as soon as `data-start` and `data-end` are filled in, with
whatever text is in it. So do all the steps below in the same pull request.

### Announce an upcoming event

1. In the `next-on` block, replace only the words `Event name` and `Day, date · time · place`. Keep
   `<span data-countdown></span>` at the end of that line exactly as it is (the countdown, "in 12 days", is written
   into it). Use `&nbsp;` so the parts do not break apart. Check the weekday on a calendar. Write the place as on the
   poster (the campus name is optional on the card). Example:
   `Next launch&nbsp;· Cloud Bootcamp` and `Sat, 16 Jan 2027&nbsp;· 2&nbsp;PM to 5&nbsp;PM&nbsp;· Seminar Hall 2`.
2. In the line `<article class="next wrap" id="next" ...>`, fill in `data-start=""` and `data-end=""` in exactly this
   form: year-month-day, the letter `T`, the time on the 24-hour clock (2 PM = `14:00`), then `+05:30` (Indian time):

```
data-start="2027-01-16T14:00+05:30" data-end="2027-01-16T17:00+05:30"
```

3. Move the word `hidden` from `<div class="next-on" hidden>` to `<div class="next-off">`, so they read
   `<div class="next-on">` and `<div class="next-off" hidden>`.
4. **"Add to calendar" button.** It needs a calendar file, made with a command, so someone needs the setup from
   section 10. In the project folder run (Windows: use Command Prompt, not PowerShell, and `py` instead of
   `python3`):

```sh
mkdir events
python3 tools/ics.py "Cloud Bootcamp" 2027-01-16T14:00+05:30 2027-01-16T17:00+05:30 "Seminar Hall 2, GEHU Bhimtal" https://www.awsclubgehu.in/#next > events/cloud-bootcamp.ics
```

   Name the file after the event, lower case with `-`, for example `aws-community-day.ics`. (If `mkdir` says the
   folder exists, that is fine. If the second command prints an error, read its last line, fix
   the dates and run it again.) Then change `href="/events/event-name.ics"` in the card to
   `href="/events/cloud-bootcamp.ics"`, and add the file to your change (`git add -A`). On the GitHub website instead:
   go to the top folder of the repository on your branch, **Add file -> Upload files**, and drag in the whole
   `events` folder with the file inside. Never paste a calendar file into GitHub's editor: it changes the line ends
   and the file stops working.
   If nobody can make the file, delete the whole `<a class="pill blue big" ...>Add to calendar</a>` part instead; the
   RSVP on Meetup button is enough.
5. The **RSVP on Meetup** link points to the club's Meetup page. If the event has its own Meetup page, put that
   address instead.

### After the event

Nothing is required: after `data-end` the card switches back to "being planned" by itself. To tidy up later: empty
`data-start` and `data-end` again (`data-start="" data-end=""`), move `hidden` back to `next-on`, put
`href="/events/event-name.ics"` back, delete the `.ics` file, and add the event to the past events (section 6).

## 8. Other text and links

- **Any text on the page:** search for a few words of it in `index.html` and change them. Only change the words
  between tags, never the `<...>` parts. Text with `&` is written `&amp;` in the file.
- **WhatsApp group link:** search for `chat.whatsapp.com` (it appears twice; change both).
- **Handbook PDF:** replace `assets/docs/Handbook.pdf` with a file of the same name.
- **Article:** `articles/article-1.html`. **Privacy page:** `privacy.html`.

## 9. When the check fails

The check (`tools/check_site.py`) runs on every pull request. If it shows a red X, click **Details** next to
**site-check**. Each problem is one line: the file, often the line number, and what to do. Lines starting with
`note:` are only reminders. The usual problems:

| The message says | Do this |
|---|---|
| `points to a file that does not exist` | The name in the line and the uploaded file must match letter for letter, in the same folder. Or the file was never uploaded to your branch (this includes `-phone.webp` copies). |
| `does not exist, but "..." does (capitals differ)` | Delete the uploaded file and upload it again with a lower-case name. Do not change the line to match. |
| `still has the template text` | Replace the capitalised placeholder (`FULL NAME`, `LINKEDIN-URL`, `DESCRIPTION`, ...) with the real text. |
| `curly quotes` | Retype every quote in that line as a plain `"`. |
| `swallows the next tag` | A closing `"` is missing in that tag, often at the end of an `alt="..."`. |
| `is never closed` / `closes a tag that is not open` / `does not close itself` | A `</li>`, `</figure>`, `</div>` or similar was deleted or doubled, or written like `<i/>`. Compare your lines with the template. |
| `starts inside another one` | The new event was pasted inside another event. Move the whole block under the `Past events` comment. |
| `people keep this running` | Set the number to the number of team cards. |
| `this photo is not ready` | Prepare the photo (section 3) and upload it; with the same name it replaces the file, with a new name fix the line and delete the old file. If it says `GPS`, also tell a maintainer. |
| `so write width="..." height="..."` | Copy the numbers it gives into that photo's line. |
| `this photo strip has ... photo(s)` | Each event needs at least 3 photos. |
| `no page shows this photo` | Delete the photo, or add the line that shows it. |
| `looks like a web address` | Write the full address, starting with `https://`. |
| `Next launch dates` / `Next launch card` | Follow section 7 again: dates exactly like `2027-01-16T14:00+05:30`, `hidden` moved, name and date line filled in, `<span data-countdown></span>` kept. |
| `calendar file` / `not UTF-8` | Make the calendar file again with the command in section 7, step 4, and upload it unchanged. |
| `loads a file from another website` / `is not allowed on this site` | Pictures, fonts and scripts must be files in this repository; frames, forms and redirects are not allowed. Remove it. |
| `looks like a password, key or token` / `private file` | Remove it and tell a maintainer: a real key must be cancelled where it was made, because it is now in the history. |
| `vercel.json` / `server code` | Undo that change; ask a maintainer. |
| `changed: it holds the site's security headers` / `must keep the line` | Undo your change to `vercel.json` / `.vercelignore`; ask a maintainer. |
| `Traceback (most recent call last)` | The check itself broke, not your change. Tell a maintainer and send the last line. |

## 10. Working on your own computer (optional)

With Git and Python 3 you can check your change and look at it before anyone else sees it:

```sh
git clone https://github.com/nilay007hckkr/AWS-WEBPAGE.git     # once
cd AWS-WEBPAGE
git switch main && git pull              # start from the latest version
git switch -c team-jane-doe              # a new branch for this change

# ... edit files, add prepared photos ...

git add -A                               # GitHub only sees files you add
git status                               # the list should hold only your files
python3 tools/check_site.py              # the same check GitHub runs (Windows: py tools/check_site.py)
python3 -I -m http.server 8000           # then open http://localhost:8000 to look at it; Ctrl+C to stop

git commit -m "Team: add Jane Doe"
git push -u origin team-jane-doe
```

Then open the repository on GitHub: it offers a **Compare & pull request** button for your branch. Continue from
section 2, step 4.

## 11. For maintainers

### Where things live

- **Code:** this GitHub repository. It is **public**: anyone can read and copy the code and its whole history, but
  only collaborators (Settings -> Collaborators) can change it.
- **Hosting:** Vercel, team **AWS**, project **awsclubgehu**, connected to this repository. Every merge to `main` builds
  and goes live by itself; the project's own address is https://awsclubgehu.vercel.app.
- **Domain:** `www.awsclubgehu.in` (the bare `awsclubgehu.in` redirects to it). Its DNS is managed at Hostinger and
  points to Vercel; the domain itself is added under the Vercel project's **Settings -> Domains**.

How the repository is set up:

- **Public, so nothing private may ever be committed.** Anyone can download every file and every old version. The
  check blocks the usual keys and photos with GPS data, and GitHub's **secret scanning** and **push protection** are
  on: GitHub refuses a push that contains a known kind of key and warns about any it finds.
- **`main` is protected.** Changes reach it only through a pull request with a green `site-check` and one approval;
  nobody can force-push or delete it. Only the merge-commit button is enabled, and branches are deleted after merging.
  As the admin, you merge your own pull requests by ticking **Merge without waiting for requirements to be met
  (bypass rules)**; use it only for those.
- **Every merge to `main` deploys by itself**, whoever wrote the change.
- **Pull requests from people outside the club** (from a fork): GitHub runs the check only after you click
  **Approve and run**, and Vercel builds a preview only after you authorize it in its comment. Read every line first,
  and do not merge outside changes to anything but text and photos.
- **Collaborators:** add only current club members you trust, remove people when they leave, and ask everyone to turn
  on two-factor authentication (GitHub -> Settings -> Password and authentication).
- **Never add Actions secrets** (such as a Vercel token) to this repository: a workflow on a member's branch could print
  them, and the logs are public.

### Reviewing a pull request

1. **site-check** must be green: open **Details**, and the last line must read `All checks passed: ...`. If the pull
   request changes `tools/` or `.github/`, a green check means nothing: the pull request can change the check itself.
2. Open **Files changed** and read every line, including every changed web address (a LinkedIn link or a WhatsApp
   invite code can be swapped). Be extra careful with `vercel.json`, `.vercelignore`, `.github/`, `tools/`, `js/`,
   `.gitmodules`, `.npmrc`, and any new `.py` file: a change there can switch off the check or the security settings.
   A member's pull request should not touch them.
3. Look at every new photo (is everyone in it fine with being online?).
4. Open the **Vercel** preview link from the pull request and look at the change on a phone-sized window.
5. To look at the page before merging: `git fetch origin && git switch BRANCH`, then `python3 -I -m http.server 8000`.
   If the pull request changes `tools/`, do not run its `tools/*.py` on your computer. The local preview has no
   security headers, so it can look right and still be blocked on the live site.
6. **Approve** it (Files changed -> Review changes -> Approve), then **Merge pull request**; the branch is deleted by
   itself. The site updates about a minute later; check it.

### When something goes wrong

- **Undo a change:** on the merged pull request click **Revert**, then merge that new pull request. Vercel redeploys
  the previous version, and auto-deploys keep working.
  (Vercel's **Instant Rollback** also works, but on Hobby it can only go back one deployment and it pauses
  auto-deploys until you **promote** a deployment again in the Vercel dashboard.)
- **A merge did not deploy:** in the Vercel dashboard open the project's **Deployments** to see why, and try
  **Redeploy** there first. As the owner you can also deploy from your own computer: make a fresh clone of `main`
  (`git status` must show nothing extra), then run `npx vercel --prod` in it (needs Node.js; log in when it asks).
- **A key, password or private photo was committed:** the repository is public, so treat it as already copied.
  Removing it from the files does not remove it from the history. Cancel the key where it was issued (or ask the
  person in the photo). Then ask a maintainer comfortable
  with Git to remove it from the history, delete the branch, delete every Vercel deployment that contained it
  (Vercel -> Deployments -> `...` -> Delete), and ask GitHub Support to remove the pull request's references and
  cached views.

### Regular jobs

- **Dependabot** opens a pull request about once a month when the GitHub Action used by the check has a new version.
  Merge it when the check is green.
- When the person who owns the repository and the Vercel account leaves the club, **hand both over**: transfer the
  repository (Settings -> General -> Transfer ownership) and move the Vercel project and the domain to the next
  maintainer's account, before they lose access.

### What protects the live site

- `vercel.json` sends strict security headers on every page: only this site's own scripts, styles, pictures and fonts
  may load, no other site can frame it, and no forms can send data anywhere. Vercel serves everything over HTTPS.
- The site has no backend, no database, no login and no secrets, so there is nothing on it to break into; changing
  it takes write access to this repository.
- `tools/check_site.py` (run by `.github/workflows/check.yml`, read-only, pinned to an exact version of GitHub's own
  checkout action) catches broken pages, unprepared photos, outside content, weakened headers and leaked keys before
  a merge.
