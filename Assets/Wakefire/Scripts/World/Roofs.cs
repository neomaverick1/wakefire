// The roofs, and the one rule of them: what sits on them is stone until a storm bell is struck.
// Struck, it is storm-hour: the clouds come over, the rain comes down, and every one of them opens its eyes. About half a minute of that; then the hum of the bell dies and
// they are stone again WHERE THEY STAND. Struck a second time inside the hour, the bell ends it there and then. So it is his to say when they stop; and where they stand when it
// stops is where they are for good, or until the next time.
//   one that leaps from ledge to ledge lies across a gap on two of them: stone there, he is a bridge
//   one that flies comes down on a pole; and the next stroke of the bell brings the lightning down the pole he is on
//   one is a block like any other stone, until he wakes with something in front of him to hit
//   one holds a gate for whoever can stand in front of him and not move
// They do not answer to a button. They speak to somebody who stands still beside them.
// What each of them says, and what it is all for, is Story/StoryRook.cs; the roofs themselves are Art/pixel/roofs_map.py.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public class Roofs : MonoBehaviour
    {
        public static Roofs I;
        /// <summary>How long one stroke of the bell lasts, in seconds.</summary>
        public static float HourLasts = 34f;
        public static bool StormHour => I && I.hour;
        /// <summary>How long he has stood still, in seconds, as they count it: no stick, no button, and nobody shoving him.</summary>
        public static float Stillness => I ? I.stillFor : 0f;

        const float Sits = 2.1f;                // how long one that goes about stays on a ledge
        const float Breath = 2.0f;              // how long one has to stand still before they take it for conversation
        public const float TenBreaths = 10f;    // ...and in front of the warden of the gate
        static readonly Color Amber = new Color(1f, 0.60f, 0.16f);

        /// <summary>One of them, and where it has got to.</summary>
        public class One
        {
            public Npc n;
            public string id, kind;
            public LightBlob eyes;
            public Vector2[] ledges = new Vector2[0];
            public Rect[] gaps = new Rect[0];           // (the gap each ledge lies over; an empty one: none)
            public int at;
            public float clock;
            public bool moving, lies, spokenOut;
            public float high;                          // how far off the roof he sits
        }
        public readonly List<One> all = new List<One>();
        public One Find(string id) { foreach (var o in all) if (o.id == id) return o; return null; }

        Map map;
        bool hour, breaking, punching;
        float left, stillFor, nextTalk, feetClock, feetAt;
        readonly List<Prop> fog = new List<Prop>();
        readonly Dictionary<Prop, Vector2> fogAt = new Dictionary<Prop, Vector2>();
        Prop feet, wall, brute, rod, hoard;
        public float Left => hour ? left : 0f;
        public bool Lies(string id) { var o = Find(id); return o != null && o.lies; }
        /// <summary>How long he has stood on the two hollows in front of the gate.</summary>
        public float OnFeet => feetClock;

        public static void Begin(Map m)
        {
            var r = m.gameObject.AddComponent<Roofs>();
            r.map = m; I = r;
            r.feet = m.Find("rk_feet"); r.wall = m.Find("rk_wall"); r.brute = m.Find("rk_brute"); r.rod = m.Find("rk_rod");
            if (r.feet) r.feet.sr.sortingOrder = -31996;
            foreach (var p in m.props) if (p && p.Kind == "rkfog") { r.fog.Add(p); r.fogAt[p] = p.transform.position; if (Story.Has("rk_fog_gone")) p.sr.enabled = false; }
            if (r.rod) r.rod.sr.enabled = Story.Has("rk_rod_set");
            r.hoard = m.Find("rk_rod_chest");
            if (Story.Has("rk_wall_down")) { r.Gone(r.wall); r.Gone(r.brute); }
            else if (r.hoard) { r.hoard.data.kind = "hid"; r.hoard.sr.enabled = false; }          // (nobody opens a chest through a wall)
        }

        void OnDestroy()
        {
            if (I == this) I = null;
            Sky.StormHour = false;
        }

        void Gone(Prop p) { if (!p) return; map.props.Remove(p); p.Clear(); }

        /// <summary>One of them is put down where the map has it: stone.</summary>
        public One Put(Npc n, string kind, params Vector2[] ledges)
        {
            var o = new One { n = n, id = n.id, kind = kind, ledges = ledges, gaps = new Rect[ledges.Length] };
            all.Add(o);
            return o;
        }

        // ------------------------------------------------------------------------------ the bell
        /// <summary>A storm bell has been struck, by his hand, his blade or something he threw.</summary>
        public void Ring()
        {
            if (breaking || punching || (Story.I && Story.I.Running)) return;
            Sfx.Play("rook_bell", 1f, 0.01f);
            if (hour) { End(); return; }
            hour = true; left = HourLasts;
            Sky.Ensure();
            Sky.StormHour = true; Sky.I.ease = 0.8f;
            Sky.I.Strike(0.22f);
            Sfx.Play("thunder_near" + Random.Range(0, 3), 0.8f, 0.04f);
            PixelView.I.Shake(2, 0.4f);
            foreach (var o in all) StartCoroutine(Wake(o, Random.Range(0.05f, 0.45f)));
            if (brute && !Story.Has("rk_wall_down"))
            {
                var s = Stone.Of(brute);
                if (s && s.Seated) StartCoroutine(Punch());
                else brute.SetSprite("stone_brute_lit", brute.data.px, brute.data.py);
            }
            var h = Find("rook_finial");
            if (h != null && !h.moving && h.ledges.Length > 2 && h.at == 2 && !Story.Has("rk_fog_gone")) StartCoroutine(Bolt(h));
            if (!Story.Has("rk_first_hour")) { Story.Set("rk_first_hour"); Story.RunWhenFree(Story.I.RookFirst()); }
        }

        IEnumerator Wake(One o, float wait)
        {
            yield return new WaitForSeconds(wait);
            if (!hour || !o.n) yield break;
            if (o.lies) Up(o);
            Sfx.Play("rook_wake", Near(o.n.pos, 0.8f), 0.08f);
            o.n.anim.Play("wake", o.n.facing, true);
            if (!o.eyes) { o.eyes = LightBlob.Create(o.n.transform, o.n.pos + new Vector2(0, 0.95f + o.high), 1.5f, Amber, 0.6f, false); o.eyes.height = 0.9f; }
            for (int i = 0; i < 4; i++) Fx.Dust(o.n.pos + new Vector2(Random.Range(-0.5f, 0.5f), Random.Range(0.1f, 1.0f) + o.high), 1);
            yield return new WaitForSeconds(0.55f);
            if (!hour || !o.n) yield break;
            o.n.Settle("idle");
            o.clock = 0;
        }

        void End()
        {
            hour = false; left = 0;
            Sky.StormHour = false; if (Sky.I) Sky.I.ease = 1.6f;
            Sfx.Play("rook_hum", 0.9f, 0f);
            foreach (var o in all) if (!o.moving) Still(o);
            if (brute && !Story.Has("rk_wall_down") && !(Stone.Of(brute) && Stone.Of(brute).Seated)) brute.SetSprite("stone_brute", brute.data.px, brute.data.py);
        }

        void Still(One o)
        {
            if (!o.n) return;
            o.n.Settle("stone");
            Sfx.Play("rook_stone", Near(o.n.pos, 0.7f), 0.1f);
            if (o.eyes) { Destroy(o.eyes.gameObject); o.eyes = null; }
            if (o.at < o.gaps.Length && o.gaps[o.at].width > 0) Down(o);
        }

        /// <summary>Stone, across a gap: there is a way over it, and he is it.</summary>
        void Down(One o)
        {
            o.lies = true;
            Pits(o.gaps[o.at], false);
            if (o.n.solid != null) o.n.solid.enabled = false;
            o.n.orderBias = -9000;                      // (he is a piece of the floor: whoever walks on him is drawn over him)
        }

        void Up(One o)
        {
            o.lies = false;
            var g = o.gaps[o.at];
            var p = Player.I;
            // (he does not get up with somebody on his back: whoever is on it is put off on the nearer side)
            if (p && g.Overlaps(new Rect(p.pos - p.half, p.half * 2)))
            {
                p.pos = new Vector2(p.pos.x < g.center.x ? g.xMin - 0.45f : g.xMax + 0.45f, p.pos.y);
                Fx.Dust(p.pos, 4);
            }
            Pits(g, true);
            if (o.n.solid != null) o.n.solid.enabled = true;
            o.n.orderBias = 0;
        }

        static void Pits(Rect g, bool on)
        {
            foreach (var s in Solids.All)
                if (s.pit && s.r.xMin >= g.xMin - 0.02f && s.r.xMax <= g.xMax + 0.02f && s.r.yMin >= g.yMin - 0.02f && s.r.yMax <= g.yMax + 0.02f) s.enabled = on;
        }

        static float Near(Vector2 at, float loud) { var p = Player.I; return p ? Mathf.Lerp(loud, loud * 0.12f, Vector2.Distance(at, p.pos) / 14f) : loud; }

        // ------------------------------------------------------------------------------ what goes on
        void Update()
        {
            if (Game.Paused || !Player.I || !map) return;
            float dt = Time.deltaTime;
            bool told = Story.I && Story.I.Running;
            Drift();
            Breathe(dt, told);
            if (!hour || told) return;
            if (!punching && !breaking && (left -= dt) <= 0) { End(); return; }
            foreach (var o in all)
            {
                if (o.moving || o.ledges.Length < 2 || !Goes(o)) continue;
                if ((o.clock += dt) < Sits) continue;
                int next = (o.at + 1) % Ledges(o);
                StartCoroutine(Leap(o, next));
            }
        }

        /// <summary>A herald does not fly without his bell; and there are two poles until somebody puts up the third.</summary>
        static bool Goes(One o) => o.kind != "herald" || Story.Has("rk_belled");
        static int Ledges(One o) => o.kind == "herald" && !Story.Has("rk_rod_set") ? 2 : o.ledges.Length;

        IEnumerator Leap(One o, int to)
        {
            o.moving = true; o.clock = 0;
            bool flies = o.kind == "herald";
            Vector2 a = o.n.pos, b = o.ledges[to];
            if (Mathf.Abs(b.x - a.x) > 0.5f) o.n.facing = b.x < a.x ? Facing.Left : Facing.Right;          // (it looks where it is going)
            o.n.anim.Play("walk", o.n.facing, true);
            Sfx.Play(flies ? "rook_wings" : "rook_leap", Near(a, 0.6f), 0.08f);
            if (flies) Sfx.Play("vell_bell", Near(a, 0.25f), 0.2f);
            float far = Vector2.Distance(a, b), time = flies ? 0.9f : 0.42f + far * 0.03f, high = flies ? 0.9f : 1.0f + far * 0.12f;
            for (float t = 0; t < 1f && o.n;)
            {
                yield return null;
                if (Game.Paused) continue;
                t = Mathf.Min(1f, t + Time.deltaTime / time);
                float k = t * t * (3f - 2f * t);
                o.n.pos = Vector2.Lerp(a, b, k);
                o.n.lift = o.high + 4f * high * t * (1f - t);
                o.n.Shift();
            }
            if (!o.n) yield break;
            o.at = to; o.n.pos = b; o.n.lift = o.high; o.n.Shift();
            o.moving = false;
            Sfx.Play("rook_land", Near(b, 0.5f), 0.08f);
            if (!flies) Fx.Dust(b, 3);
            if (hour) o.n.Settle("idle"); else Still(o);
        }

        // ---- the bolt down the pole, and what fog thinks of it
        IEnumerator Bolt(One o)
        {
            breaking = true;
            yield return new WaitForSeconds(0.9f);
            Sky.I.Strike(0.02f, 0.5f);
            Sfx.Play("thunder_near0", 1f, 0f);
            PixelView.I.Shake(4, 0.7f);
            var at = o.ledges[2] + new Vector2(0, 2.6f);
            for (int i = 0; i < 5; i++) { Fx.Sparks(at + Random.insideUnitCircle * 0.4f, new Color(0.85f, 0.94f, 1f), 7); yield return new WaitForSeconds(0.06f); }
            Story.Set("rk_fog_gone");
            for (float t = 0; t < 1f; t += Time.deltaTime / 1.1f)
            {
                foreach (var p in fog) if (p) { var c = p.sr.color; c.a = 1f - t; p.sr.color = c; }
                yield return null;
            }
            foreach (var p in fog) Gone(p);
            fog.Clear();
            breaking = false;
            Story.RunWhenFree(Story.I.RookFogGone());
        }

        /// <summary>Fog never quite stands still, not even when it has been told to stay where it is.</summary>
        void Drift()
        {
            for (int i = 0; i < fog.Count; i++)
                if (fog[i] && fog[i].sr.enabled) fog[i].transform.position = fogAt[fog[i]] + new Vector2(Mathf.Round(Mathf.Sin(Time.time * 0.55f + i * 1.9f) * 3f) / 16f, Mathf.Round(Mathf.Sin(Time.time * 0.8f + i * 2.7f) * 1.4f) / 16f);
        }

        // ---- the blow
        IEnumerator Punch()
        {
            punching = true;
            var at = brute.basePos;
            var n = Npc.Create("rook_lintel", at, "rook_brute", "stone", WorldLayer.Waking, Facing.Down, false);
            brute.sr.enabled = false;
            foreach (var l in brute.GetComponentsInChildren<LightBlob>()) if (l) Destroy(l.gameObject);
            n.anim.Play("wake", Facing.Down, true);
            var eyes = LightBlob.Create(n.transform, at + new Vector2(0, 0.9f), 2.2f, Amber, 0.9f, true);
            Sfx.Play("rook_wake", Near(at, 1f), 0f);
            yield return new WaitForSeconds(0.8f);
            n.Settle("idle");
            yield return new WaitForSeconds(0.5f);
            n.anim.Play("walk", Facing.Down, true);
            for (float t = 0; t < 1f; t += Time.deltaTime / 0.34f) { n.pos = at + new Vector2(0, -0.35f * t); yield return null; }        // (he leans back first)
            for (float t = 0; t < 1f; t += Time.deltaTime / 0.09f) { n.pos = at + new Vector2(0, -0.35f + 0.85f * t); yield return null; }
            Sfx.Play("rook_punch", Near(at, 1f), 0f);
            PixelView.I.Shake(5, 0.6f);
            HitStop.Do(0.06f);
            Story.Set("rk_wall_down");
            var w = wall ? wall.basePos : at;
            for (int i = 0; i < 16; i++) Fx.Dust(w + new Vector2(Random.Range(-0.7f, 0.7f), Random.Range(0f, 1.6f)), 1);
            for (int i = 0; i < 18; i++)
                Fx.Spawn(w + new Vector2(Random.Range(-0.6f, 0.6f), Random.Range(0.1f, 1.5f)), Random.insideUnitCircle * 3.2f + Vector2.down * 1.2f, 0.5f, Random.Range(2f, 5f), Random.Range(0.35f, 0.7f),
                    new Color(0.62f, 0.34f, 0.24f), new Color(0.24f, 0.12f, 0.14f), 16f, i % 3 == 0 ? 2 : 1);
            Gone(wall); Gone(brute); wall = brute = null;
            if (hoard) { hoard.data.kind = "chest"; hoard.sr.enabled = true; }
            yield return new WaitForSeconds(0.5f);
            // he moves over, so that what he has opened can be got at
            var spot = at + new Vector2(-2.6f, -0.4f);
            n.anim.Play("walk", Facing.Down, true);
            for (float t = 0; t < 1f; t += Time.deltaTime / 1.5f) { n.pos = Vector2.Lerp(at, spot, t); yield return null; }
            Destroy(eyes.gameObject);
            Destroy(n.gameObject);
            Story.I.RookLintel(spot, hour);
            punching = false;
            Story.RunWhenFree(Story.I.RookPunched());
        }

        // ------------------------------------------------------------------------------ standing still, which is how they talk
        void Breathe(float dt, bool told)
        {
            var p = Player.I;
            bool still = !told && (p.state == Player.State.Free || p.state == Player.State.Guard) && p.Moved.sqrMagnitude < 0.0025f && Controls.MoveVector.sqrMagnitude < 0.02f && !Controls.Any;
            stillFor = still ? stillFor + dt : 0f;
            // ---- the two hollows, and the one who is looking at them
            bool on = hour && feet && !Story.Has("rk_gate_open") && Story.Has("rk_told_feet") && Mathf.Abs(p.pos.x - feet.basePos.x) < 0.7f && p.pos.y > feet.basePos.y - 0.1f && p.pos.y < feet.basePos.y + 1.1f;
            if (on && still)
            {
                float was = feetClock; feetClock += dt;
                left = Mathf.Max(left, 3f);                                     // (he would not think of letting the hour end on somebody who is standing so well)
                var w = Find("rook_eave");
                if ((int)was != (int)feetClock)
                {
                    Sfx.Play("rook_beads", 0.35f + 0.04f * feetClock, 0f);
                    if (w != null && w.n) w.n.lift = (int)feetClock % 2 == 0 ? 0f : 1f / 16f;
                    if ((int)feetClock == 3 || (int)feetClock == 7) { Sky.I.Strike(0.10f); Sfx.Play("thunder_near" + Random.Range(0, 3), 0.9f, 0.05f); PixelView.I.Shake(2, 0.4f); }
                }
                if (feetClock >= TenBreaths)
                {
                    feetClock = 0; Story.Set("rk_gate_open");
                    if (w != null && w.n) w.n.lift = 0f;
                    Story.RunWhenFree(Story.I.RookPassed());
                }
                return;
            }
            if (feetClock > 0)
            {
                if (feetClock > 1f && hour) { Sfx.Play("rook_thud", 0.8f, 0.03f); PixelView.I.Shake(1, 0.1f); if (!told && Story.Bump("rk_moved") == 0) Story.RunWhenFree(Story.I.RookMoved()); }
                feetClock = 0;
                var w = Find("rook_eave"); if (w != null && w.n) w.n.lift = 0f;
            }
            if (!hour || told || breaking || punching) return;
            One best = null; float bd = 1.9f;
            foreach (var o in all)
            {
                if (!o.n || o.moving) continue;
                float d = Vector2.Distance(o.n.pos, p.pos);
                if (d > 2.6f) o.spokenOut = false;
                if (d < bd && !o.spokenOut) { bd = d; best = o; }
            }
            if (best == null || stillFor < Breath || Time.time < nextTalk) return;
            stillFor = 0; nextTalk = Time.time + 0.6f;
            Story.Run(Story.I.RookSays(best), best.n);
        }
    }

    public partial class Player
    {
        /// <summary>What the Rook gave him: a moment's standing still, and he is stone to anybody who looks, and to anything that hits him, until he moves.</summary>
        public bool Patient => stillClock > 1.5f && state == State.Free && Story.Has("item_patience");
        float stillClock;

        void Patience(float dt)
        {
            bool still = state == State.Free && Moved.sqrMagnitude < 0.0025f && Controls.MoveVector.sqrMagnitude < 0.02f && !Controls.Any && !(Story.I && Story.I.Running) && !Rooted;
            bool was = Patient;
            stillClock = still ? stillClock + dt : 0f;
            if (Patient)
            {
                if (!was) { Sfx.Play("rook_stone", 0.6f, 0.05f); Fx.Dust(pos, 3); }
                health.invulnerable = Mathf.Max(health.invulnerable, 0.12f);
            }
            else if (was) { Sfx.Play("rook_wake", 0.35f, 0.08f); Fx.Dust(pos, 3); }
        }
    }
}
