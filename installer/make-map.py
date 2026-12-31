#!/usr/bin/python3 -I
# Draws installer/map.png, the world map of the time zone page.   installer/make-map.py ne_50m_land.geojson
# Made with Natural Earth (public domain): github.com/nvkelso/natural-earth-vector, v5.1.2, geojson/ne_50m_land.geojson
import cairo, json, os, sys
W, H, TOP, K = 760, 317, 84.6, 760 / 360 # the same numbers as pos() in devz-installer
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
for f in json.load(open(sys.argv[1], encoding='utf-8'))['features']:
    g = f['geometry']
    for poly in [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']:
        for ring in poly:
            for i, p in enumerate(ring): (c.line_to if i else c.move_to)((p[0] + 180) * K, (TOP - p[1]) * K)
            c.close_path()
c.set_source_rgba(0x6d / 255, 0x8c / 255, 0xc8 / 255, 0x9e / 255); c.fill(); s.write_to_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'map.png'))
