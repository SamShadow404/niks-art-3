// A film poster becomes the film, with controls, on a click. Only one film plays at a time.
document.addEventListener("click", (e) => {
  const btn = e.target.closest("button.film[data-film]");
  if (!btn) return;
  document.querySelectorAll("video.film__video").forEach((v) => v.pause());
  const video = document.createElement("video");
  video.className = "film__video";
  video.src = btn.dataset.film;
  video.poster = btn.querySelector("img")?.src || "";
  video.controls = true;
  video.playsInline = true;
  video.preload = "auto";
  video.setAttribute("aria-label", btn.getAttribute("aria-label").replace(/^Play /, ""));
  const wrap = document.createElement("div");
  wrap.className = "film";
  wrap.append(video);
  btn.replaceWith(wrap);
  video.play().catch(() => {});
});
