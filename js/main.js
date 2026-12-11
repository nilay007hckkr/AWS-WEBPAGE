// AWS Student Builder Group — GEHU. No libraries.
// The page reacts to the background track by reading a pre-baked beat map (assets/audio/beatmap.js)
// at audio.currentTime. Nothing here touches layout per frame: only scale, opacity and class names.
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = document.documentElement;
  const audio = $('#bgm');
  const mq = matchMedia('(prefers-reduced-motion: reduce)');
  let reduceMotion = mq.matches || root.classList.contains('still'); // kept current by calm(), at the end of this file
  const remember = (k, v) => { try { localStorage.setItem(k, v); } catch { /* private mode */ } };

  /* ---------- beat map ---------- */
  const map = window.BEATMAP || { fps: 30, kick: '', level: '' };
  const bytes = s => Uint8Array.from(atob(s || 'AA=='), c => c.charCodeAt(0));
  const kick = bytes(map.kick), level = bytes(map.level);
  // Sound reaches the ear a little after currentTime says it played. Raise this if visuals look early
  // (Bluetooth speakers can need 0.15-0.25).
  const LATENCY = 0.06;
  const at = (arr, t) => {
    const x = Math.min(arr.length - 1, Math.max(0, t * map.fps)), i = x | 0, j = Math.min(arr.length - 1, i + 1);
    return (arr[i] + (arr[j] - arr[i]) * (x - i)) / 255;
  };
  // Seconds until the next kick, or 0 if none is close enough to wait for.
  const untilKick = t => {
    let i = Math.max(0, ((t - LATENCY) * map.fps) | 0);
    for (let n = 1; n <= 9 && i + 1 < kick.length; n++, i++) if (kick[i] < 128 && kick[i + 1] >= 128) return n / map.fps;
    return 0;
  };
  console.assert(at(new Uint8Array([0, 255]), 0.5 / map.fps) === 0.5 && at(kick, 1e9) >= 0, 'beat map sampling');
  // With sound, start the track so its first kick lands as the sunrise ends (.dawn .sunrise, css); a late or missing kick: from 0.
  const LAND = 1.8;
  const kickStart = (arr, fps) => { const t = arr.findIndex(v => v >= 128) / fps; return t > 0 && t < 15 ? Math.max(0, t + LATENCY - LAND) : 0; };
  console.assert(kickStart([0, 0, 255], 1) === 2 + LATENCY - LAND && kickStart([0], 30) === 0 && kickStart([0, 255], 1 / 20) === 0, 'first kick start');

  /* ---------- cipher text: labels and big words start as scrambled glyphs and resolve left to right ----------
     Each letter is held in a box exactly as wide as its real glyph while it scrambles, so a line never changes width and
     nothing on the page moves (serif letters differ in width). Punctuation and spaces never change; the inner markup (<em>) comes back as it was. */
  const UP = '0123456789ABCDEF#$%&@<>/=+*!', LO = UP.toLowerCase() + 'ijlrt'; // lower-case letters scramble to lower-case glyphs; the narrow ones give narrow letters a choice
  // the cipher glyphs close to a box's width w (65-108%), else the closest one: a stand-in never spills over its neighbours, nor sits in a gap
  const fitting = (set, widths, w) => {
    const f = [...set].filter((g, i) => widths[i] <= w * 1.08 && widths[i] >= w * .65);
    return f.length ? f : [set[widths.reduce((b, x, i) => Math.abs(x - w) < Math.abs(widths[b] - w) ? i : b, 0)]];
  };
  console.assert(fitting('ab', [5, 9], 6).join() === 'a' && fitting('ab', [5, 9], 9).join() === 'b' && fitting('ab', [5, 9], 2).join() === 'a' && fitting('ab', [5, 9], 20).join() === 'b', 'cipher glyphs fit their box');
  let resized = 0; addEventListener('resize', () => resized++); // counted, not read in every tick: on phones innerWidth forces a layout
  function decrypt(el, ms = 800) {
    if (reduceMotion || el.dataset.busy) return;
    el.dataset.busy = 1;
    const cs = getComputedStyle(el), asked = performance.now(); // measure in the site's own font, not a stand-in about to swap (only its first family: the whole list fails at once when a local stand-in is missing)
    document.fonts.load(`${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily.split(',')[0]}`).catch(() => { }).then(() => {
      if (reduceMotion || performance.now() - asked > 300) { delete el.dataset.busy; delete el.dataset.flown; return; } // Motion went off while the font loaded, or it came so late the real text was already read
      const texts = [], walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), range = document.createRange(), boxes = [];
      while (walk.nextNode()) texts.push(walk.currentNode);
      const seen = el.getBoundingClientRect().width, k = seen ? el.offsetWidth / seen : 1; // undo a scale on it (the beat): boxes are laid out unscaled
      // Limit: one box per UTF-16 unit, so an emoji in a scrambled text would split in two until it resolves; switch to Intl.Segmenter if one is ever added
      const swaps = texts.map(node => {
        const show = document.createElement('span'), probe = document.createElement('span'), w = []; let word = null;
        show.setAttribute('aria-hidden', 'true');
        // every cipher glyph's width in this text's own font (weight, italic, case, spacing), measured once beside it
        probe.style.cssText = 'position:absolute;visibility:hidden;white-space:pre'; probe.textContent = UP + LO; node.parentElement.append(probe);
        for (let i = 0; i < probe.firstChild.length; i++) { range.setStart(probe.firstChild, i); range.setEnd(probe.firstChild, i + 1); w.push(range.getBoundingClientRect().width * k); }
        probe.remove();
        for (let i = 0; i < node.length; i++) {
          const ch = node.data[i];
          if (/[ \t\n\r]/.test(ch)) { show.append(ch); word = null; continue; } // a breaking space: lines may still break only here
          range.setStart(node, i); range.setEnd(node, i + 1);
          const bw = range.getBoundingClientRect().width * k, box = document.createElement('span');
          box.style.cssText = `display:inline-block;text-align:center;width:${bw}px`;
          box.textContent = ch;
          boxes.push([box, ch, !/[A-Za-z0-9]/.test(ch) ? [ch] : /[a-z]/.test(ch) ? fitting(LO, w.slice(UP.length), bw) : fitting(UP, w.slice(0, UP.length), bw)]);
          if (!word) { word = document.createElement('span'); word.style.whiteSpace = 'nowrap'; show.append(word); }
          word.append(box);
        }
        return [node, show];
      });
      // all measured first, then swapped in: screen readers get the real text from a hidden copy while the boxes scramble
      const real = document.createElement('span'), t0 = performance.now(), r0 = resized, fs = cs.fontSize;
      real.className = 'sr-only'; real.textContent = el.textContent;
      swaps.forEach(([node, show]) => node.replaceWith(show)); el.prepend(real);
      (function tick() {
        const p = reduceMotion || (resized !== r0 && cs.fontSize !== fs) || 'flown' in el.dataset ? 1 : Math.min(1, (performance.now() - t0) / ms); // Motion off, a turn / resize / zoom changed its size (boxes measured for the old size), or it flew past: settle at once
        const q = Math.max(0, (p - .3) / .7); // the first 30%: all of it scrambled, so it reads as a cipher before it resolves
        boxes.forEach(([box, ch, pool], i) => {
          if (i >= q * boxes.length) box.textContent = pool[Math.random() * pool.length | 0];
          else if (box.textContent !== ch) box.textContent = ch; // settled letters are left alone: no work for the browser
        });
        if (p < 1) return setTimeout(tick, 45);
        real.remove(); swaps.forEach(([node, show]) => show.replaceWith(node)); delete el.dataset.busy; delete el.dataset.flown;
      })();
    });
  }

  /* ---------- the sky follows the scene; behind the gate it is always night ---------- */
  const SKY = { sky: 'day', stack: 'day', events: 'dusk', team: 'dusk', join: 'night' };
  let scene = 'sky', dawning = false;
  const paintSky = () => { root.dataset.sky = dawning ? 'dawn' : root.classList.contains('dropped') ? SKY[scene] : 'night'; };
  // Dawn. The tap runs the night out like a time-lapse: every belt of sky and cloud races, then eases back to its drift,
  // while the css (.dawn, data-sky="dawn") turns night into morning. It never waits for the music.
  function drop() {
    if (root.classList.contains('dropped')) return;
    root.classList.add('dropped');
    if (reduceMotion || !document.getAnimations) return paintSky();
    dawning = true;
    root.classList.add('dawn');
    paintSky();
    setTimeout(() => { dawning = false; paintSky(); }, 900); // first light has passed: the scene's own sky comes up
    const belts = document.getAnimations().filter(a => a.animationName === 'drift'), t0 = performance.now();
    (function ease(now) {
      const left = Math.max(0, 1 - (now - t0) / 3200);
      belts.forEach(a => a.updatePlaybackRate(1 + 70 * left ** 3));
      if (left) requestAnimationFrame(ease); else root.classList.remove('dawn');
    })(t0);
  }
  paintSky();

  /* ---------- things that move with the beat: data-beat="0.04" scales up 4% on a kick ---------- */
  const movers = $$('[data-beat]'), live = new Set();
  const onScreen = new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? live.add(e.target) : live.delete(e.target)));
  movers.forEach(el => onScreen.observe(el));
  const bars = $$('.eq i'), flash = $('.flash');
  let raf = 0, kickNow = 0; // kickNow: how hard the kick is hitting right now (0..1), for anything else that wants it

  function frame() {
    const t = audio.currentTime - LATENCY, k = at(kick, t), l = at(level, t);
    for (const el of live) el.style.scale = 1 + k * el.dataset.beat;
    kickNow = k;
    flash.style.opacity = k * .09; // the whole sky lifts a little with the kick
    bars[0].style.transform = `scaleY(${Math.max(.4, l)})`;
    bars[1].style.transform = `scaleY(${Math.max(.4, k)})`;
    bars[2].style.transform = `scaleY(${Math.max(.4, l * .7)})`;
    bars[3].style.transform = `scaleY(${Math.max(.4, (k + l) / 2)})`;
    raf = requestAnimationFrame(frame);
  }
  audio.addEventListener('playing', () => { if (!raf && !reduceMotion) raf = requestAnimationFrame(frame); });
  function stopBeat() {
    cancelAnimationFrame(raf); raf = 0; kickNow = 0;
    movers.forEach(el => { el.style.scale = ''; });
    flash.style.opacity = 0;
    bars.forEach(b => { b.style.transform = ''; });
  }
  audio.addEventListener('pause', stopBeat);

  /* ---------- sound on / off ---------- */
  const soundBtn = $('#sound');
  let wantSound = false;
  function setSound(on) {
    wantSound = on;
    remember('sound', on ? 'on' : 'off');
    soundBtn.setAttribute('aria-pressed', on);
    if (!on) return audio.pause();
    if (audio.error) audio.load(); // a failed load stays failed, and play() would reject without asking again
    audio.play().catch(e => {
      wantSound = false; soundBtn.setAttribute('aria-pressed', false);
      // a quick second tap that pauses (AbortError) stays quiet; js/extras.js shows the toast
      if (e.name === 'NotAllowedError' || e.name === 'NotSupportedError') document.dispatchEvent(new CustomEvent('toast', { detail: { text: 'Sound did not start. Tap the speaker to try again.', sticky: true } }));
    });
  }
  soundBtn.addEventListener('click', () => setSound(!wantSound));
  // Music from a background tab is rude; pick it back up when the visitor returns.
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) audio.pause();
    else if (wantSound) audio.play().catch(() => { });
  });

  /* ---------- gate: two equal buttons; a tap beside them only nudges them ---------- */
  const page = $('#page'), gate = $('.gate');
  function enter(withSound) {
    if (root.classList.contains('entered')) return;
    root.classList.add('entered');
    page.inert = false;
    if (withSound) { audio.currentTime = kickStart(kick, map.fps); setSound(true); } else remember('sound', 'off'); // kept as the start position until the file loads
    setTimeout(() => $$('.sky [data-crypt]').forEach(el => decrypt(el)), 200); // before the headline starts to fade in (css: .sky [data-in], 250 ms), so it never shows plain first
    drop();
    $('#main').focus({ preventScroll: true });
  }
  if (!root.classList.contains('entered')) { page.inert = true; $('[data-enter]').focus({ preventScroll: true }); }
  else $$('.sky [data-crypt]').forEach(el => decrypt(el)); // a returning visitor skips the sunrise, not the headline's cipher
  gate.addEventListener('click', e => {
    const b = e.target.closest('[data-enter]');
    if (b) enter(b.dataset.enter === 'sound');
    else if (!reduceMotion) $('.gate-row').animate([{ transform: 'none' }, { transform: 'translateX(-6px)' }, { transform: 'translateX(6px)' }, { transform: 'none' }], { duration: 360 });
  });
  // A returning visitor who chose sound skips the gate but starts silent (browsers want a tap first): say so, once per tab.
  try {
    if (root.classList.contains('entered') && localStorage.getItem('sound') === 'on' && !sessionStorage.getItem('hinted')) {
      sessionStorage.setItem('hinted', 1);
      document.dispatchEvent(new CustomEvent('toast', { detail: { text: 'Music is off. Tap the speaker to play.' } }));
    }
  } catch { /* private mode */ }

  /* ---------- things appear (and decrypt) as they scroll in, landed on the beat ---------- */
  let scrollV = 0, lastY = scrollY, lastT = 0; // px per ms between frames (a lone jump counts as still): faster than 4 (over its own height a frame) is a blur, not words
  addEventListener('scroll', () => { const t = performance.now(); scrollV = t - lastT < 50 ? Math.abs(scrollY - lastY) / (t - lastT) : 0; lastY = scrollY; lastT = t; }, { passive: true });
  const reveal = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    const el = e.target, onBeat = f => setTimeout(f, audio.paused ? 0 : untilKick(audio.currentTime) * 1000);
    reveal.unobserve(el);
    if (!('crypt' in el.dataset)) return onBeat(() => el.classList.add('in'));
    if (scrollV > 4 && performance.now() - lastT < 50) return reveal.observe(el); // flying past (an in-page link, a hard flick): no setup cost; asked again next frame
    onBeat(() => { el.classList.add('in'); decrypt(el); }); // cipher at once: it never shows its real text first
    setTimeout(() => { // gone again 150 ms later? A smooth scroll flew past: settle it now, scramble when the visitor comes back
      const r = el.getBoundingClientRect();
      if (r.bottom < 0 || r.top > innerHeight) { el.dataset.flown = ''; reveal.observe(el); }
    }, 150);
  }), { rootMargin: '0px 0px -8% 0px', threshold: .08 });
  $$('main [data-reveal], main [data-crypt]').forEach(el => { if (!el.closest('.sky')) reveal.observe(el); });

  /* ---------- event photos: a slow carousel that rides a wave ----------
     The prints sit in a normal flex row; each frame every print is shifted to its place in an endless loop,
     then lifted and tilted by where it is on a sine curve (height = the curve, tilt = the curve's slope).
     Drag, flick, sideways-wheel, arrow keys or the two buttons move it; left alone it revolves by itself, a touch
     faster on each kick, and goes back to that after every drag, flick or button press has coasted out. It holds still only while
     off screen, while a photo is open (js/lightbox.js sends 'viewer'), and under the Motion button or reduced motion. */
  const rails = []; // one wake() per rail, for whoever switches motion back on: the loops sleep while nothing moves
  let viewing = false;
  document.addEventListener('viewer', e => { viewing = e.detail; rails.forEach(wake => wake()); });
  $$('.rail').forEach(rail => {
    let items = [...rail.children], lefts, widths, loop, offset = 0, vel = 0, drag = null, last = 0, running = false, looping = false;
    const measure = () => {
      lefts = items.map(el => el.offsetLeft); widths = items.map(el => el.offsetWidth);
      loop = lefts.at(-1) + widths.at(-1) - lefts[0] + (parseFloat(getComputedStyle(rail).columnGap) || 0);
    };
    measure();
    // a short strip on a wide screen would show a gap as it wraps: repeat the prints until it cannot
    for (let n = 0; n < 3 && loop < rail.clientWidth + Math.max(...widths); n++) {
      items.forEach(el => { const twin = el.cloneNode(true); twin.setAttribute('aria-hidden', 'true'); rail.append(twin); });
      items = [...rail.children]; measure();
    }
    function place() {
      const w = rail.clientWidth, pad = Math.max(...widths);
      const wave = Math.min(1500, Math.max(700, w * 1.05)), lift = Math.min(38, Math.max(16, w * .026));
      items.forEach((el, i) => {
        const x = (((lefts[i] - offset) % loop) + loop + pad) % loop - pad; // where this print is in the loop; it re-enters from the right
        const a = (x + widths[i] / 2) / wave * 2 * Math.PI;
        el.style.transform = `translate3d(${x - lefts[i]}px, ${lift * Math.sin(a)}px, 0) rotate(${Math.atan(lift * 2 * Math.PI / wave * Math.cos(a))}rad)`;
      });
    }
    function tick(now) {
      const dt = Math.min(.05, (now - last) / 1000); last = now;
      if (!drag) {
        if (Math.abs(vel) > 4) { const k = .04 ** dt; offset += vel * (1 - k) / Math.log(25); vel *= k; }   // coast after a flick or a button: exactly what a speed shrinking to .04 of itself each second covers in dt
        if (!reduceMotion && !viewing) offset += 16 * (1 + 2 * kickNow) * dt;                              // and always revolve, very slowly, underneath (no stall when a coast hands over)
      }
      place();
      looping = running && (!!drag || Math.abs(vel) > 4 || (!reduceMotion && !viewing)); // nothing left to move: sleep until wake()
      if (looping) requestAnimationFrame(tick);
    }
    const wake = () => { if (running && !looping) { looping = true; last = performance.now(); requestAnimationFrame(tick); } };
    rails.push(wake);
    new IntersectionObserver(([e]) => {
      if (e.isIntersecting) $$('img', rail).forEach(img => { img.loading = 'eager'; }); // prints wrap in from off-screen; have them all ready (not at page load: an observer always fires once)
    }, { rootMargin: '200px 0px' }).observe(rail);
    // it turns only while on screen: no frame loop for a strip nobody can see
    new IntersectionObserver(([e]) => { running = e.isIntersecting; wake(); }).observe(rail);
    place(); // so its first frame on screen already rides the wave
    addEventListener('resize', () => { measure(); wake(); });

    // Next / Previous: the nearest print on that side comes to the middle (past the one a press still in flight is heading for;
    // a print within half a print of the middle is the one showing: the strip keeps turning). A coast travels vel / ln 25 in all, so that is the push it needs.
    function step(dir) {
      const box = rail.getBoundingClientRect(), going = Math.abs(vel) > 4 ? vel / Math.log(25) : 0;
      const d = going + dir * Math.min(...items.map(el => { const r = el.getBoundingClientRect(); return dir * (r.left + r.width / 2 - box.left - box.width / 2 - going); }).filter(x => x > Math.min(...widths) / 2));
      if (!isFinite(d)) return;
      if (reduceMotion) { offset += d; place(); } else { vel = d * Math.log(25); wake(); }
    }
    console.assert(Math.abs(Math.log(25) + Math.log(.04)) < 1e-9, 'a coast of v travels v / ln 25');

    rail.addEventListener('pointerdown', e => { if (e.button) return; drag = { x: e.clientX, t: e.timeStamp }; vel = 0; rail.setPointerCapture(e.pointerId); wake(); });
    rail.addEventListener('pointermove', e => {
      if (!drag) return;
      const dx = e.clientX - drag.x, dt = Math.max(.008, (e.timeStamp - drag.t) / 1000);
      offset -= dx; vel = .6 * (-dx / dt) + .4 * vel; drag = { x: e.clientX, t: e.timeStamp };
    });
    rail.addEventListener('pointerup', () => { drag = null; if (reduceMotion) vel = 0; }); // reduced motion: no coast
    rail.addEventListener('pointercancel', () => { drag = null; vel = 0; }); // the browser took the gesture (a vertical page scroll): that is not a touch on the carousel
    rail.addEventListener('wheel', e => {
      const d = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.shiftKey ? e.deltaY : 0; // plain vertical wheel still scrolls the page
      if (d) { e.preventDefault(); offset += d; wake(); }
    }, { passive: false });
    rail.addEventListener('keydown', e => {
      const dir = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (dir) { e.preventDefault(); step(dir); }
    });
    // Buttons, for fingers that cannot drag. Made here, so without JavaScript the strip stays a plain scroller with no dead buttons.
    const ctl = document.createElement('div');
    ctl.className = 'rail-ctl';
    [[-1, 'Previous photo', '←'], [1, 'Next photo', '→']].forEach(([dir, label, arrow]) => {
      const btn = document.createElement('button');
      btn.type = 'button'; btn.className = 'pill round'; btn.textContent = arrow; btn.setAttribute('aria-label', label);
      btn.addEventListener('click', () => step(dir));
      ctl.append(btn);
    });
    rail.after(ctl);
    rail.setAttribute('aria-label', rail.getAttribute('aria-label') + ', or the two buttons after the photos');
  });

  /* ---------- past "Certs" the campus photo zooms in and becomes the backdrop (css: [data-ground]) ---------- */
  const loadCampus = () => $$('.campus-bg img[data-src]').forEach(img => { img.src = img.dataset.src; img.removeAttribute('data-src'); });
  const land = $('.land');
  let onGround = false;
  // Asked from the page's geometry each time, not remembered, so a jump straight past "Home base" (nav buttons, a reload
  // half-way down) still lands in the right state.
  function checkGround() {
    onGround = land.getBoundingClientRect().top < innerHeight * .55; // "Home base" has reached mid-screen, or is somewhere above
    if (onGround) loadCampus();
    setTimeout(() => root.toggleAttribute('data-ground', onGround), onGround && !audio.paused ? untilKick(audio.currentTime) * 1000 : 0);
  }
  new IntersectionObserver(checkGround, { rootMargin: '0px 0px -45% 0px' }).observe(land);

  /* ---------- scene dots, nav and sky follow the scroll ---------- */
  const links = $$('.dots a, .nav a[href^="#"]:not(.brand)');
  const spy = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    scene = e.target.id;
    if (scene !== 'sky') loadCampus(); // fetch the campus photo a scene early, so it is ready to zoom
    checkGround();
    paintSky();
    links.forEach(a => a.hash === '#' + scene ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
  }), { rootMargin: '-45% 0px -50% 0px' });
  $$('main > section[id]').forEach(s => spy.observe(s));

  // The day and dusk skies are hidden behind the gate, and the italic face is barely used, so they wait until the first
  // view has loaded (at once for a returning visitor, and the moment the gate is touched, so a fast tap still gets the day photo).
  function loadLate() {
    const skies = $$('.sky-l img[data-src]');
    if (!skies.length) return; // already ran
    skies.forEach(img => { img.src = img.dataset.src; img.removeAttribute('data-src'); });
    // the italic face queues behind the skies, so a slow link carries the photos first
    Promise.all(skies.map(img => img.decode().catch(() => { })))
      .then(() => document.head.append(Object.assign(document.createElement('link'), { rel: 'stylesheet', href: 'css/italic.css' })));
  }
  if (root.classList.contains('entered')) loadLate(); else addEventListener('load', loadLate);
  gate.addEventListener('pointerdown', loadLate, { once: true });
  gate.addEventListener('click', loadLate, { once: true, capture: true }); // keyboard Enter / Space
  if (rails.length) addEventListener('load', () => document.head.append(Object.assign(document.createElement('script'), { src: 'js/lightbox.js' }))); // the photo viewer, after the page, for everyone

  // Motion can be switched off at any time, by the nav button (html.still, see the css) or by the system setting;
  // every reduceMotion check above then follows. Down here because stopBeat needs raf and the bars to exist.
  const motionBtn = $('#motion');
  function calm() {
    reduceMotion = mq.matches || root.classList.contains('still');
    if (reduceMotion) stopBeat(); else if (!audio.paused && !raf) raf = requestAnimationFrame(frame);
    rails.forEach(wake => wake()); // the carousels sleep while nothing moves
  }
  mq.addEventListener('change', calm);
  addEventListener('pageswap', e => { if (reduceMotion) e.viewTransition?.skipTransition(); }); // Motion off: no cross-fade on the way to the article either
  motionBtn.setAttribute('aria-pressed', !root.classList.contains('still'));
  motionBtn.addEventListener('click', () => {
    const still = root.classList.toggle('still');
    remember('motion', still ? 'off' : 'on');
    motionBtn.setAttribute('aria-pressed', !still);
    calm();
  });

  /* ---------- photos develop (css: .photos): mark each print and face once its picture has arrived, or failed ---------- */
  const settle = img => img.closest('.print, .face')?.setAttribute(img.naturalWidth ? 'data-ok' : 'data-broken', '');
  ['load', 'error'].forEach(type => document.addEventListener(type, e => e.target.tagName === 'IMG' && settle(e.target), true)); // these two don't bubble: capture
  $$('.print img, .face img').forEach(img => img.complete && settle(img)); // here before the script: loaded, or already failed (a broken image is "complete" too)
  root.classList.add('photos');

  $('#year').textContent = new Date().getFullYear();
})();
