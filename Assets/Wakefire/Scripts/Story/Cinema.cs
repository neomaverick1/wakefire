// The cut scenes. Each is a handful of whole-screen pictures of the kind a 32-bit machine could show: a few dozen colours to a picture,
// thirty-odd kilobytes, made by Art/scenes. There is no film anywhere. What moves is moved here, as they did it then: a picture wider
// than the screen goes slowly by, a near one goes by faster than a far one, five or six pictures follow one another, and the fire,
// the mist and the sparks are the game's own. What each scene is made of is in Story/CutScenes.cs.
//   a tap (or any button) goes on to the next picture; a finger held down goes past the whole of it.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Wakefire
{
    public class Cinema : MonoBehaviour
    {
        /// <summary>One picture, or several that follow one another, and how it goes across the screen while the cut lasts.</summary>
        public sealed class Lay
        {
            public string[] art;
            public float rate = 8f, late;             // so many a second, and the first change this long after the cut begins
            public bool round;                        // ...and round again, or the last of them stays up
            public Vector2 a, b;                      // where its middle is, from the middle of the screen: at first, and at last
            public float glow = 1f;                   // how strongly its own light comes off it (0: it gives none)
            public Lay Frames(float perSecond, float after = 0f, bool again = false) { rate = perSecond; late = after; round = again; return this; }
            public Lay Dark() { glow = 0f; return this; }
            public string[] after;                    // what it does once it has done all that: these, round and round, so many a second
            public float afterRate;
            public Lay Then(string name, int n, float perSecond) { after = new string[n]; for (int i = 0; i < n; i++) after[i] = name + "_" + i; afterRate = perSecond; return this; }
            public IEnumerable<string> Everything() { foreach (var a in art) yield return a; if (after != null) foreach (var a in after) yield return a; }
            /// <summary>Which of its pictures is up, so long into the cut.</summary>
            public string At(float t)
            {
                int n = art.Length, f = t < late ? 0 : 1 + (int)((t - late) * rate);
                if (n == 1 && after == null) return art[0];
                if (round) return art[f % n];
                if (f < n || after == null) return art[Mathf.Min(f, n - 1)];
                return after[(int)((t - late - (n - 1) / rate) * afterRate) % after.Length];
            }
        }

        public sealed class Cut
        {
            public float time;
            public Lay[] lays;
            public string words;                      // said along the foot of the picture
            public string plate, over, under;         // a name in gold, what goes over it, and what goes under it
            public float at;                          // when the name comes
            public string air;                        // what is in the air: sleep, fog, haze, offing, steam, stir, deep, embers, dust, motes
            public float shake, shakeAt;              // how hard the ground goes, and when
            public readonly List<(float t, string s, float v)> sounds = new List<(float, string, float)>();
            public string head;                       // a line along the top of it: what has just ended
            public Cut Say(string w) { words = w; return this; }
            public Cut Head(string h) { head = h; return this; }
            public Cut Air(string a) { air = a; return this; }
            public Cut Hit(float when, float hard) { shakeAt = when; shake = hard; return this; }
            public Cut Hear(float when, string s, float v = 1f) { sounds.Add((when, s, v)); return this; }
            public Cut Name(string p, float when, string line, string above = null) { plate = p; at = when; under = line; over = above; return this; }
        }

        public static Cinema I { get; private set; }
        /// <summary>The test that takes its picture wants to see all of it, however fast it reads the rest of the game.</summary>
        public static bool Whole;
        /// <summary>...and does not want to wait for it; and the widest line of words there has been (tests).</summary>
        public static float Pace = 1f;
        public static int Widest { get; private set; }
        /// <summary>How many times one picture has given way to the next (tests).</summary>
        public static int Changes { get; private set; }
        /// <summary>Which cut is up, and how far into it (the tests ask).</summary>
        public int At { get; private set; }
        public float Into { get; private set; }

        /// <summary>How much of the picture is seen from top to bottom, on any screen; the rest of the height is the two black bars.</summary>
        const int Seen = 148;
        static int Bar => Mathf.Max(6, (H - Seen) / 2);
        static readonly Color32 Night = new Color32(6, 4, 12, 255), Ink = new Color32(244, 234, 216, 255), Gold = new Color32(246, 200, 90, 255);

        readonly Dictionary<string, Texture2D> got = new Dictionary<string, Texture2D>();
        Cut[] cuts;
        RectTransform stage, front;
        RawImage back, top, foot, words, band, plate, line, white, hint, title;
        readonly List<(Lay l, RawImage img, RawImage glow)> up = new List<(Lay, RawImage, RawImage)>();
        class Mist { public RawImage img; public float dx, dy, a, phase, near; public bool lies; }
        readonly List<Mist> airs = new List<Mist>();
        struct Mote { public RawImage img; public Vector2 p, v; public float life, all, sway; }
        Mote[] motes;
        string air;
        float held, flash, jolt, joltAll, joltHard, lit;
        bool past;
        static Material add;                      // (what lays light over a picture by adding it to what is there)
        string[] said;                            // what is said in this cut, a line at a time; when each of them comes; which one is up
        float[] saidAt;
        int saying;

        static int W => PixelView.I.width;
        static int H => PixelView.Height;

        // ------------------------------------------------------------------ put on
        /// <summary>The whole of one of them, from the game's picture closing to the screen being dark at the end of it. Whoever asked for
        /// it opens the screen again. Nothing happens if there is no such scene.</summary>
        public static IEnumerator Show(string name, System.Action begins = null)
        {
            var cuts = CutScenes.Find(name);
            if (cuts == null || I) yield break;
            if (Fade.Amount < 0.98f) yield return Fade.Out(0.22f);
            Fade.Set(1f);
            var go = new GameObject("Cinema", typeof(RectTransform));
            go.layer = PixelView.PixelUILayer;
            go.transform.SetParent(PixelView.I.pixelRoot, false);
            PixelView.Stretch((RectTransform)go.transform);
            I = go.AddComponent<Cinema>();
            I.cuts = cuts;
            if (!add) { var sh = Resources.Load<Shader>("Cinema/Light"); if (sh && sh.isSupported) add = new Material(sh); }
            I.Build();
            yield return I.Load();
            begins?.Invoke();                     // (whatever is to be heard with it starts with the first picture, not with the wait for it)
            yield return I.Play();
            Fade.Set(1f);
            var c = I;
            I = null;
            if (c) Destroy(c.gameObject);
        }

        /// <summary>Whatever is showing is over, now: the story it belongs to has been put down.</summary>
        public static void Drop()
        {
            var c = I;
            I = null;
            if (c) Destroy(c.gameObject);
        }

        // (the phone may be turned round in the middle of one)
        void Cover() => back.rectTransform.sizeDelta = white.rectTransform.sizeDelta = new Vector2(W + 2, H + 2);

        float alive;
        /// <summary>Whoever was showing it has gone (the journey was put down in the middle of it): then it goes too.</summary>
        void LateUpdate()
        {
            Cover();
            if (Time.unscaledTime - alive > 3f) Destroy(gameObject);
        }

        void OnDestroy()
        {
            foreach (var t in got.Values) if (t) Destroy(t);
            foreach (var i in new[] { words, line, hint, title }) if (i && i.texture) Destroy(i.texture);
            got.Clear();
            if (I == this) I = null;
        }

        static RawImage Img(Transform parent, string name, Texture t = null)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.layer = PixelView.PixelUILayer;
            go.transform.SetParent(parent, false);
            var img = go.AddComponent<RawImage>();
            img.raycastTarget = false;
            img.texture = t;
            var rt = (RectTransform)go.transform;
            rt.anchorMin = rt.anchorMax = new Vector2(0, 1);
            rt.pivot = new Vector2(0, 1);
            if (t) rt.sizeDelta = new Vector2(t.width, t.height);
            return img;
        }

        static void Place(RawImage img, float x, float y) => img.rectTransform.anchoredPosition = new Vector2(Mathf.Round(x), -Mathf.Round(y));

        static RectTransform Group(Transform parent, string name)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.layer = PixelView.PixelUILayer;
            go.transform.SetParent(parent, false);
            var rt = (RectTransform)go.transform;
            PixelView.Stretch(rt);
            return rt;
        }

        void Build()
        {
            back = Img(transform, "dark", Texture2D.whiteTexture);
            back.color = Night;
            stage = Group(transform, "stage");
            front = Group(transform, "front");
            band = Img(front, "band");
            top = Img(front, "top", Texture2D.whiteTexture); foot = Img(front, "foot", Texture2D.whiteTexture);
            top.color = foot.color = new Color32(2, 1, 5, 255);
            title = Img(front, "title"); words = Img(front, "words"); plate = Img(front, "plate"); line = Img(front, "line");
            hint = Img(front, "hint", Written(TouchControls.Wanted ? "Hold to skip" : "Hold E to skip", new Color32(150, 140, 150, 255), out int hw, out int hh));
            Place(hint, W - hw - 6 - PixelView.I.safe.width, (Bar - hh) / 2f);
            white = Img(front, "white", Texture2D.whiteTexture);
            alive = Time.unscaledTime;
            Cover();
            foreach (var i in new[] { band, words, plate, line, white, title }) i.enabled = false;
        }

        // ------------------------------------------------------------------ the pictures
        Texture2D Pic(string name)
        {
            if (got.TryGetValue(name, out var t)) return t;
            var b = Resources.Load<TextAsset>("Cinema/" + name);
            t = null;
            if (b)
            {
                t = new Texture2D(2, 2, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, name = name };
                if (!t.LoadImage(b.bytes, true)) { Destroy(t); t = null; }
                Resources.UnloadAsset(b);
            }
            got[name] = t;
            return t;
        }

        /// <summary>All of them before the first is shown, a hundredth of a second's worth to a frame, so that nothing hangs half way through.</summary>
        IEnumerator Load()
        {
            float began = Time.realtimeSinceStartup;
            foreach (var c in cuts)
                foreach (var l in c.lays)
                    foreach (var a in l.Everything())
                    {
                        if (got.ContainsKey(a)) continue;
                        if (!Pic(a)) Debug.LogWarning("[cinema] no such picture: " + a);
                        Pic(a + "_g");
                        alive = Time.unscaledTime;
                        if (Time.realtimeSinceStartup - began < 0.010f) continue;
                        yield return null;
                        began = Time.realtimeSinceStartup;
                    }
            foreach (var c in cuts) if (c.plate != null) Pic("name_" + c.plate);
            Pic("mist"); Pic("bank"); Pic("shade");
            yield return null;
        }

        // ------------------------------------------------------------------ and shown
        bool Pressed() => Controls.Tapped || Controls.Down(Controls.Interact) || Controls.Down(Controls.Attack) || Controls.Down(Controls.Roll);
        bool Holding() => Controls.FingerDown || Controls.Held(Controls.Interact) || Controls.Held(Controls.Attack) || Controls.Held(Controls.Roll);

        IEnumerator Play()
        {
            float quick = DialogueBox.AutoAdvance > 0 && !Whole ? 0.12f : -1f;
            float open = 0f;
            for (At = 0; At < cuts.Length && !past; At++)
            {
                var c = cuts[At];
                Raise(c);
                int heard = 0;
                bool named = c.plate == null, last = At == cuts.Length - 1, shook = c.shake <= 0;
                float all = quick > 0 ? quick : c.time;
                for (Into = 0f; Into < all && !past;)
                {
                    float dt = Mathf.Min(Time.unscaledDeltaTime, 0.06f) * Pace;
                    Into += dt;
                    alive = Time.unscaledTime;
                    open = Mathf.MoveTowards(open, 1f, dt / 0.35f);
                    while (heard < c.sounds.Count && c.sounds[heard].t <= Into) { Sfx.Play(c.sounds[heard].s, c.sounds[heard].v, 0f); heard++; }
                    if (!named && Into >= c.at) { named = true; Named(c); }
                    if (!shook && Into >= c.shakeAt) { shook = true; Jolt(c.shake); }
                    Move(c, Into, dt, open);
                    // the first of them comes up out of the dark; the last goes back into it
                    Fade.Set(At == 0 ? 1f - Mathf.Clamp01(Into / 0.35f) : last ? Mathf.Clamp01((Into - all + 0.30f) / 0.28f) : 0f);
                    held = Holding() ? held + dt : 0f;
                    if (held > 0.75f || Controls.Down(Controls.Pause)) past = true;
                    if (Into > 0.40f && Pressed()) break;
                    yield return null;
                }
                Strike();
            }
            Fade.Set(1f);
            yield return null;
        }

        Vector2 pull = Vector2.one;

        void Raise(Cut c)
        {
            pull = Vector2.one;
            foreach (var l in c.lays)
            {
                var t = Pic(l.art[0]);
                if (!t) continue;
                var img = Img(stage, l.art[0], t);
                RawImage g = null;
                bool lights = false;
                foreach (var a in l.Everything()) lights |= l.glow > 0 && Pic(a + "_g");
                if (lights && add) { g = Img(stage, "glow"); g.rectTransform.sizeDelta = new Vector2(t.width, t.height); g.material = add; }      // (a phone that cannot add light does without it)
                up.Add((l, img, g));
                // (it goes by no further than there is of it, so that no screen is wide enough to see the end of a picture; and all that is in
                //  one cut is held back by the same amount, or what is near would slide off what it is standing on)
                float fx = Mathf.Max(Mathf.Abs(l.a.x), Mathf.Abs(l.b.x)), fy = Mathf.Max(Mathf.Abs(l.a.y), Mathf.Abs(l.b.y));
                if (fx > 0 && t.width >= 440) pull.x = Mathf.Min(pull.x, Mathf.Max(0, (t.width - W) / 2f) / fx);        // (a man cut out by himself has no end to be seen)
                if (fy > 0 && t.width >= 440) pull.y = Mathf.Min(pull.y, Mathf.Max(0, (t.height - Seen) / 2f) / fy);
            }
            air = c.air;
            Breathe();
            if (c.head != null)
            {
                title.texture = Written(c.head, Gold, out int tw, out int th);
                title.rectTransform.sizeDelta = new Vector2(tw, th);
                Place(title, (W - tw) / 2f, Bar + 7);
                title.enabled = true;
            }
            if (c.words != null)
            {
                // a line at a time, down in the dark under the picture, each of them for as long as it takes to read
                said = Fit(c.words);
                saidAt = new float[said.Length];
                float letters = 0, sofar = 0;
                foreach (var s in said) letters += s.Length + 12;
                for (int i = 0; i < said.Length; i++) { saidAt[i] = 0.15f + (c.time - 0.45f) * sofar / letters; sofar += said[i].Length + 12; }
                saying = -1;
            }
        }

        /// <summary>Its lines; one that is too long for a screen as square as a tablet's comes as two, one after the other.</summary>
        static string[] Fit(string all)
        {
            var lines = new List<string>();
            foreach (var s in all.Split('\n'))
            {
                int cut = -1;
                if (PixelFont.Main.Measure(s) + 10 > W)
                    for (int i = 1; i < s.Length - 1; i++) if (s[i] == ' ' && (cut < 0 || Mathf.Abs(i - s.Length / 2) < Mathf.Abs(cut - s.Length / 2))) cut = i;
                if (cut < 0) { lines.Add(s); continue; }
                lines.Add(s.Substring(0, cut)); lines.Add(s.Substring(cut + 1));
            }
            return lines.ToArray();
        }

        void Say(int n)
        {
            saying = n;
            if (words.texture) Destroy(words.texture);
            words.texture = Written(said[n], Ink, out int w, out int h);
            words.rectTransform.sizeDelta = new Vector2(w, h);
            Place(words, (W - w) / 2f, H - Bar + (Bar - h) / 2f);
            words.enabled = true;
        }

        void Shade(float y)
        {
            var s = Pic("shade");
            if (!s) return;
            band.texture = s;
            band.enabled = true;
            band.rectTransform.sizeDelta = new Vector2(W + 2, 60);
            Place(band, 0, y);
        }

        void Strike()
        {
            foreach (var u in up) { Destroy(u.img.gameObject); if (u.glow) Destroy(u.glow.gameObject); }
            up.Clear();
            foreach (var m in airs) Destroy(m.img.gameObject);
            airs.Clear();
            if (motes != null) foreach (var m in motes) if (m.img) Destroy(m.img.gameObject);
            motes = null;
            said = null;
            words.enabled = band.enabled = plate.enabled = line.enabled = white.enabled = title.enabled = false;
            foreach (var i in new[] { words, line, title }) if (i.texture) { Destroy(i.texture); i.texture = null; }
            jolt = 0; flash = 0; namedAt = -1f;
        }

        // ------------------------------------------------------------------ the name
        float namedAt = -1f;
        const int Shines = 8;

        void Named(Cut c)
        {
            namedAt = Into;
            var t = Pic("name_" + c.plate);
            string small = c.over ?? c.under;
            if (small != null)
            {
                line.texture = Written(small, c.over != null ? Gold : Ink, out int w, out int h);
                line.rectTransform.sizeDelta = new Vector2(w, h);
            }
            if (t)
            {
                plate.texture = t;
                plate.enabled = true;
                plate.uvRect = new Rect(0, 1f - 1f / Shines, 1, 1f / Shines);
                plate.rectTransform.sizeDelta = new Vector2(t.width, t.height / Shines);
            }
            Shade(H - Bar - 46);
            flash = 1f;
            Jolt(3.4f);
        }

        void Jolt(float hard) { jolt = joltAll = 0.5f; joltHard = hard; }

        // ------------------------------------------------------------------ everything that moves
        void Move(Cut c, float t, float dt, float open)
        {
            float bar = Mathf.Round(Mathf.Lerp(0, Bar, open * (2f - open)));
            top.rectTransform.sizeDelta = foot.rectTransform.sizeDelta = new Vector2(W + 2, bar);
            Place(top, 0, 0); Place(foot, 0, H - bar);
            lit += dt;
            hint.color = new Color(1, 1, 1, 0.75f * Mathf.Clamp01((lit - 0.8f) / 0.4f) * Mathf.Clamp01((4.2f - lit) / 0.5f));
            jolt = Mathf.Max(0, jolt - dt);
            var shake = Vector2.zero;
            if (jolt > 0) { float k = joltHard * jolt / joltAll; shake = new Vector2(Mathf.Sin(t * 71f) * k, Mathf.Cos(t * 93f) * k * 0.7f); }
            float along = Mathf.Clamp01(t / c.time);
            foreach (var (l, img, glow) in up)
            {
                string name = l.At(t);
                var pic = Pic(name);
                if (pic && img.texture != pic) { img.texture = pic; Changes++; }
                var at = Vector2.Scale(Vector2.Lerp(l.a, l.b, along), pull) + shake;
                float w = img.rectTransform.sizeDelta.x, h = img.rectTransform.sizeDelta.y;
                float x = (W - w) / 2f + at.x, y = (H - h) / 2f - at.y;
                Place(img, x, y);
                if (!glow) continue;
                var gp = Pic(name + "_g");
                glow.enabled = gp;
                if (gp) { gp.filterMode = FilterMode.Bilinear; glow.texture = gp; }
                Place(glow, x, y);
                // fire is never the same twice running
                float k2 = 0.72f + 0.16f * Mathf.PerlinNoise(t * 5.3f, 0.3f) + 0.20f * Mathf.PerlinNoise(t * 13.1f, 7.7f);
                glow.color = new Color(1, 1, 1, Mathf.Clamp01(k2 * l.glow));
            }
            float side = up.Count > 0 ? Vector2.Lerp(up[0].l.a, up[0].l.b, along).x * pull.x : 0f;
            foreach (var m in airs)
            {
                // (by whole dots of its own, like everything else here; what lies on the ground goes by with the ground)
                var r = m.img.uvRect;
                float tw = m.img.texture.width, th = m.img.texture.height;
                r.x = Mathf.Repeat(Mathf.Round((m.phase + m.dx * t) * tw - side * m.near * Mathf.Sign(r.width)) / tw, 1f);
                r.y = m.lies ? 0f : Mathf.Repeat(Mathf.Round((m.phase * 0.7f + m.dy * t) * th) / th, 1f);
                m.img.uvRect = r;
                var k = m.img.color;
                m.img.color = new Color(k.r, k.g, k.b, m.a * Mathf.Clamp01(0.35f + t / 0.8f) * (0.88f + 0.12f * Mathf.Sin(t * 1.3f + m.phase * 9f)));
            }
            Drift(t, dt);
            if (said != null)
            {
                int now = saying;
                while (now + 1 < said.Length && t >= saidAt[now + 1]) now++;
                if (now != saying) Say(now);
                if (words.enabled) words.color = new Color(1, 1, 1, Mathf.Clamp01((t - saidAt[saying]) / 0.30f));
            }
            if (title.enabled) title.color = new Color(1, 1, 1, Mathf.Clamp01((t - 0.15f) / 0.35f));
            if (band.enabled) band.color = new Color(1, 1, 1, Mathf.Clamp01(t / 0.4f));
            flash = Mathf.Max(0, flash - dt / 0.30f);
            white.enabled = flash > 0.02f;
            white.color = new Color(1f, 0.95f, 0.84f, flash * flash * 0.92f);
            if (namedAt >= 0 && plate.enabled)
            {
                float s = t - namedAt;
                // it lands, it holds, and a light goes across it
                int shine = s < 0.45f ? 0 : Mathf.Min(Shines - 1, 1 + (int)((s - 0.45f) * 14f));
                if (s > 0.45f + (Shines - 1) / 14f) shine = 0;
                plate.uvRect = new Rect(0, 1f - (shine + 1f) / Shines, 1, 1f / Shines);
                float drop = s < 0.10f ? (1f - s / 0.10f) * 7f : 0f;
                float pw = plate.rectTransform.sizeDelta.x, ph = plate.rectTransform.sizeDelta.y, py = H - Bar - ph - (c.over != null ? 6 : 13);
                Place(plate, (W - pw) / 2f + shake.x, py - drop);
                line.enabled = line.texture && s > 0.5f;
                line.color = new Color(1, 1, 1, Mathf.Clamp01((s - 0.5f) / 0.4f));
                float lw = line.rectTransform.sizeDelta.x;
                Place(line, (W - lw) / 2f, c.over != null ? py - 11 : py + ph + 1);
            }
        }

        // ------------------------------------------------------------------ what is in the air
        void Breathe()
        {
            switch (air)
            {
                case "sleep":      // it comes down the stairs at whoever is standing there
                    Veil(new Color(0.52f, 0.78f, 0.95f), 0.62f, 0.012f, 0.075f, 0.13f); Veil(new Color(0.62f, 0.86f, 1f), 0.50f, -0.017f, 0.13f, 0.61f); Motes(18); break;
                case "fog": Bank(new Color(0.62f, 0.72f, 0.92f), 0.55f, 0.013f, -26, 0.12f, true); Bank(new Color(0.62f, 0.72f, 0.92f), 0.50f, -0.020f, 34, 0.57f, false); break;
                case "haze": Bank(new Color(0.58f, 0.66f, 0.86f), 0.38f, 0.010f, -26, 0.23f, true); Bank(new Color(0.58f, 0.66f, 0.86f), 0.30f, -0.016f, 38, 0.68f, false); break;
                case "offing": Bank(new Color(0.58f, 0.66f, 0.86f), 0.38f, 0.010f, -26, 0.23f, true); break;      // (nothing in front of his hands)
                case "stir": Bank(new Color(0.72f, 0.56f, 0.46f), 0.24f, 0.012f, -6, 0.04f, true); Bank(new Color(0.72f, 0.56f, 0.46f), 0.34f, -0.024f, 34, 0.49f, false); Motes(20); break;
                case "steam": Bank(new Color(0.80f, 0.60f, 0.46f), 0.46f, 0.016f, -24, 0.04f, true); Bank(new Color(0.80f, 0.60f, 0.46f), 0.40f, -0.024f, 32, 0.49f, false); Motes(26); break;
                case "deep": Veil(new Color(0.40f, 0.78f, 0.86f), 0.30f, 0.016f, -0.02f, 0.3f); Bank(new Color(0.30f, 0.62f, 0.72f), 0.40f, -0.012f, 36, 0.8f, false); Motes(22); break;
                case "embers": case "dust": case "motes": Motes(air == "embers" ? 30 : 20); break;
            }
        }

        /// <summary>What fills the whole of a place.</summary>
        void Veil(Color c, float a, float dx, float dy, float phase)
        {
            var t = Pic("mist");
            if (!t) return;
            t.wrapMode = TextureWrapMode.Repeat;
            var img = Img(stage, "veil", t);
            img.rectTransform.sizeDelta = new Vector2(W + 2, H + 2);
            img.uvRect = new Rect(phase, 0, (W + 2f) / t.width, (H + 2f) / t.height);
            img.color = new Color(c.r, c.g, c.b, 0);
            airs.Add(new Mist { img = img, dx = dx, dy = dy, a = a, phase = phase });
        }

        /// <summary>What lies along the ground of it: one bank behind whoever is there (when he is a picture by himself), so that he stands
        /// out of it, and one in front of his feet.</summary>
        void Bank(Color c, float a, float dx, float foot, float phase, bool behind)
        {
            var t = Pic("bank");
            if (!t || (behind && up.Count < 2)) return;
            t.wrapModeU = TextureWrapMode.Repeat; t.wrapModeV = TextureWrapMode.Clamp;
            var img = Img(stage, "veil", t);
            img.rectTransform.sizeDelta = new Vector2(W + 2, t.height);
            float wide = (W + 2f) / t.width;
            img.uvRect = new Rect(phase, 0, behind ? wide : -wide, 1);
            img.color = new Color(c.r, c.g, c.b, 0);
            Place(img, 0, H - Bar - t.height + foot);
            if (behind) img.transform.SetSiblingIndex((up[0].glow ? up[0].glow : up[0].img).transform.GetSiblingIndex() + 1);
            airs.Add(new Mist { img = img, dx = dx, a = a, phase = phase, near = behind ? 0.9f : 1.5f, lies = true });
        }

        void Motes(int n)
        {
            motes = new Mote[n];
            for (int i = 0; i < n; i++) { motes[i].img = Img(stage, "mote", Texture2D.whiteTexture); Born(ref motes[i], true); }
        }

        void Born(ref Mote m, bool first)
        {
            bool fire = air == "embers" || air == "steam", down = air == "dust" || air == "stir";
            m.all = Random.Range(1.6f, 3.6f);
            m.life = first ? Random.Range(0f, m.all) : 0f;
            m.p = new Vector2(Random.Range(0f, W), fire ? Random.Range(H * 0.45f, H - 10f) : Random.Range(10f, H - 10f));
            m.v = fire ? new Vector2(Random.Range(-5f, 9f), Random.Range(-34f, -13f)) : down ? new Vector2(Random.Range(-3f, 3f), Random.Range(5f, 14f)) : new Vector2(Random.Range(-4f, 4f), Random.Range(-7f, -1f));
            if (first) m.p += m.v * m.life;
            m.sway = Random.Range(0f, 6.28f);
            float s = Random.value < 0.25f ? 2 : 1;
            m.img.rectTransform.sizeDelta = new Vector2(s, s);
            float q = Random.value;
            m.img.color = fire ? Color.Lerp(new Color(0.95f, 0.36f, 0.12f), new Color(1f, 0.86f, 0.46f), q) : down ? new Color(0.80f, 0.68f, 0.52f) : Color.Lerp(new Color(0.55f, 0.75f, 0.95f), Color.white, q * 0.6f);
        }

        void Drift(float t, float dt)
        {
            if (motes == null) return;
            for (int i = 0; i < motes.Length; i++)
            {
                ref var m = ref motes[i];
                m.life += dt;
                if (m.life > m.all) Born(ref m, false);
                m.p += (m.v + new Vector2(Mathf.Sin(t * 2.3f + m.sway) * 7f, 0)) * dt;
                Place(m.img, m.p.x, m.p.y);
                float k = m.life / m.all;
                var c = m.img.color;
                c.a = Mathf.Clamp01(k * 6f) * Mathf.Clamp01((1f - k) * 3f) * (0.65f + 0.35f * Mathf.Sin(t * 11f + m.sway * 3f));
                m.img.color = c;
            }
        }

        // ------------------------------------------------------------------ the writing
        static Texture2D Written(string s, Color32 ink, out int w, out int h)
        {
            var f = PixelFont.Main;
            var lines = s.Split('\n');
            w = 0;
            foreach (var l in lines) w = Mathf.Max(w, f.Measure(l));
            w += 4;
            h = lines.Length * (f.Line + 1) + 4;
            var cv = new PixelCanvas(w, h);
            cv.Clear(new Color32(0, 0, 0, 0));
            int y = 2;
            foreach (var l in lines)
            {
                int x = (w - f.Measure(l)) / 2;
                for (int ox = -1; ox <= 1; ox++) for (int oy = -1; oy <= 1; oy++) if (ox != 0 || oy != 0) f.DrawString(cv, x + ox, y + oy, l, Night);
                f.DrawString(cv, x, y, l, ink);
                y += f.Line + 1;
            }
            cv.Apply();
            Widest = Mathf.Max(Widest, w);
            return cv.tex;
        }
    }
}
