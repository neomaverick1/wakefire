// A rope, a cable, a line of light. It is drawn a pixel at a time along a run of points, the way
// everything else here is drawn, so it is as crisp as the planks it lies on, and each piece of it
// goes behind whatever is standing in front of that piece.
//
// Whoever owns one says where it runs, every frame it has moved: Begin, a Span for each straight
// reach of it, End. The pieces are kept and used again, so a rope that lies still costs nothing.
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public class Rope : MonoBehaviour
    {
        /// <summary>The two colours of its lay, turn about along it.</summary>
        public Color a = new Color(0.74f, 0.62f, 0.40f), b = new Color(0.52f, 0.41f, 0.25f);
        /// <summary>How many pixels of one colour before the other, and how thick it is.</summary>
        public int lay = 3, thick = 1;
        /// <summary>Drawn this much later (over) or earlier (under) than its place on the floor would have it.</summary>
        public int orderBias = -2;
        /// <summary>Pieces of it outside this are not drawn (a line that runs off across a whole harbour).</summary>
        public Rect? clip;

        readonly List<SpriteRenderer> bits = new List<SpriteRenderer>();
        Material mat;
        int used, run;
        static Sprite dot;

        static Sprite Dot()
        {
            if (dot) return dot;
            var t = new Texture2D(1, 1) { filterMode = FilterMode.Point };
            t.SetPixel(0, 0, Color.white);
            t.Apply();
            return dot = Sprite.Create(t, new Rect(0, 0, 1, 1), new Vector2(0f, 0f), 16f);
        }

        public static Rope Make(Transform parent, WorldLayer layer, int thick = 1)
        {
            var go = new GameObject("Rope");
            go.transform.SetParent(parent, false);
            var r = go.AddComponent<Rope>();
            r.mat = Npc.Mat(layer);
            r.thick = Mathf.Max(1, thick);
            return r;
        }

        /// <summary>Its own material: for a line that keeps its colour in the dream, or shows only there.</summary>
        public void Own(WorldLayer layer, float dreamKeep)
        {
            mat = new Material(Map.SpriteMat);
            mat.SetFloat("_Layer", (float)layer);
            mat.SetFloat("_DreamKeep", dreamKeep);
            foreach (var s in bits) if (s) s.sharedMaterial = mat;
        }

        public void Begin() { used = 0; run = 0; }

        /// <summary>One straight reach of it, from here to there (world places). sag: how far its middle hangs, in tiles.</summary>
        public void Span(Vector2 from, Vector2 to, float sag = 0f)
        {
            if (sag > 0.01f)
            {
                // a hanging rope is four short straight ones
                Vector2 last = from;
                for (int i = 1; i <= 4; i++)
                {
                    float k = i / 4f;
                    var p = Vector2.Lerp(from, to, k) + Vector2.down * (sag * 4f * k * (1 - k));
                    Straight(last, p);
                    last = p;
                }
            }
            else Straight(from, to);
        }

        void Straight(Vector2 from, Vector2 to)
        {
            int x0 = Mathf.RoundToInt(from.x * 16f), y0 = Mathf.RoundToInt(from.y * 16f), x1 = Mathf.RoundToInt(to.x * 16f), y1 = Mathf.RoundToInt(to.y * 16f);
            int dx = Mathf.Abs(x1 - x0), dy = Mathf.Abs(y1 - y0);
            int n = Mathf.Max(dx, dy);
            if (n == 0) { Piece(x0, y0, 1, 1, run++); return; }
            bool wide = dx >= dy;
            // runs of pixels that share a row (or a column) and a colour go down as one piece
            int startMajor = 0, lastMinor = int.MinValue, lastTone = -1, startRun = run;
            for (int i = 0; i <= n; i++)
            {
                int major = i;
                int minor = Mathf.RoundToInt((wide ? (float)(y1 - y0) : (x1 - x0)) * i / n);
                int tone = (run / Mathf.Max(1, lay)) & 1;
                if (i > 0 && (minor != lastMinor || tone != lastTone))
                {
                    Lay(x0, y0, x1, y1, wide, startMajor, i - 1, lastMinor, startRun);
                    startMajor = i; startRun = run;
                }
                lastMinor = minor; lastTone = tone;
                run++;
            }
            Lay(x0, y0, x1, y1, wide, startMajor, n, lastMinor, startRun);
        }

        void Lay(int x0, int y0, int x1, int y1, bool wide, int m0, int m1, int minor, int runAt)
        {
            int len = m1 - m0 + 1;
            if (wide)
            {
                int sx = x1 >= x0 ? 1 : -1;
                int xa = x0 + sx * m0, xb = x0 + sx * m1;
                Piece(Mathf.Min(xa, xb), y0 + minor, len, thick, runAt);
            }
            else
            {
                int sy = y1 >= y0 ? 1 : -1;
                int ya = y0 + sy * m0, yb = y0 + sy * m1;
                Piece(x0 + minor, Mathf.Min(ya, yb), thick, len, runAt);
            }
        }

        void Piece(int px, int py, int w, int h, int runAt)
        {
            if (clip.HasValue)
            {
                var c = clip.Value;
                if ((px + w) / 16f < c.xMin || px / 16f > c.xMax || (py + h) / 16f < c.yMin || py / 16f > c.yMax) return;
            }
            SpriteRenderer s;
            if (used < bits.Count) s = bits[used];
            else
            {
                var go = new GameObject("bit");
                go.transform.SetParent(transform, false);
                s = go.AddComponent<SpriteRenderer>();
                s.sprite = Dot();
                s.sharedMaterial = mat ? mat : Map.SpriteMat;
                bits.Add(s);
            }
            used++;
            s.enabled = true;
            s.transform.position = new Vector3(px / 16f, py / 16f, 0);
            s.transform.localScale = new Vector3(w, h, 1);
            s.color = ((runAt / Mathf.Max(1, lay)) & 1) == 0 ? a : b;
            s.sortingOrder = Map.Order(py / 16f) + orderBias;
        }

        public void End()
        {
            for (int i = used; i < bits.Count; i++) if (bits[i]) bits[i].enabled = false;
        }

        public void Hide() { used = 0; End(); }

        /// <summary>How far a run of points is, end to end.</summary>
        public static float Length(IList<Vector2> pts)
        {
            float d = 0;
            for (int i = 1; i < pts.Count; i++) d += Vector2.Distance(pts[i - 1], pts[i]);
            return d;
        }
    }
}
