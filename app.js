(async function () {
  const root = document.getElementById("gallery-root");
  const dialog = document.getElementById("player");
  const video = dialog.querySelector("video");
  document.getElementById("year").textContent = new Date().getFullYear();

  let gallery = [];
  try {
    gallery = await (await fetch("gallery.json")).json();
  } catch (e) {
    root.innerHTML = '<p class="hint">Videos could not load. See more on <a href="https://instagram.com/niksart_decorations_">Instagram</a>.</p>';
    return;
  }

  const slugs = new Set(gallery.map((c) => c.slug));
  document.querySelectorAll(".pill[data-slug]").forEach((pill) => {
    if (slugs.has(pill.dataset.slug)) pill.href = "#" + pill.dataset.slug;
  });

  root.innerHTML = "";
  for (const cat of gallery) {
    const section = document.createElement("div");
    section.className = "cat";
    section.id = cat.slug;
    const h3 = document.createElement("h3");
    h3.textContent = cat.label;
    const count = document.createElement("small");
    count.textContent = cat.videos.length + (cat.videos.length === 1 ? " video" : " videos");
    h3.append(count);
    const grid = document.createElement("div");
    grid.className = "grid";
    cat.videos.forEach((v, i) => {
      const tile = document.createElement("button");
      tile.type = "button";
      tile.className = "tile";
      tile.setAttribute("aria-label", `Play ${cat.label} video ${i + 1}`);
      const img = document.createElement("img");
      img.src = v.poster;
      img.alt = `${cat.label} by Nik'sart Decoration`;
      img.loading = "lazy";
      tile.append(img);
      tile.addEventListener("click", () => open(v));
      grid.append(tile);
    });
    section.append(h3, grid);
    root.append(section);
  }

  function open(v) {
    if (typeof dialog.showModal !== "function") { location.href = v.src; return; }
    video.poster = v.poster;
    video.src = v.src;
    dialog.showModal();
    document.body.style.overflow = "hidden";
    video.play().catch(() => {});
  }
  function close() {
    video.pause();
    video.removeAttribute("src");
    video.load();
    document.body.style.overflow = "";
    if (dialog.open) dialog.close();
  }
  dialog.querySelector(".close").addEventListener("click", close);
  dialog.addEventListener("click", (e) => { if (e.target === dialog) close(); });
  dialog.addEventListener("close", close);

  if (location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
})();
