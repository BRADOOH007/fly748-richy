// Fly748 booking flow (same pattern as our other airline sites):
// Step 1 passenger details -> Step 2 review + WhatsApp preview ->
// Step 3 confirmed. The WhatsApp message ends by asking Fly748 to confirm
// availability, the final fare and payment details.
(function () {
  var form = document.getElementById('bkFlow');
  if (!form) return;

  var params = new URLSearchParams(location.search);
  var airportName = function (code) {
    var names = { NBO: 'Nairobi (NBO) — JKIA', MBA: 'Mombasa (MBA) — Moi Intl', UKA: 'Ukunda (UKA) — Diani' };
    return names[code] || code;
  };
  var journey = {
    from: params.get('from') || 'NBO',
    to: params.get('to') || 'MBA',
    trip: params.get('trip') || 'roundtrip',
    depart: params.get('depart') || '',
    ret: params.get('return') || '',
    pax: parseInt(params.get('pax') || '1', 10) || 1,
  };
  var fmtDate = function (iso) {
    if (!iso) return 'To be confirmed';
    var d = new Date(iso + 'T00:00:00');
    return isNaN(d) ? iso : d.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' });
  };
  var tripLabel = journey.trip === 'oneway' ? 'One-way' : 'Roundtrip';

  document.getElementById('bkJourney').innerHTML =
    '<strong>' + airportName(journey.from) + ' → ' + airportName(journey.to) + '</strong>' +
    '<span> · ' + tripLabel + ' · Depart ' + fmtDate(journey.depart) +
    (journey.trip !== 'oneway' ? ' · Return ' + fmtDate(journey.ret) : '') +
    ' · ' + journey.pax + (journey.pax === 1 ? ' passenger' : ' passengers') + '</span>';

  var steps = [1, 2, 3].map(function (n) { return document.getElementById('bkStep' + n); });
  var tabs = [1, 2, 3].map(function (n) { return document.getElementById('bkTab' + n); });
  function goStep(n) {
    steps.forEach(function (s, i) { s.classList.toggle('active', i === n - 1); });
    tabs.forEach(function (t, i) {
      t.classList.toggle('active', i === n - 1);
      t.classList.toggle('done', i < n - 1);
    });
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  function val(id) { return document.getElementById(id).value.trim(); }

  function buildMessage() {
    var lines = [
      'Hello Fly748, I would like to book a flight.',
      '',
      'Route: ' + airportName(journey.from) + ' → ' + airportName(journey.to),
      'Trip: ' + tripLabel,
      'Depart: ' + fmtDate(journey.depart),
    ];
    if (journey.trip !== 'oneway') lines.push('Return: ' + fmtDate(journey.ret));
    lines.push('Passengers: ' + journey.pax);
    lines.push('');
    lines.push('Passenger: ' + val('bkFullName'));
    lines.push('Phone: ' + val('bkPhone'));
    var email = val('bkEmail');
    if (email) lines.push('Email: ' + email);
    var bag = document.getElementById('bkBaggage').value;
    if (bag) lines.push('Extra baggage: ' + bag);
    var pay = document.getElementById('bkPayment').value;
    if (pay) lines.push('Preferred payment: ' + pay);
    var notes = val('bkNotes');
    if (notes) lines.push('Notes: ' + notes);
    lines.push('');
    lines.push('Please confirm availability, the final fare and payment details. Thank you.');
    return lines.join('\n');
  }

  function renderReview() {
    document.getElementById('bkReview').innerHTML =
      '<div class="ticket-route"><span>' + journey.from + '</span><span class="ticket-arrow">—— ✈ ——</span><span>' + journey.to + '</span></div>' +
      '<dl>' +
      '<div><dt>Route</dt><dd>' + airportName(journey.from) + ' → ' + airportName(journey.to) + '</dd></div>' +
      '<div><dt>Trip</dt><dd>' + tripLabel + '</dd></div>' +
      '<div><dt>Depart</dt><dd>' + fmtDate(journey.depart) + '</dd></div>' +
      (journey.trip !== 'oneway' ? '<div><dt>Return</dt><dd>' + fmtDate(journey.ret) + '</dd></div>' : '') +
      '<div><dt>Passengers</dt><dd>' + journey.pax + '</dd></div>' +
      '<div><dt>Name</dt><dd>' + val('bkFullName') + '</dd></div>' +
      '<div><dt>Phone</dt><dd>' + val('bkPhone') + '</dd></div>' +
      (val('bkEmail') ? '<div><dt>Email</dt><dd>' + val('bkEmail') + '</dd></div>' : '') +
      (val('bkBaggage') ? '<div><dt>Extra baggage</dt><dd>' + val('bkBaggage') + '</dd></div>' : '') +
      '<div><dt>Payment preference</dt><dd>' + (val('bkPayment') || 'To be confirmed') + '</dd></div>' +
      (val('bkNotes') ? '<div><dt>Notes</dt><dd>' + val('bkNotes') + '</dd></div>' : '') +
      '</dl>';
    document.getElementById('bkWaPreview').textContent = buildMessage();
  }

  document.getElementById('bkToReview').addEventListener('click', function () {
    var err = document.getElementById('bkError');
    if (!val('bkFullName') || !val('bkPhone')) {
      err.textContent = 'Please enter the passenger’s full name and phone number.';
      err.hidden = false;
      return;
    }
    err.hidden = true;
    renderReview();
    goStep(2);
  });
  document.getElementById('bkBack').addEventListener('click', function () { goStep(1); });

  document.getElementById('bkConfirm').addEventListener('click', function () {
    var msg = buildMessage();
    window.open('https://wa.me/254700000000?text=' + encodeURIComponent(msg), '_blank');
    goStep(3);
  });
  document.getElementById('bkAgain').addEventListener('click', function () {
    document.getElementById('bkFlow').reset();
    goStep(1);
  });
})();
