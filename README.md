# SaunaShare Open Sauna Data

Find a wood-fired sauna, map places with dedicated plunge pools or compare venues offering Aufguss. Each row links to the [SaunaShare directory](https://saunashare.com/) for current visitor information.

**December 30, 2026 · 523 listings · 27 countries · 493 mapped listings**

| Get the data | What you get |
| --- | --- |
| [CSV](data/saunas.csv) | All 523 listings and 29 fields |
| [JSON](data/saunas.json) | An array of records matching the [listing schema](schema/listing.json) |
| [GeoJSON](data/saunas.geojson) | 493 listings at 355 locality points and 30 with no geometry |
| [Country files](data/countries/) | One CSV per country, including [Canada](data/countries/CA.csv), [Finland](data/countries/FI.csv), [Germany](data/countries/DE.csv) and the [US](data/countries/US.csv) |
| [Coverage by country](statistics/countries.csv) | Listing, map, heat and amenity counts |
| [Coverage by field](statistics/fields.csv) | Documented features across all countries |

## Explore the map

Download the repository using **Code → Download ZIP** and extract it. Open [examples/map.html](examples/map.html) in a browser, choose **Open GeoJSON** and select `data/saunas.geojson`. Search by town and combine filters for country, venue type, heat source, amenities and cold immersion. The map runs offline.

**Points represent localities.** Several listings can share a point. A mobile rental's town is its service base. For directions, visitor restrictions and booking, follow the listing link.

## Use the files

The examples run from the repository root with Python 3.10+ or Node.js 18+. They use only standard libraries.

```sh
python3 examples/count.py
node examples/find.mjs FI
```

The first example counts listings by country. The second finds Finnish listings with documented cold immersion. A blank CSV cell, JSON `null` or empty tag list means unknown.

## What the numbers mean

This snapshot covers selected bathhouses, community saunas, sauna studios, hotel spas and mobile rentals. It excludes overnight stays and members-only listings. Coverage differs by country. Counts describe this sample and cannot establish how many saunas a country has.

Of 368 listings with documented cold immersion, 321 have a dedicated bath, tank or pool and 64 mention natural water. Twenty-two have both options and five have no confirmed type. Some options are seasonal, nearby or available as an add-on. Use the `dedicated` tag in `cold_plunge_types` to find operator-provided plunges.

The directory records a heat source for 207 listings, including 142 with wood-fired heat. It also documents Aufguss at 94 listings. Coverage varies with the detail available from each source.

We compare published listings with SaunaShare research or operator pages and check each listing URL against our sitemap. The most recent directory checks for these records were December 29–30, 2026. A check date does not guarantee that a venue is open today. See the [field guide and selection method](METHODS.md).

[Suggest a correction](CONTRIBUTING.md) or explore the [live directory via MCP](https://saunashare.com/api/mcp). The [exchange schema](https://saunashare.com/open-source/) on our website describes a richer format for contributing listings. This dataset uses its own flat schema.

## Credit and reuse

> SaunaShare, Inc. (2026). SaunaShare Open Sauna Data, December 30 snapshot. https://saunashare.com/open-source/ · Locality points adapted from [GeoNames](https://www.geonames.org/). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

SaunaShare licenses its original compilation and documentation under [CC BY 4.0](LICENSE). You may adapt and redistribute them commercially. Credit the sources, link the license and indicate changes. Individual facts in the public domain remain free to use. Business names identify venues and their owners retain their trademark rights. No license is granted to photos, descriptions or other material on linked pages.

Code and examples use the [MIT license](LICENSE-CODE). The example map includes adapted [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/) public domain land outlines. See [sources and processing](METHODS.md) for the geographic data credits.
