// lamp.js: the hanging lamp that switches night reading, shared by every page.
// Each page loads it in <head> without "defer" on purpose: it must run before the page is drawn,
// so a reader who chose night reading never sees a flash of the cream day paper first.
(() => {
  const key = "field-notes-night";
  const root = document.documentElement;
  function show(on) {
    root.classList.toggle("night", on);
    // Match the phone's browser bar to the paper: cream by day, navy at night.
    const bar = document.querySelector('meta[name="theme-color"]');
    if (bar) bar.content = on ? "#192940" : "#faf4df";
    document.querySelectorAll(".lamp").forEach(button => {
      button.hidden = false;
      button.setAttribute("aria-pressed", String(on));
    });
  }
  // With no saved choice yet, follow the reader's device: dark mode on the phone or computer means night reading.
  const system = matchMedia("(prefers-color-scheme: dark)");
  function restore() {
    try {
      const saved = localStorage.getItem(key);
      show(saved ? saved === "yes" : system.matches);
    }
    catch { show(root.classList.contains("night")); }
  }
  restore();
  system.addEventListener("change", restore);
  document.addEventListener("DOMContentLoaded", restore);
  window.addEventListener("pageshow", restore);
  window.addEventListener("storage", e => { if (e.key === key) restore(); });
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let drag, lastRelease = -Infinity;
  document.addEventListener("pointerdown", e => {
    const button = e.target.closest(".lamp");
    if (!button || !e.isPrimary || e.button !== 0) return;
    button.setPointerCapture(e.pointerId);
    const cord = button.querySelector(".cord");
    cord.getAnimations().forEach(a => a.cancel());
    drag = {id:e.pointerId, x:e.clientX, y:e.clientY, cord, angle:0};
  });
  document.addEventListener("pointermove", e => {
    if (!drag || drag.id !== e.pointerId || reduced.matches) return;
    drag.angle = Math.max(-34, Math.min(34, (drag.x-e.clientX)*2));
    const stretch = Math.max(0, Math.min(2, (e.clientY-drag.y)/6));
    drag.cord.style.transform = 'rotate('+drag.angle+'deg) scaleY('+(1+stretch/17)+')';
  });
  for (const type of ["pointerup","pointercancel","lostpointercapture"]) {
    document.addEventListener(type, e => {
      if (!drag || drag.id !== e.pointerId) return;
      drag.cord.style.transform = "";
      drag.cord.dataset.angle = type === "pointerup" ? drag.angle : 0;
      if (type === "pointerup") {
        lastRelease = performance.now();
        activate(drag.cord.closest(".lamp"));
      }
      drag = null;
    });
  }
  function swing(button) {
    const cord = button.querySelector(".cord");
    const angle = Number(cord.dataset.angle || 0);
    cord.dataset.angle = 0;
    if (reduced.matches || !cord.animate) return;
    cord.getAnimations().forEach(a => a.cancel());
    const frames = Array.from({length:81}, (_,i) => {
      const t = i/60;
      const a = Math.exp(-3.5*t)*(angle*Math.cos(14*t)+
        (Math.abs(angle)<8 ? 38 : angle/4)*Math.sin(14*t));
      return {transform:'rotate('+(i===80 ? 0 : a)+'deg)'};
    });
    cord.animate(frames,{duration:1333});
    const hang = button.querySelector(".hang");
    const push = Math.abs(angle) < 8 ? 3.5 : Math.max(-6, Math.min(6, angle/5));
    hang.getAnimations().forEach(a => a.cancel());
    hang.animate(Array.from({length:61}, (_,i) => {
      if (i === 60) return {transform:"none"};
      const t = i/36, rock = Math.exp(-2.2*t)*push*Math.sin(7*t);
      const bounce = Math.exp(-4*t)*0.09*Math.cos(13*t);
      return {transform:'rotate('+rock+'deg) scale('+(1-bounce/2)+','+(1+bounce)+')'};
    }),{duration:1700});
  }
  document.addEventListener("click", e => {
    if (!e.target.closest(".lamp")) return;
    if (e.detail && performance.now()-lastRelease < 650) return;
    activate(e.target.closest(".lamp"));
  });
  function activate(button) {
    swing(button);
    const on = !root.classList.contains("night");
    show(on);
    try { localStorage.setItem(key, on ? "yes" : "no"); } catch {}
  }
})();

