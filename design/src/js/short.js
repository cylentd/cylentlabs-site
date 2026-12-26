/* A short address (/gridblaze) goes straight on to its game, taking along whatever followed the address. The game is always
   the page's own link. replace() leaves no stop here, so Back returns to where the address was opened. It is a script and
   not a redirect so that a chat app, which runs none, stays and reads the page's preview. */
(() => {
  location.replace(document.querySelector(".short a").href + location.search + location.hash);
})();
