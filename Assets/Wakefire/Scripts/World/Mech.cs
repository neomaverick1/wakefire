// What the bars and doors of a dungeon answer to. A grille names what lifts it (in the map, as
// its text): a plate pressed, a gong struck, fires lit, a sun disc lit, a room cleared of what
// was guarding it. Things that happen set a flag in the story ("on_" + the thing's id), so what
// has been done stays done when Azar comes back, and anything can answer to anything.
//
//   plate:ID  gong:ID  disc:ID  on:ID     that thing has been pressed, struck, lit
//   off:ID                                 it has not (a gong that turns things over opens one grille and shuts another)
//   lit:A,B,C                              every one of those fires is burning
//   clear:ROOM                             nothing is left alive in that room
//   flag:NAME  noflag:NAME                 anything else the story knows
// A stair hidden under a floor (a "hatch" with a condition) answers to the same things, the other way
// round: it is not there until they hold, and once it has shown itself it stays ("open_" + its id).
// Several, joined with ';', must all hold. A grille marked "shut" stands open until Azar walks
// into its room with something still alive in it; then it drops behind him, and stays down until
// what it answers to holds. Its room is the one it waits on ("clear:ROOM"), or the one it is told
// ("shut:ROOM", when it answers to something else).
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public class Mech : MonoBehaviour
    {
        public static Mech I;

        class Gate
        {
            public string id, say;
            public readonly List<Prop> props = new List<Prop>();
            public string[] conds;
            public bool shutter, armed, open, hatch, door;
            public string room;
        }

        readonly List<Gate> gates = new List<Gate>();
        readonly List<Rect> pools = new List<Rect>();
        Map map;
        float scan;
        float shine;
        Prop shining;
        Beam beam;
        readonly List<Vector2> path = new List<Vector2>();

        public static string ClearFlag(string mapName, string room) => "clear_" + mapName + "_" + room;

        public static void Setup(Map m)
        {
            I = m.gameObject.AddComponent<Mech>();
            I.map = m;
            I.Build();
        }

        void Build()
        {
            if (Story.Has("bars_z1")) { Story.Set("on_z1_plate"); Story.Set("on_z1_plate2"); }           // a journey from before there were rooms
            var byId = new Dictionary<string, Gate>();
            var broken = new List<Prop>();
            var down = new List<Prop>();
            foreach (var pr in map.props)
            {
                if (!pr) continue;
                switch (pr.Kind)
                {
                    case "bars":
                        if (string.IsNullOrEmpty(pr.data.text) || string.IsNullOrEmpty(pr.data.id)) break;
                        if (!byId.TryGetValue(pr.data.id, out var g))
                        {
                            g = new Gate { id = pr.data.id, conds = pr.data.text.Split(';'), say = pr.data.say };
                            g.door = Player.HouseDoor(pr);
                            g.shutter = !g.door && !string.IsNullOrEmpty(pr.data.who) && pr.data.who.Contains("shut");
                            foreach (var c in g.conds) if (c.StartsWith("clear:")) g.room = c.Substring(6);
                            if (g.shutter)
                                foreach (var w in pr.data.who.Split(' ')) if (w.StartsWith("shut:")) g.room = w.Substring(5);
                            byId[g.id] = g;
                            gates.Add(g);
                        }
                        g.props.Add(pr);
                        break;
                    case "brazier":
                        if (!string.IsNullOrEmpty(pr.data.id) && Story.Has("on_" + pr.data.id)) pr.Ignite();
                        break;
                    case "hatch":
                        // (whoever comes up it from below has found it, whatever the room over it thinks; and if a stone
                        // was standing on it, the stone goes first)
                        if (!string.IsNullOrEmpty(pr.data.who) && !string.IsNullOrEmpty(pr.data.id) && Game.I.CurrentSpawn == pr.data.who)
                        {
                            Story.Set("open_" + pr.data.id);
                            StartCoroutine(ShoveOff(pr));
                        }
                        if (string.IsNullOrEmpty(pr.data.text) || string.IsNullOrEmpty(pr.data.id)) break;      // a stair that was never hidden
                        var hg = new Gate { id = pr.data.id, conds = pr.data.text.Split(';'), say = pr.data.say, hatch = true };
                        hg.props.Add(pr);
                        gates.Add(hg);
                        break;
                    case "crack":
                        if (Story.Has("door_" + pr.data.id)) down.Add(pr);
                        break;
                    case "latch":
                        if (!string.IsNullOrEmpty(pr.data.id) && Story.Has("on_" + pr.data.id)) { pr.Bar(false); pr.data.kind = "open"; }
                        break;
                    case "breach":
                        pr.sr.enabled = Story.Has("door_" + pr.data.id);
                        break;
                    case "bullhead":
                        if (string.IsNullOrEmpty(pr.data.id)) break;
                        if (Story.Has(pr.data.id)) { broken.Add(pr); break; }
                        var head = pr.gameObject.AddComponent<BullHead>();
                        head.prop = pr; head.flag = pr.data.id;
                        head.straight = !string.IsNullOrEmpty(pr.data.who) && pr.data.who.Contains("straight");
                        head.dormant = !string.IsNullOrEmpty(pr.data.who) && pr.data.who.Contains("herd");
                        if (!string.IsNullOrEmpty(pr.data.text) && float.TryParse(pr.data.text, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float ph)) head.phase = ph;
                        break;
                    case "disc":
                        if (Story.Has("on_" + pr.data.id)) pr.SetSprite(pr.data.s + "_lit", pr.data.px, pr.data.py);
                        break;
                }
            }
            foreach (var pr in broken) { map.props.Remove(pr); pr.Clear(); }             // (its block of wall goes with it: Clear takes the solid too)
            foreach (var pr in down) { map.props.Remove(pr); pr.Clear(); }          // a wall he brought down on an earlier visit
            foreach (var mk in map.data.markers)
                if (mk.kind == "pool")
                {
                    var a = Map.ToWorld(mk.x, mk.y + mk.h);
                    pools.Add(new Rect(a.x, a.y, mk.w / 16f, mk.h / 16f));
                }
            Plate.Setup(map);
            Stone.Setup(map);
            Inlay.Setup(map);
            Works.Setup(map);
            ShadowFog.Setup(map);
            Steps.Setup(map);
            Curtain.Setup(map);
            foreach (var g in gates) Put(g, Holds(g), true);
            map.PlatePressed += OnPlate;
            if (Player.I) Player.I.Interacted += OnNotify;
            Rooms.Entered += OnRoom;
            Twins();
        }

        IEnumerator ShoveOff(Prop hatch)
        {
            yield return null;
            var well = new Rect(hatch.basePos.x, hatch.basePos.y - hatch.data.h / 16f, hatch.data.w / 16f, hatch.data.h / 16f);
            foreach (var pr in map.props)
            {
                if (!pr || pr.Kind != "block" || pr.solid == null || !pr.solid.r.Overlaps(well)) continue;
                foreach (var d in new[] { Vector2.right, Vector2.left, Vector2.up, Vector2.down })
                    if (pr.Slide(d)) { Sfx.Play("block_push"); break; }
            }
        }

        void OnDestroy()
        {
            if (Player.I) Player.I.Interacted -= OnNotify;
            Rooms.Entered -= OnRoom;
            if (I == this) I = null;
        }

        void OnPlate(string id)
        {
            Story.Set("on_" + id);
        }

        void OnRoom(Room r)
        {
            if (!Rooms.I) return;
            // (he backed out of a room before he had cleared it: its bars go up behind him, or he could never go in again)
            foreach (var g in gates) if (g.shutter && g.armed && g.room != r.id) { g.armed = false; Put(g, Holds(g), true); }
            foreach (var g in gates)
                if (g.shutter && g.room == r.id && !g.armed && !Story.Has(ClearFlag(Game.I.CurrentMap, r.id)) && Rooms.I.Left(r) > 0)
                    StartCoroutine(Arm(g));
        }

        IEnumerator Arm(Gate g)
        {
            yield return new WaitForSeconds(0.3f);
            if (Rooms.I && Rooms.I.current != null && Rooms.I.current.id == g.room) g.armed = true;      // (he may have gone again)
        }

        /// <summary>He is standing where these bars come down. They wait until he is out from under them.</summary>
        static bool Under(Gate g)
        {
            var p = Player.I;
            if (!p || g.hatch) return false;
            var him = new Rect(p.pos - p.half - new Vector2(0.1f, 0.1f), p.half * 2 + new Vector2(0.2f, 0.2f));
            foreach (var pr in g.props) if (pr && pr.BarGround.width > 0 && pr.BarGround.Overlaps(him)) return true;
            return false;
        }

        void OnNotify(Prop pr)
        {
            if (pr && pr.Kind == "latch")
            {
                // the bar on the inside of a door: lifted once, and the door is a door again
                if (string.IsNullOrEmpty(pr.data.id) || Story.Has("on_" + pr.data.id)) return;
                Story.Set("on_" + pr.data.id);
                Sfx.Play("unlock", 1f, 0.02f);
                Fx.Dust(pr.basePos + new Vector2(0, 0.3f), 6);
                pr.Bar(false);
                pr.data.kind = "open";
                if (!string.IsNullOrEmpty(pr.data.say) && Story.I && !Story.I.Running) Story.Run(Story.Narrate(Story.ByNow(pr.data.say)));
                return;
            }
            var stone = pr ? Stone.Of(pr) : null;
            if (stone && stone.Mirror != 0) { stone.Turn(); return; }
            if (!pr || pr.Kind != "gong") return;
            if (Roofs.I && pr.data.id != null && pr.data.id.StartsWith("rk_bell"))          // (a storm bell: it does not open anything, it wakes them)
            {
                Noise.Make(pr.basePos, 26f);
                StartCoroutine(Swing(pr));
                Roofs.I.Ring();
                return;
            }
            Sfx.Play("gong", 1f, 0.02f);
            Noise.Make(pr.basePos, 26f);
            PixelView.I.Shake(1, 0.12f);
            StartCoroutine(Swing(pr));
            string id = pr.data.id;
            if (string.IsNullOrEmpty(id)) return;
            if (!string.IsNullOrEmpty(pr.data.who) && pr.data.who.Contains("toggle"))
            {
                if (Story.Has("on_" + id)) Story.Clear("on_" + id); else Story.Set("on_" + id);
            }
            else Story.Set("on_" + id);
        }

        IEnumerator Swing(Prop pr)
        {
            string s = pr.data.s;
            for (int i = 0; i < 6 && pr; i++)
            {
                pr.SetSprite(s + (i % 2 == 0 ? "_a" : "_b"), pr.data.px, pr.data.py);
                yield return new WaitForSeconds(0.07f + i * 0.012f);
            }
            if (pr) pr.SetSprite(s, pr.data.px, pr.data.py);
        }

        bool Cond(Gate g, string c)
        {
            int k = c.IndexOf(':');
            string key = k < 0 ? c : c.Substring(0, k), arg = k < 0 ? "" : c.Substring(k + 1);
            switch (key)
            {
                // (done, and the light has come along the floor from it to here)
                case "plate": case "gong": case "disc": case "on": return Story.Has("on_" + arg) && !Inlay.Busy(arg);
                case "off": return !Story.Has("on_" + arg);
                case "lit":
                    foreach (var id in arg.Split(',')) if (!Story.Has("on_" + id) || Inlay.Busy(id)) return false;
                    return true;
                case "clear": return Story.Has(ClearFlag(Game.I.CurrentMap, arg));
                case "flag": return Story.Has(arg);
                case "noflag": return !Story.Has(arg);
            }
            return false;
        }

        bool Holds(Gate g)
        {
            if (g.hatch && Story.Has("open_" + g.id)) return true;
            if (g.shutter && !g.armed) return true;
            foreach (var c in g.conds) if (!Cond(g, c)) return false;
            return true;
        }

        void Put(Gate g, bool open, bool quiet)
        {
            g.open = open;
            if (g.hatch)
            {
                foreach (var pr in g.props) if (pr) pr.sr.enabled = open;
                if (!open) return;
                Story.Set("open_" + g.id);
                if (quiet) return;
                Sfx.Play("stone_door", 0.9f, 0.03f);
                Sfx.Play("secret", 0.8f, 0);
                PixelView.I.Shake(2, 0.25f);
                foreach (var pr in g.props) if (pr) Fx.Dust(pr.basePos + new Vector2(0.9f, -0.7f), 9);
                if (!string.IsNullOrEmpty(g.say) && Story.Bump("said_" + g.id) == 0) Story.Run(Story.Narrate(Story.ByNow(g.say)));
                return;
            }
            Prop near = null;
            foreach (var pr in g.props)
            {
                if (!pr) continue;
                pr.Bar(!open);
                if (!near || (Player.I && Vector2.Distance(pr.basePos, Player.I.pos) < Vector2.Distance(near.basePos, Player.I.pos))) near = pr;
            }
            if (quiet || !near) return;
            if (g.door)
            {
                Sfx.Play("gate_open", 0.8f, 0.03f);
                Fx.Dust(near.basePos, 6);
                if (open && !string.IsNullOrEmpty(g.say) && Story.Bump("said_" + g.id) == 0) Story.Run(Story.Narrate(Story.ByNow(g.say)));
                return;
            }
            Sfx.Play(open ? "bars_up" : "bars_down", 0.9f, 0.03f);
            PixelView.I.Shake(open ? 1 : 2, 0.18f);
            foreach (var pr in g.props) if (pr) Fx.Dust(pr.basePos, 5);
            if (open && !string.IsNullOrEmpty(g.say) && Story.Bump("said_" + g.id) == 0) Story.Run(Story.Narrate(Story.ByNow(g.say)));
        }

        /// <summary>A door unlocked from one side is unlocked from the other.</summary>
        void Twins()
        {
            foreach (var pr in map.props)
                if (pr && (pr.Kind == "lockdoor" || pr.Kind == "bigdoor") && Story.Has("door_" + pr.data.id)) pr.Open(true);
        }

        void Update()
        {
            if (Game.Paused) return;
            var p = Player.I;
            scan -= Time.deltaTime;
            if (scan <= 0)
            {
                scan = 0.15f;
                Twins();
                // fires that have been lit stay lit, and a dark room with all its fires burning is dark no longer
                foreach (var pr in map.props)
                    if (pr && pr.Kind == "brazier" && pr.lit && !string.IsNullOrEmpty(pr.data.id) && !Story.Has("on_" + pr.data.id)) Story.Set("on_" + pr.data.id);
                if (Rooms.I)
                {
                    var rooms = Rooms.I;
                    foreach (var r in rooms.all)
                    {
                        if (!r.Is("dark") || Story.Has("lit_" + Game.I.CurrentMap + "_" + r.id)) continue;
                        int fires = 0, lit = 0;
                        foreach (var pr in map.props)
                            if (pr && pr.Kind == "brazier" && r.rect.Contains(pr.basePos)) { fires++; if (pr.lit) lit++; }
                        if (fires > 0 && lit == fires)
                        {
                            Story.Set("lit_" + Game.I.CurrentMap + "_" + r.id);
                            Sfx.Play("secret", 0.8f, 0);
                        }
                    }
                    // a room with nothing left alive in it is cleared, for good
                    var cur = rooms.current;
                    if (cur != null && !Rooms.Sliding && !Story.Has(ClearFlag(Game.I.CurrentMap, cur.id)) && rooms.Left(cur) == 0 && HadEnemies(cur))
                        Story.Set(ClearFlag(Game.I.CurrentMap, cur.id));
                }
            }
            foreach (var g in gates)
            {
                bool want = Holds(g);
                if (want != g.open && (want || !Under(g))) Put(g, want, false);
            }
            Shine(p);
        }

        bool HadEnemies(Room r)
        {
            foreach (var mk in map.data.markers)
                if (mk.kind == "enemy" && r.rect.Contains(Map.ToWorld(mk.x, mk.y))) return true;
            return false;
        }

        // ---------------------------------------------------------------------------- light off the shield
        /// <summary>Standing in a pool of moonlight with the mirror shield raised, Azar throws the light where he faces. A stone with
        /// a mirror on it throws it on round the corner. Held on a sun disc for a moment, it lights it.</summary>
        void Shine(Player p)
        {
            bool on = false;
            if (p && p.Guarding && pools.Count > 0)
                foreach (var r in pools) if (r.Contains(p.pos)) on = true;
            if (!on)
            {
                if (beam) beam.Off();
                shine = 0; shining = null;
                return;
            }
            Vector2 dir = p.facing == Facing.Down ? Vector2.down : p.facing == Facing.Up ? Vector2.up : p.facing == Facing.Left ? Vector2.left : Vector2.right;
            Vector2 at = p.pos + dir * 0.5f;
            path.Clear();
            path.Add(at);
            // (the mirrors are not walls to it)
            foreach (var pr in map.props) { var s = Stone.Of(pr); if (s && s.Mirror != 0 && pr.solid != null) pr.solid.enabled = false; }
            Prop hit = null;
            Stone last = null;
            for (int turn = 0; turn < 9; turn++)
            {
                // how far the light goes before a wall takes it
                float reach = 0;
                for (; reach < 26f; reach += 0.25f)
                    if (Solids.Blocks(new Rect(at + dir * reach - new Vector2(0.08f, 0.08f), new Vector2(0.16f, 0.16f)), at + dir * reach, p)) break;
                Stone next = null;
                float nd = reach + 0.3f;
                foreach (var pr in map.props)
                {
                    var s = Stone.Of(pr);
                    if (!s || s.Mirror == 0 || s == last || (pr.data.layer != 0 && Dream.I && Dream.I.IsDreamAt(pr.basePos) != (pr.data.layer == 2))) continue;
                    var d = pr.basePos + new Vector2(0, 0.4f) - at;
                    float along = Vector2.Dot(d, dir), off = Mathf.Abs(d.x * dir.y - d.y * dir.x);
                    if (along > 0.3f && along < nd && off < 0.52f) { nd = along; next = s; }
                }
                if (next)
                {
                    at += dir * nd;
                    path.Add(at);
                    dir = next.Throw(dir);
                    last = next;
                    continue;
                }
                foreach (var pr in map.props)
                {
                    if (!pr || pr.Kind != "disc") continue;
                    var d = pr.basePos - at;
                    float along = Vector2.Dot(d, dir), off = Mathf.Abs(d.x * dir.y - d.y * dir.x);
                    if (along > 0 && along < reach + 1.2f && off < 0.75f) { hit = pr; reach = Mathf.Min(reach, along); }
                }
                path.Add(at + dir * reach);
                break;
            }
            foreach (var pr in map.props) { var s = Stone.Of(pr); if (s && s.Mirror != 0 && pr.solid != null) pr.solid.enabled = true; }
            if (!beam) beam = Beam.Create(transform);
            beam.Draw(path, 0.9f);
            if (hit && !Story.Has("on_" + hit.data.id))
            {
                if (shining != hit) { shining = hit; shine = 0; }
                shine += Time.deltaTime;
                if (shine > 0.55f)
                {
                    Story.Set("on_" + hit.data.id);
                    hit.SetSprite(hit.data.s + "_lit", hit.data.px, hit.data.py);
                    var glow = LightBlob.Create(hit.transform, hit.basePos + new Vector2(0, 1.5f), 4.2f, new Color(1f, 0.86f, 0.5f), 0.8f, true);
                    glow.height = 1.5f;
                    Sfx.Play("disc_lit", 1f, 0);
                    PixelView.I.Shake(1, 0.2f);
                    Fx.Sparks(hit.basePos + new Vector2(0, 1.5f), new Color(1f, 0.9f, 0.5f), 12);
                }
            }
            else { shining = null; shine = 0; }
        }
    }
}
