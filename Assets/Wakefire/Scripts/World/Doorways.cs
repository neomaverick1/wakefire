// Ways in and out that are walked through. The map says where the opening is on the picture ("doorway": its foot, its width and
// how high the lintel is); this takes him in at it, under the lintel and into the dark or the lamplight of the room, while the
// picture goes; and on the far side he comes out of the opening he should be coming out of, over the sill, and is let go of.
// A door that hangs in one stands ajar, swings in when he comes up to it, and is pulled to when he has gone.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public static class Doorways
    {
        /// <summary>One opening. way: the way he goes to go in at it. hole: what can be seen through it (world). lit: there is a lamp in there.</summary>
        public class Hole
        {
            public Vector2 way;
            public Rect hole;
            public bool stair;
            public Color light;             // what burns in there
            /// <summary>Not in at a wall but down through a floor: the rim of it hides what of him is under it.</summary>
            public bool into;
            /// <summary>Not made for a man to walk through: a drain, a burrow, the gate on the Hill. He bends double.</summary>
            public bool low;
            public Vector2 Foot => way.y > 0 ? new Vector2(hole.center.x, hole.yMin) : way.y < 0 ? new Vector2(hole.center.x, hole.yMax)
                                 : way.x > 0 ? new Vector2(hole.xMin, hole.center.y) : new Vector2(hole.xMax, hole.center.y);
        }

        const float Pace = 3.1f, StairPace = 2.3f, LowPace = 2.2f;
        static float PaceOf(Hole h) => h.stair ? StairPace : h.low ? LowPace : Pace;

        /// <summary>A story has begun on the other side of the door: he is where it thinks he is, and what follows is its business.</summary>
        static bool Told => Story.I && Story.I.Running;

        static Hole Of(MarkerJson mk)
        {
            var a = Map.ToWorld(mk.x, mk.y + mk.h);
            var h = new Hole { hole = new Rect(a.x, a.y, mk.w / 16f, mk.h / 16f), light = mk.text == "lit" ? new Color(0.78f, 0.50f, 0.28f) : mk.text == "dead" ? new Color(0.28f, 0.56f, 0.52f) : mk.text == "fig" ? new Color(0.52f, 0.34f, 0.62f) : new Color(0.12f, 0.11f, 0.19f), stair = mk.id == "stair", into = mk.who == "into" };
            h.way = mk.who == "down" ? Vector2.down : mk.who == "left" ? Vector2.left : mk.who == "right" ? Vector2.right : Vector2.up;
            h.low = h.way.y > 0 && !h.into && mk.h < 23;
            return h;
        }

        /// <summary>The opening that this way out goes out by (nothing: it is a road off the edge of the map, a hole in the ground...).</summary>
        public static Hole For(MarkerJson exit)
        {
            var a = Map.ToWorld(exit.x, exit.y + exit.h);
            return Find(new Rect(a.x, a.y, exit.w / 16f, exit.h / 16f), Vector2.zero, 1.0f);
        }

        /// <summary>The opening behind a man who has just come in here, with his back to it.</summary>
        public static Hole Behind(Vector2 at, Vector2 facing) => Find(new Rect(at - facing * 0.9f - Vector2.one * 0.35f, Vector2.one * 0.7f), -facing, 2.4f);

        static Hole Find(Rect r, Vector2 way, float within)
        {
            var map = Map.Current;
            if (!map) return null;
            Hole best = null; float bd = within;
            foreach (var mk in map.data.markers)
            {
                if (mk.kind != "doorway" || !Map.Wanted(mk.need)) continue;
                var h = Of(mk);
                if (way != Vector2.zero && Vector2.Dot(way, h.way) < 0.9f) continue;
                var f = h.Foot;
                float side = Mathf.Max(0, Mathf.Max(r.xMin - f.x, f.x - r.xMax)), along = Mathf.Max(0, Mathf.Max(r.yMin - f.y, f.y - r.yMax));
                if (h.way.x != 0) (side, along) = (along, side);
                float d = along + side * 2.5f;
                if (d < bd) { bd = d; best = h; }
            }
            return best;
        }

        /// <summary>In he goes: he is taken through it, and the picture is gone by the time there is nothing of him left to see.</summary>
        public static IEnumerator In(Player p, Hole h)
        {
            StreetDoor.Hold(h.Foot, 1.2f);
            float pace = PaceOf(h), far = 0;
            bool sunk = false;
            p.Face(FacingOf(h.way));
            p.SetState(Player.State.Cutscene, h.low ? "duck" : "run");
            p.Through(h);
            Game.I.StartCoroutine(Fade.Out(0.36f));
            while (Fade.Amount < 0.995f && far < 3f)
            {
                Along(p, h, pace);
                far += pace * Time.deltaTime;
                // (down a stair in the floor: a step on to it, and then he goes down more than he goes along)
                if (h.into && p.pos.y > h.hole.yMin + 0.22f) sunk = true;
                if (sunk) p.march = new Vector2(p.march.x, -4.4f);
                yield return null;
            }
            p.march = Vector2.zero;
            p.Through(null);
        }

        /// <summary>And out: from inside the opening to where the map says he should stand.</summary>
        public static IEnumerator Out(Player p, Hole h)
        {
            var to = p.pos;
            var way = -h.way;
            if (h.into) { yield return Up(p, h, to); yield break; }
            // (down a flight: he is let go of a step or two out of the doorway, and has the rest of it to himself)
            if (Vector2.Dot(to - h.Foot, way) > 1.5f) to = h.Foot + way * 1.2f + Vector2.Scale(to - h.Foot, new Vector2(Mathf.Abs(way.y), Mathf.Abs(way.x)));
            float pace = PaceOf(h), off = Mathf.Max(0.9f, Vector2.Dot(to - h.Foot, way) + (h.way.y < 0 ? 0.55f : 0.8f));
            StreetDoor.Hold(h.Foot, 1.0f, true);
            p.pos = to - way * off;
            p.transform.position = new Vector3(p.pos.x, p.pos.y, 0);
            p.Through(h);
            p.Face(FacingOf(way));
            p.SetState(Player.State.Cutscene, h.low ? "duck" : "run");
            Game.I.StartCoroutine(Fade.In(0.26f));
            for (float t = 0; t < 1.2f; t += Time.deltaTime)
            {
                float left = Vector2.Dot(to - p.pos, way);
                if (left < 0.04f || Told) break;
                p.march = way * Mathf.Min(pace, left / Mathf.Max(0.001f, Time.deltaTime));
                yield return null;
            }
            p.march = Vector2.zero;
            p.pos = to;
            p.Through(null);
            while (Fade.Amount > 0.01f) yield return null;
        }

        /// <summary>Up out of a stair in the floor: his head, his shoulders, all of him; and over the rim.</summary>
        static IEnumerator Up(Player p, Hole h, Vector2 to)
        {
            float rim = h.hole.yMin, top = rim + 0.24f;
            p.pos = new Vector2(h.hole.center.x, rim - 1.5f);
            p.transform.position = new Vector3(p.pos.x, p.pos.y, 0);
            p.Through(h);
            p.Face(Facing.Down);
            p.SetState(Player.State.Cutscene, "run");
            Game.I.StartCoroutine(Fade.In(0.26f));
            for (float t = 0; t < 0.9f && p.pos.y < top - 0.02f && !Told; t += Time.deltaTime)
            {
                p.march = new Vector2(0, Mathf.Min(4.2f, (top - p.pos.y) / Mathf.Max(0.001f, Time.deltaTime)));
                yield return null;
            }
            p.OverRim = true;
            for (float t = 0; t < 0.8f && p.pos.y > to.y + 0.04f && !Told; t += Time.deltaTime)
            {
                p.march = (to - p.pos).normalized * Mathf.Min(StairPace * 1.2f, (to - p.pos).magnitude / Mathf.Max(0.001f, Time.deltaTime));
                yield return null;
            }
            p.OverRim = false;
            p.march = Vector2.zero;
            p.pos = to;
            p.Through(null);
            while (Fade.Amount > 0.01f) yield return null;
        }

        /// <summary>No doorway: a road, off the edge of the map. He goes on walking, and he comes in walking.</summary>
        public static IEnumerator Leave(Player p, Vector2 way)
        {
            Game.I.StartCoroutine(Fade.Out(0.24f));
            p.SetState(Player.State.Cutscene, "run");
            p.march = way * Pace * 1.25f;
            while (Fade.Amount < 0.995f) yield return null;
            p.march = Vector2.zero;
        }

        public static IEnumerator Arrive(Player p)
        {
            var to = p.pos;
            Vector2 way = p.Dir, from = to - way * 0.95f;
            Game.I.StartCoroutine(Fade.In(0.24f));
            if (Solids.Clear(from, to, p.half, none, p) && !Solids.Overlaps(new Rect(from - p.half, p.half * 2), from, p))
            {
                p.pos = from;
                p.transform.position = new Vector3(from.x, from.y, 0);
                p.SetState(Player.State.Cutscene, "run");
                for (float t = 0; t < 0.6f; t += Time.deltaTime)
                {
                    float left = Vector2.Dot(to - p.pos, way);
                    if (left < 0.04f || Told) break;
                    p.march = way * Mathf.Min(Pace * 1.25f, left / Mathf.Max(0.001f, Time.deltaTime));
                    yield return null;
                }
                p.march = Vector2.zero;
                p.pos = to;
            }
            while (Fade.Amount > 0.01f) yield return null;
        }
        static readonly List<Solid> none = new List<Solid>();

        // ---- ladders that go up out of a room, into the dark over it (Art/pixel/dkit.py, ladder)
        /// <summary>The ladder whose foot is here, as something to be climbed; or nothing.</summary>
        public static MarkerJson LadderAt(Vector2 at)
        {
            var map = Map.Current;
            if (map)
                foreach (var mk in map.data.markers)
                    if (mk.kind == "warp" && mk.id == "ladder" && Vector2.Distance(Map.ToWorld(mk.x + 7, mk.y + 14), at) < 1.1f)
                        return new MarkerJson { kind = "rail", who = "ladder", x = mk.x + 7, y = mk.y + 12, w = 0, h = -40 };
            return null;
        }

        public static IEnumerator UpLadder(Player p, MarkerJson rail)
        {
            p.ClimbOn(rail, true);
            bool dark = false;
            for (float t = 0; t < 3f && p.OnRail && Fade.Amount < 0.995f; t += Time.deltaTime)
            {
                if (!dark && p.Climbed > 1.15f) { dark = true; Game.I.StartCoroutine(Fade.Out(0.42f)); }
                yield return null;
            }
            if (!dark) yield return Fade.Out(0.2f);
            p.DropRail();
            p.SetState(Player.State.Cutscene, "idle");
        }

        public static IEnumerator DownLadder(Player p, MarkerJson rail)
        {
            var to = p.pos;
            p.ClimbOn(rail, false, 2.25f);
            p.transform.position = new Vector3(p.pos.x, p.pos.y, 0);
            Game.I.StartCoroutine(Fade.In(0.30f));
            for (float t = 0; t < 3f && p.OnRail; t += Time.deltaTime) yield return null;
            p.DropRail();
            p.SetState(Player.State.Cutscene, "idle");
            p.Face(Facing.Down);
            p.pos = to;
            while (Fade.Amount > 0.01f) yield return null;
        }

        static void Along(Player p, Hole h, float pace)
        {
            // in at the middle of it, or as near the middle as it is wide
            float half = Mathf.Max(0, (Mathf.Abs(h.way.y) > 0 ? h.hole.width : h.hole.height) / 2f - 0.42f);
            Vector2 side = new Vector2(Mathf.Abs(h.way.y), Mathf.Abs(h.way.x)), off = Vector2.Scale(p.pos - h.Foot, side);
            var want = Vector2.ClampMagnitude(off, half) - off;
            p.march = h.way * pace + Vector2.ClampMagnitude(want * 9f, 2.6f);
        }

        static Facing FacingOf(Vector2 d) => d.y > 0.5f ? Facing.Up : d.y < -0.5f ? Facing.Down : d.x > 0 ? Facing.Right : Facing.Left;
    }

    public partial class Player
    {
        /// <summary>The opening he is being taken through, if he is.</summary>
        public Doorways.Hole Passing { get; private set; }
        /// <summary>He is standing at the head of a stair in the floor: the rim of it is under his feet, and not in front of him.</summary>
        public bool OverRim;
        static readonly int HoleId = Shader.PropertyToID("_Hole"), HoleDarkId = Shader.PropertyToID("_HoleDark");

        /// <summary>Into an opening and out of sight in it, or out of one (null: he is out of it, and walls are walls again).</summary>
        public void Through(Doorways.Hole h)
        {
            Passing = h;
            var mat = anim.sr.sharedMaterial;
            if (h == null) { mat.SetVector(HoleId, Vector4.zero); mat.SetVector(HoleDarkId, Vector4.zero); shadow.enabled = true; return; }
            Pass();
        }

        /// <summary>Every frame of it: what shows of him, and how much of the light of the room he left still reaches him.</summary>
        void Pass()
        {
            var h = Passing;
            if (h == null) return;
            var mat = anim.sr.sharedMaterial;
            var r = h.hole;
            // (going up into it he is seen through the hole, and under the lintel; going down out of a room there is nothing over him)
            mat.SetVector(HoleId, h.into ? (OverRim ? Vector4.zero : new Vector4(r.xMin - 1f, r.xMax + 1f, r.yMin, -9999f)) : h.way.y > 0 ? new Vector4(r.xMin, r.xMax, r.yMin, r.yMax) : Vector4.zero);
            float deep = h.into ? Mathf.Clamp01((r.yMin - pos.y) / 1.4f) : Mathf.Clamp01(Vector2.Dot(pos - h.Foot, h.way) / 1.5f);
            var to = h.light;
            mat.SetVector(HoleDarkId, new Vector4(to.r, to.g, to.b, deep * deep * (3 - 2 * deep)));
            shadow.enabled = deep < 0.12f && !(h.into && !OverRim);
            if (h.into) anim.sr.sortingOrder = Map.Order(r.yMin) + 1;
            else if (h.way.y > 0 && pos.y > r.yMin - 0.05f) anim.sr.sortingOrder = Map.Order(r.yMin) + 3;            // (in the hole, not behind the wall it is in)
        }
    }

    /// <summary>The door of a house, on its hinge.</summary>
    public class StreetDoor : MonoBehaviour
    {
        static readonly List<StreetDoor> all = new List<StreetDoor>();
        Prop prop;
        Vector2 foot;
        float open, held, still;
        int shown = -1;
        bool wide;

        /// <summary>Every door of a map that hangs on a hinge gets one of these.</summary>
        public static void Setup(Map m)
        {
            foreach (var pr in m.props)
                if (pr && pr.Kind == "streetdoor" && !pr.GetComponent<StreetDoor>())
                {
                    var d = pr.gameObject.AddComponent<StreetDoor>();
                    d.prop = pr; d.foot = pr.basePos;
                    d.Show();
                }
        }

        void OnEnable() => all.Add(this);
        void OnDisable() => all.Remove(this);

        /// <summary>Somebody is going through the one that is here: it stays open for him.</summary>
        public static void Hold(Vector2 at, float seconds, bool already = false)
        {
            foreach (var d in all)
                if (Vector2.Distance(d.foot, at) < 0.6f) { d.held = Mathf.Max(d.held, seconds); if (already) { d.open = 3f; d.wide = true; d.Show(); } }
        }

        void Update()
        {
            var p = Player.I;
            if (!p || prop.data.frames == null) return;
            float dt = Time.deltaTime;
            held -= dt;
            Vector2 to = foot - p.pos;
            // he is coming to it: in front of it, near it, and going its way or standing at it
            bool near = p.pos.y < foot.y + 0.4f && Mathf.Abs(to.x) < 0.95f && to.y < 1.7f && to.y > -0.4f && !(p.Moved.y < -0.6f);
            bool want = held > 0 || (near && (p.Moved.y > 0.4f || wide || to.y < 0.75f));
            if (want) still = 0.35f; else { still -= dt; if (still > 0) want = wide; }
            if (want != wide)
            {
                wide = want;
                float loud = Mathf.Clamp01(1.25f - to.magnitude / 9f);
                if (loud > 0.05f)
                {
                    if (prop.data.who == "cloth") Sfx.Play("net_swish", 0.22f * loud, 0.12f);
                    else Sfx.Play(wide ? "door_open" : "door_shut", (wide ? 0.5f : 0.55f) * loud, 0.06f);
                }
            }
            open = Mathf.MoveTowards(open, wide ? 3f : 0f, dt * (wide ? 15f : 9f));
            Show();
        }

        void Show()
        {
            int f = Mathf.RoundToInt(open);
            if (f == shown) return;
            shown = f;
            prop.ShowFrame(f);
        }
    }
}
