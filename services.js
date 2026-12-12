// The services list as a player: choosing a function shows its first film in the stage (press play),
// with that function's other films as thumbnails under it. Below 1024px the player moves directly
// under the chosen row, so it is always on screen. films.js plays a film button when it is clicked.
(async function () {
  const list = document.querySelector(".svc-list");
  const player = document.getElementById("svc-player");
  if (!list || !player) return;
  const stage = player.querySelector(".svc-stage");
  const thumbs = player.querySelector(".svc-thumbs");
  const home = player.parentElement;
  const rows = [...list.querySelectorAll(".svc-row")];
  const stacked = matchMedia("(max-width: 1023px)");
  const PLAY = '<span class="film__play" aria-hidden="true"><svg viewBox="0 0 18 18"><path d="M4.5 2.6v12.8c0 .8.9 1.3 1.6.9l10.3-6.4c.6-.4.6-1.3 0-1.7L6.1 1.7c-.7-.4-1.6.1-1.6.9Z" fill="currentColor"/></svg></span>';

  let gallery = [];
  try { gallery = await (await fetch("gallery.json")).json(); } catch { return; }
  const filmsFor = (row) => {
    const all = row.dataset.cats.split(",").flatMap((slug) => (gallery.find((c) => c.slug === slug) || { videos: [] }).videos);
    const lead = all.findIndex((f) => f.src === row.dataset.lead);   // the film the row's photograph comes from plays first
    return lead > 0 ? [all[lead], ...all.slice(0, lead), ...all.slice(lead + 1)] : all;
  };
  const nameOf = (row) => row.querySelector(".rows__name").textContent.trim();

  const stopAll = () => document.querySelectorAll("video").forEach((v) => v.pause());

  function stageFilm(film, poster, alt, label, play) {
    stopAll();
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "film svc-film";
    btn.dataset.film = film.src;
    btn.setAttribute("aria-label", "Play the " + label.toLowerCase() + " film");
    const img = document.createElement("img");
    img.src = poster;
    img.alt = alt;
    btn.append(img);
    btn.insertAdjacentHTML("beforeend", PLAY);
    stage.replaceChildren(btn);
    if (play) btn.click();
  }

  let current = null;
  function choose(row, fromUser) {
    if (row === current) return;
    current = row;
    rows.forEach((r) => { r.classList.toggle("is-on", r === row); r.setAttribute("aria-pressed", r === row ? "true" : "false"); });
    const films = filmsFor(row);
    if (!films.length) return;
    const label = nameOf(row);
    stageFilm(films[0], row.dataset.poster, row.dataset.alt, label, false);

    thumbs.replaceChildren();
    // a row may name its own thumbnails (data-thumbs) when its first films look alike
    const named = (row.dataset.thumbs || "").split(",").filter(Boolean)
      .map((src) => gallery.flatMap((c) => c.videos).find((f) => f.src === src)).filter(Boolean);
    (named.length ? named : films.slice(1, 4)).forEach((f, i) => {
      const t = document.createElement("button");
      t.type = "button";
      t.className = "svc-thumb";
      t.setAttribute("aria-label", `Play ${label.toLowerCase()} film ${i + 2}`);
      t.innerHTML = `<img src="${f.poster}" alt="" loading="lazy">${PLAY}`;
      t.addEventListener("click", () => stageFilm(f, f.poster, `${label} decoration by Nik'sart Decoration`, label, true));
      thumbs.append(t);
    });
    // the visitor's first message, ready to send: "Hi, I want birthday decoration"
    const ask = document.createElement("div");
    ask.className = "svc-ask";
    const msg = `Hi Nik'sart Decoration, I want ${row.dataset.ask || label.toLowerCase()} decoration.`;
    ask.innerHTML = `<a class="btn btn--primary" href="https://wa.me/917843090473?text=${encodeURIComponent(msg)}" target="_blank" rel="noopener"></a><a class="link" href="work.html#${row.dataset.cats.split(",")[0]}">See all ${films.length} films</a>`;
    ask.querySelector(".btn").textContent = `Ask about ${row.dataset.ask || label.toLowerCase()}`;
    thumbs.append(ask);

    place(row);
    // the chosen film is brought on screen: under the row on a phone, beside the list when the list runs past the screen
    if (fromUser) {
      requestAnimationFrame(() => player.scrollIntoView({ block: "nearest", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }));
    }
  }

  // stacked screens: the player sits in a list item right after the chosen row
  let slot = null;
  function place(row) {
    if (stacked.matches) {
      if (!slot) { slot = document.createElement("li"); slot.className = "svc-slot"; }
      row.after(slot);
      if (player.parentElement !== slot) slot.append(player);
    } else {
      if (slot) slot.remove();
      if (player.parentElement !== home) home.append(player);
    }
  }
  stacked.addEventListener("change", () => current && place(current));

  rows.forEach((r) => {
    r.addEventListener("click", () => choose(r, true));
    r.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); choose(r, true); }
    });
  });
  choose(rows[0], false);
})();
