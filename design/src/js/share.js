/* The Share button on a game's card. It opens the phone's own share menu with the game's name and short address. With no
   such menu it copies the address and says so; if it can't copy, it shows the address, selected, until a tap elsewhere.
   The note sits in the card, inside the stage's live region, so a screen reader hears it. */
(() => {
  const NOTE_MS = 2400; // long enough to read two words twice
  const CLOSED = ["AbortError", "InvalidStateError"]; // the menu was closed by hand, or is already opening
  document.querySelectorAll(".games__share").forEach((button) => {
    const { name, url } = button.dataset, note = button.nextElementSibling;
    let timer;
    const say = (text, isAddress = false) => { clearTimeout(timer); note.textContent = text; note.classList.toggle("is-address", isAddress); };
    async function copy() {
      try {
        await navigator.clipboard.writeText(url);
        say(note.dataset.copied);
        timer = setTimeout(say, NOTE_MS, "");
      } catch {
        say(url, true);
        getSelection().selectAllChildren(note);
      }
    }
    button.addEventListener("click", async () => {
      say(""); // so a second copy is announced too
      if (!navigator.share) return copy();
      try { await navigator.share({ title: name, text: name, url }); } catch (e) { if (!CLOSED.includes(e.name)) await copy(); }
    });
    document.addEventListener("click", (e) => { if (!button.contains(e.target) && !note.contains(e.target)) say(""); });
  });
})();
