// The bronze let into a dungeon's floor between a thing and what it opens. It is dull until the thing is done (a stone on its
// button, a gong struck, a disc lit); then light runs along it, and the bars go up when the light gets there, not before. So a
// room says for itself what belongs to what. The lines are drawn into the floor by the map tools (Floor.inlay, Art/pixel/dkit.py),
// which leave a marker for each: its id is the thing's, its text the corners it goes round. "a+b=c": a line that waits for both of
// them, and for their light, and when it is alight from end to end (it and every other line that ends in "=c"), c is done.
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public class Inlay : MonoBehaviour
    {
        class Line
        {
            public string id, makes;                              // whose it is ("a+b": two things' together); what is done when it is alight
            public string[] parts;
            public bool cold;                                     // silver, and burns blue: the king's
            public readonly List<Vector2> pts = new List<Vector2>();
            public float length, run;                             // how long it is, and how far the light has got
            public bool on;
            public float wait;
            public readonly List<SpriteRenderer> core = new List<SpriteRenderer>(), halo = new List<SpriteRenderer>();
            public LightBlob head;
            public readonly List<LightBlob> along = new List<LightBlob>();
            public bool Home => run >= length;
        }

        static Inlay I;
        static Sprite white;
        readonly List<Line> lines = new List<Line>();

        const float Speed = 9.5f;                                 // tiles a second
        static readonly Color Gold = new Color(1f, 0.86f, 0.46f), GoldHalo = new Color(1f, 0.56f, 0.16f, 0.34f), GoldLight = new Color(1f, 0.70f, 0.30f),
                              Silver = new Color(0.86f, 0.94f, 1f), SilverHalo = new Color(0.36f, 0.58f, 1f, 0.34f), SilverLight = new Color(0.55f, 0.74f, 1f);

        public static void Setup(Map m)
        {
            I = null;
            foreach (var mk in m.data.markers)
            {
                if (mk.kind != "inlay" || string.IsNullOrEmpty(mk.id) || string.IsNullOrEmpty(mk.text)) continue;
                if (!I) I = m.gameObject.AddComponent<Inlay>();
                int eq = mk.id.IndexOf('=');
                var l = new Line { id = eq < 0 ? mk.id : mk.id.Substring(0, eq), makes = eq < 0 ? null : mk.id.Substring(eq + 1), cold = mk.who == "cold" };
                l.parts = l.id.Split('+');
                foreach (var w in mk.text.Split(' '))
                {
                    int c = w.IndexOf(',');
                    if (c > 0) l.pts.Add(Map.ToWorld(int.Parse(w.Substring(0, c)), int.Parse(w.Substring(c + 1))));
                }
                for (int i = 1; i < l.pts.Count; i++) l.length += Vector2.Distance(l.pts[i - 1], l.pts[i]);
                bool done = true;
                foreach (var q in l.parts) if (!Story.Has("on_" + q)) done = false;
                if (done) { l.on = true; l.run = l.length; I.Draw(l); I.Settle(l); }
                I.lines.Add(l);
            }
            if (I) foreach (var l in I.lines) if (l.makes != null && l.Home) Story.Set("on_" + l.makes);
        }

        /// <summary>Is it this line's turn? Everything it belongs to is done, and where there is more than one of them, their own light is home.</summary>
        bool Due(Line l)
        {
            foreach (var q in l.parts) if (!Story.Has("on_" + q) || (l.parts.Length > 1 && Busy(q))) return false;
            return true;
        }

        /// <summary>The thing has been done, and the light has not got to where it is going yet.</summary>
        public static bool Busy(string id)
        {
            if (!I) return false;
            foreach (var l in I.lines) if (l.id == id && !l.Home && (l.on || Story.Has("on_" + id))) return true;
            return false;
        }

        /// <summary>How far along the light is, 0 to 1 (the tests ask); -1 when there is no such line here.</summary>
        public static float Far(string id)
        {
            if (I) foreach (var l in I.lines) if (l.id == id) return l.length <= 0 ? 1f : Mathf.Clamp01(l.run / l.length);
            return -1f;
        }

        void OnDestroy() { if (I == this) I = null; }

        void Update()
        {
            if (Game.Paused) return;
            float dt = Time.deltaTime;
            foreach (var l in lines)
            {
                bool want = Due(l);
                if (want && !l.on)
                {
                    l.on = true;
                    l.run = 0;
                    l.wait = 0.28f;                               // (the button has to get to the bottom first)
                    if (!Near(l)) { l.run = l.length; Draw(l); Settle(l); Made(l); continue; }
                }
                else if (!want && l.on) { l.on = false; l.run = 0; Dull(l); continue; }          // (a gong that turns things over)
                if (!l.on || l.Home) continue;
                if (l.wait > 0) { l.wait -= dt; if (l.wait <= 0) Sfx.Play("inlay_run", 0.8f, 0.03f); continue; }
                l.run = Mathf.Min(l.length, l.run + Speed * dt);
                Draw(l);
                var at = At(l, l.run);
                if (!l.head) { l.head = LightBlob.Create(transform, at, 2.4f, l.cold ? SilverLight : GoldLight, 0.95f, true); l.head.height = 0.25f; }
                l.head.transform.position = new Vector3(at.x, at.y, 0);
                if (Random.value < 0.6f) Fx.Sparks(at, l.cold ? Silver : Gold, 1);
                if (l.Home)
                {
                    Destroy(l.head.gameObject);
                    l.head = null;
                    Settle(l);
                    Sfx.Play("inlay_home", 0.85f, 0.02f);
                    Fx.Sparks(at, l.cold ? Silver : Gold, 9);
                    Made(l);
                }
            }
        }

        void Made(Line l)
        {
            if (l.makes == null || Story.Has("on_" + l.makes)) return;
            foreach (var o in lines) if (o.makes == l.makes && !o.Home) return;
            Story.Set("on_" + l.makes);
            Sfx.Play("sky_lit", 1f, 0);
            PixelView.I.Shake(1, 0.5f);
        }

        static bool Near(Line l)
        {
            if (!Rooms.I || Rooms.I.current == null) return true;
            foreach (var p in l.pts) if (Rooms.I.current.rect.Contains(p)) return true;
            return false;
        }

        static Vector2 At(Line l, float run)
        {
            for (int i = 1; i < l.pts.Count; i++)
            {
                float d = Vector2.Distance(l.pts[i - 1], l.pts[i]);
                if (run <= d) return Vector2.Lerp(l.pts[i - 1], l.pts[i], d <= 0 ? 1 : run / d);
                run -= d;
            }
            return l.pts[l.pts.Count - 1];
        }

        SpriteRenderer Bar(Color c, int order)
        {
            if (!white)
            {
                var t = new Texture2D(1, 1) { filterMode = FilterMode.Point };
                t.SetPixel(0, 0, Color.white); t.Apply();
                white = Sprite.Create(t, new Rect(0, 0, 1, 1), new Vector2(0, 0), 16f);
            }
            var go = new GameObject("inlay");
            go.transform.SetParent(transform, false);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = white;
            sr.sharedMaterial = Fx.Glow;                          // (laid over the floor: what the floor gives back it goes on giving back)
            sr.color = c;
            sr.sortingOrder = order;
            return sr;
        }

        static void Lay(SpriteRenderer sr, Vector2 a, Vector2 b, float half)
        {
            float x0 = Mathf.Min(a.x, b.x) - half, x1 = Mathf.Max(a.x, b.x) + half, y0 = Mathf.Min(a.y, b.y) - half, y1 = Mathf.Max(a.y, b.y) + half;
            sr.transform.position = new Vector3(Mathf.Round(x0 * 16f) / 16f, Mathf.Round(y0 * 16f) / 16f, 0);
            sr.transform.localScale = new Vector3(Mathf.Max(1f, Mathf.Round((x1 - x0) * 16f)), Mathf.Max(1f, Mathf.Round((y1 - y0) * 16f)), 1);
        }

        void Draw(Line l)
        {
            float left = l.run;
            for (int i = 1; i < l.pts.Count; i++)
            {
                if (l.core.Count < i) { l.halo.Add(Bar(l.cold ? SilverHalo : GoldHalo, -31998)); l.core.Add(Bar(l.cold ? Silver : Gold, -31997)); }
                float d = Vector2.Distance(l.pts[i - 1], l.pts[i]);
                bool show = left > 0;
                l.core[i - 1].enabled = l.halo[i - 1].enabled = show;
                if (!show) continue;
                var b = Vector2.Lerp(l.pts[i - 1], l.pts[i], d <= 0 ? 1 : Mathf.Clamp01(left / d));
                Lay(l.halo[i - 1], l.pts[i - 1], b, 2.5f / 16f);
                Lay(l.core[i - 1], l.pts[i - 1], b, 0.5f / 16f);
                left -= d;
            }
        }

        /// <summary>All of it alight: a low light every few tiles of it, and it stays.</summary>
        void Settle(Line l)
        {
            for (float s = 1.2f; s < l.length; s += 2.6f)
            {
                var b = LightBlob.Create(transform, At(l, s), 1.5f, l.cold ? SilverLight : GoldLight, 0.42f, false);
                b.height = 0.2f;
                l.along.Add(b);
            }
        }

        static void Dull(Line l)
        {
            foreach (var s in l.core) s.enabled = false;
            foreach (var s in l.halo) s.enabled = false;
            foreach (var b in l.along) if (b) Destroy(b.gameObject);
            l.along.Clear();
            if (l.head) { Destroy(l.head.gameObject); l.head = null; }
        }
    }
}
