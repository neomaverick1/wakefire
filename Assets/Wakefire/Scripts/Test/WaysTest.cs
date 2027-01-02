// Getting stuck on the way from one place to the next.
//   -wfScene ways    every door, stair, hatch and hole of every map, taken the way a thumb takes it: with the stick held down, and
//                    still held on the far side. He must come through once and not be walked straight back; he must be able to move
//                    when he is there; and turned round, he must be able to go back the way he came.
//                    (-wfPart 2/3, -wfMap <map>; -wfThumb old: as it was, to see that the test sees it)
//   -wfScene stutter every one of those ways again: walked at and rolled at on a machine that stumbles, a third of a second at every other
//                    picture; rolled at on one that does not; and walked at behind his shield. He must go through, and never past it.
//   -wfScene edges   every doorway between two rooms of a floor, both ways: through the middle of it with the game stumbling half way,
//                    along either side of it on a slant, and turned round in it at once. He must never be left in a wall, outside
//                    every room, or shut out of a room he backed out of.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public static class WaysTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() { AutoTest.Scenes["ways"] = Ways; AutoTest.Scenes["edges"] = Edges; AutoTest.Scenes["stutter"] = Stutter; }

        static readonly string[] Floors = { "crypt", "zig_1", "zig_2", "zig_hi", "zig_3", "barrow", "tomb_1", "tomb_2", "tomb_hi", "tomb_3", "prompt", "ashkel_in", "lowtown_in", "harbour_in", "tock_in", "necro_road_in", "vell_in" };

        static string[] Mine(string[] maps)
        {
            var part = (Boot.Arg("-wfPart") ?? "1/1").Split('/');
            int mine = int.Parse(part[0]) - 1, of = int.Parse(part[1]);
            if (Boot.Arg("-wfMap") != null) return new[] { Boot.Arg("-wfMap") };
            return System.Array.FindAll(maps, m => System.Array.IndexOf(maps, m) % of == mine);
        }

        static IEnumerator Settle(float limit = 6f)
        {
            for (float s = 0; s < limit && (Rooms.Sliding || Game.Busy || (Story.I && Story.I.Running) || Player.I.state != Player.State.Free); s += Time.deltaTime) yield return null;
            // (a story takes as long as it takes)
            for (float s = 0; s < 60f && Story.I && Story.I.Running; s += Time.deltaTime) yield return null;
        }

        static void Empty() { foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject); }

        static bool InSomething() { var p = Player.I; return Solids.Overlaps(new Rect(p.pos - p.half, p.half * 2), p.pos, p); }

        /// <summary>Where he is and what there is to run into round him, for the note of a fault.</summary>
        static string Round()
        {
            var p = Player.I;
            var near = new List<Solid>();
            Solids.On(new Rect(p.pos - p.half - Vector2.one * 0.2f, p.half * 2 + Vector2.one * 0.4f), p.pos, near, p);
            string s = $"; at {p.pos.x:0.00},{p.pos.y:0.00}, the clock at {Time.timeScale:0.00}";
            foreach (var o in near) s += $", {(o.owner ? o.owner.name : "a wall")} {o.r.xMin:0.00},{o.r.yMin:0.00} {o.r.width:0.00}x{o.r.height:0.00}";
            return s;
        }

        /// <summary>How far he gets with the stick pushed this way for so long.</summary>
        static IEnumerator Push(Vector2 dir, float seconds, System.Action<float> far)
        {
            var from = Player.I.pos;
            int gone = Game.Passed;
            float best = 0;
            for (float s = 0; s < seconds; s += Time.deltaTime)
            {
                Controls.Fake = dir;
                yield return null;
                if (Game.Passed != gone || Game.Busy) { best = 9f; break; }      // (he went somewhere: he is not stuck)
                best = Mathf.Max(best, Vector2.Distance(from, Player.I.pos));
            }
            Controls.Fake = Vector2.zero;
            far(best);
        }

        static IEnumerator Ways(AutoTest t)
        {
            DialogueBox.AutoAdvance = 0.05f;
            Controls.OldThumb = Boot.Arg("-wfThumb") == "old";
            ExitTest.OpenAll();
            int n = 0, bounced = 0, stuck = 0, noBack = 0, never = 0;
            foreach (var map in Mine(ExitTest.Maps))
            {
                // (whatever he was still going through on the last map comes to its end there: it would carry him off this one)
                for (float s = 0; s < 20f && Game.Busy; s += Time.deltaTime) yield return null;
                Game.I.EnterMap(map);
                foreach (var ex in System.Array.FindAll(Map.Current.data.markers, m => m.kind == "exit"))
                {
                    for (float s = 0; s < 20f && Game.Busy; s += Time.deltaTime) yield return null;
                    Game.I.EnterMap(map);
                    var dir = ExitTest.WayIn(map, ex, out var inside);      // (which edge a way is on is asked of the map he is on)
                    Fade.Set(0);
                    yield return null;
                    Empty();
                    var p = Player.I;
                    bool asleep = ex.who == "@dream" || (Map.Current.HasBed && Player.OverPit(Map.ToWorld(inside.x, inside.y)));
                    Dream.I.Drowsiness = 1; Dream.I.SetInstant(asleep);
                    p.pos = Map.ToWorld(inside.x, inside.y);
                    if (Rooms.I) Rooms.I.Jump(p.pos);
                    p.SetState(Player.State.Free, "idle");
                    yield return null; yield return null;
                    yield return Settle(15f);
                    if (asleep && !Dream.I.Dreaming) { Dream.I.Drowsiness = 1; Dream.I.SetInstant(true); }
                    p.pos = Map.ToWorld(inside.x, inside.y);
                    // (what is under a stone is not a way out until the stone is off it, and that is a puzzle, not a walk)
                    var hole = new Rect(Map.ToWorld(ex.x, ex.y + ex.h), new Vector2(ex.w, ex.h) / 16f);
                    foreach (var pr in Map.Current.props) if (pr && pr.Kind == "block" && pr.solid != null && pr.solid.r.Overlaps(hole)) pr.solid.enabled = false;
                    yield return new WaitForSeconds(0.1f);
                    n++;
                    string what = $"{map} -> {ex.id} ({ex.text})";
                    // in, with the stick held; and it stays held
                    int at = Game.Passed, through = 0; float since = 0, soonest = 99f;
                    Controls.Fake = dir;
                    for (float s = 0; s < 4f && through == 0; s += Time.deltaTime)
                    {
                        yield return null;
                        if (Game.Passed != at) { through++; at = Game.Passed; }
                    }
                    if (through == 0) { Controls.Fake = Vector2.zero; never++; t.Note($"FAIL {what}: he never went through ({p.state}, {(p.pos - Map.ToWorld(inside.x, inside.y)).magnitude:0.0} tiles on, in something {InSomething()})"); continue; }
                    for (float s = 0; s < 12f && Game.Busy; s += Time.deltaTime) yield return null;
                    Empty();
                    var facing = p.Dir;
                    for (float s = 0; s < 1.6f; s += Time.deltaTime)
                    {
                        since += Time.deltaTime;
                        yield return null;
                        if (Game.Passed != at)
                        {
                            through++; at = Game.Passed; soonest = Mathf.Min(soonest, since);
                            for (float w = 0; w < 12f && Game.Busy; w += Time.deltaTime) yield return null;
                            since = 0;
                        }
                    }
                    Controls.Fake = Vector2.zero;
                    yield return null; yield return null;
                    bool b = through > 1 && soonest < 0.9f;
                    if (b) { bounced++; t.Note($"FAIL {what}: the held stick took him through {through} times, the first time back after {soonest:0.00} s"); }
                    // and there he is: can he move?
                    yield return Settle();
                    float far = 0;
                    foreach (var d in new[] { facing, new Vector2(facing.y, facing.x), new Vector2(-facing.y, -facing.x), -facing })
                    {
                        if (far >= 0.5f) break;
                        yield return Push(d, 0.35f, k => far = Mathf.Max(far, k));
                        yield return Settle();
                    }
                    if (far < 0.5f) { stuck++; t.Note($"FAIL {what}: he cannot get away from where he came out ({far:0.00} tiles; {p.state}, busy {Game.Busy}, in something {InSomething()})"); }
                    // round again, and back
                    if (!b && through == 1 && !asleep)
                    {
                        var sp = Map.Current.Marker("spawn", ex.text);
                        if (sp != null)
                        {
                            p.pos = Map.ToWorld(sp.x, sp.y);
                            yield return new WaitForSeconds(0.12f);
                            int here = Game.Passed;
                            bool gone = false;
                            for (float s = 0; s < 1.4f && !gone; s += Time.deltaTime) { Controls.Fake = -facing; yield return null; gone = Game.Busy || Game.Passed != here; }
                            Controls.Fake = Vector2.zero;
                            for (float s = 0; s < 12f && Game.Busy; s += Time.deltaTime) yield return null;
                            if (!gone) { noBack++; t.Note($"note {what}: turned round, there is no way back there"); }
                        }
                    }
                }
                t.Note($"ok   {map}: gone through ({n} so far)");
            }
            Controls.OldThumb = false;
            t.Note($"{n} ways: walked straight back {bounced}, stuck {stuck}, never through {never}; one way only {noBack}");
            t.Note(bounced + stuck + never == 0 ? "WAYS OK" : "WAYS FAILED");
        }

        // ------------------------------------------------------------------------------------ on a machine that stumbles
        class Hitch : MonoBehaviour
        {
            int n;
            void Update()
            {
                bool now = ++n % 2 == 0;
                if (AutoTest.Fast) Time.captureFramerate = now ? 3 : 30;      // (the clock says a third of a second has gone by, and nobody has to wait for it)
                else if (now) System.Threading.Thread.Sleep(300);
            }
            void OnDisable() { if (AutoTest.Fast) Time.captureFramerate = 30; }
        }

        static IEnumerator Stutter(AutoTest t)
        {
            DialogueBox.AutoAdvance = 0.05f;
            ExitTest.OpenAll();
            int n = 0, never = 0, off = 0;
            var hitch = new GameObject("Hitch").AddComponent<Hitch>();
            hitch.enabled = false;
            foreach (var map in Mine(ExitTest.Maps))
            {
                for (float s = 0; s < 20f && Game.Busy; s += Time.deltaTime) yield return null;
                Game.I.EnterMap(map);
                foreach (var ex in System.Array.FindAll(Map.Current.data.markers, m => m.kind == "exit"))
                    foreach (string how in new[] { "walked at, stumbling", "rolled at, stumbling", "rolled at", "walked at behind the shield" })
                    {
                        for (float s = 0; s < 20f && Game.Busy; s += Time.deltaTime) yield return null;
                        bool rolls = how.StartsWith("rolled"), stumbles = how.EndsWith("stumbling"), shield = how.EndsWith("shield");
                        Game.I.EnterMap(map);
                        var dir = ExitTest.WayIn(map, ex, out var inside);      // (which edge a way is on is asked of the map he is on)
                        Fade.Set(0);
                        yield return null;
                        Empty();
                        var p = Player.I;
                        var from = Map.ToWorld(inside.x, inside.y);
                        bool asleep = ex.who == "@dream" || (Map.Current.HasBed && Player.OverPit(from));
                        Dream.I.Drowsiness = 1; Dream.I.SetInstant(asleep);
                        p.pos = from;
                        if (Rooms.I) Rooms.I.Jump(from);         // (straight into that room: carried there by the picture's slide he would walk four tiles on, and out of the door)
                        p.SetState(Player.State.Free, "idle");
                        yield return null; yield return null;
                        yield return Settle(15f);
                        if (asleep && !Dream.I.Dreaming) { Dream.I.Drowsiness = 1; Dream.I.SetInstant(true); }
                        p.pos = from;
                        var hole = new Rect(Map.ToWorld(ex.x, ex.y + ex.h), new Vector2(ex.w, ex.h) / 16f);
                        foreach (var pr in Map.Current.props) if (pr && pr.Kind == "block" && pr.solid != null && pr.solid.r.Overlaps(hole)) pr.solid.enabled = false;
                        yield return new WaitForSeconds(0.1f);
                        n++;
                        p.health.hp = p.health.max;
                        string what = $"{map} -> {ex.id} ({ex.text}), {how}";
                        int at = Game.Passed;
                        bool through = false, outside = false;
                        var land = Map.Current.bounds;
                        hitch.enabled = stumbles;
                        Controls.Fake = dir;
                        if (rolls) Controls.FakePress = Controls.Roll;
                        bool had = p.hasShield;
                        if (shield) { p.hasShield = true; p.StartGuard(); Controls.FakeHold = Controls.Interact; }
                        for (float s = 0; s < (shield ? 6f : 4f) && !through; s += Time.deltaTime)
                        {
                            Empty();             // (the room has only now sent its soldiers in: a blow on the shield would push him past the door)
                            yield return null;
                            through = Game.Passed != at;
                            if (!through && !land.Contains(p.pos)) outside = true;
                        }
                        hitch.enabled = false;
                        Controls.Fake = Vector2.zero; Controls.FakePress = null; Controls.FakeHold = null;
                        p.hasShield = had;
                        if (outside) { off++; t.Note($"FAIL {what}: he was off the edge of the map ({(p.pos - from).magnitude:0.0} tiles on)"); }
                        else if (!through) { never++; t.Note($"FAIL {what}: he never went through ({p.state}, {(p.pos - from).magnitude:0.0} tiles on: from {from.x * 16f:0},{-from.y * 16f:0} to {p.pos.x * 16f:0},{-p.pos.y * 16f:0}, going {dir}, busy {Game.Busy}, on {(Map.Current ? Map.Current.data.name : "no map")}, {p.health.hp} of {p.health.max} left, a story running {Story.I && Story.I.Running})"); }
                    }
                t.Note($"ok   {map}: gone through ({n} so far)");
            }
            Object.Destroy(hitch.gameObject);
            t.Note($"{n} times: never through {never}, off the edge of the map {off}");
            t.Note(never + off == 0 ? "STUTTER OK" : "STUTTER FAILED");
        }

        // ------------------------------------------------------------------------------------ between two rooms
        static IEnumerator Edges(AutoTest t)
        {
            DialogueBox.AutoAdvance = 0.05f;
            ExitTest.OpenAll();
            int n = 0, bad = 0, doors = 0;
            foreach (var map in Mine(Floors))
            {
                if (!Resources.Load<TextAsset>("Maps/" + map)) continue;
                // (whatever the last floor was still in the middle of, a fall, a stair, comes to its end there and not on this one)
                for (float s = 0; s < 6f && Game.Busy; s += Time.deltaTime) yield return null;
                Game.I.EnterMap(map);
                Fade.Set(0);
                yield return new WaitForSeconds(0.3f);
                yield return Settle(15f);
                if (!Rooms.I) continue;
                var p = Player.I;
                var all = new List<(string a, string b, Vector2 mid, Vector2 dir, float wide)>();
                foreach (var a in Rooms.I.all)
                    foreach (var b in Rooms.I.all)
                    {
                        if (a == b) continue;
                        // b to the east of a, or to the north of it, with an edge between them
                        if (Mathf.Abs(a.rect.xMax - b.rect.xMin) < 0.1f) Openings(a, b, Vector2.right, all);
                        if (Mathf.Abs(a.rect.yMax - b.rect.yMin) < 0.1f) Openings(a, b, Vector2.up, all);
                    }
                doors += all.Count;
                foreach (var o in all)
                    for (int way = 0; way < 2; way++)
                        for (int how = 0; how < 4; how++)
                        {
                            var dir = way == 0 ? o.dir : -o.dir;
                            string from = way == 0 ? o.a : o.b, to = way == 0 ? o.b : o.a;
                            var side = new Vector2(Mathf.Abs(dir.y), Mathf.Abs(dir.x));
                            float slip = Mathf.Max(0f, o.wide / 2f - 0.05f);
                            var start = o.mid - dir * 0.9f + side * (how == 1 ? slip : how == 2 ? -slip : 0f);
                            if (Solids.Overlaps(new Rect(start - p.half, p.half * 2), start, p)) start = o.mid - dir * 0.35f + side * (how == 1 ? slip : how == 2 ? -slip : 0f);
                            if (Solids.Overlaps(new Rect(start - p.half, p.half * 2), start, p)) continue;
                            Rooms.I.Jump(start);
                            Empty();
                            p.health.hp = p.health.max;
                            p.pos = start; p.SetState(Player.State.Free, "idle");
                            yield return null;
                            yield return Settle(15f);
                            p.pos = start;
                            if (!Rooms.I || Rooms.I.current == null || Map.Current.data.name != map)
                            {
                                bad++; t.Note($"FAIL {map}: {from} -> {to}: before he set out he was on {Map.Current.data.name}, in no room at all");
                                Game.I.EnterMap(map); Fade.Set(0); yield return new WaitForSeconds(0.3f); yield return Settle(15f); p = Player.I;
                                continue;
                            }
                            if (Rooms.I.current.id != from) continue;
                            n++;
                            string what = $"{map}: {from} -> {to}, " + (how == 0 ? "the middle, the game stumbling" : how == 1 ? "along one side, on a slant" : how == 2 ? "along the other" : "turned round at once");
                            var push = how == 1 ? (dir + side * 0.8f).normalized : how == 2 ? (dir - side * 0.8f).normalized : dir;
                            bool slid = false, tripped = false;
                            for (float s = 0; s < 2.5f && !(slid && !Rooms.Sliding); s += Time.deltaTime)
                            {
                                Controls.Fake = push;
                                yield return null;
                                if (Rooms.Sliding) slid = true;
                                if (how == 0 && Rooms.Sliding && !tripped) { tripped = true; System.Threading.Thread.Sleep(260); }        // (a long frame, on a phone with something else to do)
                            }
                            if (!slid) { Controls.Fake = Vector2.zero; bad++; t.Note($"FAIL {what}: he does not get to the other room (he is at {p.pos.x:0.0},{p.pos.y:0.0} from {start.x:0.0},{start.y:0.0})"); continue; }
                            if (how == 3) for (float s = 0; s < 1.0f; s += Time.deltaTime) { Controls.Fake = -dir; yield return null; }
                            Controls.Fake = Vector2.zero;
                            yield return new WaitForSeconds(0.45f);
                            yield return Settle();
                            if (!Rooms.I || Rooms.I.current == null) { bad++; t.Note($"FAIL {what}: after it he is in no room at all ({Game.I.CurrentMap}, {(Player.I ? Player.I.state.ToString() : "nobody")})"); p = Player.I; break; }
                            string room = Rooms.I.current.id;
                            float far = 0;
                            int hooks = 0; bool root = false;
                            for (int again = 0; again < 2 && far < 0.5f && (again == 0 || hooks > 0 || root); again++)
                            {
                                if (again == 1)
                                {
                                    // (something has hold of him: that is a fight and no doorway)
                                    t.Note($"     {what}: he gets {far:0.00} tiles with {hooks} of them on his ankle{(root ? " and something that has his shadow" : "")}{Round()}. Once more with nobody there");
                                    Empty(); p.rooted = 0;
                                    yield return null;
                                }
                                foreach (var d in new[] { dir, -dir, side, -side })
                                {
                                    if (far >= 0.5f) break;
                                    yield return Push(d, 0.35f, k => far = Mathf.Max(far, k));
                                    hooks = Mathf.Max(hooks, Holdfast.On(p)); root |= p.rooted > 0;
                                    yield return Settle();
                                }
                            }
                            var shut = "";
                            if (how == 3 && room == from)
                            {
                                // he backed out: is the way in still there?
                                bool again = false;
                                p.pos = start;
                                for (float s = 0; s < 1.6f && !again; s += Time.deltaTime) { Controls.Fake = dir; yield return null; again = Rooms.Sliding || Rooms.I.current.id == to; }
                                Controls.Fake = Vector2.zero;
                                yield return Settle();
                                // (bars that have dropped because a fight has begun in there are as they should be)
                                bool fight = false;
                                foreach (var e in Enemy.All) if (e && Rooms.I.At(e.transform.position) == Rooms.I.current) fight = true;
                                if (!again && !fight) shut = "; he backed out of it and it is shut to him now";
                            }
                            bool lost = Rooms.I.At(p.pos) == null;
                            if (far < 0.5f || lost || InSomething() || shut != "")
                            { bad++; t.Note($"FAIL {what}: moves {far:0.00} tiles, {(lost ? "outside every room" : "in " + Rooms.I.current.id)}, {p.state}, in something {InSomething()}{shut}{Round()}"); }
                        }
                t.Note($"ok   {map}: {all.Count} doorways between its rooms");
            }
            t.Note($"{doors} doorways, {n} goes through them, {bad} bad");
            t.Note(bad == 0 ? "EDGES OK" : "EDGES FAILED");
        }

        /// <summary>Where there is a way through the edge between two rooms: the middle of each gap in the wall, and how far to either side he can be in it.</summary>
        static void Openings(Room a, Room b, Vector2 dir, List<(string, string, Vector2, Vector2, float)> into)
        {
            var p = Player.I;
            bool up = dir == Vector2.up;
            float lo = up ? Mathf.Max(a.rect.xMin, b.rect.xMin) : Mathf.Max(a.rect.yMin, b.rect.yMin), hi = up ? Mathf.Min(a.rect.xMax, b.rect.xMax) : Mathf.Min(a.rect.yMax, b.rect.yMax);
            float edge = up ? a.rect.yMax : a.rect.xMax, open = float.NaN;            // (NaN: not in one. Places on a map are less than nothing half the time)
            for (float s = lo + 0.05f; s < hi; s += 0.05f)
            {
                bool free = true;
                for (float k = -0.5f; k <= 0.5f && free; k += 0.1f)
                {
                    var q = up ? new Vector2(s, edge + k) : new Vector2(edge + k, s);
                    if (Solids.Overlaps(new Rect(q - p.half, p.half * 2), q, p)) free = false;
                }
                if (free && float.IsNaN(open)) open = s;
                if ((!free || s + 0.05f >= hi) && !float.IsNaN(open))
                {
                    float mid = (open + s) / 2f;
                    into.Add((a.id, b.id, up ? new Vector2(mid, edge) : new Vector2(edge, mid), dir, s - open));
                    open = float.NaN;
                }
            }
        }
    }
}
