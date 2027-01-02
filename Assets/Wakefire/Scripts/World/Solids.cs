// Top-down collision: every solid thing is an axis-aligned box in tile units, tagged with the
// world it exists in. Movers slide along walls one axis at a time, like the classic games.
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public class Solid
    {
        public Rect r;
        public WorldLayer layer;
        public bool enabled = true;
        public bool pit;          // water or a drop: walls you can't enter, that swallow you if the world changes under you
        public bool low;          // the edge of a raised floor: it stops feet, and nothing that is in the air
        public Vector2 drop;      // ...the way down off it (zero: there is none), and how far down that is, in tiles
        public float fall;
        public string gate;       // ...and what a man has to have seen to before he will go down it ("anchor": the Sleeper's Anchor, set down)
        public Object owner;
    }

    public static class Solids
    {
        static readonly List<Solid> all = new List<Solid>();
        public static IReadOnlyList<Solid> All => all;

        public static void Clear() => all.Clear();

        public static Solid Add(Rect r, WorldLayer layer = WorldLayer.Both, Object owner = null)
        {
            var s = new Solid { r = r, layer = layer, owner = owner };
            all.Add(s);
            return s;
        }

        public static void Remove(Solid s) => all.Remove(s);

        static bool Active(Solid s, Vector2 at)
        {
            if (!s.enabled) return false;
            if (s.layer == WorldLayer.Both || Dream.I == null) return true;
            bool dream = Dream.I.IsDreamAt(at);
            return (s.layer == WorldLayer.Dream) == dream;
        }

        /// <summary>Water or a drop at this point, in whichever world is there now (the bottom of the sea is dry in the dream).</summary>
        public static bool PitAt(Vector2 at)
        {
            var feet = new Rect(at - new Vector2(0.12f, 0.06f), new Vector2(0.24f, 0.12f));
            foreach (var s in all) if (s.pit && s.r.Overlaps(feet) && Active(s, at)) return true;
            return false;
        }

        public static bool Overlaps(Rect r, Vector2 at, Object ignore = null)
        {
            foreach (var s in all)
                if (s.owner != ignore && s.r.Overlaps(r) && Active(s, at)) return true;
            return false;
        }

        /// <summary>An edge with more than this much air under it (tiles) is the top of a wall: the side of a house, not a kerb.</summary>
        public const float TallEdge = 1.3f;

        /// <summary>For things in the air: walls and furniture stop them; water, drops and the edges of raised floors do not
        /// (the edge of a roof does: under it is the wall of the house).</summary>
        public static bool Blocks(Rect r, Vector2 at, Object ignore = null)
        {
            foreach (var s in all)
                if (!s.pit && !(s.low && s.fall <= TallEdge) && s.owner != ignore && s.r.Overlaps(r) && Active(s, at)) return true;
            return false;
        }

        /// <summary>Standing in the edge of a raised floor, which nothing should be (the world moved under him).</summary>
        public static bool InEdge(Rect r, Vector2 at)
        {
            // (an edge that is only there in the other world is no edge to him: awake, the kerb of a quay is a kerb, and it is
            // only for a dreamer that the sea has gone from under it and left a drop)
            foreach (var s in all)
                if (s.low && s.r.Overlaps(r) && Active(s, at)) return true;
            return false;
        }

        /// <summary>Everything solid that is on this spot now.</summary>
        public static void On(Rect r, Vector2 at, List<Solid> into, Object ignore = null)
        {
            into.Clear();
            foreach (var s in all) if (s.owner != ignore && s.r.Overlaps(r) && Active(s, at)) into.Add(s);
        }

        /// <summary>From here to there without going through anything but what he is already in?</summary>
        public static bool Clear(Vector2 from, Vector2 to, Vector2 half, List<Solid> but, Object ignore = null)
        {
            int n = Mathf.Max(1, Mathf.CeilToInt(Vector2.Distance(from, to) / 0.1f));
            for (int i = 1; i <= n; i++)
            {
                var p = Vector2.Lerp(from, to, i / (float)n);
                var r = new Rect(p - half, half * 2);
                foreach (var s in all) if (s.owner != ignore && s.r.Overlaps(r) && !but.Contains(s) && Active(s, p)) return false;
            }
            return true;
        }

        /// <summary>Is there a wall between these two points, or a thing that shuts a way (bars, a door, a gate), in whichever world is there? Furniture, people and creatures
        /// are neither: what is thrown goes over them. Nor are water, a drop, and the kerb of a raised floor.</summary>
        public static bool WallBetween(Vector2 a, Vector2 b)
        {
            int n = Mathf.Max(2, Mathf.CeilToInt(Vector2.Distance(a, b) / 0.1f));
            var h = new Vector2(0.08f, 0.06f);
            for (int i = 1; i < n; i++)
            {
                var q = Vector2.Lerp(a, b, i / (float)n);
                var r = new Rect(q - h, h * 2);
                foreach (var s in all)
                    if (!s.pit && !(s.low && s.fall <= TallEdge) && (!s.owner || (s.owner is Prop p && p.Shuts)) && s.r.Overlaps(r) && Active(s, q)) return true;
            }
            return false;
        }

        public static Solid FirstOverlap(Rect r, Vector2 at)
        {
            foreach (var s in all)
                if (s.r.Overlaps(r) && Active(s, at)) return s;
            return null;
        }

        static readonly List<Rect> near = new List<Rect>();

        /// <summary>He has walked into the jamb of a doorway, or the corner of a wall, and a little to one side the way is open: this
        /// takes him round it. A thumb on glass never points dead straight, so it counts for as good as straight when it nearly is, and
        /// when he is wedged in the corner itself it does not matter where it points. Walls only: whatever else is in his way (a door, a
        /// stone, somebody) he means to walk up to; and the edge of a drop he may mean to go over.</summary>
        static bool Round(ref Vector2 p, Vector2 step, Vector2 h, Object ignore, float most)
        {
            bool up = Mathf.Abs(step.y) >= Mathf.Abs(step.x);           // the way he is mostly going
            near.Clear();
            for (int turn = 0; turn < 2; turn++, up = !up)
            {
                float main = up ? step.y : step.x, other = up ? step.x : step.y;
                if (Mathf.Abs(main) < 0.0002f) return false;
                Vector2 way = up ? new Vector2(0, Mathf.Sign(main)) : new Vector2(Mathf.Sign(main), 0), across = up ? Vector2.right : Vector2.up;
                var ahead = p + way * Mathf.Abs(main);
                var r = new Rect(ahead - h, h * 2);
                bool wall = false;
                foreach (var s in all)
                {
                    if (s.owner == ignore && ignore != null || !s.r.Overlaps(r) || !Active(s, ahead)) continue;
                    if (s.owner != null || s.pit || s.low) return false;
                    wall = true;
                }
                if (!wall) return false;
                if (turn == 0)
                {
                    // (he is sliding along it, and that is what he is asking for)
                    var side = p + across * other;
                    if (Mathf.Abs(other) > Mathf.Abs(main) * 0.35f && !Overlaps(new Rect(side - h, h * 2), side, ignore)) return false;
                    var all_ = new Rect(p - h - Vector2.one * (most + 0.4f), h * 2 + Vector2.one * (2f * most + 0.8f));
                    foreach (var s in all) if (s.owner != ignore && s.r.Overlaps(all_) && Active(s, p)) near.Add(s.r);
                }
                bool plus = true, minus = true;
                for (float n = 0.03f; n <= most && (plus || minus); n += 0.03f)
                    for (int k = 0; k < 2; k++)
                    {
                        if (!(k == 0 ? plus : minus)) continue;
                        float sgn = k == 0 ? 1f : -1f;
                        var at = p + across * (sgn * n);
                        if (Hit(at, h)) { if (k == 0) plus = false; else minus = false; continue; }
                        if (Hit(at + way * 0.10f, h) || Hit(at + way * 0.26f, h)) continue;
                        p += across * (sgn * Mathf.Min(n, step.magnitude));
                        return true;
                    }
            }
            return false;
        }

        static bool Hit(Vector2 at, Vector2 h)
        {
            var r = new Rect(at - h, h * 2);
            foreach (var n in near) if (n.Overlaps(r)) return true;
            return false;
        }

        /// <summary>Move a box (centre p, half size h) by d, sliding along walls. Returns the new centre.
        /// round: how far off a doorway, or past the corner of a wall, he may be (tiles) and still be taken round it.</summary>
        public static Vector2 Move(Vector2 p, Vector2 d, Vector2 h, Object ignore = null, float round = 0)
        {
            // (never a stride longer than a twelfth of a tile, however long the frame was: he comes right up to what stops him)
            int steps = Mathf.Max(4, Mathf.CeilToInt(d.magnitude * 12f));
            Vector2 step = d / steps;
            bool upFirst = round > 0 && Mathf.Abs(d.y) >= Mathf.Abs(d.x);
            for (int i = 0; i < steps; i++)
            {
                if (round > 0 && Round(ref p, step, h, ignore, round)) continue;
                if (upFirst)
                {
                    // (the way he is mostly going comes first, or the bit of it that goes sideways would carry him past the opening he is in)
                    var y = new Vector2(p.x, p.y + step.y);
                    if (!Overlaps(new Rect(y - h, h * 2), y, ignore))
                    {
                        p = y;
                        var x = new Vector2(p.x + step.x, p.y);
                        if (!Overlaps(new Rect(x - h, h * 2), x, ignore)) p = x;
                        continue;
                    }
                }
                var nx = new Vector2(p.x + step.x, p.y);
                if (!Overlaps(new Rect(nx - h, h * 2), nx, ignore)) p = nx;
                else
                {
                    // corner help: nudge round small edges so you don't snag on them
                    foreach (float nudge in new[] { 0.06f, -0.06f, 0.12f, -0.12f })
                    {
                        var t = new Vector2(p.x + step.x, p.y + nudge);
                        if (Mathf.Abs(step.y) < 0.0001f && !Overlaps(new Rect(t - h, h * 2), t, ignore)) { p = new Vector2(p.x, p.y + Mathf.Sign(nudge) * 0.02f); break; }
                    }
                }
                var ny = new Vector2(p.x, p.y + step.y);
                if (!Overlaps(new Rect(ny - h, h * 2), ny, ignore)) p = ny;
                else
                {
                    foreach (float nudge in new[] { 0.06f, -0.06f, 0.12f, -0.12f })
                    {
                        var t = new Vector2(p.x + nudge, p.y + step.y);
                        if (Mathf.Abs(step.x) < 0.0001f && !Overlaps(new Rect(t - h, h * 2), t, ignore)) { p = new Vector2(p.x + Mathf.Sign(nudge) * 0.02f, p.y); break; }
                    }
                }
            }
            return p;
        }
    }
}
