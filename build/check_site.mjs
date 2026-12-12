// Usage: node build/check_site.mjs <site root>
import { readFileSync, existsSync, statSync, readdirSync } from "node:fs";
import { join } from "node:path";

const root = process.argv[2] || ".";
const fails = [];
const check = (ok, msg) => { if (!ok) fails.push(msg); };
function html0() { return read("index.html"); }
const read = (f) => (existsSync(join(root, f)) ? readFileSync(join(root, f), "utf8") : "");

const domain = read("CNAME").trim();
check(/^niksartstudio\.(com|online|org)$/.test(domain), `unexpected CNAME: ${domain}`);
check(html0().includes('rel="canonical" href="https://niksartstudio.com/"'), "canonical link missing");
const html = html0();
for (const s of [
  "tel:+917843090473", "tel:+918624070785", "wa.me/917843090473",
  "instagram.com/niksart_decorations_", "क्षण आपुलकीचे",
  "Shivaji nagar, Dattachaya bungalow",
  "Wedding", "Birthday", "Name ceremony", "Jawal", "Rukvat craft work", "Couple entry",
  "First night", "Baby welcome", "Baby shower", "Shop opening",
]) check(html.includes(s), `index.html missing: ${s}`);
for (const f of ["styles.css", "app.js", "assets/banner.jpg"]) check(existsSync(join(root, f)), `missing ${f}`);

let gallery = [];
try { gallery = JSON.parse(read("gallery.json")); } catch { fails.push("gallery.json unreadable"); }
check(gallery.length > 0, "gallery.json empty");
for (const cat of gallery) for (const v of cat.videos)
  for (const f of [v.src, v.poster]) check(existsSync(join(root, f)), `gallery file missing: ${f}`);

let total = 0;
const walk = (d) => {
  for (const e of readdirSync(d, { withFileTypes: true })) {
    if ([".git", ".superpowers", "build", "node_modules"].includes(e.name)) continue;
    const p = join(d, e.name);
    if (e.isDirectory()) walk(p);
    else { const s = statSync(p).size; total += s; check(s < 100 * 1024 * 1024, `file > 100MB: ${p}`); }
  }
};
walk(root);
check(total < 1024 ** 3, `site > 1GB (${total})`);

if (fails.length) { console.error("FAIL\n" + fails.join("\n")); process.exit(1); }
console.log(`OK — ${gallery.length} categories, ${(total / 1048576).toFixed(0)} MB`);
