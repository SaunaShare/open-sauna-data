# How to read a listing

Each record represents one SaunaShare visit listing. One business may have several locations. A hotel spa may have access restrictions. A rental may travel beyond its base town.

| Field | Meaning |
| --- | --- |
| `slug` | Unique SaunaShare identifier within this snapshot. A renamed venue can change its slug. |
| `name` | Public venue or service name |
| `city`, `region` | Locality and region as shown in the directory. A neighborhood may appear in the locality. |
| `country_code` | Two-letter ISO 3166-1 code, for example GB for the United Kingdom |
| `kind` | `visit` in this edition |
| `type` | `public-bathhouse`, `community-sauna`, `sauna-studio`, `hotel-spa` or `mobile-rental` |
| `access` | Directory category for reservations, walk-ins or external booking. A walk-in category does not guarantee availability. |
| `lockers`, `showers`, `changing_rooms`, `cool_down_deck` | Documented facilities for guests |
| `hot_pool`, `steam_room`, `infrared_sauna` | Amenities documented at the venue |
| `guided_rituals`, `aufguss` | Guided rituals or an Aufguss session. Schedules vary. |
| `heat_sources` | Documented heating categories across units, including `electric`, `wood-fired`, `gas`, `hybrid` and `smoke` |
| `room_types` | Units individually classified as `infrared` or `steam`. A venue can report an amenity without a separate unit record. |
| `cold_plunge` | Documented cold immersion, including nearby natural water. A bucket pour or shower alone does not qualify. |
| `cold_plunge_types` | `dedicated` for an operator-provided bath, tank or pool. Other values are `lake`, `river`, `sea` and `other-natural`. A listing may have more than one type. |
| `cold_plunge_add_on` | A plunge is an extra option for at least one booking. The terms can vary by session. |
| `confirmed_on` | Last SaunaShare listing check, YYYY-MM-DD. Individual amenities may have been checked earlier. |
| `latitude`, `longitude` | Representative locality point, decimal degrees in WGS84, or both missing |
| `geonames_id` | GeoNames locality identifier as a string |
| `timezone` | IANA time zone at the locality |
| `location_basis` | Name match (`exact`, `alternate` or `short`) or reviewed geographic match (`locality`, `parent` or `municipality`) |
| `saunashare_url` | Public SaunaShare page with the current listing details |

Feature flags use `true` for a documented feature. A blank cell, JSON `null` or empty array means unknown. A broad immersion flag can be true even when its type is unknown. Nearby water may be seasonal. Check local access rules and current conditions before visiting.

CSV uses UTF-8 with a header. Multi-value fields use a vertical bar as a separator, for example `electric|wood-fired`. JSON uses an array of records, with arrays for all three multi-value fields. GeoJSON uses longitude first, then latitude. Every feature has a slug as its ID. Its properties contain the other listing fields, including the slug. Geometry is null when a town match is uncertain.

## Selection

1. Select published [SaunaShare](https://saunashare.com/saunas/) visit listings with editorial review, a credited photo, an operator source and a directory check within 60 days of selection. Leave out archived venues, withdrawals, announced openings, event listings, members-only clubs and overnight stays.
2. Compare listing identities with SaunaShare editorial research or public pages on the operator’s domain. Resolve the venue and locality before including a record. Use the current directory access category. Retain matching heat and amenity tags and review cooling details separately. The listing date refers to the directory check. Individual facilities can change between checks.
3. Check each listing URL against the [sitemap](https://saunashare.com/sitemap.xml). Omit media, descriptions, street addresses, contact details, booking links, ratings and private records.
4. Match country and normalized locality to one nearby populated place, checking state or province in the US and Canada. The distance threshold is 0.35 degrees with longitude scaled by the cosine of latitude. Review alternate names, boroughs and parent localities separately. Round coordinates to three decimals. Keep ambiguous listings in the table with all five location fields blank.

## Geographic sources

Locality names, identifiers, coordinates and time zones use [GeoNames](https://www.geonames.org/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The December 30, 2026 snapshot uses [cities500](https://download.geonames.org/export/dump/cities500.zip), [administrative codes](https://download.geonames.org/export/dump/admin1CodesASCII.txt) and [country extracts](https://download.geonames.org/export/dump/) for CA, CZ, DK, GB, IT, NL, PL and US. SaunaShare selected, matched and rounded the points. Use listing pages for directions. The map background uses simplified [Natural Earth 1:110m land](https://www.naturalearthdata.com/downloads/110m-physical-vectors/110m-land/) outlines in the public domain.

## Verify a snapshot

Run these commands from the root with Python 3.10 or newer.

```sh
python3 build.py --check
python3 -m unittest -v
```

The JSON file is the reviewed input. Running `python3 build.py` regenerates CSV, GeoJSON, country files, statistics and SHA-256 checksums from it. This works offline. The checks test file consistency and field constraints. They cannot establish whether a business is open or authenticate an edited snapshot.
