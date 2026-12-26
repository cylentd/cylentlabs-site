/* The Share button on a game's card. It opens the phone's own share menu with the game's name and short address. With no
   such menu it copies the address and says so; if it can't copy, it shows the address, selected, until Escape, a tap
   elsewhere or another game. The note sits in the card, inside the stage's live region, so a screen reader hears it. */
window.LAB = window.LAB || {};
(() => {
  const NOTE_MS = 2400; // long enough to read two words twice
  const CLOSED = ["AbortError", "InvalidStateError"]; // the menu was closed by hand, or is already opening
  const buttons = [...document.querySelectorAll(".games__share")], notes = buttons.map((b) => b.nextElementSibling);
  let press = 0, timer; // the press whose outcome still counts: a phone can answer after the visitor has moved on

  function hush() {
    press++; clearTimeout(timer);
    notes.forEach((n) => { n.textContent = ""; n.classList.remove("is-address"); });
  }
  async function copy(url, note, mine) {
    let copied = true;
    try { await navigator.clipboard.writeText(url); } catch { copied = false; } // refused, or there is no clipboard at all
    if (mine !== press) return;
    note.textContent = copied ? note.dataset.copied : url;
    note.classList.toggle("is-address", !copied);
    if (copied) timer = setTimeout(hush, NOTE_MS); else getSelection().selectAllChildren(note);
  }

  buttons.forEach((button, i) => {
    const { name, url } = button.dataset;
    let asked; // the press that opened this button's menu. Pressing again meanwhile is the same press, so the menu's answer still counts
    button.addEventListener("click", async () => {
      if (asked !== press) hush(); // so a second copy is announced too
      const mine = press;
      if (!navigator.share) return copy(url, notes[i], mine);
      asked = mine;
      try { await navigator.share({ title: name, text: name, url }); } catch (e) {
        if (mine !== press || CLOSED.includes(e.name)) return;
        asked = null;
        await copy(url, notes[i], mine);
      }
    });
  });
  document.addEventListener("click", (e) => { if (![...buttons, ...notes].some((n) => n.contains(e.target))) hush(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") hush(); });
  window.LAB.hush = hush; // games.js calls it when another game is picked
})();
