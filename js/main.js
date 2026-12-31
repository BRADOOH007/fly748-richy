// Fly748 mirror: mobile drawer, booking widget (swap / trip type / passengers),
// booking enquiry -> WhatsApp, FAQ handled by native <details>.
(function () {
  // mobile drawer toggle
  var burger = document.querySelector('.burger');
  var drawer = document.querySelector('.mobile-drawer');
  if (burger && drawer) {
    burger.addEventListener('click', function () {
      var open = drawer.classList.toggle('open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  var form = document.getElementById('bookingForm');
  if (!form) return;

  var fromSel = document.getElementById('bkFrom');
  var toSel = document.getElementById('bkTo');
  var swapBtn = document.getElementById('bkSwap');
  var departIn = document.getElementById('bkDepart');
  var returnIn = document.getElementById('bkReturn');
  var returnField = document.getElementById('bkReturnField');
  var countEl = document.getElementById('bkCount');
  var msgEl = document.getElementById('bookingMsg');
  var manageFields = document.getElementById('manageFields');
  var nameIn = document.getElementById('bkName');
  var refIn = document.getElementById('bkRef');
  var passengers = 1;

  // preselect from ?from= / ?to= (destination cards link here)
  var params = new URLSearchParams(location.search);
  ['from', 'to'].forEach(function (k) {
    var v = params.get(k);
    if (!v) return;
    var sel = k === 'from' ? fromSel : toSel;
    for (var i = 0; i < sel.options.length; i++) {
      if (sel.options[i].value === v) { sel.selectedIndex = i; break; }
    }
  });

  if (swapBtn) swapBtn.addEventListener('click', function () {
    var t = fromSel.selectedIndex;
    fromSel.selectedIndex = toSel.selectedIndex;
    toSel.selectedIndex = t;
  });

  document.querySelectorAll('input[name="trip"]').forEach(function (r) {
    r.addEventListener('change', function () {
      var oneWay = document.querySelector('input[name="trip"]:checked').value === 'oneway';
      returnField.style.opacity = oneWay ? '0.45' : '1';
      returnIn.disabled = oneWay;
    });
  });

  document.querySelectorAll('.passger button').forEach(function (b) {
    b.addEventListener('click', function () {
      passengers = Math.min(9, Math.max(1, passengers + parseInt(b.dataset.step, 10)));
      countEl.textContent = passengers + (passengers === 1 ? ' Passenger' : ' Passengers');
    });
  });

  document.querySelectorAll('.btab').forEach(function (tab) {
    tab.addEventListener('click', function () {
      document.querySelectorAll('.btab').forEach(function (t) { t.classList.remove('active'); });
      tab.classList.add('active');
      var manage = tab.dataset.mode === 'manage';
      manageFields.classList.toggle('show', manage);
      document.getElementById('bkSearchBtn').textContent = manage ? 'Retrieve Booking' : 'Search Flights';
    });
  });

  // sensible default dates
  var today = new Date();
  var plus = function (d) { var x = new Date(today); x.setDate(x.getDate() + d); return x.toISOString().slice(0, 10); };
  if (!departIn.value) departIn.value = plus(7);
  if (!returnIn.value) returnIn.value = plus(10);
  departIn.min = plus(0);
  returnIn.min = plus(0);

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var manage = document.querySelector('.btab.active').dataset.mode === 'manage';
    var lines = [];
    if (manage) {
      if (!nameIn.value.trim() || !refIn.value.trim()) {
        msgEl.textContent = 'Please enter the passenger name and booking reference to retrieve your booking.';
        return;
      }
      lines = [
        'Hello Fly748, I would like to retrieve my booking.',
        'Name: ' + nameIn.value.trim(),
        'Booking reference: ' + refIn.value.trim(),
      ];
    } else {
      if (fromSel.value === toSel.value) {
        msgEl.textContent = 'Please choose different departure and destination airports.';
        return;
      }
      var trip = document.querySelector('input[name="trip"]:checked').value === 'oneway' ? 'One-way' : 'Roundtrip';
      lines = [
        'Hello Fly748, I would like to book a flight.',
        'Trip: ' + trip,
        'Route: ' + fromSel.options[fromSel.selectedIndex].text + ' → ' + toSel.options[toSel.selectedIndex].text,
        'Depart: ' + departIn.value,
      ];
      if (!returnIn.disabled) lines.push('Return: ' + returnIn.value);
      lines.push('Passengers: ' + passengers);
      lines.push('Please confirm availability and fares. Thank you.');
    }
    if (!manage) {
      // Booking flow: hand over to /book/ steps (passenger details -> review ->
      // WhatsApp asking for payment details), same as our other airline sites.
      var trip = document.querySelector('input[name="trip"]:checked').value;
      var qs = 'from=' + fromSel.value + '&to=' + toSel.value + '&trip=' + trip +
        '&depart=' + departIn.value + '&return=' + returnIn.value + '&pax=' + passengers;
      location.href = '/book/?' + qs;
      return;
    }
    msgEl.textContent = 'Opening WhatsApp with your enquiry…';
    window.open('https://wa.me/254700000000?text=' + encodeURIComponent(lines.join('\n')), '_blank');
  });

  // Carousels (Deals + Supporting Journey): scroll-snap track, arrows, dots,
  // gentle auto-advance that pauses on hover/touch/interaction.
  document.querySelectorAll('[data-carousel]').forEach(function (wrap) {
    var track = wrap.querySelector('.carousel-track');
    if (!track) return;
    var cards = track.children;
    var prevBtn = wrap.querySelector('.carousel-btn.prev');
    var nextBtn = wrap.querySelector('.carousel-btn.next');
    var dotsBox = wrap.querySelector('.carousel-dots');
    var paused = false;
    var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    var dots = [];
    if (dotsBox) {
      for (var i = 0; i < cards.length; i++) {
        var d = document.createElement('button');
        d.type = 'button';
        d.setAttribute('aria-label', 'Go to slide ' + (i + 1));
        (function (idx) { d.addEventListener('click', function () { goTo(idx); }); })(i);
        dotsBox.appendChild(d);
        dots.push(d);
      }
    }
    function cardW() { return cards.length ? cards[0].getBoundingClientRect().width + 20 : 320; }
    function goTo(idx) {
      track.scrollTo({ left: idx * cardW(), behavior: reduced ? 'auto' : 'smooth' });
    }
    function currentIdx() { return Math.round(track.scrollLeft / cardW()); }
    function step(dir) {
      var idx = currentIdx() + dir;
      if (idx < 0) idx = 0;
      if (idx > cards.length - 1) idx = cards.length - 1;
      goTo(idx);
    }
    if (prevBtn) prevBtn.addEventListener('click', function () { step(-1); pause(); });
    if (nextBtn) nextBtn.addEventListener('click', function () { step(1); pause(); });

    var timer = null;
    function pause() {
      paused = true;
      if (timer) { clearInterval(timer); timer = null; }
      setTimeout(function () { paused = false; startAuto(); }, 6000);
    }
    function startAuto() {
      if (reduced || timer || cards.length < 2) return;
      timer = setInterval(function () {
        if (paused || document.hidden) return;
        var idx = currentIdx();
        goTo(idx >= cards.length - 1 ? 0 : idx + 1);
      }, 4200);
    }
    ['pointerdown', 'touchstart', 'wheel'].forEach(function (ev) {
      track.addEventListener(ev, pause, { passive: true });
    });
    track.addEventListener('scroll', function () {
      var idx = Math.min(cards.length - 1, Math.max(0, currentIdx()));
      dots.forEach(function (d, i) { d.classList.toggle('active', i === idx); });
    }, { passive: true });
    if (dots[0]) dots[0].classList.add('active');
    startAuto();
  });
})();
