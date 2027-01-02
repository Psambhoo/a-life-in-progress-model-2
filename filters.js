// filters.js: topic buttons on the archive page.
// Each letter row lists its topics as <li data-topic="slug">Name</li> inside <ul class="topic-list">.
// This script reads those lists, makes one button per topic, and hides the rows that don't match.
// Without JavaScript the buttons never appear and every letter shows, so nothing is lost.
(() => {
  const bar = document.querySelector(".topics-bar");
  const rows = [...document.querySelectorAll("article.row")];
  if (!bar || !rows.length) return;
  const status = document.querySelector(".shown");
  // Every topic, in the order it first appears (newest letter first).
  const topics = new Map();
  for (const row of rows) {
    row.topics = [...row.querySelectorAll(".topic-list [data-topic]")].map(li => {
      if (!topics.has(li.dataset.topic)) topics.set(li.dataset.topic, li.textContent.trim());
      return li.dataset.topic;
    });
  }
  if (!topics.size) return;
  const buttons = [];
  function button(slug, name) {
    const b = document.createElement("button");
    b.type = "button";
    b.textContent = name;
    b.dataset.topic = slug;
    b.addEventListener("click", () => show(slug));
    bar.append(b);
    buttons.push(b);
  }
  button("", "All letters");
  topics.forEach((name, slug) => button(slug, name));
  function show(slug, quiet) {
    if (slug && !topics.has(slug)) slug = "";
    let count = 0;
    for (const row of rows) {
      row.hidden = Boolean(slug) && !row.topics.includes(slug);
      if (!row.hidden) count++;
    }
    buttons.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.topic === slug)));
    const letters = count === 1 ? "letter" : "letters";
    if (status && !quiet) status.textContent = slug ? `Showing ${count} ${letters} about ${topics.get(slug)}` : `Showing all ${count} ${letters}`;
    // Keep the choice in the address (archive.html?topic=growing-up), so a filtered list can be linked to.
    const url = new URL(location.href);
    if (slug) url.searchParams.set("topic", slug); else url.searchParams.delete("topic");
    history.replaceState(null, "", url);
  }
  bar.hidden = false;
  show(new URLSearchParams(location.search).get("topic") || "", true);
})();
