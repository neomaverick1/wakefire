// A Holdfast throws itself at where a thing is going, and that is not always somewhere it could lie. From every place below the
// wreck's decks where one could be lying it is sent after a man running each way there is, near and far, and where it means to
// come down is looked at each time: never in a wall, never on water that is there. The ones asked for the water are counted, so
// that a day when nobody asks for the water is not a pass. Then one is let go at it, in the game's own time.   -wfScene holdfast
using System.Collections;
using System.Linq;
using System.Reflection;
using UnityEngine;

namespace Wakefire
{
    public static class HoldfastTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["holdfast"] = Run;

        const BindingFlags Own = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;

        static bool CannotLie(Holdfast h, Vector2 q) => Solids.PitAt(q) || Solids.Overlaps(new Rect(q - h.half, h.half * 2), q, h);

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            foreach (var f in new[] { "ch2", "chapter_done", "chapter2_done", "ch3", "sea_awake", "sky_fog", "on_harbour_fire", "harbour_fire_lit", "fire_seen",
                                      "item_shield", "item_pocket", "dead_pr_bower", "item_anchor", "on_pr_brow" }) Story.Set(f);
            Story.SetCount("pr_bower_x", 1300); Story.SetCount("pr_bower_y", -750); Story.SetCount("pr_bower_turns", 1212);
            Story.I.ApplyItems();
            Game.I.EnterMap("prompt", "kerb");
            Fade.Set(0);
            yield return new WaitForSeconds(0.6f);
            Story.Abort();
            var p = Player.I;
            p.SetState(Player.State.Free, "idle");
            yield return SeaTest.Scene(0.4f);

            // (she puts her creatures out a room at a time, as he walks in, and keeps them in the room he is in; here every Holdfast
            // aboard is wanted at once, each on its own mark, so not a frame goes by between putting them out and asking them)
            foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);
            yield return null;

            var aim = typeof(Holdfast).GetMethod("Aim", Own);
            var after = typeof(Holdfast).GetField("after", Own);
            var vel = typeof(Player).GetField("vel", Own);
            Check("the test can reach what it looks at", aim != null && after != null && vel != null);
            if (aim == null || after == null || vel == null) { t.Note("HOLDFAST FAILED: 1"); yield break; }

            // It gets about: every throw leaves it lying somewhere else. So one is laid in every place it could lie, a tile apart, in
            // each room that keeps any for a waking man (the ones on the bottom of the great hold are only there for a dreamer, and
            // for him the bottom is dry), and asked from there where it would go after a man running every way there is.
            var marks = Map.Current.data.markers.Where(mk => mk.kind == "enemy" && mk.who == "holdfast").ToList();
            var dry = marks.Where(mk => !Player.OverPit(Map.ToWorld(mk.x, mk.y))).ToList();
            var rooms = dry.Select(mk => Rooms.Of(Map.ToWorld(mk.x, mk.y))).Where(r => r != null).Distinct().ToList();
            Check($"{marks.Count} Holdfasts aboard, {dry.Count} of them there for a waking man, in {rooms.Count} of her rooms", dry.Count >= 3 && rooms.Count >= 1);
            if (dry.Count == 0) { t.Note("HOLDFAST FAILED: 1"); yield break; }
            // (not a frame goes by between laying it down and the last question: a room keeps what lives in it inside its own walls)
            Enemy.Frozen = true;
            var h = Holdfast.Spawn(Map.ToWorld(dry[0].x, dry[0].y));
            int places = 0, throws = 0, sea = 0, wall = 0, wrong = 0, still = 0;
            string first = "";
            bool found = false; Vector2 spot = default, way = default;
            foreach (var r in rooms)
                for (float x = r.Floor.xMin; x <= r.Floor.xMax; x += 1f)
                    for (float y = r.Floor.yMin; y <= r.Floor.yMax; y += 1f)
                    {
                        var at = new Vector2(x, y);
                        if (CannotLie(h, at)) continue;
                        places++;
                        for (int k = 0; k < 16; k++)
                            foreach (float far in new[] { 1.0f, 2.2f })
                            {
                                float a = k * Mathf.PI / 8f;
                                var dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                                h.pos = at;
                                p.pos = at + dir * far;
                                vel.SetValue(p, dir * 5.5f);
                                after.SetValue(h, p);
                                // where it would come down if it did not look: straight at where he will be, as far as it can throw itself
                                var blind = at + dir * Mathf.Min(far + 5.5f * 0.34f, Holdfast.Throw);
                                var q = (Vector2)aim.Invoke(h, new object[] { p });
                                throws++;
                                if (Solids.PitAt(blind))
                                {
                                    sea++;
                                    // (one for the end: he can run past it towards the water on dry boards)
                                    if (!found && far < 1.5f && !new[] { -0.8f, -0.4f, 0.3f, 0.6f, 0.9f, 1.2f }.Any(s => CannotLie(h, at + dir * s))) { found = true; spot = at; way = dir; }
                                }
                                else if (CannotLie(h, blind)) wall++;
                                if ((q - at).sqrMagnitude < 0.0001f) still++;                 // (nowhere on the way it could lie: it stays where it is)
                                else if (CannotLie(h, q)) { wrong++; if (first == "") first = $" (first: from {at.x * 16:0},{-at.y * 16:0} to {q.x * 16:0},{-q.y * 16:0})"; }
                            }
                    }
            vel.SetValue(p, Vector2.zero);
            after.SetValue(h, null);
            Object.Destroy(h.gameObject);
            Enemy.Frozen = false;
            Check($"{throws} throws from {places} places: {sea} would have come down on the water and {wall} in a wall, had it not looked", sea >= 10 && wall >= 10);
            Check($"and not one of them means to: {wrong} would{first}; {still} stay where they are", wrong == 0);

            // one of them, asked for the water, let go in the game's own time: he is stood beside it first, so that its room has been
            // walked into and is done with it, and then it alone is laid there
            if (found)
            {
                p.health.invulnerable = 999;
                yield return SeaTest.Put((spot.x - way.x * 0.8f) * 16f, -(spot.y - way.y * 0.8f) * 16f, Facing.Down);
                foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);
                yield return null;
                var one = Holdfast.Spawn(spot);
                yield return null;
                float w = 0, lap = 1f; bool flew = false;
                var came = spot;
                while (w < 9f && one && !(flew && !one.InAir))
                {
                    // (he runs past it, out towards the water, over and over, until it has thrown itself and come down)
                    if (lap > 0.55f) { lap = 0; p.SetState(Player.State.Free, "idle"); p.pos = spot - way * 0.8f; }
                    Controls.Fake = way;
                    if (one.InAir) flew = true;
                    came = one.pos;
                    w += Time.deltaTime; lap += Time.deltaTime;
                    yield return null;
                }
                Controls.Fake = null;
                Check($"let go from {spot.x * 16:0},{-spot.y * 16:0} at a man running for the water it flies ({flew}), and comes down where it can lie, {came.x * 16:0},{-came.y * 16:0}", flew && one && !Solids.PitAt(one.pos));
                yield return t.Shot("h0-down-again", 0.1f);
            }
            else Check("one of them lies where a man can run past it to the water", false);
            t.Note(bad == 0 ? "holdfast: all ok" : $"HOLDFAST FAILED: {bad}");
        }
    }
}
