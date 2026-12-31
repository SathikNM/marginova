// The "Stop course emails" link in our emails opens this page. The part after # is the id of that email (Code.gs, stop_).
(function () {
  "use strict";
  var cfg = window.MARGINOVA || {}, box = document.getElementById("mail-stop"); if (!box) return;
  var go = box.querySelector("button"), say = box.querySelector(".status"), id = location.hash.slice(1);
  if (!cfg.inbox || !/^[0-9a-f-]{36}$/.test(id)) {
    go.disabled = true;
    say.textContent = id === "sample" ? "This link came from a sample email, so there is nothing to stop." : "Open this page from the link at the end of one of our emails. If that does not work, write to us on the contact page.";
    return;
  }
  go.addEventListener("click", function () {
    go.disabled = true; say.textContent = "One moment.";
    fetch(cfg.inbox, { method: "POST", body: JSON.stringify({ form: "stop", id: id }) }).then(function (r) { return r.json(); }).then(function (r) {
      if (!r.ok) throw 0; say.textContent = "Done. You will get no more course emails at this address.";
    }).catch(function () { go.disabled = false; say.textContent = "That did not go through. Try again, or write to us on the contact page."; });
  });
})();
