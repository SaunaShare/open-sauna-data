"""Run with python3 -m unittest -v from the project root."""
import csv
import json
import unittest

from build import ROOT, FIELDS, validate


class Snapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads((ROOT / 'data/saunas.json').read_text(encoding='utf-8'))

    def test_safe_schema(self):
        validate(self.rows)
        schema = json.loads((ROOT / 'schema/listing.json').read_text(encoding='utf-8'))
        self.assertEqual(set(schema['required']), set(FIELDS))
        self.assertFalse(schema['additionalProperties'])
        self.assertEqual(set(schema['properties']), set(FIELDS))
        for row in self.rows:
            self.assertEqual(set(row), set(FIELDS))

    def test_rejects_unsafe_changes(self):
        row = self.rows[0]
        for patch in [dict(email='x'), dict(name='=1+1'), dict(city='@city'),
                      dict(city='\nCity'), dict(name='<html>'),
                      dict(region='+123'), dict(slug='../file'), dict(country_code='../'),
                      dict(kind='stay'), dict(access='private'), dict(cold_plunge=False),
                      dict(latitude=92), dict(latitude=5, longitude=None), dict(latitude=0.12345),
                      dict(heat_sources=['steam']), dict(heat_sources=['gas', 'gas']),
                      dict(geonames_id='-23'), dict(timezone='../zone'), dict(showers=False),
                      dict(room_types=['wood-fired']), dict(cold_plunge_types=['bucket']),
                      dict(cold_plunge=None, cold_plunge_types=['lake']),
                      dict(cold_plunge=None, cold_plunge_add_on=True),
                      dict(confirmed_on='9999-01-01'), dict(saunashare_url='https://example.org')]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                validate([row | patch])
        for sample in [[], [row, row]]:
            with self.assertRaises(ValueError):
                validate(sample)

    def test_field_totals(self):
        with (ROOT / 'statistics/fields.csv').open(encoding='utf-8', newline='') as f:
            for record in csv.DictReader(f):
                field, value = record['field'], record['value']
                total = sum((row[field] is True if value == 'true' else value in row[field])
                            for row in self.rows)
                self.assertEqual(total, int(record['listings']))

    def test_geojson_round_trip(self):
        doc = json.loads((ROOT / 'data/saunas.geojson').read_text(encoding='utf-8'))
        self.assertEqual(doc['type'], 'FeatureCollection')
        for row, feature in zip(self.rows, doc['features'], strict=True):
            self.assertEqual(feature['id'], row['slug'])
            self.assertEqual(feature['type'], 'Feature')
            props = row.copy()
            point = [props.pop('longitude'), props.pop('latitude')]
            self.assertEqual(feature['properties'], props)
            self.assertEqual(feature['geometry'], None if point == [None, None] else
                             {'type': 'Point', 'coordinates': point})

    def test_csv_and_country_totals(self):
        def read(name):
            with (ROOT / name).open(encoding='utf-8', newline='') as stream:
                return list(csv.DictReader(stream))
        rows = read('data/saunas.csv')
        for record, csv_row in zip(self.rows, rows, strict=True):
            self.assertEqual(csv_row, {key: '' if val is None else 'true' if val is True else
                                       '|'.join(val) if isinstance(val, list) else str(val)
                                       for key, val in record.items()})
        summary = read('statistics/countries.csv')
        self.assertEqual([s['country_code'] for s in summary], sorted({r['country_code'] for r in rows}))
        for stats in summary:
            code = stats['country_code']
            group = read(f'data/countries/{code}.csv')
            self.assertEqual(group, [x for x in rows if x['country_code'] == code])
            self.assertEqual(len(group), int(stats['listings']))
            self.assertEqual(sum(bool(x['latitude']) for x in group), int(stats['mapped']))
            self.assertEqual(sum(x['cold_plunge'] == 'true' for x in group), int(stats['documented_cold_plunge']))


if __name__ == '__main__':
    unittest.main()
