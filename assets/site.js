/* The only script on the site. Everything above it is already HTML. */
(function(){
  /* Theme, remembered. Wrapped because a private window throws on access. */
  try{ var t = localStorage.getItem('nc-theme'); if(t) document.documentElement.dataset.theme = t; }catch(e){}
  var themer = document.getElementById('themer');
  if (themer) themer.addEventListener('click', function(){
    var dark = document.documentElement.dataset.theme === 'dark'
      || (!document.documentElement.dataset.theme
          && matchMedia('(prefers-color-scheme: dark)').matches);
    var next = dark ? 'light' : 'dark';
    document.documentElement.dataset.theme = next;
    try{ localStorage.setItem('nc-theme', next); }catch(e){}
  });

  /* The star-rating check: the first question an operator has, answered
     before they have to ring anyone. */
  var verdict = document.getElementById('verdict');
  Array.prototype.forEach.call(document.querySelectorAll('.star'), function(btn){
    btn.addEventListener('click', function(){
      Array.prototype.forEach.call(document.querySelectorAll('.star'), function(b){
        b.setAttribute('aria-pressed', String(b === btn)); });
      var n = Number(btn.dataset.stars);
      if (n <= 2){
        verdict.dataset.state = 'fail';
        verdict.innerHTML = '<strong>' + n + ' star \u2014 a Progressive Safe System is required.</strong> '
          + 'The vehicle cannot enter Greater London without one, and the penalty is \u00a3550 per '
          + 'vehicle per day. We can survey, fit and supply the permit evidence.';
      } else {
        verdict.dataset.state = 'pass';
        verdict.innerHTML = '<strong>' + n + ' star \u2014 no modification needed.</strong> '
          + 'Vehicles rated three stars and above meet the standard as built. Worth re-checking '
          + 'if the vehicle or its bodywork changes.';
      }
    });
  });

  /* The 3D vehicle. The poster is already on screen; pressing the button
     swaps in the real scene. Nothing loads before that, and a visitor who
     never presses it never downloads three.js. */
  Array.prototype.forEach.call(document.querySelectorAll('.scene'), function(fig){
    var go = fig.querySelector('.scene-go');
    if (!go) return;
    go.addEventListener('click', function(){
      var f = document.createElement('iframe');
      f.src = fig.dataset.src;
      f.title = 'Interactive 3D vehicle showing camera coverage';
      f.loading = 'lazy';
      f.allow = 'fullscreen';
      fig.dataset.live = '1';
      fig.replaceChildren(f);
      f.focus();
    });
  });

  /* Leads. Set LEAD_ENDPOINT in content.py to a URL that accepts a JSON
     POST and every enquiry lands there. Until it is set the form says so
     rather than pretending to have sent something. */
  var LEAD_ENDPOINT = "";
  var form = document.getElementById('leadform');
  var done = document.getElementById('done');
  var note = document.getElementById('formnote');
  if (form) form.addEventListener('submit', function(ev){
    ev.preventDefault();
    /* A bot fills every field it can see, including the hidden one. */
    if (form.querySelector('[name=website]').value) { return; }
    var missing = Array.prototype.filter.call(form.querySelectorAll('[required]'), function(f){
      return f.type === 'checkbox' ? !f.checked : !f.value.trim(); });
    if (missing.length){
      missing[0].focus();
      note.textContent = 'Please fill in the starred fields and tick the box so we can reply.';
      return;
    }
    var payload = {};
    new FormData(form).forEach(function(v, k){ payload[k] = v; });
    delete payload.website;
    payload.page = location.pathname;
    payload.sent_at = new Date().toISOString();
    var first = (payload.name || '').split(' ')[0];

    function thanks(extra){
      form.hidden = true; done.hidden = false;
      done.innerHTML = '<strong>Thanks ' + first.replace(/[<>&]/g,'') + '.</strong><br>' + extra;
    }
    if (!LEAD_ENDPOINT){
      thanks('This build has no destination wired up yet, so nothing has left the page. '
           + 'Set the lead endpoint and this same form delivers into your inbox or CRM.');
      return;
    }
    fetch(LEAD_ENDPOINT, {method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify(payload)}).then(function(r){
        if (!r.ok) throw new Error(r.status);
        thanks('Your enquiry is with us and we will come back the same working day.');
      }).catch(function(){
        note.textContent = 'That did not send. Please ring 024 7672 6618 and we will pick it up.';
      });
  });
})();
