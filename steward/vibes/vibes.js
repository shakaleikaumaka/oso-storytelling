// SPDX-License-Identifier: GPL-3.0-or-later
// Copyright (C) 2026 Shaka Lei Kaumaka & the Open Source Orchestra ʻohana
// THE VIBES BOX — stage-page front end. Three big buttons: a letter, a voice note, a video note for Shaka.
// Laws kept: L10 nothing connects before a tap (no fetch, no getUserMedia until the visitor taps); L9 everything in flow;
// L7 the section says it is kept by machines. Zero third-party code; works without a wallet; phone first.
// MediaRecorder + isTypeSupported per https://developer.mozilla.org/docs/Web/API/MediaRecorder (the box accepts
// audio/webm, audio/mp4, video/webm, video/mp4 — matched to what Chromium/Firefox (webm) and Safari (mp4) produce).
(function () {
  "use strict";
  var root = document.getElementById("vibes");
  if (!root || !window.FormData) return;
  var ENDPOINT = (root.getAttribute("data-endpoint") || "").replace(/\/$/, "");
  var CONSENT = "i-wrote-this-for-shaka"; // the literal the relay requires; sent only when the box is ticked
  var CAPS = { audio: 60, video: 30 }; // seconds
  var MAX_BYTES = 25 * 1024 * 1024;
  var SAY = {
    pick: "Pick a letter, a voice note or a video note.",
    consent: "Tick the box to say this is your own message for Shaka.",
    empty: "Write something first.",
    record: "Record something first.",
    mic: "The browser did not give the microphone/camera to this page. Allow it and tap Record again, or write a letter instead.",
    nomr: "This browser cannot record here. You can still write a letter.",
    big: "That recording is bigger than the box takes (25 MB). Please record a shorter one.",
    sending: "Sending to Shaka…",
    net: "Could not reach the vibes box just now. Nothing was sent. Please try again in a minute.",
    sent: "Delivered to Shaka's private inbox. Mahalo — nothing is published, and a reply is not promised.",
  };
  var $ = function (id) { return document.getElementById(id); };
  var box = $("vibe-box"), title = $("vibe-title"), say = $("vibe-say"), send = $("vibe-send"), consent = $("vibe-consent");
  var letter = $("vibe-letter"), text = $("vibe-text"), count = $("vibe-count"), name = $("vibe-name");
  var rec = $("vibe-rec"), recGo = $("vibe-rec-go"), recStop = $("vibe-rec-stop"), timer = $("vibe-timer"), live = $("vibe-live");
  var preview = $("vibe-preview"), aud = $("vibe-audio"), vid = $("vibe-video"), again = $("vibe-again");
  var kind = null, blob = null, blobType = "", recorder = null, stream = null, tick = null, deadline = 0, busy = false, objectUrl = null;

  function tell(msg) { say.textContent = msg || ""; }
  function pressed(k) { root.querySelectorAll(".vibe-btn").forEach(function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-kind") === k)); }); }
  function canSend() {
    if (busy || !kind || !consent.checked) return false;
    if (kind === "letter") return text.value.trim().length > 0;
    return !!blob;
  }
  function refresh() { send.disabled = !canSend(); }

  function open(k) {
    kind = k; pressed(k); tell("");
    box.hidden = false;
    letter.hidden = k !== "letter"; rec.hidden = k === "letter";
    title.textContent = k === "letter" ? "Your letter" : k === "audio" ? "Your voice note" : "Your video note";
    recGo.textContent = k === "video" ? "● Record video" : "● Record";
    if (k !== "letter") resetRecording();
    refresh();
    if (k === "letter") text.focus(); else recGo.focus();
    try { box.scrollIntoView({ block: "nearest" }); } catch (e) { /* older engines */ }
  }
  function close() { stopTracks(); box.hidden = true; kind = null; pressed(null); tell(""); }

  function stopTracks() { if (stream) { stream.getTracks().forEach(function (t) { t.stop(); }); stream = null; } live.hidden = true; try { live.srcObject = null; } catch (e) {} }
  function resetRecording() {
    stopTracks(); blob = null; blobType = "";
    if (objectUrl) { URL.revokeObjectURL(objectUrl); objectUrl = null; }
    preview.hidden = true; aud.hidden = true; vid.hidden = true; aud.removeAttribute("src"); vid.removeAttribute("src");
    recGo.hidden = false; recStop.hidden = true; timer.textContent = ""; recGo.classList.remove("vibe-rec-on");
    refresh();
  }
  function mimeFor(k) {
    var MR = window.MediaRecorder;
    if (!MR || !MR.isTypeSupported) return "";
    var list = k === "audio" ? ["audio/webm;codecs=opus", "audio/webm", "audio/mp4"] : ["video/webm;codecs=vp9,opus", "video/webm;codecs=vp8,opus", "video/webm", "video/mp4"];
    for (var i = 0; i < list.length; i++) if (MR.isTypeSupported(list[i])) return list[i];
    return "";
  }
  function fmt(s) { return Math.floor(s / 60) + ":" + ("0" + (s % 60)).slice(-2); }

  function startRecording() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || !window.MediaRecorder) { tell(SAY.nomr); return; }
    var mime = mimeFor(kind);
    if (!mime) { tell(SAY.nomr); return; }
    tell("");
    var constraints = kind === "video" ? { audio: true, video: { facingMode: "user", width: { ideal: 640 }, height: { ideal: 480 } } } : { audio: true };
    navigator.mediaDevices.getUserMedia(constraints).then(function (s) { // L10: the first thing that touches a device, after the tap
      stream = s;
      if (kind === "video") { live.srcObject = s; live.hidden = false; }
      var chunks = [];
      recorder = new MediaRecorder(s, { mimeType: mime });
      recorder.addEventListener("dataavailable", function (e) { if (e.data && e.data.size) chunks.push(e.data); });
      recorder.addEventListener("stop", function () {
        clearInterval(tick); tick = null;
        blobType = (recorder.mimeType || mime).split(";")[0];
        blob = new Blob(chunks, { type: blobType });
        stopTracks();
        recGo.hidden = false; recStop.hidden = true; recGo.classList.remove("vibe-rec-on"); recGo.textContent = "● Record again";
        if (blob.size > MAX_BYTES) { tell(SAY.big); blob = null; refresh(); return; }
        objectUrl = URL.createObjectURL(blob);
        if (kind === "audio") { aud.src = objectUrl; aud.hidden = false; } else { vid.src = objectUrl; vid.hidden = false; }
        preview.hidden = false; refresh(); send.focus();
      });
      recorder.start(1000);
      var cap = CAPS[kind], started = Date.now(); deadline = started + cap * 1000;
      recGo.hidden = true; recStop.hidden = false; recGo.classList.add("vibe-rec-on"); recStop.classList.add("vibe-rec-on");
      timer.textContent = fmt(cap) + " left";
      tick = setInterval(function () {
        var left = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
        timer.textContent = fmt(left) + " left";
        if (left <= 0) stopRecording();
      }, 250);
    }, function () { tell(SAY.mic); });
  }
  function stopRecording() {
    clearInterval(tick); tick = null; recStop.classList.remove("vibe-rec-on");
    if (recorder && recorder.state !== "inactive") recorder.stop(); else stopTracks();
  }

  function submit() {
    if (!kind) { tell(SAY.pick); return; }
    if (!consent.checked) { tell(SAY.consent); return; }
    if (kind === "letter" && !text.value.trim()) { tell(SAY.empty); return; }
    if (kind !== "letter" && !blob) { tell(SAY.record); return; }
    var fd = new FormData();
    fd.append("kind", kind);
    fd.append("consent", CONSENT);
    if (name.value.trim()) fd.append("name", name.value.trim().slice(0, 40));
    if (kind === "letter") fd.append("text", text.value.trim().slice(0, 2000));
    else fd.append("file", blob, "vibe." + (blobType.indexOf("mp4") >= 0 ? (kind === "audio" ? "m4a" : "mp4") : "webm"));
    busy = true; refresh(); tell(SAY.sending);
    fetch(ENDPOINT + "/vibe", { method: "POST", body: fd, mode: "cors", credentials: "omit" }).then(function (res) {
      return res.json().catch(function () { return { ok: false, say: SAY.net }; }).then(function (j) {
        busy = false;
        if (j && j.ok && j.delivered) {
          tell(SAY.sent + (j.id ? " (#" + j.id + ")" : ""));
          if (kind === "letter") text.value = ""; else resetRecording();
          count.textContent = "0"; consent.checked = false; refresh();
        } else { tell((j && j.say) || SAY.net); refresh(); }
      });
    }, function () { busy = false; tell(SAY.net); refresh(); });
  }

  root.querySelectorAll(".vibe-btn").forEach(function (b) { b.addEventListener("click", function () { open(b.getAttribute("data-kind")); }); });
  $("vibe-x").addEventListener("click", close);
  text.addEventListener("input", function () { count.textContent = String(text.value.length); refresh(); });
  consent.addEventListener("change", refresh);
  recGo.addEventListener("click", startRecording);
  recStop.addEventListener("click", stopRecording);
  again.addEventListener("click", function () { resetRecording(); startRecording(); });
  send.addEventListener("click", submit);
  window.addEventListener("pagehide", stopTracks);
  root.setAttribute("data-vibes", "ready");
})();
