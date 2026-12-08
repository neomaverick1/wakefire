"""Ready-made journeys: save files that come with the game, for the title screen to start a journey from.

ch3: the beginning of chapter three. Azar stands on the summit where chapter two left him, as a man who did everything
there was to do in the first two chapters: every item, map, fork and flame vessel (the potter's and the widow's too);
every chest of them empty and its money in his purse; every lock of them open, every bar lifted, every wall that hid
something down; whatever stays dead once it is dead, dead; the errands run (the figs carried down the hill, the rain danced
out and the cold after it, with Kessi's drumstick still in his pack). And nothing that is said once is said to him again:
no place describes itself to him as new, and nobody explains to him what he has already beaten.

It is read off the maps, so it stays true when they change: run it after the maps are built. The file is in the shape
the game saves in (SaveData), under Resources/Journeys.
"""
import glob
import json
import os

RES = '/srv/Wakefire/Assets/Wakefire/Resources'
LATER = {'harbour', 'harbour_in'}                       # maps that belong to chapter three
LATER_IDS = {'sea_gate', 'sea_gate_t'}                  # things on older maps that chapter three opens

# what a chest's contents put in his hands (Story.GiveItem)
GIVES = {'sword': 'item_sword', 'wakefire': 'item_wakefire', 'shield': 'item_shield', 'wheel': 'item_wheel', 'pocket': 'item_pocket', 'oil': 'item_oil', 'lamp': 'item_lamp',
         'map_zig': 'item_map_zig', 'map_tomb': 'item_map_tomb', 'map_barrow': 'item_map_barrow', 'map_crypt': 'item_map_crypt', 'fork_zig': 'item_fork_zig', 'fork_tomb': 'item_fork_tomb',
         'bigkey': 'bigkey', 'ghostkey': 'ghostkey'}

# the story of the first two chapters, as its own flags tell it
STORY = [
    # the first night
    'prequel', 'prequel_done',
    # chapter one: the captain's key, the three fires in the square, the temple gate, the bridge in the yard, the ziggurat, the bull
    'key', 'braziers', 'gate_open', 'dead_ak_snuffer', 'yard_bridge', 'z2_bull', 'bull_seen', 'bull_dead', 'chapter_done',
    # chapter two: the hill's key and gate, the ferryman, the queue, the three stones of the king's name, his door, the barrow's war, the seal, the king, the horn, the dawn
    'ch2', 'item_hillkey', 'hill_gate', 'met_namtar', 'queue_passed', 'name_kur', 'name_ash', 'name_tar', 'king_door',
    'bw_truce_over', 'dead_bw_tr0', 'dead_bw_tr1', 'dead_bw_tb0', 'dead_bw_tb1', 'bw_nobody_won',
    'door_t2_seal', 'king_seen', 'king_done', 'item_horn', 'chapter2_done',
]
# who kept the great chests, and the debt on the road of the dead (settled: the vault it opens is open)
GONE = {'underbed', 'herdsman', 'last_piece', 'sun_roller', 'debt'}

# the errands, which no map shows: the potter's vessel bought; old Belu's figs carried to his widow, who gave a vessel for
# them; the rain danced out on the twelfth step and the cold on the thirteenth, with Kessi's drumstick; the goat, looked at asleep
ERRANDS = ['kesh_sold', 'item_figs', 'figs_given', 'rain_begun', 'item_drumstick', 'rain_done', 'cold_done', 'goat_dream']
ERRAND_VESSELS = 2
ERRAND_SHEKELS = -40 + 60                               # (what the potter asked; what the temple pays for a rain)

# what is said once, and has been: the places that describe themselves the first time, what a dungeon keeps off its plan,
# and how the staff of the high halls and of the tomb are beaten
SAID = ['crypt_seen', 'beds_seen', 'den_seen', 'bw_door_seen', 'bw_red_seen', 'bw_blue_seen', 'bw_nod_seen', 'bw_truce_seen', 'bw_piece_seen',
        'herd_seen', 'walk_seen', 'gate_seen', 'mouths_seen', 'roller_seen',
        'wall_hollow', 'wall_down', 'secret_room', 'burrowed', 'came_down',
        'medusa_seen', 'medusa_tomb', 'medusa_looked', 'medusa_mirror', 'medusa_asleep', 'medusa_broken',
        'thurifer_seen', 'censer_returned', 'thurifer_down',
        'glass_seen', 'glass_tomb', 'glass_struck', 'glass_answered', 'glass_broken']
SAID_ROOMS = ('tomb_1', 'tomb_2', 'tomb_hi')            # ("tomb_seen_<map>_<room>": every room of the king's tomb has had its say)


def build(name='ch3'):
    flags, coins, vessels, keys_found, locks = [], ERRAND_SHEKELS, ERRAND_VESSELS, 0, 0
    counts = {k: 1 for k in SAID}

    def add(f):
        if f and f not in flags:
            flags.append(f)

    for f in STORY + ERRANDS:
        add(f)
    maps = []
    for path in sorted(glob.glob(os.path.join(RES, 'Maps', '*.json'))):
        m = os.path.basename(path)[:-5]
        if m in LATER:
            continue
        try:
            d = json.load(open(path))
        except Exception:
            continue
        if not isinstance(d, dict) or 'objects' not in d:
            continue
        maps.append(m)
        add('seen_' + m)
        for o in d.get('objects', []):
            k, i, text = o.get('kind'), o.get('id'), o.get('text')
            if o.get('need') or i in LATER_IDS:
                continue                                # (there, or not, because of something a later chapter does)
            if k in ('chest', 'bigchest') and i:
                add('chest_' + i)
                what = text or ('shield' if k == 'bigchest' else 'shekels:10')
                if what.startswith('shekels:'):
                    coins += int(what[8:])
                elif what == 'vessel':
                    vessels += 1
                elif what == 'key':
                    keys_found += 1
                elif what in GIVES:
                    add(GIVES[what])
                else:
                    raise SystemExit(f'{m}: chest {i} holds "{what}", which this does not know how to give')
            elif k in ('lockdoor', 'bigdoor', 'dreamlock', 'crack') and i:
                if 'door_' + i not in flags and k == 'lockdoor':
                    locks += 1
                add('door_' + i)
            elif k in ('bars', 'hatch') and text:
                for cond in text.split(';'):
                    key, _, arg = cond.partition(':')
                    if arg in LATER_IDS:
                        continue
                    if key in ('plate', 'gong', 'disc', 'on'):
                        add('on_' + arg)
                    elif key == 'lit':
                        for a in arg.split(','):
                            add('on_' + a)
                    elif key == 'clear':
                        add(f'clear_{m}_{arg}')
                    elif key == 'flag':
                        add(arg)
                    else:
                        raise SystemExit(f'{m}: {k} {i} waits on "{cond}", which this does not know how to satisfy')
                if k == 'hatch' and i:
                    add('open_' + i)
            elif k in ('latch', 'plate', 'disc', 'plankgap', 'bluelamp', 'scale', 'rope', 'bridgeup') and i:
                add('on_' + i)
            elif k == 'gong' and i and 'toggle' not in (o.get('who') or ''):
                add('on_' + i)
            elif k == 'roots' and i:
                add('cut_' + i)
            elif k == 'standard' and i:
                add(i)                                  # (the barrow's two standards: hauled down)
        for mk in d.get('markers', []):
            # (an enemy whose marker begins "once" is not seen again once it is dead)
            if mk.get('kind') == 'enemy' and mk.get('id') and not mk.get('need') and (mk.get('who') in GONE or (mk.get('text') or '').startswith('once')):
                add('dead_' + mk['id'])
            elif mk.get('kind') == 'room' and m in SAID_ROOMS and mk.get('id'):
                counts[f'tomb_seen_{m}_{mk["id"]}'] = 1
    add('debt_paid')
    data = {
        'map': 'zig_3', 'spawn': 'south',
        'coins': min(coins, 999), 'keys': max(0, keys_found - locks),      # (the purse's counter stops at 999)
        'maxHp': 6 + (2 if 'item_lamp' in flags else 0) + 2 * vessels,
        'flags': flags, 'countKeys': ['vessels'] + list(counts), 'countVals': [vessels] + list(counts.values()),
        'playTime': 0.0, 'item': 'wakefire',
    }
    out = os.path.join(RES, 'Journeys')
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name + '.json'), 'w') as f:
        json.dump(data, f, indent=1)
    items = sorted(x for x in flags if x.startswith('item_'))
    dead = sum(1 for x in flags if x.startswith('dead_'))
    print(f'{name}: {len(flags)} flags and {len(counts)} things said, over {len(maps)} maps; {coins} shekels, {vessels} vessels (life {data["maxHp"]}), '
          f'keys {keys_found} found and {locks} locks, {data["keys"]} left; {dead} dead for good')
    print('  items:', ' '.join(items), '| bigkey' if 'bigkey' in flags else '', '| ghostkey' if 'ghostkey' in flags else '')
    return data


if __name__ == '__main__':
    build()
