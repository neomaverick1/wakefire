// The Prompt of Dilmun, and the Sleeper's Anchor:  -wfScene prompt
//   in by the hole in her quarter, asleep, from the bottom of the harbour; dry on her barley awake, and over the sea in her
//   not; a Holdfast on his ankle and a blade to knock it off; the Best Bower led round her two bitts until it is made fast;
//   the master's chest; the anchor set down, slept, woken back at it, taken up, and thrown on a great jar; the jars all held;
//   the stove-in rail refused, then taken with the anchor down; the brow fetched out of a dream and laid; off her on to the
//   mole; and the three places in the harbour that only the anchor opens (the scour hole, the king's plate, the drifting
//   hatch board), the first of them woken out of into another place entirely.
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Wakefire
{
    public static class PromptTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() { AutoTest.Scenes["prompt"] = Run; AutoTest.Scenes["brow"] = BrowBack; }

        static Vector2 At() => SeaTest.At();
        static bool In(string map, string spawn) => Game.I.CurrentMap == map && Game.I.CurrentSpawn == spawn;
        /// <summary>A place, as the map counts it, from one in the world.</summary>
        static Vector2 Px(Vector2 world) => new Vector2(world.x * 16f, -world.y * 16f);
        static float Tiles(Vector2 a, Vector2 b) => Vector2.Distance(a, b) / 16f;

        static IEnumerator Press(UnityEngine.InputSystem.InputAction a, float settle = 0.6f)
        {
            // (a button pressed while somebody is talking only moves the talk on: let the words be said first, as a player would)
            for (float w = 0; w < 15f && (Game.Busy || (Story.I && Story.I.Running)); w += Time.deltaTime) yield return null;
            Controls.FakePress = a;
            yield return new WaitForSeconds(0.4f);
            yield return SeaTest.Scene(settle);
        }

        static T First<T>() where T : Enemy
        {
            foreach (var e in Enemy.All) if (e is T x && x) return x;
            return null;
        }

        /// <summary>Lead the Best Bower: stand at each place in turn until it has come within two tiles (or three seconds
        /// have gone), round and round, until `done` holds or the time is up.</summary>
        static IEnumerator Lead(Bower b, Vector2[] route, System.Func<bool> done, float limit)
        {
            float clock = 0;
            for (int lap = 0; clock < limit && !done(); lap++)
                foreach (var wp in route)
                {
                    if (done() || clock >= limit || !b) yield break;
                    yield return SeaTest.Put(wp.x, wp.y, Facing.Down);
                    for (float w = 0; w < 3f && clock < limit; w += Time.deltaTime, clock += Time.deltaTime)
                    {
                        if (!b || done() || Tiles(Px(b.pos), At()) < 2.0f) break;
                        yield return null;
                    }
                    yield return SeaTest.Scene(0.05f);
                }
        }

        /// <summary>What a walk past the Holdfasts came to.</summary>
        class Past { public float nearest = 99f, walked, seconds, fastest; public bool woke, guarded = true; public string why = "none woke"; }

        /// <summary>How many sets of bars the place has by that name, and how many of them are down.</summary>
        static (int all, int down) Bars(string id)
        {
            int all = 0, down = 0;
            foreach (var pr in Map.Current.props) if (pr && pr.data.id == id && pr.Kind == "bars") { all++; if (pr.sr.enabled) down++; }
            return (all, down);
        }

        /// <summary>Asleep, from her afterdeck, straight at the door of the master's cabin, for so long or until he is well inside.</summary>
        static IEnumerator AtCabinDoor(float seconds)
        {
            var p = Player.I;
            yield return HarbourTest.PutIn(208, 648, Facing.Down);
            for (float w = 0; w < 15f && (Game.Busy || (Story.I && Story.I.Running)); w += Time.deltaTime) yield return null;
            for (float w = 0; w < seconds && At().y < 746; w += Time.deltaTime)
            {
                Controls.Fake = p.state == Player.State.Free ? Vector2.down : Vector2.zero;
                yield return null;
            }
            Controls.Fake = Vector2.zero;
            yield return SeaTest.Scene(0.6f);
        }

        /// <summary>Walk him `dir` at `stick` of a full push, shield up or not, for `seconds`, with the picture running unevenly
        /// the way a phone's can (every other frame twice as long): how near he came to a Holdfast, and whether one woke.</summary>
        static IEnumerator WalkPast(Vector2 dir, float stick, bool shield, float seconds, Past r)
        {
            var p = Player.I;
            if (shield)
            {
                Controls.FakeHold = Controls.Interact; Controls.FakePress = Controls.Interact;
                yield return new WaitForSeconds(0.3f);
            }
            var from = p.pos;
            float w = 0;
            for (; w < seconds; w += Time.deltaTime)
            {
                Time.captureDeltaTime = (Time.frameCount & 1) == 0 ? 1f / 60f : 1f / 30f;
                Controls.Fake = p.state == Player.State.Free || p.state == Player.State.Guard ? dir * stick : Vector2.zero;
                if (shield && !p.Guarding) r.guarded = false;
                foreach (var e in Enemy.All)
                    if (e is Holdfast h && h)
                    {
                        r.nearest = Mathf.Min(r.nearest, Vector2.Distance(h.pos, p.pos));
                        if (h.s != Holdfast.S.Lie && !r.woke) { r.woke = true; r.why = $"one was {h.s} at {Vector2.Distance(h.pos, p.pos):0.0} tiles; he was {p.state}, his step {p.Moved.magnitude:0.00}"; }
                    }
                r.fastest = Mathf.Max(r.fastest, p.Moved.magnitude);
                if (r.woke || Holdfast.On(p) > 0) { r.woke = true; break; }
                yield return null;
            }
            Time.captureDeltaTime = 0;
            Controls.Fake = Vector2.zero;
            r.walked = Vector2.Distance(from, p.pos);
            r.seconds = w;
            Controls.FakeHold = null;
            yield return new WaitForSeconds(0.3f);
        }

        /// <summary>The brow from both ends in both worlds, and the edges of the quays (a short scene of its own). Awake, the
        /// kerb of a quay is ground like any other: it is only for a dreamer that the sea has gone from under it and left a drop.</summary>
        static IEnumerator BrowBack(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            foreach (var f in new[] { "item_oil", "item_pocket", "item_shield", "item_anchor", "chapter_done", "chapter2_done", "item_horn", "ch2", "ch3", "sea_awake", "on_sea_gate",
                                      "on_harbour_fire", "harbour_fire_lit", "fire_seen", "dead_pr_bower", "on_pr_brow" }) Story.Set(f);
            Sky.Set("fog", true);
            Story.I.ApplyItems();
            var p = Player.I;
            IEnumerator Go(Vector2 dir, float seconds, System.Func<bool> until)
            {
                for (float w = 0; w < seconds && !until(); w += Time.deltaTime)
                {
                    Controls.Fake = p.state == Player.State.Free ? dir : Vector2.zero;
                    yield return null;
                }
                Controls.Fake = Vector2.zero;
                yield return SeaTest.Scene(0.8f);
            }
            IEnumerator Still(float seconds, System.Action<float> moved)
            {
                var a0 = At();
                yield return new WaitForSeconds(seconds);
                moved(Vector2.Distance(a0, At()));
            }

            // ---- awake, in every edge that only a dreamer has, wherever a waking man can stand in it: he stands still
            foreach (var place in new[] { "harbour", "lowtown" })
            {
                yield return SeaTest.Enter(place, null);
                yield return SeaTest.Scene(0.4f);
                int edges = 0, stood = 0; float worst = 0; string where = "";
                foreach (var s in Solids.All.ToArray())
                {
                    if (!s.low || !s.enabled || s.layer != WorldLayer.Dream) continue;
                    edges++;
                    // (three places along it, if a waking man can stand there at all)
                    for (int k = 1; k <= 3; k++)
                    {
                        Vector2 q = default; bool found = false;
                        // (anywhere his feet are in the strip: across its depth as well as along it)
                        for (int i = 0; i < 60 && !found; i++)
                            for (int j = 0; j < 7 && !found; j++)
                            {
                                float fx = (k / 4f + i / 61f) % 1f;
                                q = new Vector2(Mathf.Lerp(s.r.xMin + 0.4f, s.r.xMax - 0.4f, fx), Mathf.Lerp(s.r.yMin - p.half.y * 0.8f, s.r.yMax + p.half.y * 0.8f, j / 6f));
                                var feet = new Rect(q - p.half, p.half * 2);
                                found = feet.Overlaps(s.r) && !Solids.Overlaps(feet, q, p) && !Player.OverPit(q);
                            }
                        if (!found) continue;
                        p.pos = q; p.SetState(Player.State.Free, "idle");
                        yield return null;
                        float d = 0;
                        yield return Still(0.4f, m => d = m);
                        stood++;
                        if (d > worst) { worst = d; where = $"{Px(q).x:0},{Px(q).y:0}"; }
                    }
                }
                Check($"{place}: awake, standing in the edges that only a dreamer has, he is not moved ({edges} such edges, stood in them {stood} times, moved at most {worst:0.0} px{(worst > 0 ? " at " + where : "")}; asleep {Dream.I.Dreaming})",
                      edges >= 2 && stood >= 4 && worst < 1.5f && !Dream.I.Dreaming);
            }

            // ---- and nodding off there: asleep he is standing in the edge of a drop, which nothing should be. He is set on the
            //      nearest ground at once (a step back from the water), and then he stands: he is not carried along the kerb
            foreach (var (x, y, name) in new[] { (300f, 294f, "the quay"), (300f, 648f, "the mole") })
            {
                yield return SeaTest.Enter("harbour", "quay");
                yield return SeaTest.Put(x, y, Facing.Down);
                float awake = 0; yield return Still(0.4f, m => awake = m);
                var kerb = At();
                yield return SeaTest.Sleep(true);
                // (the first time he falls asleep in the harbour he is told that the harbour is not there, and nobody is shoved anywhere
                //  in the middle of being told something: the step back comes in the first frame he is free to take it)
                yield return new WaitForSeconds(0.6f);
                var me = Player.I;
                var set = At(); float then = 0; yield return Still(1.0f, m => then = m);
                bool inEdge = Solids.InEdge(new Rect(me.pos - me.half, me.half * 2), me.pos);
                Check($"nodding off on the very edge of {name}: asleep he is set {Vector2.Distance(kerb, set):0.0} px off it and then stands (moved {then:0.0} px in the next second; still in an edge: {inEdge}; awake before it {awake:0.0} px; asleep {Dream.I.Dreaming})",
                      awake < 1.5f && Vector2.Distance(kerb, set) > 1f && Vector2.Distance(kerb, set) < 24f && then < 1.5f && !inEdge && Dream.I.Dreaming);
                yield return SeaTest.Sleep(false);
            }

            // ---- off her and back aboard, awake
            yield return SeaTest.Enter("prompt", "kerb");
            yield return SeaTest.Scene(0.5f);
            yield return Go(Vector2.right, 4f, () => Game.I.CurrentMap != "prompt");
            float slid = 0;
            yield return Still(0.5f, m => slid = m);
            Check($"awake, over the brow, he comes off her on to the mole and stays where he steps off ({Game.I.CurrentMap}/{Game.I.CurrentSpawn}; at {At().x:0},{At().y:0}; moved {slid:0.0} px in half a second standing)",
                  In("harbour", "mole_brow") && slid < 1.5f);
            yield return t.Shot("b0-on-the-mole-by-the-brow", 0.3f);
            // (along the kerb from the east, as a man walks back to her: down on to the kerb, then west)
            yield return SeaTest.Put(560, 650, Facing.Left);
            yield return Go(Vector2.left, 4f, () => Game.I.CurrentMap != "harbour");
            Check($"back along the kerb, the brow takes him aboard ({Game.I.CurrentMap}/{Game.I.CurrentSpawn}; at {At().x:0},{At().y:0})", In("prompt", "kerb"));
            yield return t.Shot("b1-back-aboard", 0.3f);
            // (and from the top of the mole, straight at the head of the brow)
            yield return SeaTest.Enter("harbour", "mole_brow");
            yield return SeaTest.Put(498, 624, Facing.Down);
            yield return Go(Vector2.down, 4f, () => Game.I.CurrentMap != "harbour");
            Check($"and from the top of the mole, straight at the head of it ({Game.I.CurrentMap}/{Game.I.CurrentSpawn}; at {At().x:0},{At().y:0})", In("prompt", "kerb"));
            // (the mole itself is not the brow: walking its length past the head of the brow leaves him on the mole)
            yield return SeaTest.Enter("harbour", "mole_brow");
            yield return SeaTest.Put(560, 630, Facing.Left);
            yield return Go(Vector2.left, 1.4f, () => Game.I.CurrentMap != "harbour");
            Check($"walking the length of the mole past the head of the brow leaves him on the mole ({Game.I.CurrentMap}; at {At().x:0},{At().y:0})", Game.I.CurrentMap == "harbour" && At().x < 480);

            // ---- and asleep: off her, standing where he steps off, and back aboard from the top of the mole
            yield return SeaTest.Enter("prompt", "kerb");
            yield return SeaTest.Sleep(true);
            yield return Go(Vector2.right, 4f, () => Game.I.CurrentMap != "prompt");
            slid = 0;
            yield return Still(0.5f, m => slid = m);
            Check($"asleep, over the brow, the same ({Game.I.CurrentMap}/{Game.I.CurrentSpawn}; at {At().x:0},{At().y:0}; moved {slid:0.0} px; asleep {Dream.I.Dreaming})",
                  In("harbour", "mole_brow") && slid < 1.5f && Dream.I.Dreaming);
            yield return SeaTest.Put(498, 624, Facing.Down);
            yield return Go(Vector2.down, 4f, () => Game.I.CurrentMap != "harbour");
            Check($"and asleep, from the top of the mole at the head of the brow, aboard ({Game.I.CurrentMap}/{Game.I.CurrentSpawn}; asleep {Dream.I.Dreaming})", In("prompt", "kerb"));
            yield return SeaTest.Sleep(false);

            // ---- with no brow laid there is no way aboard there, awake or asleep
            Story.Clear("on_pr_brow");
            yield return SeaTest.Enter("harbour", "mole_brow");
            yield return SeaTest.Put(498, 624, Facing.Down);
            yield return Go(Vector2.down, 1.5f, () => Game.I.CurrentMap != "harbour");
            Check($"with no brow laid, the same walk goes nowhere ({Game.I.CurrentMap}; at {At().x:0},{At().y:0})", Game.I.CurrentMap == "harbour");

            // ---- aboard: every ladder and hatch, walked into from where a man comes out of its pair, takes him to its other end
            Story.Set("on_pr_brow");
            yield return SeaTest.Enter("prompt", "fore_scuttle");
            {
                var md = Map.Current.data;
                var warps = System.Array.FindAll(md.markers, m => m.kind == "warp");
                var spawns = System.Array.FindAll(md.markers, m => m.kind == "spawn");
                int good = 0; var said = new System.Text.StringBuilder();
                foreach (var wp in warps)
                {
                    var c = new Vector2(wp.x + wp.w / 2f, wp.y + wp.h / 2f);
                    MarkerJson near = null, target = null;
                    foreach (var sp in spawns)
                    {
                        if (sp.who == wp.text) target = sp;
                        if (near == null || Vector2.Distance(new Vector2(sp.x, sp.y), c) < Vector2.Distance(new Vector2(near.x, near.y), c)) near = sp;
                    }
                    bool ok = false; float left = -1, off = -1;
                    if (near != null && target != null)
                    {
                        yield return HarbourTest.PutIn(near.x, near.y, Facing.Up);
                        yield return SeaTest.Scene(0.3f);
                        off = Vector2.Distance(At(), new Vector2(near.x, near.y));         // (he has to be standing where a man comes out, or the walk proves nothing)
                        var dir = new Vector2(c.x - near.x, -(c.y - near.y)).normalized;       // (pixels run down the page; the world runs up)
                        var goal = new Vector2(target.x, target.y);
                        yield return Go(dir, 2.5f, () => Vector2.Distance(At(), goal) < 12f);
                        left = Vector2.Distance(At(), goal);
                        ok = left < 12f && off < 2f;
                    }
                    if (ok) good++;
                    said.Append($" {(near != null ? near.who : "?")}>{wp.text}:{(ok ? "ok" : $"NO, {left:0} px short, he is at {At().x:0},{At().y:0}, {p.state}, {Holdfast.On(p)} Holdfasts on him, and stood {off:0.0} px from the foot of it to begin with")}");
                }
                Check($"aboard, every ladder and hatch takes him to its other end ({good} of {warps.Length}:{said})", warps.Length == 6 && good == warps.Length);
            }

            t.Note(bad == 0 ? "brow: all ok" : $"brow: {bad} FAILED");
        }

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            foreach (var f in new[] { "item_oil", "item_pocket", "item_shield", "chapter_done", "chapter2_done", "item_horn", "ch2", "ch3", "sea_awake", "on_sea_gate",
                                      "on_harbour_fire", "harbour_fire_lit", "fire_seen" }) Story.Set(f);
            Sky.Set("fog", true);
            Story.I.ApplyItems();
            var p = Player.I;
            p.health.hp = p.health.max;

            // ================================================================== in, by the hole in her quarter
            yield return SeaTest.Enter("harbour", "wreck_breach");
            // awake there is no way into her (until her brow is laid): every way in from the harbour wants a dreamer, or the brow
            {
                int open = 0, ways = 0;
                foreach (var mk in Map.Current.data.markers)
                    if (mk.kind == "exit" && mk.id == "prompt")
                    {
                        ways++;
                        var c = Map.ToWorld(mk.x + mk.w / 2f, mk.y + mk.h / 2f);
                        if ((string.IsNullOrEmpty(mk.who) || Game.ExitOpen(mk.who, c)) && Map.Wanted(mk.need)) open++;
                    }
                Check($"awake, there is no way into her from the harbour ({open} of {ways} ways in open; asleep {Dream.I.Dreaming})", ways >= 2 && open == 0 && !Dream.I.Dreaming);
            }
            yield return SeaTest.Sleep(true);
            yield return SeaTest.Put(466, 768, Facing.Up);
            yield return t.Shot("p0-the-hole-in-her-quarter", 0.3f);
            yield return SeaTest.Walk(Vector2.up, 3f, () => Game.I.CurrentMap != "harbour" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            Check($"asleep, along the bottom and in through the hole in her side ({Game.I.CurrentMap}/{Game.I.CurrentSpawn}; asleep {Dream.I.Dreaming})", In("prompt", "breach") && Dream.I.Dreaming);
            yield return t.Shot("p1-inside-her-asleep", 0.3f);
            // asleep, aft along her: the master's cabin is barred until she is made fast (as the notes say)
            {
                yield return AtCabinDoor(2.5f);
                var (all0, down0) = Bars("pr_cabin");
                Check($"until her bower is made fast, the master's cabin is barred ({down0} of {all0} sets of bars down; walking at its door asleep he got to {At().x:0},{At().y:0})",
                      all0 >= 2 && down0 == all0 && At().y < 700 && At().y > 640);
                yield return HarbourTest.PutIn(512, 772, Facing.Down);
            }
            // dry on her barley, awake; over the sea in her, not
            yield return SeaTest.Put(512, 772, Facing.Down);
            int hp = p.health.hp;
            yield return SeaTest.Sleep(false);
            Check($"he wakes on the heap of barley, dry (life {hp} -> {p.health.hp}; asleep {Dream.I.Dreaming})", p.health.hp == hp && !Dream.I.Dreaming && Game.I.CurrentMap == "prompt");
            yield return t.Shot("p2-on-the-barley-awake", 0.3f);
            yield return SeaTest.Sleep(true);
            yield return SeaTest.Put(600, 820, Facing.Down);
            hp = p.health.hp;
            yield return SeaTest.Sleep(false);
            yield return SeaTest.Scene(1.5f);
            Check($"he wakes over the sea in her hold, and it has him: back to the last dry place, a flame the worse ({hp} -> {p.health.hp}, at {At().x:0},{At().y:0})",
                  p.health.hp == hp - 1 && Vector2.Distance(At(), new Vector2(600, 820)) > 20);
            p.health.hp = p.health.max;
            // the other heap of barley, and her plan in the chest on it (as the notes say)
            yield return SeaTest.Sleep(true);
            yield return SeaTest.Put(612, 680, Facing.Up);
            hp = p.health.hp;
            yield return SeaTest.Sleep(false);
            yield return SeaTest.Scene(0.8f);
            Check($"he wakes on the other heap of barley, dry (life {hp} -> {p.health.hp}; at {At().x:0},{At().y:0}; asleep {Dream.I.Dreaming})",
                  p.health.hp == hp && !Dream.I.Dreaming && Vector2.Distance(At(), new Vector2(612, 680)) < 6);
            {
                var mc = Map.Current.Find("pr_map");
                if (mc) { p.pos = mc.basePos + new Vector2(0, -0.7f); p.Face(Facing.Up); p.SetState(Player.State.Free, "idle"); yield return new WaitForSeconds(0.2f); yield return Press(Controls.Interact, 0.6f); }
                for (float w = 0; w < 15f && (Game.Busy || (Story.I && Story.I.Running)); w += Time.deltaTime) yield return null;
                Check($"in the chest on it, her plan, for the map in his pack ({(mc ? Story.Has("item_map_prompt").ToString() : "no chest")})", mc && Story.Has("item_map_prompt"));
            }

            // ================================================================== a Holdfast
            yield return HarbourTest.PutIn(560, 130, Facing.Right);
            // (one of them by itself for this: the one in the middle of the tier, with a clear run up to it and on past it)
            Holdfast hf = null;
            var mid = new Vector2(648, 150);
            foreach (var e in Enemy.All) if (e is Holdfast x && x && (!hf || Vector2.Distance(Px(x.pos), mid) < Vector2.Distance(Px(hf.pos), mid))) hf = x;
            int inTier = Enemy.All.Count(e => e is Holdfast x && x && Px(x.pos).y < 260);
            Check($"the cable tier has its three Holdfasts ({inTier})", hf && inTier == 3);
            if (hf)
            {
                foreach (var e in Enemy.All.ToArray()) if (e is Holdfast x && x != hf && Px(x.pos).y < 260) Object.Destroy(x.gameObject);
                yield return null;
                yield return SeaTest.Put(Px(hf.pos).x - 40, Px(hf.pos).y, Facing.Right);
                yield return SeaTest.Walk(Vector2.right, 2.5f, () => Holdfast.On(p) > 0, 0.1f);
                bool hooked = Holdfast.On(p) > 0;
                Check($"he runs by one, and it has him by the ankle ({Holdfast.On(p)})", hooked);
                yield return t.Shot("p3-a-holdfast-has-him", 0.2f);
                if (hooked)
                {
                    // (the first time, there are a few words about it: let them be said)
                    for (float w = 0; w < 15f && (Game.Busy || (Story.I && Story.I.Running)); w += Time.deltaTime) yield return null;
                    yield return SeaTest.Scene(0.2f);
                    var a0 = At();
                    yield return SeaTest.Walk(Vector2.right, 0.6f, null, 0f);
                    float with = Vector2.Distance(a0, At()) / 16f / 0.6f;
                    Check($"he drags it: about half his stride ({with:0.0} tiles a second; free he goes 5.4)", with > 0.25f * 5.4f && with < 0.6f * 5.4f);
                    var h = First<Holdfast>();
                    foreach (var e in Enemy.All) if (e is Holdfast x && x.s == Holdfast.S.Hold) h = x;
                    if (h) { var d = h.pos - p.pos; p.Face(Mathf.Abs(d.x) > Mathf.Abs(d.y) ? (d.x > 0 ? Facing.Right : Facing.Left) : (d.y > 0 ? Facing.Up : Facing.Down)); }
                    int on0 = Holdfast.On(p);
                    string lay = h ? $"{(h.pos - p.pos).x:0.00},{(h.pos - p.pos).y:0.00} tiles from him, and he faced {p.facing}" : "nowhere";
                    yield return Press(Controls.Attack, 0.4f);
                    Check($"a blade knocks it off him ({on0} on him -> {Holdfast.On(p)}; it lay {lay}; now it is {(h ? h.s.ToString() : "gone")})", on0 == 1 && Holdfast.On(p) == 0);
                }
            }
            foreach (var e in Enemy.All.ToArray()) if (e is Holdfast) Object.Destroy(e.gameObject);

            // ================================================================== going by them slowly (as the notes say)
            //   shield up, or a light touch on the stick, and they never know; a little more than that, and one does
            //   (each walk with the tier's three lying fresh, on the clear floor between them, and the picture running unevenly)
            {
                IEnumerator Fresh(float x, float y)
                {
                    for (float w = 0; w < 15f && (Game.Busy || (Story.I && Story.I.Running)); w += Time.deltaTime) yield return null;
                    foreach (var e in Enemy.All.ToArray()) if (e is Holdfast) Object.Destroy(e.gameObject);
                    yield return null;
                    yield return SeaTest.Put(x, y, Facing.Right);
                    foreach (var mk in Map.Current.data.markers) if (mk.kind == "enemy" && mk.who == "holdfast" && mk.y < 260) Game.SpawnEnemy(mk);
                    yield return SeaTest.Scene(0.5f);
                }
                int Lying() => Enemy.All.Count(e => e is Holdfast h && h && h.s == Holdfast.S.Lie);

                yield return Fresh(580, 130);
                Check($"the cable tier's three Holdfasts are lying there again ({Lying()})", Lying() == 3);
                Check($"standing among them, still, none stirs; and with nothing in front of him the button is his shield ({Lying()} lying; the button: {p.Action})",
                      Lying() == 3 && p.Action == Player.Act.Guard);
                var slow = new Past();
                yield return WalkPast(Vector2.right, 1f, true, 2.4f, slow);
                Check($"shield up, he goes by them and they never know (within {slow.nearest:0.0} tiles of one, at {slow.walked / Mathf.Max(slow.seconds, 0.01f):0.00} tiles a second, his fastest step {slow.fastest:0.00}; " +
                      $"shield up all the way {slow.guarded}; {slow.why})", !slow.woke && slow.guarded && slow.nearest < Holdfast.Sense && slow.walked > 3.5f);
                yield return Fresh(654, 130);
                var light = new Past();
                yield return WalkPast(Vector2.left, 0.3f, false, 2.6f, light);
                Check($"a light touch on the stick, and the same (within {light.nearest:0.0} tiles of one, at {light.walked / Mathf.Max(light.seconds, 0.01f):0.00} tiles a second, his fastest step {light.fastest:0.00}; {light.why})",
                      !light.woke && light.nearest < Holdfast.Sense && light.walked > 3.0f);
                yield return Fresh(587, 130);
                var more = new Past();
                yield return WalkPast(Vector2.right, 0.5f, false, 3f, more);
                Check($"a little more than that, and one knows (his fastest step {more.fastest:0.00}; {more.why})", more.woke && more.fastest > Holdfast.Brisk && more.fastest < 3.2f);
                for (float w = 0; w < 15f && (Game.Busy || (Story.I && Story.I.Running)); w += Time.deltaTime) yield return null;
                yield return SeaTest.Scene(0.3f);
                foreach (var e in Enemy.All.ToArray()) if (e is Holdfast) Object.Destroy(e.gameObject);
            }

            // ================================================================== two of them take hold of each other (as the notes say)
            //   one throws itself at him and misses (he stops dead as it goes up); the other, too far off to feel him, sees it go by
            //   in the air and throws itself at where it comes down; then they have each other, and neither lets go first
            {
                yield return null;
                var hA = Holdfast.Spawn(Map.ToWorld(600, 156));
                var hB = Holdfast.Spawn(Map.ToWorld(650, 136));
                yield return SeaTest.Put(556, 130, Facing.Right);
                yield return new WaitForSeconds(0.3f);
                for (float w = 0; w < 2.5f && hA && hA.s != Holdfast.S.Fly; w += Time.deltaTime)
                {
                    Controls.Fake = p.state == Player.State.Free ? Vector2.right : Vector2.zero;
                    yield return null;
                }
                Controls.Fake = Vector2.zero;
                bool flew = hA && hA.s == Holdfast.S.Fly;
                for (float w = 0; w < 1f && hA && hA.s == Holdfast.S.Fly; w += Time.deltaTime) yield return null;
                bool missed = Holdfast.On(p) == 0;
                for (float w = 0; w < 3f && hA && hB && !(hA.s == Holdfast.S.Tangle && hB.s == Holdfast.S.Tangle); w += Time.deltaTime) yield return null;
                string Of(Holdfast h) => h ? h.s.ToString() : "gone";
                float apart = hA && hB ? Vector2.Distance(hA.pos, hB.pos) : -1f;
                Check($"one throws itself at him and misses; the other sees it go by, and they have each other, a rope's length apart (it went up {flew}; missed him {missed}; {Of(hA)} / {Of(hB)}; {apart:0.00} tiles apart)",
                      flew && missed && hA && hB && hA.s == Holdfast.S.Tangle && hB.s == Holdfast.S.Tangle && apart > 0.6f && apart < 1.4f);
                for (float w = 0; w < 15f && (Game.Busy || (Story.I && Story.I.Running)); w += Time.deltaTime) yield return null;
                yield return t.Shot("p3b-two-holdfasts-have-each-other", 0.2f);
                yield return new WaitForSeconds(3f);
                Check($"and neither lets go first ({Of(hA)} / {Of(hB)}, three seconds on)", hA && hB && hA.s == Holdfast.S.Tangle && hB.s == Holdfast.S.Tangle);
                foreach (var e in Enemy.All.ToArray()) if (e is Holdfast) Object.Destroy(e.gameObject);
            }

            // ================================================================== the Best Bower
            p.health.invulnerable = 9999f;
            yield return HarbourTest.PutIn(208, 196, Facing.Up);
            yield return SeaTest.Scene(1.0f);
            var b = First<Bower>();
            Check($"the Best Bower is on her foredeck ({(b ? "yes" : "none")})", b);
            if (b)
            {
                yield return SeaTest.Put(208, 150, Facing.Up);
                for (float w = 0; w < 12f && b.s == Bower.S.Wait; w += Time.deltaTime) yield return null;
                yield return SeaTest.Scene(0.5f);
                Check($"it wakes, and comes on ({b.s})", b.s != Bower.S.Wait);
                yield return t.Shot("p4-the-best-bower", 0.2f);
                yield return SeaTest.Put(Px(b.pos).x, Px(b.pos).y + 26, Facing.Up);
                yield return Press(Controls.Attack, 0.6f);
                Check($"a blade rings off it ({Story.Count("pr_bower_rang")}; still {b.s})", Story.Count("pr_bower_rang") > 0 && !Story.Has("dead_pr_bower"));
                var round0 = new[] { new Vector2(150, 100), new Vector2(122, 140), new Vector2(125, 185), new Vector2(160, 198), new Vector2(200, 190), new Vector2(205, 140) };
                yield return Lead(b, round0, () => b.Turns >= 1, 40f);
                Check($"led round the first bitt, its cable takes a turn ({b.Turns}; {b.Free:0.0} tiles free)", b.Turns >= 1);
                var round1 = new[] { new Vector2(240, 115), new Vector2(288, 135), new Vector2(295, 170), new Vector2(275, 200), new Vector2(235, 195), new Vector2(225, 150) };
                yield return Lead(b, round1, () => Story.Has("dead_pr_bower") || !b || b.s == Bower.S.Fast, 90f);
                yield return SeaTest.Scene(1.0f);
                Check($"round the second, and on round it, until it has no cable left: made fast ({Story.Has("dead_pr_bower")}; turns {(b ? b.Turns : -1)})", Story.Has("dead_pr_bower"));
                yield return t.Shot("p5-made-fast", 0.4f);
            }
            p.health.invulnerable = 0;
            if (!Story.Has("dead_pr_bower")) { Story.Set("dead_pr_bower"); Check("(the rest goes on with her bower made fast by hand)", true); }

            // ================================================================== made fast, she settles: the master's cabin is open, the hole in her side under her
            {
                for (float w = 0; w < 3f && Bars("pr_cabin").down > 0; w += Time.deltaTime) yield return null;
                var (all1, down1) = Bars("pr_cabin");
                yield return SeaTest.Sleep(true);
                yield return AtCabinDoor(5f);
                Check($"made fast, she settles, and the master's cabin is open ({all1 - down1} of {all1} sets of bars up; asleep he walks in at its door, to {At().x:0},{At().y:0})",
                      all1 >= 2 && down1 == 0 && At().y >= 740);
                int holes = 0, open = 0;
                foreach (var mk in Map.Current.data.markers)
                    if (mk.kind == "exit" && mk.text == "wreck_breach") { holes++; if (Map.Wanted(mk.need)) open++; }
                Check($"and the hole she was holed by is under her: no way out by it now ({open} of {holes} open)", holes == 1 && open == 0);
                yield return HarbourTest.PutIn(208, 196, Facing.Up);
                yield return SeaTest.Sleep(false);
            }

            // ================================================================== the master's chest
            yield return SeaTest.Enter("prompt", "bunk");
            yield return HarbourTest.PutIn(322, 772, Facing.Up);
            // (up to it, as a man walks up to a chest: from where he wakes it is a step too far to reach)
            yield return SeaTest.Put(322, 756, Facing.Up);
            yield return Press(Controls.Interact, 0.5f);
            // (a main item comes up out of its chest in a little scene of its own: wait it out)
            for (float w = 0; w < 15f && !Story.Has("item_anchor"); w += Time.deltaTime) yield return null;
            for (float w = 0; w < 15f && (Game.Busy || (Story.I && Story.I.Running)); w += Time.deltaTime) yield return null;
            yield return SeaTest.Scene(0.5f);
            Check($"the master's sea chest: the Sleeper's Anchor ({Story.Has("item_anchor")})", Story.Has("item_anchor"));
            yield return t.Shot("p6-the-sleepers-anchor", 0.2f);

            // ================================================================== the anchor: down, slept, woken back at it, up
            Items.Chosen = "anchor";
            Story.I.ApplyItems();
            yield return SeaTest.Put(322, 772, Facing.Down);
            var stood = At();
            yield return Press(Controls.Item, 0.8f);
            Check($"set down where he stands ({Anchor.DownHere}; it lies {(Anchor.I ? Tiles(Px(Anchor.I.pos), stood) : -1):0.0} tiles off)", Anchor.DownHere && Anchor.I && Tiles(Px(Anchor.I.pos), stood) < 1f);
            yield return SeaTest.Sleep(true);
            yield return SeaTest.Put(208, 620, Facing.Down);
            yield return t.Shot("p7-the-gold-line", 0.3f);
            var line = Object.FindFirstObjectByType<AnchorLine>();
            Check($"asleep, a gold line runs back to it, set down this very visit ({(line ? line.Showing.ToString() : "no line")})", line && line.Showing);
            int hpW = p.health.hp;
            yield return Press(Controls.Nod, 1.5f);
            yield return SeaTest.Scene(0.5f);
            Check($"he wakes where it lies, not where he was standing, and dry on the master's locker (at {At().x:0},{At().y:0}; asleep {Dream.I.Dreaming}; life {hpW} -> {p.health.hp})",
                  !Dream.I.Dreaming && Vector2.Distance(At(), stood) < 8 && p.health.hp == hpW);
            // and when the dream runs out by itself, the same (as the notes say: by choice, or because the dream runs out)
            yield return SeaTest.Sleep(true);
            yield return SeaTest.Put(208, 620, Facing.Down);
            Dream.I.Seconds = 1f; Dream.I.Drowsiness = 0.25f;
            for (float w = 0; w < 8f && Dream.I.Dreaming; w += Time.deltaTime) yield return null;
            yield return SeaTest.Scene(0.8f);
            Check($"when the dream runs out by itself, he wakes where it lies too (at {At().x:0},{At().y:0}; asleep {Dream.I.Dreaming})", !Dream.I.Dreaming && Vector2.Distance(At(), stood) < 8);
            Story.I.ApplyItems(); Dream.I.Drowsiness = 1;
            yield return Press(Controls.Item, 0.8f);
            Check($"and takes it up again ({!Anchor.Down})", !Anchor.Down);

            // ================================================================== a Holdfast, held where it lies (as the notes say)
            yield return HarbourTest.PutIn(548, 186, Facing.Down);           // (the cable tier: its Holdfasts are there again)
            Holdfast lie = null;
            foreach (var e in Enemy.All)
                if (e is Holdfast h && h && h.s == Holdfast.S.Lie && (!lie || Vector2.Distance(Px(h.pos), new Vector2(582, 110)) < Vector2.Distance(Px(lie.pos), new Vector2(582, 110)))) lie = h;
            Check($"a Holdfast lying in the cable tier ({(lie ? "yes" : "none")})", lie);
            if (lie)
            {
                var lp = Px(lie.pos);
                yield return SeaTest.Put(lp.x - 18, lp.y, Facing.Right);
                yield return Press(Controls.Item, 1.0f);
                Check($"thrown at a Holdfast, the anchor holds it where it lies ({Anchor.Holding(lie)})", Anchor.Holding(lie));
                yield return SeaTest.Put(lp.x - 40, lp.y + 14, Facing.Right);
                yield return SeaTest.Walk(Vector2.right, 0.6f);
                Check($"and held, it does not wake for him running by ({Holdfast.On(p)} on him)", Holdfast.On(p) == 0);
                yield return SeaTest.Put(lp.x - 18, lp.y, Facing.Right);
                yield return Press(Controls.Item, 0.8f);
                Check($"and he takes the anchor up off it ({!Anchor.Down})", !Anchor.Down);
            }
            foreach (var e in Enemy.All.ToArray()) if (e is Holdfast) Object.Destroy(e.gameObject);

            // ================================================================== thrown: a great jar held; all three held
            yield return SeaTest.Enter("prompt", "fh_ladder");
            // (letting him in clears every creature: out of the room and back, and the hold is as she left it)
            yield return HarbourTest.PutIn(548, 186, Facing.Down);
            yield return HarbourTest.PutIn(720, 300, Facing.Down);
            var jars = new List<LooseJar>();
            foreach (var e in Enemy.All) if (e is LooseJar lj && lj) jars.Add(lj);
            Check($"the fore hold has its three loose jars ({jars.Count})", jars.Count == 3);
            // her own two Holdfasts in here take a jar each, by themselves, while he stands still at the ladder's foot
            for (float w = 0; w < 20f && jars.Count(j => j && j.Stopped) < 2; w += Time.deltaTime) yield return null;
            Check($"her two Holdfasts have taken a jar each, by themselves ({jars.Count(j => j && j.Stopped)} of 3 stopped)", jars.Count(j => j && j.Stopped) >= 2);
            yield return t.Shot("p8-holdfasts-on-jars", 0.2f);
            var jar = jars.FirstOrDefault(j => j && !j.Stopped);
            Check($"one jar is left rolling, for the anchor ({(jar ? "yes" : "none")})", jar);
            if (jar)
            {
                // from between its row and the next, when it is out in the middle of her (the first row: from below it)
                for (float w = 0; w < 10f && !(jar.Rolling && Px(jar.pos).x > 540 && Px(jar.pos).x < 720); w += Time.deltaTime) yield return null;
                var jp = Px(jar.pos);
                bool below = jp.y < 360;
                float lead = jar.Velocity * 16f * 0.27f;        // (where it will be when he throws: putting him there takes a quarter second)
                yield return SeaTest.Put(jp.x + lead, jp.y + (below ? 18 : -18), below ? Facing.Up : Facing.Down);
                Check($"he can stand between the rows and not be hit (hp {p.health.hp})", p.health.hp > 0);
                int hpBefore = p.health.hp;
                yield return Press(Controls.Item, 1.0f);
                Check($"thrown on a rolling jar, the anchor holds it where it is ({jar.Stopped}; anchor on it {Anchor.Holding(jar)})", jar.Stopped && Anchor.Holding(jar));
                Check($"and no jar touched him while he stood there (hp {hpBefore} -> {p.health.hp})", p.health.hp == hpBefore);
                yield return t.Shot("p8-a-jar-held", 0.2f);
                yield return SeaTest.Scene(1.0f);
                Check($"all three held at once, the master's stores let go ({Story.Has("pr_jars_held")})", Story.Has("pr_jars_held"));
                var ap = Px(Anchor.I ? Anchor.I.pos : p.pos);
                yield return SeaTest.Put(ap.x, ap.y + (below ? 18 : -18), below ? Facing.Up : Facing.Down);
                yield return Press(Controls.Item, 0.8f);
                Check($"and he takes the anchor up off it ({!Anchor.Down})", !Anchor.Down);
            }
            // in the master's stores, a flame vessel (as the notes say)
            {
                int v0 = Story.Count("vessels"), max0 = p.health.max;
                var vc = Map.Current.Find("pr_vessel");
                if (vc) { p.pos = vc.basePos + new Vector2(0, -0.7f); p.Face(Facing.Up); p.SetState(Player.State.Free, "idle"); yield return new WaitForSeconds(0.2f); yield return Press(Controls.Interact, 0.6f); }
                for (float w = 0; w < 15f && (Game.Busy || (Story.I && Story.I.Running)); w += Time.deltaTime) yield return null;
                Check($"in the master's stores, a flame vessel ({v0} -> {Story.Count("vessels")} vessels; life {max0} -> {p.health.max})", vc && Story.Count("vessels") == v0 + 1 && p.health.max == max0 + 2);
            }

            // ================================================================== the brow
            yield return SeaTest.Enter("prompt", "start");
            yield return SeaTest.Put(300, 169, Facing.Right);
            yield return SeaTest.Walk(Vector2.right, 1.5f);
            yield return SeaTest.Scene(0.5f);
            Check($"without the anchor down, he will not go over the stove-in rail (at {At().x:0},{At().y:0})", At().x < 325);
            yield return SeaTest.Put(300, 169, Facing.Left);
            yield return Press(Controls.Item, 0.8f);
            var deck = At();
            yield return SeaTest.Put(305, 169, Facing.Right);
            yield return SeaTest.Walk(Vector2.right, 2.5f, () => At().x > 335);
            yield return SeaTest.Scene(1.0f);
            Check($"with it down on her deck, he goes over, down on to the stones under her bow (at {At().x:0},{At().y:0})", At().x > 335 && At().y > 180);
            yield return SeaTest.Sleep(true);
            yield return SeaTest.Put(356, 192, Facing.Left);
            yield return Press(Controls.Interact, 1.0f);
            Check($"asleep, the brow is whole, and goes in the Pocket ({Pocket.Holding?.id})", Pocket.Holding != null && Pocket.Holding.id == "brow");
            yield return Press(Controls.Nod, 1.5f);
            yield return SeaTest.Scene(0.5f);
            Check($"he wakes on her deck, at the anchor (at {At().x:0},{At().y:0})", !Dream.I.Dreaming && Vector2.Distance(At(), deck) < 8);
            // (taking a thing out of a dream puts it in his hand: the anchor has to be chosen again to take it up)
            Items.Chosen = "anchor";
            Story.I.ApplyItems();
            yield return Press(Controls.Item, 0.8f);
            Check($"and he takes the anchor up off her deck ({!Anchor.Down})", !Anchor.Down);
            Items.Chosen = "pocket";
            Story.I.ApplyItems();
            yield return SeaTest.Put(270, 112, Facing.Right);
            yield return Press(Controls.Item, 1.5f);
            Check($"laid in its two bronze shoes, the brow is across to the mole ({Story.Has("on_pr_brow")})", Story.Has("on_pr_brow"));
            yield return t.Shot("p9-the-brow-out", 0.3f);
            // (the first time, she is made fast to the mole with a few words: let them be said, then go over)
            for (float w = 0; w < 15f && (Game.Busy || (Story.I && Story.I.Running)); w += Time.deltaTime) yield return null;
            yield return SeaTest.Scene(0.3f);
            yield return SeaTest.Walk(Vector2.right, 4f, () => Game.I.CurrentMap != "prompt" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            Check($"and over it, awake, on to the mole ({Game.I.CurrentMap}/{Game.I.CurrentSpawn}; he got to {At().x:0},{At().y:0}; busy {Game.Busy})", In("harbour", "mole_brow"));
            Items.Chosen = "anchor";
            Story.I.ApplyItems();

            // ================================================================== the scour hole: woken out of, into another place
            yield return SeaTest.Enter("prompt", "start");
            yield return SeaTest.Put(208, 190, Facing.Down);
            yield return Press(Controls.Item, 0.8f);
            var onDeck = At();
            yield return SeaTest.Enter("harbour", "mole_brow");
            yield return SeaTest.Sleep(true);
            yield return SeaTest.Put(761, 654, Facing.Down);
            yield return SeaTest.Walk(Vector2.down, 2.5f, () => At().y > 700);
            yield return SeaTest.Scene(1.0f);
            Check($"with the anchor down (on the Prompt), down into the scour hole (at {At().x:0},{At().y:0})", At().y > 700);
            yield return SeaTest.Put(761, 699, Facing.Down);
            yield return Press(Controls.Interact, 1.2f);
            Check($"the chest in the bottom of it ({Story.Has("chest_hb_scour")})", Story.Has("chest_hb_scour"));
            yield return Press(Controls.Nod, 2.5f);
            yield return SeaTest.Scene(1.0f);
            Check($"he wakes at the anchor, on the Prompt's deck ({Game.I.CurrentMap}, at {At().x:0},{At().y:0}; asleep {Dream.I.Dreaming})",
                  Game.I.CurrentMap == "prompt" && !Dream.I.Dreaming && Vector2.Distance(At(), onDeck) < 8);
            yield return Press(Controls.Item, 0.8f);

            // ================================================================== the king's plate
            yield return SeaTest.Enter("harbour_in", "hb_customs_in");
            yield return SeaTest.Put(832 + 300, 110, Facing.Down);
            yield return Press(Controls.Item, 1.5f);
            yield return SeaTest.Scene(1.5f);
            Check($"thrown on the king's plate, the anchor weighs, and a stair opens ({Story.Has("on_hb_beam")} / {Story.Has("open_hb_duty_hatch")})", Story.Has("on_hb_beam"));
            yield return SeaTest.Put(832 + 350, 128, Facing.Up);
            yield return SeaTest.Walk(Vector2.up, 3f, () => Game.I.CurrentSpawn == "hb_duty_up" || Game.Busy);
            yield return SeaTest.Scene(0.8f);
            Check($"down it, the king's tenth ({Game.I.CurrentSpawn})", Game.I.CurrentSpawn == "hb_duty_up");
            yield return t.Shot("p10-the-kings-tenth", 0.3f);

            // ================================================================== the hatch board
            Story.Clear("anchor@harbour_in");
            foreach (var f in Story.Flags.ToArray()) if (f.StartsWith("anchor@")) Story.Clear(f);
            yield return SeaTest.Enter("harbour", "mole_brow");
            foreach (var mk in Map.Current.data.markers) if (mk.kind == "enemy" && mk.who == "raft") Game.SpawnEnemy(mk);   // (letting him in clears creatures)
            Raft raft = null;
            for (float w = 0; w < 2f && !raft; w += Time.deltaTime) { raft = First<Raft>(); yield return null; }
            Check($"the hatch board is going round the harbour ({(raft ? "yes" : "none")})", raft);
            if (raft)
            {
                var rp = Px(raft.pos);
                yield return SeaTest.Put(rp.x, 616, Facing.Up);
                yield return Press(Controls.Item, 1.0f);
                Check($"the anchor holds it alongside ({Anchor.Holding(raft)})", Anchor.Holding(raft));
                int coins = p.coins;
                yield return SeaTest.Put(Px(raft.pos).x, 616, Facing.Up);
                yield return Press(Controls.Interact, 1.5f);
                yield return SeaTest.Scene(1.0f);
                Check($"and the mate's chest on it opens ({coins} -> {p.coins})", p.coins > coins);
                yield return t.Shot("p11-the-hatch-board", 0.2f);
            }

            // ================================================================== what else it holds, as the notes say: the Seal, a Sleeping Watchman
            foreach (var f in Story.Flags.ToArray()) if (f.StartsWith("anchor@")) Story.Clear(f);
            Game.I.EnterMap("temple_yard", "south");
            Story.Abort(); Fade.Set(0);
            p.SetState(Player.State.Free, "idle");
            yield return SeaTest.Scene(0.6f);
            var seal = Enemy.All.OfType<Seal>().FirstOrDefault();
            Check($"the temple yard's Seal is there ({(seal ? "yes" : "none")})", seal);
            if (seal)
            {
                for (float w = 0; w < 15f && !(seal.s == Seal.S.Roll && Px(seal.pos).y > 410 && Px(seal.pos).y < 460); w += Time.deltaTime) yield return null;
                var sp = Px(seal.pos);
                yield return SeaTest.Put(294, sp.y, Facing.Right);
                yield return Press(Controls.Item, 1.0f);
                var heldAt = Px(seal.pos);
                yield return SeaTest.Scene(1.0f);
                Check($"thrown at the Seal, the anchor holds it where it is ({Anchor.Holding(seal)}; it moved {Vector2.Distance(heldAt, Px(seal.pos)):0} px)",
                      Anchor.Holding(seal) && Vector2.Distance(heldAt, Px(seal.pos)) < 3f);
                yield return t.Shot("p12-the-seal-held", 0.2f);
                // (from its end, not its side: the side of it still hurts, and its middle is a man's reach and a half off)
                yield return SeaTest.Put(Px(seal.pos).x, Px(seal.pos).y - 14, Facing.Down);
                yield return Press(Controls.Item, 0.8f);
                Check($"and he takes it up off the Seal ({!Anchor.Down})", !Anchor.Down);
            }
            foreach (var f in Story.Flags.ToArray()) if (f.StartsWith("anchor@")) Story.Clear(f);
            Game.I.EnterMap("ashkel", "ak_watch");
            Story.Abort(); Fade.Set(0);
            p.SetState(Player.State.Free, "idle");
            yield return SeaTest.Scene(0.6f);
            SleepWatch watch = null;
            foreach (var e in Enemy.All) if (e is SleepWatch sw && sw && Mathf.Abs(Px(sw.pos).y - 236) < 12) watch = sw;
            Check($"a Sleeping Watchman is walking his round in the city ({(watch ? "yes" : "none")})", watch);
            if (watch)
            {
                for (float w = 0; w < 20f && !(Px(watch.pos).x > 240 && Px(watch.pos).x < 320); w += Time.deltaTime) yield return null;
                var wp = Px(watch.pos);
                yield return SeaTest.Put(wp.x, 258, Facing.Up);
                yield return Press(Controls.Item, 1.0f);
                var heldAt = Px(watch.pos);
                yield return SeaTest.Scene(1.5f);
                Check($"thrown at a Sleeping Watchman, the anchor holds him where he is ({Anchor.Holding(watch)}; he moved {Vector2.Distance(heldAt, Px(watch.pos)):0} px)",
                      Anchor.Holding(watch) && Vector2.Distance(heldAt, Px(watch.pos)) < 3f);
                yield return t.Shot("p13-a-watchman-held", 0.2f);
                yield return SeaTest.Put(Px(watch.pos).x, 258, Facing.Up);
                yield return Press(Controls.Item, 0.8f);
                Check($"and he takes it up off him ({!Anchor.Down})", !Anchor.Down);
            }

            // ================================================================== her crew: each of them has something to say in the dream (as the notes say)
            foreach (var f in Story.Flags.ToArray()) if (f.StartsWith("anchor@")) Story.Clear(f);
            yield return SeaTest.Enter("prompt", "start");
            foreach (var (who, x, y) in new[] { ("pr_cook_self", 139f, 354f), ("pr_lookout_self", 228f, 376f), ("pr_mate_self", 244f, 417f), ("pr_helm_self", 208f, 624f), ("pr_master_self", 112f, 767f) })
            {
                yield return HarbourTest.PutIn(x, y + 14, Facing.Up);
                if (!Dream.I.Dreaming) yield return SeaTest.Sleep(true);
                Npc n = null;
                foreach (var q in Npc.All) if (q && q.id == who) n = q;
                bool said = false;
                if (n)
                {
                    p.pos = n.pos + new Vector2(0, -0.9f); p.Face(Facing.Up); p.SetState(Player.State.Free, "idle");
                    yield return new WaitForSeconds(0.2f);
                    Controls.FakePress = Controls.Interact;
                    for (float w = 0; w < 3f && !said; w += Time.deltaTime) { said = DialogueBox.I && (DialogueBox.I.Busy || DialogueBox.I.PageShown); yield return null; }
                    yield return SeaTest.Scene(0.3f);
                }
                Check($"{who.Replace("pr_", "").Replace("_self", "")}, asleep where he stood, has something to say in the dream ({(n ? said.ToString() : "nobody there")})", n && said);
            }

            t.Note(bad == 0 ? "prompt: all ok" : $"prompt: {bad} FAILED");
        }
    }
}
