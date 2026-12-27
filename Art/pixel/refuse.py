"""refuse.py: what only lies about is not there. "Clean up refuse like this, it's just extra garbage" (2026-12-27, of two stone anchors on the quay that had nothing to them but a joke).

A thing on the ground stays if it is used: picked up, opened, pushed, climbed on, sat at, cooked on, prayed to, sold from, or if it says where a way goes. Something to read is no reason.
mapkit.Map.save() asks swept() before it writes a map down, so that nothing comes back when a map is drawn again.

  python3 refuse.py <Resources/Maps folder>      sweeps the maps that are written down already"""
import glob, json, os, re, sys

# wherever they are
GONE = re.compile(r'^(amphorae(_b)?|sacks|cart_wreck|crates_e|bed_ash_[12]|bed_ingots|bed_weed_\d|(hb|lt)_bed_(anchor|jars)_\d|in_basket(_thread)?|in_fuel_basket|in_cushion_\w+|in_goat_cushion|in_goat_crate|in_money(_b)?|in_net_heap|'
                  r'pr_coil(_\d)?|pr_spares|pr_ingots|pr_brow_broken|tablets_\d|thorn_\d|baskets_\d|beating_poles|cove_jars|crypt_sandals(_sock)?|dr_pillows(_\d)?|dr_rubble_\w+|dr_shards_\w+|dr_shovel|dr_masons|driftwood_\d|field_lunch|'
                  r'hb_anchors|hb_coil|shore_anchors|shore_coil|shore_traps|in_sandals|in_spars|lt_nets|tb_broom|tb_sacks|tb_sandals)$')
# out of doors (in a store room, a cellar or a shop they are where they belong)
OUT = re.compile(r'^(crates(_b)?|lt_amph(_w)?|lt_sacks(_b)?)$')
OPEN = {'ashkel', 'lowtown', 'harbour', 'terraces', 'cliffs', 'temple_yard', 'necropolis', 'necro_road'}
# broken ones that stand in a row with whole ones
WHOLE = {'col_1': 'col_0'}


def swept(name, objects):
    """The things of a map without what only lies about in it, and what was taken out."""
    keep, gone = [], []
    for o in objects:
        if o.get('id') not in (None, '', 'say'): keep.append(o); continue      # (the story asks for it by name)
        if GONE.match(o['s']) or (name in OPEN and OUT.match(o['s'])): gone.append(o['s']); continue
        keep.append(o)
    return keep, gone


def unpaint(res, gone):
    """Their pictures go with them (not of what stays indoors)."""
    for n in set(gone):
        if not GONE.match(n): continue
        for x in ('', '_lin', '_sh'):
            for e in ('.png', '.png.meta'):
                q = f'{res}/Objects/{n}{x}{e}'
                if os.path.exists(q): os.remove(q)


def main():
    total = 0
    for p in sorted(glob.glob(os.path.join(sys.argv[1], '*.json'))):
        d = json.load(open(p))
        if 'objects' not in d: continue
        n = os.path.basename(p)[:-5]; keep, gone = swept(n, d['objects'])
        whole = {o['s']: o for o in keep if o['s'] in WHOLE.values()}; mended = 0
        for o in keep:
            w = whole.get(WHOLE.get(o['s']))
            if w:
                for k in ('s', 'px', 'py', 'w', 'h', 'n', 'sh', 'shx', 'shy', 'bx0', 'by0', 'bx1', 'by1'):
                    if k in w: o[k] = w[k]
                    elif k in o: del o[k]
                mended += 1
        if gone or mended:
            d['objects'] = keep; json.dump(d, open(p, 'w')); total += len(gone)
            c = {}
            for g in gone: c[g] = c.get(g, 0) + 1
            print(f"{n}: {len(gone)} out, {mended} mended: " + ', '.join(f'{k} {v}' if v > 1 else k for k, v in sorted(c.items())))
    print(total, 'things taken out')


if __name__ == '__main__': main()
