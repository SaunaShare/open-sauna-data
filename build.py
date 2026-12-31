"""Regenerate derivative files from the reviewed JSON snapshot. Python 3.10+."""
import argparse
import csv
import datetime
import hashlib
import io
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = 'slug name city region country_code kind type access cold_plunge confirmed_on latitude longitude saunashare_url'.split()
TYPES = ['community-sauna', 'hotel-spa', 'mobile-rental', 'public-bathhouse', 'sauna-studio']
MODES = ['external-booking', 'reservation', 'walk-in', 'hotel-guests']
AMENITIES = ('lockers showers changing_rooms hot_pool steam_room guided_rituals '
             'cool_down_deck aufguss infrared_sauna').split()
FLAGS = AMENITIES + ['cold_plunge', 'cold_plunge_add_on']
GROUPS = {'heat_sources': ['electric', 'gas', 'hybrid', 'smoke', 'wood-fired'],
          'room_types': ['infrared', 'steam'],
          'cold_plunge_types': ['dedicated', 'lake', 'other-natural', 'river', 'sea']}
POINT = ['latitude', 'longitude', 'geonames_id', 'timezone', 'location_basis']
BASES = ['exact', 'alternate', 'short', 'parent', 'locality', 'municipality']
FIELDS += AMENITIES + list(GROUPS) + ['cold_plunge_add_on'] + POINT[2:]



def validate(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError('Expected a nonempty JSON array')
    previous = ''
    for row in rows:
        if set(row) != set(FIELDS):
            raise ValueError('Unexpected columns')
        for key in FIELDS:
            if key in FLAGS or key in GROUPS or key in POINT:
                continue
            v = row[key]
            if (not isinstance(v, str) or not v or len(v) > 240 or v != v.strip()
                    or unicodedata.normalize('NFKC', v)[0] in '=+-@'
                    or any(unicodedata.category(c).startswith('C') for c in v)
                    or re.search(r'[<>@]|[0-9]{7}', v)):
                raise ValueError(f'Invalid or unsafe {key}')
        slug = row['slug']
        if slug <= previous or not re.fullmatch('[a-z0-9]+(-[a-z0-9]+)*', slug):
            raise ValueError('Expected unique slugs in ascending order')
        previous = slug
        if row['saunashare_url'] != f'https://saunashare.com/book/{slug}/':
            raise ValueError('Unexpected listing URL')
        if not re.fullmatch('[A-Z]{2}', row['country_code']):
            raise ValueError('Invalid country code')
        if row['kind'] != 'visit' or row['type'] not in TYPES or row['access'] not in MODES:
            raise ValueError('Unknown category')
        for key in FLAGS:
            if row[key] is not True and row[key] is not None:
                raise ValueError('Use true or null for ' + key)
        for key, allowed in GROUPS.items():
            values = row[key]
            if (not isinstance(values, list) or any(v not in allowed for v in values)
                    or values != sorted(set(values))):
                raise ValueError('Invalid or repeated tags for ' + key)
        if (row['cold_plunge_types'] or row['cold_plunge_add_on']) and not row['cold_plunge']:
            raise ValueError('Missing immersion evidence')
        date = datetime.date.fromisoformat(row['confirmed_on'])
        if str(date) != row['confirmed_on'] or date > datetime.datetime.now(datetime.timezone.utc).date():
            raise ValueError('Invalid check date')
        lat, lon = row['latitude'], row['longitude']
        if all(row[k] is None for k in POINT):
            continue
        if not isinstance(row['geonames_id'], str) or not re.fullmatch('[1-9][0-9]{0,10}', row['geonames_id']):
            raise ValueError('Invalid GeoNames identifier')
        if (row['location_basis'] not in BASES or not isinstance(row['timezone'], str)
                or not re.fullmatch('[A-Za-z_]+(/[A-Za-z_0-9+-]+){1,2}', row['timezone'])):
            raise ValueError('Invalid locality metadata')
        for val, bound in [(lat, 90), (lon, 180)]:
            if type(val) not in (int, float) or not -bound <= val <= bound or round(val, 3) != val:
                raise ValueError('Invalid locality point')


def table(fields, rows):
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k: '|'.join(v) if isinstance(v, list) else 'true' if v is True else v
                         for k, v in row.items()})
    return buf.getvalue()


def derive(rows):
    validate(rows)
    features = []
    countries = Counter()
    for row in rows:
        countries[row['country_code']] += 1
        props = row.copy()
        coords = [props.pop('longitude'), props.pop('latitude')]
        point = None if coords[0] is None else {'type': 'Point', 'coordinates': coords}
        features.append({'type': 'Feature', 'id': row['slug'], 'geometry': point, 'properties': props})
    data = {'data/saunas.csv': table(FIELDS, rows),
            'data/saunas.geojson': json.dumps({'type': 'FeatureCollection', 'features': features},
                                             ensure_ascii=False, indent=2) + '\n'}
    summary = []
    for code, count in sorted(countries.items()):
        group = [row for row in rows if row['country_code'] == code]
        data[f'data/countries/{code}.csv'] = table(FIELDS, group)
        summary.append(dict(country_code=code, listings=count,
                            mapped=sum(row['latitude'] is not None for row in group),
                            documented_cold_plunge=sum(row['cold_plunge'] is True for row in group),
                            with_heat_source=sum(bool(row['heat_sources']) for row in group),
                            **{key: sum(row[key] is True for row in group) for key in AMENITIES}))
    data['statistics/countries.csv'] = table(list(summary[0]), summary)
    facts = []
    for key in FLAGS:
        facts.append(dict(field=key, value='true', listings=sum(r[key] is True for r in rows)))
    for key, options in GROUPS.items():
        for tag in options:
            facts.append(dict(field=key, value=tag, listings=sum(tag in r[key] for r in rows)))
    data['statistics/fields.csv'] = table(['field', 'value', 'listings'], facts)
    return {key: val.encode('utf-8') for key, val in data.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='verify without writing')
    args = parser.parse_args()
    source = 'data/saunas.json'
    raw = (ROOT / source).read_bytes()
    rows = json.loads(raw)
    files = derive(rows)
    files[source] = raw
    files['SHA256SUMS'] = ''.join(f'{hashlib.sha256(content).hexdigest()}  {key}\n'
                                 for key, content in sorted(files.items())).encode()
    extra = {str(p.relative_to(ROOT)) for d in ('data', 'statistics')
             for p in (ROOT / d).rglob('*') if p.is_file()} - set(files)
    if extra:
        raise SystemExit(f'Unexpected files: {sorted(extra)}')
    for key, content in files.items():
        path = ROOT / key
        if args.check:
            if not path.is_file() or path.read_bytes() != content:
                raise SystemExit(f'Missing or stale: {key}')
        elif key != source:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    print(f'{len(rows)} listings, {len(set(r["country_code"] for r in rows))} countries')


if __name__ == '__main__':
    main()
