// The crabs and the jackals, where they have always been: -wfScene wild goes to each of their places (the sea
// cliffs, the cellar under the Seven Jars, the olive terraces, the crypt under the old shrine), counts them, sees
// that each one was put down on its own spot and on free floor, and that each kind still comes for a man who
// stands near it. Whatever else lives in those places is left out of the last part, so that what is measured is
// the crab or the jackal and nothing beside it. Then who is out on the cliffs and the terraces by night (the
// Dragnets and the Wicks beside them) and in the Dawn Horn's morning (the crabs and the jackals alone).
using System.Collections;
using System.Linq;
using UnityEngine;

namespace Wakefire
{
    public static class WildTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["wild"] = Run;

        static int bad;
        static AutoTest T;
        static void Check(string what, bool ok) { T.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }

        static IEnumerator Enter(string map, string spawn)
        {
            Game.I.EnterMap(map, spawn);
            Story.Abort();
            Fade.Set(0);
            var p = Player.I;
            p.SetState(Player.State.Free, "idle");
            p.health.hp = p.health.max;
            yield return null; yield return null;
        }

        static bool Free(Vector2 at, Vector2 half) => !Solids.Overlaps(new Rect(at - half, half * 2), at);
        static bool Inside(Rect r, Vector2 at, float margin) => at.x > r.xMin + margin && at.x < r.xMax - margin && at.y > r.yMin + margin && at.y < r.yMax - margin;

        /// <summary>The ones of a kind that are alive now: exactly that kind, not something built on it.</summary>
        static System.Collections.Generic.List<Enemy> Live<K>() where K : Enemy => Enemy.All.Where(e => e && e.GetType() == typeof(K)).ToList();

        /// <summary>Counts a kind in the place he is in: as many as the map puts there (and as many as there have always
        /// been), each on its own spot, none of them put down in something solid. <paramref name="room"/> narrows the
        /// map's spots to one room of a place that is laid out a room at a time.</summary>
        static void Counted<K>(string place, string who, int want, string room = null) where K : Enemy
        {
            var spots = Map.Current.data.markers.Where(m => m.kind == "enemy" && m.who == who).Select(m => Map.ToWorld(m.x, m.y)).ToList();
            if (room != null) { var r = Rooms.I.Find(room).rect; spots = spots.Where(s => r.Contains(s)).ToList(); }
            var live = Live<K>();
            int onSpot = spots.Count(s => live.Any(e => Vector2.Distance(e.home, s) < 0.05f));
            int stuck = live.Count(e => !Free(e.pos, e.half));
            Check($"{place}: {live.Count} {who}s (there have always been {want}; the map has {spots.Count} spots for them), each on its own spot ({onSpot}), none put down in something solid ({stuck})",
                  live.Count == want && spots.Count == want && onSpot == want && stuck == 0);
        }

        /// <summary>One of a kind, a man a little way off it on free floor with nothing between them, and everything else
        /// in the place taken away for the moment. It is given a few seconds to come for him.</summary>
        static IEnumerator Comes<K>(string what, string shot, float off) where K : Enemy
        {
            var p = Player.I;
            // (in a place laid out a room at a time he has to stand in the creature's own room: a step into the next one
            // puts this one away, and the creature with it)
            var room = Rooms.I != null ? Rooms.I.current : null;
            Enemy e = null; Vector2 spot = default; bool found = false;
            bool any = false, anyInRoom = true;         // (the first free spot of all, whichever room it is in: said in the line below)
            foreach (var c in Live<K>())
            {
                for (int i = 0; i < 16 && !found; i++)
                {
                    float a = i * Mathf.PI / 8f;
                    var dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                    var at = c.pos + dir * off;
                    if (!Free(at, p.half)) continue;
                    bool clear = true;
                    for (float s = 0.25f; s < off && clear; s += 0.25f) clear = Free(c.pos + dir * s, c.half);
                    if (!clear) continue;
                    bool inRoom = room == null || Inside(room.rect, at, 0.6f);
                    if (!any) { any = true; anyInRoom = inRoom; }
                    if (inRoom) { e = c; spot = at; found = true; }
                }
                if (found) break;
            }
            Check($"{what}: one of them has free floor {off:0.0} tiles off it, in its own room, with nothing in between (the first free spot of all was in its room: {anyInRoom})", found);
            if (!found) yield break;
            float put = Vector2.Distance(e.pos, spot);
            p.pos = spot; p.SetState(Player.State.Free, "idle"); p.Face(Vector2.Dot(e.pos - spot, Vector2.right) > 0 ? Facing.Right : Facing.Left);
            yield return T.Shot(shot, 0.2f);
            foreach (var x in Enemy.All.ToArray()) if (x && x != e) Object.Destroy(x.gameObject);
            yield return null;
            if (!e) { Check($"{what}: it is still there to be met", false); yield break; }
            p.pos = spot; p.SetState(Player.State.Free, "idle"); p.health.hp = p.health.max; p.health.invulnerable = 0;
            float best = Vector2.Distance(e.pos, p.pos); int hp0 = p.health.hp; bool struck = false;
            for (float w = 0; w < 20f && e && best > 1.2f && !struck; w += Time.deltaTime)
            {
                if (Story.I && Story.I.Running) Story.Abort();       // (a room that has something to say on his arrival would hold every creature still while it said it)
                if (p.state == Player.State.Free) p.pos = spot;      // (he stands his ground: it is the creature that has to do the walking)
                best = Mathf.Min(best, Vector2.Distance(e.pos, p.pos));
                struck = p.health.hp < hp0;
                yield return null;
            }
            Check($"{what} comes for a man put down {put:0.0} tiles off it (nearest it came {best:0.0}; it struck him: {struck}; it is still there: {(bool)e})", best <= 1.2f || struck);
            p.health.hp = p.health.max; p.health.invulnerable = 0;
            p.SetState(Player.State.Free, "idle");
        }

        static IEnumerator Run(AutoTest t)
        {
            T = t; bad = 0;
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();

            // ---- the sea cliffs: five on the beach, three in the cove
            yield return Enter("cliffs", "west");
            Counted<Crab>("the sea cliffs", "crab", 8);
            Check($"by night the Dragnets are on the beach with them ({Live<Dragnet>().Count}; day: {Sky.Day})", !Sky.Day && Live<Dragnet>().Count == 3);
            yield return Comes<Crab>("a brine crab", "w1-crabs-on-the-sea-cliffs", 2.4f);

            // ---- the olive terraces
            yield return Enter("terraces", "east");
            Counted<Jackal>("the olive terraces", "jackal", 7);
            Check($"by night the Wicks are on the terraces with them ({Live<Wick>().Count}; day: {Sky.Day})", !Sky.Day && Live<Wick>().Count == 5);
            yield return Comes<Jackal>("a jackal of the terraces", "w2-jackals-on-the-olive-terraces", 3.2f);

            // ---- the cellar under the Seven Jars
            yield return Enter("lowtown_in", "beer_cellar_top");
            var cellar = Map.Current.data.markers.Where(m => m.kind == "enemy" && m.who == "crab").Select(m => Map.ToWorld(m.x, m.y)).FirstOrDefault();
            // (the room is laid out, counted and he is stood in it all in one frame: left where he came in for even a frame he
            // is in another room than the one laid out, and the rooms slide back to him and put this one away)
            Rooms.I.Jump(cellar);
            Check($"under the Seven Jars is where the map keeps its two ({Rooms.I.current?.id})", Rooms.I.current != null && Rooms.I.current.id == "beer_cellar");
            Counted<Crab>("the cellar under the Seven Jars", "crab", 2, "beer_cellar");
            yield return Comes<Crab>("a crab in the cellar", "w3-crabs-under-the-seven-jars", 2.0f);

            // ---- the crypt under the old shrine, a room at a time
            int all = 0;
            foreach (var (room, want) in new[] { ("beds", 5), ("larder", 2), ("run", 2), ("lamps", 2) })
            {
                yield return Enter("crypt", "south");
                var r = Rooms.I.Find(room);
                var first = Map.Current.data.markers.Where(m => m.kind == "enemy" && m.who == "jackal").Select(m => Map.ToWorld(m.x, m.y)).FirstOrDefault(s => r != null && r.rect.Contains(s));
                Check($"the crypt has a room called {room} with jackals' spots in it", r != null && first != default);
                if (r == null || first == default) continue;
                if (room == "beds")
                {
                    // (a note, not a check: what this scene did wrong the first two times it was run. The room laid out and
                    // the man left standing in the room he came in by.)
                    Rooms.I.Jump(first);
                    int n0 = Live<Jackal>().Count; bool slid = false; float took = 0;
                    for (; took < 4f && Live<Jackal>().Count == n0; took += Time.deltaTime) { slid |= Rooms.Sliding; yield return null; }
                    T.Note($"(left standing in the room he came in by after the room was laid out: the rooms slid back to him: {slid}; the {n0} jackals of beds were put away after {took:0.0} s, {Live<Jackal>().Count} left)");
                    yield return Enter("crypt", "south");
                }
                Rooms.I.Jump(first);
                Counted<Jackal>($"the crypt, {room}", "jackal", want, room);
                all += Live<Jackal>().Count;
                yield return Comes<Jackal>($"a jackal of the crypt ({room})", $"w4-jackals-in-the-crypt-{room}", 2.6f);
            }
            Check($"that is eleven jackals under the shrine ({all})", all == 11);

            // ---- by day: the Dawn Horn's morning. What walks only at night stays at home; a crab and a jackal keep no hours.
            Story.Set("item_horn"); Story.Set("chapter_done"); Story.Set("chapter2_done");
            yield return Enter("terraces", "east");
            foreach (var x in Enemy.All.ToArray()) if (x) Object.Destroy(x.gameObject);      // (nothing is to knock the horn out of his hands)
            yield return null;
            Items.Choose("horn");
            Player.I.SetState(Player.State.Free, "idle");
            Controls.FakePress = Controls.Item;
            for (float w = 0; w < 30f && !Sky.Day; w += Time.deltaTime) yield return null;
            for (float w = 0; w < 30f && (w < 1.5f || (Story.I && Story.I.Running) || Game.Busy); w += Time.deltaTime) yield return null;
            Check($"he blows the Dawn Horn on the terraces and it is morning ({Sky.Day})", Sky.Day);
            yield return Enter("cliffs", "west");
            Check($"by day the sea cliffs have their crabs ({Live<Crab>().Count}) and no Dragnet ({Live<Dragnet>().Count}; day: {Sky.Day})", Sky.Day && Live<Crab>().Count == 8 && Live<Dragnet>().Count == 0);
            yield return T.Shot("w5-the-sea-cliffs-by-day", 0.5f);
            yield return Enter("terraces", "east");
            Check($"by day the olive terraces have their jackals ({Live<Jackal>().Count}) and no Wick ({Live<Wick>().Count}; day: {Sky.Day})", Sky.Day && Live<Jackal>().Count == 7 && Live<Wick>().Count == 0);
            yield return T.Shot("w6-the-olive-terraces-by-day", 0.5f);

            t.Note(bad == 0 ? "wild: all ok" : $"WILD FAILED: {bad}");
        }
    }
}
