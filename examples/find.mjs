// List saunas with documented cold immersion. Try node examples/find.mjs US
import { readFile } from "node:fs/promises";

const path = new URL("../data/saunas.json", import.meta.url);
const saunas = JSON.parse(await readFile(path, "utf8"));
const country = process.argv[2]?.toUpperCase();
const matches = saunas.filter(
  s => (!country || s.country_code === country) && s.cold_plunge === true
);

for (const s of matches) {
  console.log([s.name, s.city, s.country_code, s.saunashare_url].join("\t"));
}
console.log(`${matches.length} listings with documented cold immersion`);
