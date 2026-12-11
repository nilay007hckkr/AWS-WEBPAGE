# AWS Student Builder Group · GEHU Bhimtal

The club's website, live at **https://www.awsclubgehu.in**.

It's plain HTML, CSS and JavaScript, with no build step, no backend and no database. The live site updates itself
about a minute after a maintainer merges a change into `main`.

- **To change team members, photos, events or text, follow [instructions.md](instructions.md).** A browser and a
  GitHub account are enough; you don't need to install anything.
- Every change goes through a pull request. An automatic check (`tools/check_site.py`) runs on each one, and a
  maintainer merges it once it passes.

| Folder | What is in it |
|---|---|
| `index.html` | the home page: team, events, Next launch card |
| `assets/img/team/`, `assets/img/events/` | team and event photos |
| `css/`, `js/` | styles and behaviour |
| `articles/` | the article page |
| `tools/` | helper scripts (not published) |
| `vercel.json` | security headers for the live site (do not edit without a maintainer) |
