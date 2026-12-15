/* Dalali Faster: small progressive enhancements. Every page works without this file. */
(function () {
  'use strict';

  function getCookie(name) {
    var match = document.cookie.match('(?:^|; )' + name + '=([^;]*)');
    return match ? decodeURIComponent(match[1]) : '';
  }

  /* Flash messages fade after a few seconds */
  var flash = document.querySelector('.messages');
  if (flash) setTimeout(function () { flash.querySelectorAll('li').forEach(function (li) { li.style.opacity = '0'; }); setTimeout(function () { flash.remove(); }, 400); }, 5000);

  /* Mobile menu */
  var navToggle = document.querySelector('[data-nav-toggle]');
  var menu = document.getElementById('mobile-menu');
  if (navToggle && menu) {
    navToggle.addEventListener('click', function () {
      var open = menu.dataset.open !== 'true';
      menu.dataset.open = String(open);
      navToggle.setAttribute('aria-expanded', String(open));
      navToggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && menu.dataset.open === 'true') { navToggle.click(); navToggle.focus(); }
    });
  }

  /* Budget finder: swap the budget ladder when the category changes */
  var finder = document.querySelector('[data-finder]');
  if (finder) {
    var ladders = JSON.parse(document.getElementById('df-ladders').textContent);
    var budget = finder.querySelector('[data-budget]');
    var fill = function (cat) {
      var current = budget.value;
      budget.innerHTML = '<option value="">Any price</option>';
      (ladders[cat] || []).forEach(function (step) {
        var opt = document.createElement('option');
        opt.value = (step[1] || 0) + '-' + (step[2] || '');
        opt.textContent = step[0];
        budget.appendChild(opt);
      });
      if ([].some.call(budget.options, function (o) { return o.value === current; })) budget.value = current;
    };
    finder.addEventListener('change', function (e) {
      if (e.target.name === 'category') fill(e.target.value);
    });
    finder.addEventListener('submit', function () {
      // Turn "min-max" into min_price / max_price fields.
      var parts = (budget.value || '').split('-');
      finder.querySelectorAll('input[data-generated]').forEach(function (n) { n.remove(); });
      [['min_price', parts[0]], ['max_price', parts[1]]].forEach(function (pair) {
        if (!pair[1] || pair[1] === '0') return;
        var input = document.createElement('input');
        input.type = 'hidden'; input.name = pair[0]; input.value = pair[1]; input.dataset.generated = '';
        finder.appendChild(input);
      });
      budget.disabled = true;
      setTimeout(function () { budget.disabled = false; }, 0);
    });
  }

  /* Fold the browse filters away on small screens unless filters are in use */
  var filterBox = document.querySelector('[data-filters]');
  if (filterBox && window.matchMedia('(max-width: 1024px)').matches && !/[?&](q|region|min_price|max_price)=[^&]/.test(location.search)) {
    filterBox.open = false;
  }

  /* Tabs (sign in / join) */
  document.querySelectorAll('[role="tablist"]').forEach(function (list) {
    var tabs = list.querySelectorAll('[role="tab"]');
    var select = function (tab) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', String(on));
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
      });
    };
    tabs.forEach(function (tab, i) {
      tab.addEventListener('click', function () { select(tab); });
      tab.addEventListener('keydown', function (e) {
        var next = e.key === 'ArrowRight' ? tabs[(i + 1) % tabs.length] : e.key === 'ArrowLeft' ? tabs[(i - 1 + tabs.length) % tabs.length] : null;
        if (next) { e.preventDefault(); select(next); next.focus(); }
      });
    });
  });

  /* AI chat widget */
  var chat = document.querySelector('[data-chat]');
  if (!chat) return;
  var panel = chat.querySelector('#chat-panel');
  var toggle = chat.querySelector('[data-chat-toggle]');
  var log = chat.querySelector('[data-chat-log]');
  var form = chat.querySelector('[data-chat-form]');
  var input = chat.querySelector('[data-chat-input]');
  var sessionKey = 'dalali_faster_ai_session';
  var busy = false;

  function setOpen(open) {
    panel.hidden = !open;
    toggle.setAttribute('aria-expanded', String(open));
    if (open) input.focus(); else toggle.focus();
  }
  function add(role, text) {
    var item = document.createElement('div');
    item.className = 'msg ' + role;
    item.textContent = text;
    log.appendChild(item);
    log.scrollTop = log.scrollHeight;
    return item;
  }
  async function send(question) {
    if (!question || busy) return;
    busy = true;
    var suggest = log.querySelector('.chat-suggest');
    if (suggest) suggest.remove();
    add('user', question);
    var typing = add('assistant typing', 'Thinking…');
    var body = new FormData();
    body.append('message', question);
    var session = localStorage.getItem(sessionKey);
    if (session) body.append('session_id', session);
    try {
      var res = await fetch(chat.dataset.endpoint, { method: 'POST', body: body, headers: { 'X-CSRFToken': getCookie('csrftoken') } });
      var data = await res.json();
      typing.remove();
      if (res.ok && data.response) {
        add('assistant', data.response);
        if (data.session_id) localStorage.setItem(sessionKey, data.session_id);
      } else {
        add('assistant', data.error || 'The AI dalali could not answer just now. Try again in a moment.');
      }
    } catch (err) {
      typing.remove();
      add('assistant', 'No connection. Check your internet and send again.');
    }
    busy = false;
  }

  toggle.addEventListener('click', function () { setOpen(panel.hidden); });
  chat.querySelector('[data-chat-close]').addEventListener('click', function () { setOpen(false); });
  panel.addEventListener('keydown', function (e) { if (e.key === 'Escape') setOpen(false); });
  form.addEventListener('submit', function (e) { e.preventDefault(); var q = input.value.trim(); input.value = ''; send(q); });
  input.addEventListener('keydown', function (e) { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); } });
  log.addEventListener('click', function (e) { if (e.target.matches('[data-suggest]')) send(e.target.textContent); });
  if (document.body.dataset.openChat === 'true') setOpen(true);
})();

// Moving photo backgrounds: cross-fade through each scene's photos.
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('[data-slides]').forEach(function (box) {
    var slides = box.querySelectorAll('.slide');
    var label = box.querySelector('[data-place-label]');
    var chip = label && label.parentNode;
    if (slides.length < 2 || reduce) return;
    var i = 0;
    setInterval(function () {
      if (document.hidden) return;
      var next = (i + 1) % slides.length;
      if (!slides[next].complete) return; // wait until the next photo has loaded
      slides[i].classList.remove('is-on');
      slides[next].classList.add('is-on');
      i = next;
      if (chip) {
        chip.classList.add('is-fading');
        setTimeout(function () { label.textContent = slides[i].dataset.place; chip.classList.remove('is-fading'); }, 600);
      }
    }, 7000);
  });
})();

// Listing gallery: click a thumbnail to show it large.
(function () {
  document.querySelectorAll('.thumbs').forEach(function (list) {
    var main = list.parentNode.querySelector('[data-gallery-main]');
    if (!main) return;
    list.addEventListener('click', function (event) {
      var btn = event.target.closest('.thumb');
      if (!btn) return;
      main.src = btn.dataset.src;
      main.alt = btn.dataset.alt;
      list.querySelectorAll('.thumb').forEach(function (t) { t.classList.remove('is-on'); t.removeAttribute('aria-current'); });
      btn.classList.add('is-on');
      btn.setAttribute('aria-current', 'true');
    });
  });
})();
