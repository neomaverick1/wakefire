// A shaft of moonlight thrown across a room: a bright thread, the glow round it, what is floating about in the air it goes through,
// and a light wherever it turns or stops. It goes through the corners it is given, at a height over the floor.
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public class Beam : MonoBehaviour
    {
        class Leg { public SpriteRenderer core, mid, halo; public LightBlob end; }
        class Mote { public SpriteRenderer sr; public float along, off, speed, seed; }
        readonly List<Leg> legs = new List<Leg>();
        readonly List<Mote> motes = new List<Mote>();
        static Sprite white;

        public static Beam Create(Transform parent)
        {
            var go = new GameObject("Beam");
            go.transform.SetParent(parent, false);
            return go.AddComponent<Beam>();
        }

        /// <summary>Is there one to be seen?</summary>
        public bool On { get; private set; }

        public static SpriteRenderer Bit(Transform parent, Color c)
        {
            if (!white)
            {
                var t = new Texture2D(1, 1) { filterMode = FilterMode.Point };
                t.SetPixel(0, 0, Color.white); t.Apply();
                white = Sprite.Create(t, new Rect(0, 0, 1, 1), new Vector2(0, 0), 16f);
            }
            var go = new GameObject("ray");
            go.transform.SetParent(parent, false);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = white;
            sr.sharedMaterial = Fx.Glow;
            sr.color = c;
            return sr;
        }

        public void Off()
        {
            if (!On) return;
            On = false;
            foreach (var l in legs) { l.core.enabled = l.mid.enabled = l.halo.enabled = false; l.end.gameObject.SetActive(false); }
            foreach (var m in motes) m.sr.enabled = false;
        }

        public static void Lay(SpriteRenderer sr, Vector2 a, Vector2 b, int half, int order)
        {
            float x0 = Mathf.Round(Mathf.Min(a.x, b.x) * 16f), x1 = Mathf.Round(Mathf.Max(a.x, b.x) * 16f), y0 = Mathf.Round(Mathf.Min(a.y, b.y) * 16f), y1 = Mathf.Round(Mathf.Max(a.y, b.y) * 16f);
            if (Mathf.Abs(a.x - b.x) >= Mathf.Abs(a.y - b.y)) { y0 -= half; y1 += half; } else { x0 -= half; x1 += half; }
            sr.transform.position = new Vector3(x0 / 16f, y0 / 16f, 0);
            sr.transform.localScale = new Vector3(Mathf.Max(1f, x1 - x0), Mathf.Max(1f, y1 - y0), 1);
            sr.sortingOrder = order;
            sr.enabled = true;
        }

        /// <summary>Through these corners (on the floor), this high over it.</summary>
        public void Draw(List<Vector2> pts, float high)
        {
            On = true;
            float pulse = 0.88f + 0.12f * Mathf.Sin(Time.time * 17f);
            float total = 0;
            for (int i = 1; i < pts.Count; i++)
            {
                if (legs.Count < i)
                {
                    var l = new Leg { halo = Bit(transform, new Color(0.62f, 0.76f, 1f, 0.13f)), mid = Bit(transform, new Color(0.80f, 0.90f, 1f, 0.30f)), core = Bit(transform, new Color(1f, 0.99f, 0.90f, 0.95f)) };
                    l.end = LightBlob.Create(transform, pts[i], 2.4f, new Color(0.86f, 0.93f, 1f), 0.9f, false);
                    l.end.height = high;
                    legs.Add(l);
                }
                var g = legs[i - 1];
                Vector2 a = pts[i - 1], b = pts[i], up = new Vector2(0, high);
                int order = Map.Order(Mathf.Min(a.y, b.y)) + 3;
                Lay(g.halo, a + up, b + up, 4, order);
                Lay(g.mid, a + up, b + up, 2, order + 1);
                Lay(g.core, a + up, b + up, 1, order + 2);
                g.core.color = new Color(1f, 0.99f, 0.90f, 0.95f * pulse);
                g.end.gameObject.SetActive(true);
                g.end.transform.position = new Vector3(b.x, b.y, 0);
                total += Vector2.Distance(a, b);
            }
            for (int i = pts.Count - 1; i < legs.Count; i++) { var l = legs[i]; l.core.enabled = l.mid.enabled = l.halo.enabled = false; l.end.gameObject.SetActive(false); }
            // what is in the air shows where the light goes through it
            int want = Mathf.Min(40, Mathf.RoundToInt(total * 1.6f));
            while (motes.Count < want)
                motes.Add(new Mote { sr = Bit(transform, Color.white), along = Random.value, off = Random.Range(-0.26f, 0.26f), speed = Random.Range(0.006f, 0.03f), seed = Random.value * 9f });
            for (int i = 0; i < motes.Count; i++)
            {
                var m = motes[i];
                if (i >= want) { m.sr.enabled = false; continue; }
                m.along = Mathf.Repeat(m.along + m.speed * Time.deltaTime, 1f);
                float run = m.along * total;
                Vector2 at = pts[0], d = Vector2.right;
                for (int k = 1; k < pts.Count; k++)
                {
                    float len = Vector2.Distance(pts[k - 1], pts[k]);
                    d = len > 0 ? (pts[k] - pts[k - 1]) / len : d;
                    if (run <= len || k == pts.Count - 1) { at = pts[k - 1] + d * run; break; }
                    run -= len;
                }
                var q = at + new Vector2(0, high) + new Vector2(-d.y, d.x) * (m.off + 0.05f * Mathf.Sin(Time.time * 0.9f + m.seed));
                m.sr.transform.position = new Vector3(Mathf.Round(q.x * 16f) / 16f, Mathf.Round(q.y * 16f) / 16f, 0);
                m.sr.color = new Color(1f, 1f, 1f, 0.35f + 0.35f * Mathf.Sin(Time.time * 2.3f + m.seed * 5f));
                m.sr.sortingOrder = Map.Order(at.y) + 6;
                m.sr.enabled = true;
            }
        }
    }
}
