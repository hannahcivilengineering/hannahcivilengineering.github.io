// Enquiry form: posts to a Google Apps Script web app (sheet + email + Telegram).
// Falls back to a prefilled email when no endpoint is set or the post fails.
(() => {
  const form = document.getElementById('enquiry');
  if (!form) return;
  const status = form.querySelector('.enquiry__status');
  const button = form.querySelector('button[type="submit"]');
  const done = form.parentElement.querySelector('.enquiry__done');
  const endpoint = form.dataset.endpoint;
  const opened = Date.now();
  const MAIL = 'hannah@hannahcivil.com';
  const card = document.getElementById('enquiry-card');
  let cta = 'direct';

  // Every "Get a fixed fee" key lands on the form: close an open project entry, scroll, focus the first answer.
  document.addEventListener('click', (ev) => {
    const a = ev.target.closest('a[href="#enquiry"]');
    if (!a) return;
    ev.preventDefault();
    cta = a.dataset.cta || 'link';
    const open = document.querySelector('dialog[open]');
    if (open) open.close();
    if (a.dataset.job) {
      const pick = [...form.querySelectorAll('[name="job"]')].find((r) => r.value === a.dataset.job);
      if (pick) pick.checked = true;
    }
    if (a.dataset.like) {
      const note = form.querySelector('[name="message"]');
      if (note && !note.value) note.value = 'Similar to: ' + a.dataset.like + '. ';
      const more = form.querySelector('.enquiry__more'); if (more) more.open = true;
    }
    if (a.dataset.ask) {
      const note = form.querySelector('[name="message"]');
      if (note && !note.value) note.value = 'Please send me a clear copy of: ' + a.dataset.ask + '. ';
      const more = form.querySelector('.enquiry__more'); if (more) more.open = true;
    }
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    card.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    const first = form.querySelector('[name="job"]:checked') || form.querySelector('[name="job"]');
    if (first) first.focus({ preventScroll: true });
    if (location.hash !== '#enquiry') history.replaceState(null, '', '#enquiry');
  });
  document.addEventListener('click', (ev) => {
    const m = ev.target.closest('a[href^="mailto:"][data-cta]');
    if (m) cta = m.dataset.cta;
  });

  const data = () => {
    const f = new FormData(form);
    const o = {};
    for (const [k, v] of f.entries()) o[k] = String(v).trim();
    return o;
  };

  const mailto = (d) => {
    const body = [
      'Job: ' + (d.job || ''), 'Suburb: ' + (d.suburb || ''), 'When: ' + (d.timing || ''),
      'Name: ' + (d.name || ''), 'Phone: ' + (d.phone || ''), 'Company: ' + (d.company || ''), '', d.message || '',
    ].join('\n');
    return 'mailto:' + MAIL + '?subject=' + encodeURIComponent('Civil drainage enquiry: ' + (d.job || '')) + '&body=' + encodeURIComponent(body);
  };

  const say = (html, bad) => { status.innerHTML = html; status.classList.toggle('is-bad', !!bad); };

  const check = (d) => {
    form.querySelectorAll('[aria-invalid]').forEach((el) => el.removeAttribute('aria-invalid'));
    const miss = [];
    if (!d.job) miss.push(['job', 'the job type']);
    if (!d.name) miss.push(['name', 'your name']);
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(d.email || '')) miss.push(['email', 'an email I can reply to']);
    miss.forEach(([n]) => form.querySelectorAll('[name="' + n + '"]').forEach((el) => el.setAttribute('aria-invalid', 'true')));
    if (miss.length) {
      say('Add ' + miss.map((m) => m[1]).join(' and ') + '.', true);
      const first = form.querySelector('[name="' + miss[0][0] + '"]');
      if (first) first.focus();
      return false;
    }
    return true;
  };

  form.addEventListener('submit', async (ev) => {
    ev.preventDefault();
    const d = data();
    if (!check(d)) return;
    if (!endpoint) { window.location.href = mailto(d); say('Your email app should open with the details filled in.'); return; }
    button.disabled = true; button.textContent = 'Sending…'; say('');
    try {
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'text/plain;charset=utf-8' },
        body: JSON.stringify({ ...d, elapsed: Date.now() - opened, source: 'website/' + cta }),
      });
      const out = await res.json();
      if (!out.ok) throw new Error(out.error || 'failed');
      done.querySelector('[data-ref]').textContent = out.ref;
      done.querySelector('[data-mail]').textContent = d.email;
      form.hidden = true; done.hidden = false; done.focus();
    } catch (err) {
      button.disabled = false; button.textContent = 'Send enquiry';
      const msg = String(err && err.message) === 'too-fast' ? 'That was quick. Give it a second and send again, or ' : 'It didn’t go through. Try again, or ';
      say(msg + '<a href="' + mailto(d) + '">send it by email</a> instead.', true);
    }
  });

  form.addEventListener('input', (ev) => { if (ev.target.hasAttribute('aria-invalid')) ev.target.removeAttribute('aria-invalid'); });
  form.addEventListener('change', (ev) => {
    if (ev.target.name === 'job') form.querySelectorAll('[name="job"]').forEach((el) => el.removeAttribute('aria-invalid'));
  });
})();
