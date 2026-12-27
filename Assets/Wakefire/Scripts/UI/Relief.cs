// The metalwork of the pause screen: a slab of dark stone in a bronze frame with a course of blue brick along the top, bronze trays
// for the things in the pack, and the niche where whatever he is looking at stands turning in the light. The pictures are made by
// Art/items (menu.py, paint.py); this puts them where they go, at whatever size the phone gives the screen.
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public static class Relief
    {
        public const int Tray = 26, Niche = 78, Turn = 64;
        /// <summary>How many pictures there are to one time round, and how many of them a second.</summary>
        public const int Frames = 24, Columns = 6;
        const float Pace = 9f;

        static readonly Dictionary<long, Pic> made = new Dictionary<long, Pic>();

        /// <summary>A picture stretched to w by h the way a mason would: the corners as they are, and the rest of it laid again and again.</summary>
        static Pic Nine(string name, int w, int h, int l, int t, int r, int b)
        {
            long key = ((long)name.GetHashCode() << 24) ^ (w * 4096L + h);
            if (made.TryGetValue(key, out var p)) return p;
            var s = Pic.Get(name);
            if (s == null) return null;
            p = new Pic { w = w, h = h, px = new Color32[w * h] };
            int mw = Mathf.Max(1, s.w - l - r), mh = Mathf.Max(1, s.h - t - b);
            for (int y = 0; y < h; y++)
            {
                int sy = y < t ? y : y >= h - b ? s.h - (h - y) : t + (y - t) % mh;
                for (int x = 0; x < w; x++)
                {
                    int sx = x < l ? x : x >= w - r ? s.w - (w - x) : l + (x - l) % mw;
                    p.px[y * w + x] = s.px[sy * s.w + sx];
                }
            }
            if (made.Count > 24) made.Clear();              // (somebody is turning the phone over and over)
            made[key] = p;
            return p;
        }

        public static void Slab(PixelCanvas cv, int x, int y, int w, int h) => cv.Blit(Nine("slab", w, h, 24, 28, 24, 24), x, y);
        public static void Tablet(PixelCanvas cv, int x, int y, int w, int h) => cv.Blit(Nine("tablet", w, h, 8, 8, 8, 8), x, y);
        /// <summary>A tray: 0 nothing in it, 1 something, 2 the cursor on it, 3 it is on the item button.</summary>
        public static void TrayAt(PixelCanvas cv, int x, int y, int state) => cv.Blit(Pic.Get("tray_" + state), x, y);

        /// <summary>A thing in its tray.</summary>
        public static void Thing(PixelCanvas cv, string art, int x, int y)
        {
            var p = Pic.Get("kit_" + art) ?? Pic.Get(art);
            if (p != null) cv.Blit(p, x + (Tray - p.w) / 2, y + (Tray - p.h) / 2);
        }

        /// <summary>The niche with a thing standing in it, turning; since: how long he has been looking at it. It comes up out of the light.</summary>
        public static void NicheAt(PixelCanvas cv, string art, int x, int y, float clock, float since)
        {
            int f = (int)(clock * 7f);
            cv.Blit(Pic.Get("niche_" + (f * 7 + f / 3) % 3), x, y);
            if (art == null) return;
            var p = Pic.Get("turn_" + art);
            if (p == null) return;
            int k = (int)(since * Pace) % Frames;
            float rise = Mathf.Clamp01(since / 0.22f);
            int up = Mathf.RoundToInt((1f - rise) * (1f - rise) * 9f), bob = Mathf.RoundToInt(Mathf.Sin(since * 1.9f) * 1.2f);
            cv.Blit(p, x + (Niche - Turn) / 2, y + 3 + up + bob, 1, 0.55f + 0.45f * rise, k % Columns * Turn, k / Columns * Turn, Turn, Turn);
        }

        /// <summary>...and out in the world, held up for everybody to see (Resources/Items, 48 across).</summary>
        public static Sprite Held(string art, float since)
        {
            var t = Resources.Load<Texture2D>("Items/turn_" + art);
            if (!t) return null;
            int s = t.width / Columns, k = (int)(since * Pace) % Frames;
            long key = ((long)art.GetHashCode() << 8) ^ k;
            if (held.TryGetValue(key, out var sp) && sp) return sp;
            sp = Sprite.Create(t, new Rect(k % Columns * s, t.height - (k / Columns + 1) * s, s, s), new Vector2(0.5f, 0.5f), 16f, 0, SpriteMeshType.FullRect);
            if (held.Count > 200) held.Clear();
            held[key] = sp;
            return sp;
        }
        static readonly Dictionary<long, Sprite> held = new Dictionary<long, Sprite>();
    }
}
