// AWS Student Builder Group — GEHU. Extras around the scene: status messages, the next-event card, the stars over Join, sharing,
// and (switched off) asking whether a visit may be counted, and counting it.
// Loaded before js/main.js, so a message main.js sends while it starts is already heard. No libraries.
(() => {
  const $ = (s, r = document) => r.querySelector(s);

  /* ---------- toast: one short status message at a time ----------
     Anything on the page can show one:  document.dispatchEvent(new CustomEvent('toast', { detail: { text, sticky } }))
     It never takes focus. A plain one leaves after 6 s; a sticky one stays until it is dismissed. */
  const toast = $('.toast');
  if (toast) {
    const say = $('[role=status]', toast), close = $('button', toast);
    let timer = 0, sticky = false;
    const hold = () => clearTimeout(timer);
    const hide = () => { hold(); toast.classList.remove('show'); close.hidden = true; timer = setTimeout(() => { say.textContent = ''; }, 400); }; // emptied once it has faded
    const run = () => { hold(); if (!sticky) timer = setTimeout(hide, 6000); };
    document.addEventListener('toast', e => { say.textContent = e.detail.text; sticky = !!e.detail.sticky; close.hidden = false; toast.classList.add('show'); run(); });
    close.addEventListener('click', hide);
    // being read or reached for: it waits
    toast.addEventListener('pointerenter', hold); toast.addEventListener('focusin', hold);
    toast.addEventListener('pointerleave', run); toast.addEventListener('focusout', run);
    $('#bgm')?.addEventListener('playing', hide); // the music started after all
  }

  /* ---------- next launch: the card shows the coming event until it is over, then the "being planned" note ----------
     Worked out once when the page loads; nothing ticks. */
  const day = t => { const d = new Date(t); return Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5; }; // which calendar day, on the visitor's own clock
  const until = (start, now) => { const n = day(start) - day(now); return now >= start ? 'live now' : !n ? 'today' : n === 1 ? 'tomorrow' : `in ${n} days`; };
  console.assert(until(new Date(2027, 0, 13, 9), new Date(2027, 0, 1, 23)) === 'in 12 days' && until(new Date(2027, 0, 2, 0, 5), new Date(2027, 0, 1, 23, 55)) === 'tomorrow'
    && until(new Date(2027, 0, 1, 18), new Date(2027, 0, 1, 9)) === 'today' && until(5, 5) === 'live now', 'countdown words');
  const next = $('#next');
  if (next) {
    const start = Date.parse(next.dataset.start), end = Date.parse(next.dataset.end), now = Date.now(), on = start <= end && now < end; // no dates: NaN, so off
    $('.next-on', next).hidden = !on; $('.next-off', next).hidden = on;
    const cd = $('[data-countdown]', next); // missing if someone deleted it: the rest of the page must still work
    if (on && cd) cd.textContent = until(start, now);
  }

  /* ---------- join: one star per Meetup member ----------
     Off until index.html gives a real count (data-members). The places come from a fixed sequence, so the sky is the same on every visit. */
  const stars = $('.stars'), members = parseInt(stars?.dataset.members);
  const frac = x => x - Math.floor(x), rnd = i => frac(Math.sin(i) * 43758.5453); // scattered, not a lattice: a step sequence drew diagonal rows
  console.assert(frac(2.25) === .25 && [...Array(302).keys()].every(i => rnd(i) >= 0 && rnd(i) < 1), 'star places stay inside the box');
  if (members > 0) {
    const n = Math.min(members, 150); // more would only crowd it; the caption still gives the real number
    for (let i = 0; i <= n; i++) {
      const s = document.createElement(i < n ? 'i' : 'b'); // the last one is an empty ring: the next member
      s.style.cssText = `left:${rnd(2 * i + 1) * 100}%;top:${rnd(2 * i + 2) * 100}%;animation-delay:${i % 7 * .1}s`;
      stars.append(s);
    }
    $('.star-note').textContent = `${members}+ students on our Meetup. Be the next star.`;
  }

  /* ---------- share: the phone's own share sheet; where there is none the link is copied, and failing that, shown ---------- */
  const say = (text, sticky) => document.dispatchEvent(new CustomEvent('toast', { detail: { text, sticky } }));
  const copy = url => (navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(() => say('Link copied'), () => say(url, true));
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-share]');
    if (!b) return;
    const url = location.origin + location.pathname + b.dataset.share; // data-share is the part of the page to land on, e.g. "#next"
    if (navigator.share) navigator.share({ title: document.title, url }).catch(err => err.name === 'AbortError' || copy(url)); // closing the sheet is a choice, not a failure
    else copy(url);
  });

  /* ---------- counting visits: switched off ----------
     To switch it on, follow tools/analytics/README.md and fill in both lines below. While either is empty nothing here runs:
     no question, no request to anywhere, nothing stored. */
  const STATS_URL = '', STATS_KEY = '';
  if (!STATS_URL || !STATS_KEY) return;
  const answer = () => { try { return localStorage.getItem('stats'); } catch { /* private mode: counts as no answer */ } };
  const remember = v => { try { localStorage.setItem('stats', v); } catch { /* not remembered, so not counted */ } };

  // The question: asked once, after the visitor is in and has scrolled to "What we build with"; never over the gate or the hero's buttons.
  // Not answering counts as no.
  const dock = $('.dock'), stack = $('#stack');
  if (dock && stack && !answer()) {
    const ask = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting || !document.documentElement.classList.contains('entered')) return;
      ask.disconnect();
      dock.insertAdjacentHTML('beforeend', '<div class="consent" role="region" aria-label="Privacy choice"><p>Can we count your visits to this site? No cookies, no names. <a href="/privacy.html">Details</a></p>'
        + '<button class="pill" type="button" value="yes">Allow</button><button class="pill" type="button" value="no">No thanks</button></div>');
      const bar = dock.lastChild, hero = new IntersectionObserver(([h]) => { bar.hidden = h.isIntersecting && !bar.contains(document.activeElement); }); // scrolled back up: out of the way, unless it is being used
      hero.observe($('.sky .cta'));
      bar.addEventListener('click', e => {
        if (!e.target.value) return;
        remember(e.target.value); hero.disconnect();
        if (bar.contains(document.activeElement)) $('#main').focus({ preventScroll: true }); // the next Tab goes on into the page
        bar.remove(); say('Saved. Change it any time under Privacy.');
      });
    }, { rootMargin: '0px 0px -50% 0px' }); // "in view" starts at the middle of the screen
    ask.observe(stack);
  }

  // privacy.html: the part about counting becomes true, and its button changes the answer
  const toggle = $('#stats-toggle');
  if (toggle) {
    $('#stats-off').hidden = true; $('#stats-on').hidden = false;
    const paint = () => { const on = answer() === 'yes'; toggle.setAttribute('aria-pressed', on); toggle.textContent = `Counting my visits: ${on ? 'on' : 'off'}`; };
    toggle.addEventListener('click', () => { remember(answer() === 'yes' ? 'no' : 'yes'); paint(); });
    paint();
  }

  /* ---------- counting: one small row per counted thing, and only after "Allow" ----------
     A row is a word, a short label and the time (tools/analytics/events.sql). Nothing from before the answer is saved up and sent later. */
  const track = (name, label) => {
    if (answer() !== 'yes') return;
    fetch(STATS_URL + '/rest/v1/events', { method: 'POST', keepalive: true, headers: { apikey: STATS_KEY, 'Content-Type': 'application/json', Prefer: 'return=minimal' }, body: JSON.stringify({ name, label: label.slice(0, 40) }) })
      .catch(() => { }); // a lost count is not worth telling anyone
  };
  track('view', location.pathname);
  document.addEventListener('click', e => { const a = e.target.closest('[data-ev]'); if (a) track(...a.dataset.ev.split(':')); }); // data-ev="out:meetup"
  const seen = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting || answer() !== 'yes') return;
    seen.unobserve(e.target); track('scene', e.target.id); // once per scene per visit
  }), { rootMargin: '-45% 0px -50% 0px' });
  document.querySelectorAll('main > section[id]:not(#sky)').forEach(s => seen.observe(s)); // the first scene is already the page view
})();
