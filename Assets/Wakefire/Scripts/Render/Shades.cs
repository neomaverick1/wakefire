// The shadows fire throws. The moon has always thrown one off everything; a fire used to shine through walls. Now a light stops where something stands
// in its way: the walls of a place, written down small for the shaders (_WF_Walls), and everything that stands on its floor, thing or man, laid out behind
// itself in its own shape, once for every fire that is near it. So a grille lies across a floor in bars, a room is lit through its door, and when he walks
// with his lantern all of it turns round him.
//
// How: the light layer draws a fire's shadows first, into its alpha, the darkest one counting (WFCast), and then the fire itself where they are not
// (WFLight), and so on for the next one. The walls are looked for by the fire's own shader, along the line from each place to the fire (WFShadow.hlsl).
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    /// <summary>Something that stands in the light: a thing of the map (its sprite), or a figure (its square of the model stage).</summary>
    public class Caster
    {
        public SpriteRenderer sr;           // a thing: whatever picture it is showing now
        public ModelActor figure;           // or a figure
        public bool flat;                   // it runs east and west (a grille, a door, a fence), whatever side the fire is on
        public LightBlob own;               // a light it carries itself
        public bool none;                   // it throws no shadow (the dead)
        public WorldLayer layer;
        public Component owner;
    }

    [DefaultExecutionOrder(900)]
    public class Shades : MonoBehaviour
    {
        public static Shades I;
        /// <summary>Do fires throw shadows? (Off for tests that only play, and on a phone that cannot keep up with it.)</summary>
        public static bool On = true;
        static readonly List<Caster> casters = new List<Caster>();

        const int MostLights = 14, MostQuads = 72;
        const float Cell = 0.25f;                           // tiles to a texel of the walls

        struct Lamp { public LightBlob blob; public Vector2 foot; public float high, reach, strong; public int seen; }
        struct Pair { public Caster c; public int lamp; public Vector2 foot; public float lift, high, half, strong; public Vector4 cell, piv; public Texture tex; }
        readonly List<Lamp> lamps = new List<Lamp>();
        readonly List<Pair> pairs = new List<Pair>();
        readonly List<MeshRenderer> quads = new List<MeshRenderer>();
        Material mat;
        MaterialPropertyBlock mpb;
        int shown;

        // ---- the walls
        Texture2D walls;
        Color32[] wallPix;
        int wallW, wallH;
        long wallKey = -1;
        Map wallMap;

        static readonly int AtId = Shader.PropertyToID("_At"), FootId = Shader.PropertyToID("_Foot"), CellId = Shader.PropertyToID("_Cell"), PivId = Shader.PropertyToID("_Piv"),
            TexId = Shader.PropertyToID("_MainTex"), ReachId = Shader.PropertyToID("_Reach"), KindId = Shader.PropertyToID("_Kind"),
            WallsId = Shader.PropertyToID("_WF_Walls"), WallsAtId = Shader.PropertyToID("_WF_WallsAt"), OnId = Shader.PropertyToID("_WF_Shadows");

        public static void Ensure()
        {
            if (I) return;
            var go = new GameObject("Shades");
            DontDestroyOnLoad(go);
            I = go.AddComponent<Shades>();
            I.mpb = new MaterialPropertyBlock();
            if (Boot.Flag("-wfPlain")) On = false;
        }

        public static Caster Add(Component owner, SpriteRenderer sr, ModelActor figure, bool flat, WorldLayer layer)
        {
            var c = new Caster { owner = owner, sr = sr, figure = figure, flat = flat, layer = layer };
            casters.Add(c);
            return c;
        }

        void OnDestroy() { if (walls) Destroy(walls); }

        // ------------------------------------------------------------------------------------------------ the walls, written down small
        /// <summary>How high this solid thing stands, in tiles: nought if light goes over it.</summary>
        static float HighOf(Solid s, bool closed)
        {
            if (!s.enabled || s.pit || s.low) return 0;
            float w = s.r.width, h = s.r.height;
            if (s.owner == null)
            {
                if (!closed) return 0;                                              // (outdoors it is hedges, kerbs and the end of the map)
                return Mathf.Min(w, h) <= 0.76f ? 1.5f : 3f;                         // a partition; or the wall of the room and the rock behind it
            }
            // a house, a tomb, a tower: big enough to be a wall. (Everything smaller throws its own shape.)
            if (w < 1.2f || h < 0.9f || !(s.owner is Prop p) || p.data == null) return 0;
            return Mathf.Clamp(p.data.py / 16f - h, 0.4f, 6f);
        }

        void Walls()
        {
            var map = Map.Current;
            if (!map || map.data == null) return;
            bool closed = !Sky.Open(map.data.name);
            long key = 17;
            foreach (var s in Solids.All)
            {
                float hi = HighOf(s, closed);
                if (hi <= 0) continue;
                key = key * 31 + (int)(s.r.x * 16f) * 7 + (int)(s.r.y * 16f) * 13 + (int)(hi * 8f);
            }
            if (map == wallMap && key == wallKey) return;
            wallKey = key;
            int w = Mathf.CeilToInt(map.data.w / 16f / Cell), h = Mathf.CeilToInt(map.data.h / 16f / Cell);
            if (!walls || w != wallW || h != wallH)
            {
                if (walls) Destroy(walls);
                walls = new Texture2D(w, h, TextureFormat.RGBA32, false, true) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, name = "WF Walls" };
                wallPix = new Color32[w * h];
                wallW = w; wallH = h;
            }
            wallMap = map;
            System.Array.Clear(wallPix, 0, wallPix.Length);
            float south = -map.data.h / 16f;
            foreach (var s in Solids.All)
            {
                float hi = HighOf(s, closed);
                if (hi <= 0) continue;
                byte b = (byte)Mathf.Clamp(Mathf.RoundToInt(hi / 8f * 255f), 1, 255);
                int x0 = Mathf.Clamp(Mathf.FloorToInt(s.r.xMin / Cell + 0.5f), 0, w), x1 = Mathf.Clamp(Mathf.CeilToInt(s.r.xMax / Cell - 0.5f), 0, w);
                int y0 = Mathf.Clamp(Mathf.FloorToInt((s.r.yMin - south) / Cell + 0.5f), 0, h), y1 = Mathf.Clamp(Mathf.CeilToInt((s.r.yMax - south) / Cell - 0.5f), 0, h);
                if (x1 <= x0) x1 = Mathf.Min(w, x0 + 1);
                if (y1 <= y0) y1 = Mathf.Min(h, y0 + 1);
                for (int y = y0; y < y1; y++)
                    for (int x = x0; x < x1; x++)
                    {
                        var c = wallPix[y * w + x];
                        if (s.layer != WorldLayer.Dream && c.r < b) c.r = b;
                        if (s.layer != WorldLayer.Waking && c.g < b) c.g = b;
                        wallPix[y * w + x] = c;
                    }
            }
            walls.SetPixels32(wallPix);
            walls.Apply(false);
            Shader.SetGlobalTexture(WallsId, walls);
            Shader.SetGlobalVector(WallsAtId, new Vector4(1f / Cell / w, 1f / Cell / h, 0, -south / Cell / h));
        }

        float WallAt(Vector2 p, bool dream)
        {
            if (wallPix == null || !wallMap) return 0;
            int x = Mathf.FloorToInt(p.x / Cell), y = Mathf.FloorToInt((p.y + wallMap.data.h / 16f) / Cell);
            if (x < 0 || y < 0 || x >= wallW || y >= wallH) return 0;
            var c = wallPix[y * wallW + x];
            return (dream ? c.g : c.r) / 255f * 8f;
        }

        /// <summary>Does the light of this fire get to somebody standing here? (The same line the shaders look along.)</summary>
        public static bool Reaches(LightBlob l, Vector2 foot)
        {
            if (!On || !I || I.wallPix == null) return true;
            Vector2 at = l.Foot;
            float far = Vector2.Distance(at, foot);
            int n = Mathf.Clamp(Mathf.CeilToInt(far / 0.24f), 1, 40);
            bool dream = Dream.I && Dream.I.IsDreamAt(foot), clear = false;
            for (int k = 0; k <= n; k++)
            {
                float t = k / (float)n, d = t * far;
                if (far - d < 0.42f) break;
                if (I.WallAt(Vector2.Lerp(foot, at, t), dream) > 0.9f + (l.height - 0.9f) * t) { if (clear || d > 1.3f) return false; }
                else clear = true;
            }
            return true;
        }

        // ------------------------------------------------------------------------------------------------ who stands in whose light
        static float slow;
        static readonly bool tested = Boot.Arg("-wfShots") != null;
        static int slowFrames;

        void LateUpdate()
        {
            var v = PixelView.I;
            bool on = On && v && Map.Current && !Title.I;
            Shader.SetGlobalFloat(OnId, on ? 1f : 0f);
            if (!on)
            {
                // (whoever has gone is let go of here too: this list held on to them, and they to everything they were made of)
                for (int k = casters.Count - 1; k >= 0; k--) if (!casters[k].owner) casters.RemoveAt(k);
                Hide(0);
                return;
            }
            // (a phone that cannot draw it at an even pace goes without: a smooth game is worth more than a shadow)
            if (!tested && Application.isFocused && !Game.Busy)
            {
                slow = Mathf.Lerp(slow, Time.unscaledDeltaTime, 0.02f);
                slowFrames = slow > 1f / 34f ? slowFrames + 1 : 0;
                if (slowFrames > 240) { On = false; return; }
            }
            Walls();
            float halfW = v.width / (2f * PixelView.PPU) + 0.5f, halfH = PixelView.Height / (2f * PixelView.PPU) + 0.5f;
            Vector2 mid = v.world.transform.position;
            // ---- the fires that can be seen, or whose light can
            lamps.Clear();
            foreach (var l in LightBlob.All)
            {
                if (!l) continue;
                l.SetOrder(10000);
                if (!l.Throws) continue;
                Vector2 p = l.transform.position;
                float dx = Mathf.Max(0, Mathf.Abs(p.x - mid.x) - halfW), dy = Mathf.Max(0, Mathf.Abs(p.y - mid.y) - halfH);
                if (dx > l.radius || dy > l.radius) continue;
                var lamp = new Lamp { blob = l, foot = l.Foot, high = Mathf.Max(0.35f, l.height), reach = l.radius * 0.94f, strong = l.intensity * l.radius / (1f + dx + dy) };
                if (lamps.Count < MostLights) lamps.Add(lamp);
                else
                {
                    int worst = 0;
                    for (int i = 1; i < lamps.Count; i++) if (lamps[i].strong < lamps[worst].strong) worst = i;
                    if (lamps[worst].strong < lamp.strong) lamps[worst] = lamp;
                }
            }
            for (int i = 0; i < lamps.Count; i++) lamps[i].blob.SetOrder(i * 2 + 1);
            // ---- and what stands in the light of them
            pairs.Clear();
            for (int k = casters.Count - 1; k >= 0; k--)
            {
                var c = casters[k];
                if (!c.owner) { casters.RemoveAt(k); continue; }
                if (c.none) continue;
                var p = new Pair { c = c };
                if (c.figure)
                {
                    p.cell = c.figure.Cell;
                    if (p.cell.z <= 0 || !c.figure.sr || !c.figure.sr.enabled) continue;
                    var root = c.figure.sr.transform.parent ? c.figure.sr.transform.parent : c.figure.sr.transform;
                    p.foot = root.position; p.lift = c.figure.height;
                    p.high = 2.3f * c.figure.def.span; p.half = 0.95f * c.figure.def.span;
                }
                else
                {
                    if (!c.sr || !c.sr.enabled || !c.sr.gameObject.activeInHierarchy || !c.sr.sprite) continue;
                    var s = c.sr.sprite;
                    p.foot = c.sr.transform.position; p.tex = s.texture;
                    p.piv = new Vector4(s.pivot.x, s.pivot.y, s.rect.width, s.rect.height);
                    p.high = (s.rect.height - s.pivot.y) / 16f; p.half = Mathf.Max(s.pivot.x, s.rect.width - s.pivot.x) / 16f;
                }
                if (Mathf.Abs(p.foot.x - mid.x) > halfW + 6f || Mathf.Abs(p.foot.y - mid.y) > halfH + 6f) continue;
                if (c.layer != WorldLayer.Both && Dream.I && !Dream.I.Sweeping && Dream.I.IsDreamAt(p.foot) != (c.layer == WorldLayer.Dream)) continue;
                for (int i = 0; i < lamps.Count; i++)
                {
                    var l = lamps[i];
                    if (l.blob == c.own) continue;
                    float d = Vector2.Distance(p.foot, l.foot);
                    if (d < 0.34f || d > l.reach) continue;
                    if (c.flat && Mathf.Abs(p.foot.y - l.foot.y) < 0.12f) continue;
                    float f = 1f - d / l.reach;
                    p.lamp = i;
                    p.strong = f * f * (3f - 2f * f) * l.blob.intensity * (c.figure ? 1.6f : 1f);
                    if (p.strong < 0.035f) continue;
                    if (!Reaches(l.blob, p.foot)) continue;
                    pairs.Add(p);
                }
            }
            if (pairs.Count > MostQuads) { pairs.Sort((a, b) => b.strong.CompareTo(a.strong)); pairs.RemoveRange(MostQuads, pairs.Count - MostQuads); }
            for (int i = 0; i < pairs.Count; i++) Lay(i, pairs[i]);
            Hide(pairs.Count);
        }

        void Hide(int from)
        {
            for (int i = from; i < shown; i++) if (quads[i]) quads[i].enabled = false;
            shown = from;
        }

        MeshRenderer Quad(int i)
        {
            while (quads.Count <= i)
            {
                var go = new GameObject("Cast");
                go.layer = PixelView.LightLayer;
                go.transform.SetParent(transform, false);
                go.AddComponent<MeshFilter>().sharedMesh = Map.Quad;
                var mr = go.AddComponent<MeshRenderer>();
                if (!mat) mat = Resources.Load<Material>("Materials/Cast");
                mr.sharedMaterial = mat;
                quads.Add(mr);
            }
            return quads[i];
        }

        /// <summary>One shadow: everywhere this thing can be in the way of this fire, on the floor and up a wall.</summary>
        void Lay(int i, Pair p)
        {
            var l = lamps[p.lamp];
            Vector2 d = p.foot - l.foot;
            float dist = d.magnitude;
            Vector2 n = d / dist, side = p.c.flat ? Vector2.right : new Vector2(-n.y, n.x);
            // from its foot as far as the light goes, or as the top of it reaches
            float top = p.lift + p.high, k = l.reach / dist;
            if (top < l.high - 0.05f) k = Mathf.Min(k, l.high / (l.high - top));
            Vector2 a = p.foot + side * p.half, b = p.foot - side * p.half, a1 = l.foot + (a - l.foot) * k, b1 = l.foot + (b - l.foot) * k;
            Vector2 lo = Vector2.Min(Vector2.Min(a, b), Vector2.Min(a1, b1)), hi = Vector2.Max(Vector2.Max(a, b), Vector2.Max(a1, b1));
            hi.y += Mathf.Min(2.6f, top + 0.6f);
            lo -= Vector2.one * 0.1f; hi += Vector2.one * 0.1f;
            // (never outside the fire's own circle of light: what is written there would be left lying for the next fire)
            Vector2 c = l.blob.transform.position;
            lo = Vector2.Max(lo, c - Vector2.one * l.reach); hi = Vector2.Min(hi, c + Vector2.one * l.reach);
            var mr = Quad(i);
            if (hi.x <= lo.x || hi.y <= lo.y) { mr.enabled = false; return; }
            mr.enabled = true;
            mr.sortingOrder = p.lamp * 2;
            mr.transform.position = new Vector3((lo.x + hi.x) * 0.5f, (lo.y + hi.y) * 0.5f, 0);
            mr.transform.localScale = new Vector3(hi.x - lo.x, hi.y - lo.y, 1);
            mpb.Clear();
            mpb.SetVector(AtId, new Vector4(l.foot.x, l.foot.y, l.high, 1));
            mpb.SetVector(FootId, new Vector4(p.foot.x, p.foot.y, p.lift, p.c.flat ? 1 : 0));
            mpb.SetVector(ReachId, new Vector4(l.reach, 0.92f, (float)p.c.layer, 0));
            mpb.SetFloat(KindId, p.c.figure ? 1 : 0);
            if (p.c.figure) mpb.SetVector(CellId, p.cell);
            else { mpb.SetTexture(TexId, p.tex); mpb.SetVector(PivId, p.piv); }
            mr.SetPropertyBlock(mpb);
        }
    }
}
