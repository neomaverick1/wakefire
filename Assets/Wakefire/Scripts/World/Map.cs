// Loads a map built by the art tools: the baked ground, every prop as a sprite sorted by its
// base (so Azar walks behind trees and in front of houses), solid boxes, torch and window
// lights, and markers for spawns and characters. Map pixels: origin top-left, y down.
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    [Serializable] public class MapJson { public string name, music; public int w, h; public string ground, normal; public PropJson[] objects; public BoxJson[] boxes; public LightJson[] lights; public MarkerJson[] markers; public string[] surface; public int cell;
        /// <summary>A second ground that is only there in the dream (the bed of a sea that has stopped sleeping), the story flag it waits for, and what it is to walk on.</summary>
        public string bed, bed_need; public string[] bed_surface; }
    [Serializable] public class PropJson { public string s; public int x, y, px, py, w, h, layer; public string[] frames; public bool solid; public int bx0, by0, bx1, by1; public string kind, id, text, who, say, need; public int n; public string sh; public int shx, shy; }
    [Serializable] public class BoxJson { public int x0, y0, x1, y1, layer; public string kind, need; }
    [Serializable] public class LightJson { public int x, y; public float r; public float[] c; public float i; public bool f; public string tag, need; public float h; public int layer; }
    [Serializable] public class MarkerJson { public string kind; public int x, y, w, h; public string who, id, text, need; }

    public class Map : MonoBehaviour
    {
        public static Map Current;
        public MapJson data;
        public readonly List<Prop> props = new List<Prop>();
        public Rect bounds;
        /// <summary>The nearest spot to this one that is on the map: nobody walks, rolls or is knocked off the edge of the country.</summary>
        public Vector2 Keep(Vector2 p) => new Vector2(Mathf.Clamp(p.x, bounds.xMin + 0.06f, bounds.xMax - 0.06f), Mathf.Clamp(p.y, bounds.yMin + 0.06f, bounds.yMax - 0.06f));
        static readonly Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>();
        static Material spriteMat, lightMat;
        static Mesh quad;

        public static Vector2 ToWorld(float px, float py) => new Vector2(px / 16f, -py / 16f);

        /// <summary>What the ground is made of at a world point: g grass, s sand or earth, w wood,
        /// a water, c stone.</summary>
        public char Surface(Vector2 world)
        {
            if (data.surface == null || data.surface.Length == 0 || data.cell <= 0) return 'c';
            int cx = Mathf.FloorToInt(world.x * 16f / data.cell), cy = Mathf.FloorToInt(-world.y * 16f / data.cell);
            if (cy < 0 || cy >= data.surface.Length) return 'c';
            // (asleep, over a sea that is not there: what he walks on is the bottom of it)
            if (HasBed && data.bed_surface != null && cy < data.bed_surface.Length && cx >= 0 && cx < data.bed_surface[cy].Length
                && data.bed_surface[cy][cx] != ' ' && Dream.I && Dream.I.IsDreamAt(world)) return data.bed_surface[cy][cx];
            var row = data.surface[cy];
            return cx < 0 || cx >= row.Length ? 'c' : row[cx];
        }

        /// <summary>Is there open water on this map (the sea, a pool)? It gives back what stands behind it.</summary>
        public static bool HasWater => Current && Current.water;
        bool water;
        /// <summary>How much a polished floor gives back of what stands on it (0 = it is not one): the king's black stone most, the
        /// fired tiles of the ziggurat some.</summary>
        public static float Polish => Current ? Current.polish : 0f;
        float polish;

        /// <summary>The dream has its own ground here: a sea bed, with the sea gone from over it.</summary>
        public bool HasBed { get; private set; }

        /// <summary>Is this thing of the map there yet? "flag": once the story has it. "!flag": until it has.</summary>
        public static bool Wanted(string need)
        {
            if (string.IsNullOrEmpty(need)) return true;
            if (need[0] == '@') return Story.FirstNight == (need == "@first");          // ("@first": the night the god lay down; "@later": any other)
            return need[0] == '!' ? !Story.Has(need.Substring(1)) : Story.Has(need);
        }

        /// <summary>The sea has stopped sleeping (it has had a light on under it since the Horn): it is not in anybody's dream.
        /// Asleep, he walks the bottom of the harbour; waking down there is waking under the sea.</summary>
        public static bool SeaAwake => Story.Has("sea_awake");
        public static int Order(float worldY) => Mathf.RoundToInt(-worldY * 16f);

        public static Material SpriteMat
        {
            get
            {
                if (!spriteMat) spriteMat = Resources.Load<Material>("Materials/Sprite");
                return spriteMat;
            }
        }

        static readonly Material[] shadeMats = new Material[3];

        /// <summary>The material moon shadows are drawn with, for things in both worlds, the waking one or the dream.</summary>
        public static Material ShadeMat(int layer)
        {
            layer = Mathf.Clamp(layer, 0, 2);
            if (!shadeMats[layer])
            {
                var src = Resources.Load<Material>("Materials/Shade");
                if (!src) return null;
                shadeMats[layer] = new Material(src);
                shadeMats[layer].SetFloat("_Layer", layer);
            }
            return shadeMats[layer];
        }

        public static Sprite GetSprite(string name, float px, float py)
        {
            string key = $"{name}@{px},{py}";
            if (sprites.TryGetValue(key, out var s)) return s;
            var tex = Resources.Load<Texture2D>(name.Contains("/") ? name : "Objects/" + name);
            if (!tex) { Debug.LogWarning("missing sprite " + name); return null; }
            tex.filterMode = FilterMode.Point;
            s = Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new Vector2(px / tex.width, 1 - py / tex.height), 16f, 0, SpriteMeshType.FullRect);
            sprites[key] = s;
            return s;
        }

        /// <summary>Is there a picture of this name? (Asked before it is asked for: a missing one is a fault everywhere else.)</summary>
        public static bool HasSprite(string name)
        {
            if (known.TryGetValue(name, out var yes)) return yes;
            return known[name] = Resources.Load<Texture2D>("Objects/" + name);
        }
        static readonly Dictionary<string, bool> known = new Dictionary<string, bool>();

        float born;
        /// <summary>It has been there long enough for somebody to have seen it as it is.</summary>
        public static bool Settled => Current && Time.time - Current.born > 0.3f;

        public static Map Load(string name)
        {
            if (Current) Destroy(Current.gameObject);
            Solids.Clear();
            var go = new GameObject("Map " + name);
            var m = go.AddComponent<Map>();
            Current = m;
            m.Build(name);
            return m;
        }

        void Build(string name)
        {
            born = Time.time;
            data = JsonUtility.FromJson<MapJson>(Resources.Load<TextAsset>("Maps/" + name).text);
            bounds = new Rect(0, -data.h / 16f, data.w / 16f, data.h / 16f);
            if (data.surface != null) foreach (var row in data.surface) if (row.IndexOf('a') >= 0) { water = true; break; }
            polish = name.StartsWith("tomb_") ? 1f : name == "zig_3" ? 0.85f : name.StartsWith("zig_") ? 0.62f : 0f;
            // ground
            var g = new GameObject("Ground");
            g.transform.SetParent(transform, false);
            var gsr = g.AddComponent<SpriteRenderer>();
            gsr.sprite = GetSprite(data.ground, 0, 0);
            gsr.sharedMaterial = SpriteMat;
            gsr.sortingOrder = -32000;
            Normals(gsr, data.normal);
            if (normalBlock != null) { gsr.GetPropertyBlock(normalBlock); normalBlock.SetFloat("_Ground", 1f); gsr.SetPropertyBlock(normalBlock); }
            Weathering.Setup(this, name, gsr);
            Giants.Setup(this, name);
            // the bed of the sea: a second ground, laid over the first, that only the dream has
            HasBed = !string.IsNullOrEmpty(data.bed) && Wanted(data.bed_need);
            if (HasBed)
            {
                var bg = new GameObject("Bed");
                bg.transform.SetParent(transform, false);
                var bsr = bg.AddComponent<SpriteRenderer>();
                bsr.sprite = GetSprite(data.bed, 0, 0);
                bsr.material = new Material(SpriteMat);
                bsr.material.SetFloat("_Layer", (float)WorldLayer.Dream);
                bsr.material.SetFloat("_DreamKeep", name == "prompt" ? 0f : 0.4f);        // wet sand keeps some of its own gold, for the light that comes along it; the wreck's boards are one with the rest of her deck
                bsr.material.SetFloat("_Ground", 1f);             // (a floor like the other one: the light that comes down through the water lies on it too)
                bsr.sortingOrder = -31999;
                Normals(bsr, data.bed + "_lin");
            }
            // props
            foreach (var pj in data.objects)
            {
                if (pj.x < 0 || !Wanted(pj.need)) continue;
                var p = Prop.Create(pj, transform);
                props.Add(p);
                if (pj.kind == "hang" || pj.s == "olive_first") p.gameObject.AddComponent<Hanging>().prop = p;
            }
            foreach (var b in data.boxes)
            {
                if (!Wanted(b.need)) continue;
                var a = ToWorld(b.x0, b.y1);
                var sol = Solids.Add(new Rect(a.x, a.y, (b.x1 - b.x0) / 16f, (b.y1 - b.y0) / 16f), (WorldLayer)b.layer);
                sol.pit = b.kind == "pit";
                // the sea: a wall of water to everyone, until it stops sleeping; then it is only there for the waking,
                // and waking over it is going in
                if (b.kind == "sea") { sol.pit = HasBed; sol.layer = HasBed ? WorldLayer.Waking : WorldLayer.Both; }
                if (!string.IsNullOrEmpty(b.kind) && b.kind.StartsWith("ledge_"))
                {
                    // the edge of a raised floor: "ledge_s:16" drops south, sixteen pixels; "ledge_x" has no way down it;
                    // "ledge_e:24:anchor" is a drop with no way back up, that he will not take until his anchor is down
                    sol.low = true;
                    char way = b.kind.Length > 6 ? b.kind[6] : 'x';
                    sol.drop = way == 's' ? Vector2.down : way == 'e' ? Vector2.right : way == 'w' ? Vector2.left : Vector2.zero;
                    var parts = b.kind.Split(':');
                    if (parts.Length > 1 && float.TryParse(parts[1], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float px)) sol.fall = px / 16f;
                    if (parts.Length > 2) sol.gate = parts[2];
                }
            }
            foreach (var l in data.lights) if (Wanted(l.need)) Lit(l);
        }

        /// <summary>The lights that were waiting for this flag come on, while he stands there.</summary>
        public void LightUp(string flag) { foreach (var l in data.lights) if (l.need == flag) Lit(l); }

        void Lit(LightJson l)
        {
            var c = l.c != null && l.c.Length >= 3 ? new Color(l.c[0], l.c[1], l.c[2]) : new Color(1, 0.6f, 0.3f);
            var blob = LightBlob.Create(transform, ToWorld(l.x, l.y), l.r, c, l.i, l.f);
            if (l.h > 0) blob.height = l.h;
            blob.world = (WorldLayer)l.layer;
            if (!l.f && l.h > 0.19f && l.h < 0.21f && c.b > 0.95f && c.r < 0.7f) blob.Window();       // (hin.py, House.moon)
        }

        static MaterialPropertyBlock normalBlock;
        /// <summary>Every normal map in use is kept hold of here: a picture that only a renderer's own properties point at
        /// is not "in use" as far as the engine's tidying goes, and would be let go of from under what it lights.</summary>
        static readonly Dictionary<string, Texture2D> normals = new Dictionary<string, Texture2D>();

        /// <summary>Gives a sprite its normal map (same size as its picture), so fires light the faces turned towards them.</summary>
        public static void Normals(SpriteRenderer sr, string name)
        {
            if (!sr) return;
            Texture2D tex = null;
            if (!string.IsNullOrEmpty(name) && !(normals.TryGetValue(name, out tex) && tex))
            {
                tex = Resources.Load<Texture2D>(name.Contains("/") ? name : "Objects/" + name);
                normals[name] = tex;
            }
            if (normalBlock == null) normalBlock = new MaterialPropertyBlock();
            sr.GetPropertyBlock(normalBlock);
            if (tex)
            {
                tex.filterMode = FilterMode.Point;
                normalBlock.SetTexture("_NormalTex", tex);
            }
            normalBlock.SetFloat("_HasNormal", tex ? 1f : 0f);
            sr.SetPropertyBlock(normalBlock);
        }

        public event Action<string> PlatePressed;

        /// <summary>A plate is pressed while a block sits on it; tells the story which one.</summary>
        public void CheckPlates()
        {
            foreach (var plate in props)
            {
                if (!plate || plate.Kind != "plate" || plate.lit) continue;
                foreach (var b in props)
                {
                    if (!b || b.Kind != "block") continue;
                    var st = Stone.Of(b);
                    if (st && (st.Seated || st.Mirror != 0)) continue;
                    if (Vector2.Distance(b.basePos, plate.basePos) > 0.3f) continue;
                    if (st) st.Seat(plate);
                    Press(plate);
                    break;
                }
            }
        }

        /// <summary>Something heavy enough has come to rest on this plate. (The map does not judge weights: it is told.)</summary>
        public void Press(Prop plate)
        {
            if (!plate || plate.Kind != "plate" || plate.lit) return;
            plate.lit = true;                    // (World/Plate.cs sees to how it goes down)
            Sfx.Play("plate_down", 1f, 0.02f);
            PlatePressed?.Invoke(plate.data.id);
        }

        public MarkerJson Marker(string kind, string who = null)
        {
            foreach (var m in data.markers) if (m.kind == kind && (who == null || m.who == who)) return m;
            return null;
        }

        /// <summary>Where he is set down when no spot is named (a new journey, the end of the first night), or the one
        /// named is no longer on the map: the map's own spot, the one with no name, wherever it stands on the list.
        /// A map that has none gives its first.</summary>
        public MarkerJson Arrival()
        {
            foreach (var m in data.markers) if (m.kind == "spawn" && string.IsNullOrEmpty(m.who)) return m;
            return Marker("spawn");
        }

        public Prop Find(string id)
        {
            foreach (var p in props) if (p.data.id == id) return p;
            return null;
        }

        public static Mesh Quad
        {
            get
            {
                if (quad) return quad;
                quad = new Mesh { name = "WF Quad" };
                quad.vertices = new[] { new Vector3(-0.5f, -0.5f), new Vector3(0.5f, -0.5f), new Vector3(0.5f, 0.5f), new Vector3(-0.5f, 0.5f) };
                quad.uv = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) };
                quad.triangles = new[] { 0, 2, 1, 0, 3, 2 };
                quad.colors = new[] { Color.white, Color.white, Color.white, Color.white };
                return quad;
            }
        }

        public static Material LightMat
        {
            get
            {
                if (!lightMat) lightMat = Resources.Load<Material>("Materials/Light");
                return lightMat;
            }
        }
    }

    /// <summary>A placed prop: a sorted sprite, an optional solid box, and what it does when touched.</summary>
    public partial class Prop : MonoBehaviour
    {
        public PropJson data;
        public SpriteRenderer sr;
        public Solid solid;
        public Vector2 basePos;
        Sprite[] frames;
        float frameClock;
        public bool lit;
        LightBlob glow;

        public string Kind => data.kind ?? "";

        public static Prop Create(PropJson pj, Transform parent)
        {
            var go = new GameObject(pj.s);
            go.transform.SetParent(parent, false);
            var p = go.AddComponent<Prop>();
            p.data = pj;
            p.basePos = Map.ToWorld(pj.x, pj.y);
            go.transform.position = new Vector3(p.basePos.x, p.basePos.y, 0);
            p.sr = go.AddComponent<SpriteRenderer>();
            p.sr.sprite = Map.GetSprite(pj.s, pj.px, pj.py);
            p.sr.sharedMaterial = Map.SpriteMat;
            p.sr.sortingOrder = Map.Order(p.basePos.y);
            if (pj.layer != 0)
            {
                p.sr.material = new Material(Map.SpriteMat);
                p.sr.material.SetFloat("_Layer", pj.layer);
            }
            if (pj.solid)
            {
                var a = Map.ToWorld(pj.x + pj.bx0, pj.y + pj.by1);
                p.solid = Solids.Add(new Rect(a.x, a.y, (pj.bx1 - pj.bx0) / 16f, (pj.by1 - pj.by0) / 16f), (WorldLayer)pj.layer, p);
            }
            if (pj.frames != null && pj.frames.Length > 1) p.SetFrames(pj.frames);
            if (pj.n != 0) Map.Normals(p.sr, (pj.frames != null && pj.frames.Length > 0 ? pj.frames[0] : pj.s) + "_lin");
            p.Stand();
            return p;
        }

        SpriteRenderer shade;
        /// <summary>Is it a tree, a bush or a hedge? (Snow lies on it in clumps, and comes off it.)</summary>
        public bool Leafy { get; private set; }
        bool shadeDrawn;           // the shadow is its own picture (worked out from the model), not this sprite laid over
        static MaterialPropertyBlock swayBlock;

        /// <summary>Things that stand up throw a moon shadow; trees and bushes also move in the wind.</summary>
        void Stand()
        {
            string n = data.s ?? "";
            bool leafy = n.StartsWith("olive") || n.StartsWith("cypress") || n.StartsWith("palm") || n.StartsWith("bush") || n.StartsWith("rtree") || n.StartsWith("ftree") || n == "ak_fig";
            Leafy = leafy || n.StartsWith("hedge") || n.StartsWith("tub_") || n.StartsWith("planter") || n.StartsWith("vine");
            if (Leafy)
            {
                if (swayBlock == null) swayBlock = new MaterialPropertyBlock();
                sr.GetPropertyBlock(swayBlock);
                swayBlock.SetFloat("_Leafy", 1f);
                sr.SetPropertyBlock(swayBlock);
            }
            string k = Kind;
            float burns = k == "spirit" ? 2f : k == "torch" || k == "brazier" || n.StartsWith("kiln") || n.StartsWith("oven") || n.StartsWith("pier_") || n.StartsWith("harbour_fire") || n == "ak_watch" ? 1f : 0f;
            if (burns > 0)
            {
                // (the weather leaves a flame alone, and snow does not lie on the bowl under one)
                if (swayBlock == null) swayBlock = new MaterialPropertyBlock();
                sr.GetPropertyBlock(swayBlock);
                swayBlock.SetFloat("_Burns", burns);
                sr.SetPropertyBlock(swayBlock);
            }
            bool casts = (data.solid && k != "bars" && k != "bigdoor" && k != "lockdoor" && k != "gate" && k != "bullhead" && data.h >= 10) || n == "wall_temple" || k == "banner";
            float sway = n.StartsWith("bush") ? 0.045f : n.StartsWith("palm") ? 0.035f : leafy ? 0.026f
                       : n.StartsWith("tub_") || n.StartsWith("washing") ? 0.028f : n.StartsWith("hedge") ? 0.012f : 0f;
            if (sway > 0)
            {
                if (swayBlock == null) swayBlock = new MaterialPropertyBlock();
                sr.GetPropertyBlock(swayBlock);
                swayBlock.SetFloat("_Sway", sway);
                sr.SetPropertyBlock(swayBlock);
            }
            // what it throws in the light of a fire is its own shape (a house is a wall: Render/Shades.cs)
            bool gate = k == "bars" || k == "bigdoor" || k == "lockdoor" || k == "gate" || k == "dreamlock";
            float boxW = (data.bx1 - data.bx0) / 16f, boxH = (data.by1 - data.by0) / 16f;
            if ((data.solid || gate) && data.h >= 10 && !(boxW >= 1.2f && boxH >= 0.9f)) Shades.Add(this, sr, null, gate || boxW > 1.6f && boxW > boxH * 2.2f, (WorldLayer)data.layer);
            var mat = Map.ShadeMat(data.layer);
            if (mat && !string.IsNullOrEmpty(data.sh))
            {
                var sgo = new GameObject("Shade");
                sgo.transform.SetParent(transform, false);
                shade = sgo.AddComponent<SpriteRenderer>();
                shade.sprite = Map.GetSprite(data.sh, data.shx, data.shy);
                shade.sharedMaterial = mat;
                shade.sortingOrder = -31990;
                if (swayBlock == null) swayBlock = new MaterialPropertyBlock();
                shade.GetPropertyBlock(swayBlock);
                swayBlock.SetFloat("_Flat", 1f);
                swayBlock.SetFloat("_Sway", 0f);
                swayBlock.SetFloat("_Dark", k == "hang" ? 0.24f : 0f);      // what hangs a long way over the ground is known by its shadow
                shade.SetPropertyBlock(swayBlock);
                shadeDrawn = true;
                return;
            }
            if (!casts || !mat || !sr.sprite) return;
            var go = new GameObject("Shade");
            go.transform.SetParent(transform, false);
            shade = go.AddComponent<SpriteRenderer>();
            shade.sprite = sr.sprite;
            shade.sharedMaterial = mat;
            shade.sortingOrder = sr.sortingOrder - 1;
            if (sway > 0)
            {
                shade.GetPropertyBlock(swayBlock);
                swayBlock.SetFloat("_Sway", sway);
                shade.SetPropertyBlock(swayBlock);
            }
        }

        public void SetFrames(string[] names)
        {
            frames = new Sprite[names.Length];
            for (int i = 0; i < names.Length; i++) frames[i] = Map.GetSprite(names[i], data.px, data.py);
            sr.sprite = frames[0];
        }

        /// <summary>One of its pictures, and it stays on that one.</summary>
        public void ShowFrame(int i)
        {
            var f = data.frames;
            if (f == null || f.Length == 0) return;
            frames = null;
            i = Mathf.Clamp(i, 0, f.Length - 1);
            sr.sprite = Map.GetSprite(f[i], data.px, data.py);
        }

        public void SetSprite(string name, int px, int py)
        {
            frames = null;
            sr.sprite = Map.GetSprite(name, px, py);
            Map.Normals(sr, name + "_lin");
        }

        public Rect Bounds => solid != null ? solid.r : new Rect(basePos - new Vector2(0.4f, 0), new Vector2(0.8f, 0.5f));

        Rect barRect;
        bool barKnown;

        /// <summary>A grille that can drop again: there and solid, or lifted out of the way.</summary>
        /// <summary>The ground a grille comes down on, whether it is down or not.</summary>
        public Rect BarGround => barKnown ? barRect : solid != null ? solid.r : default;

        /// <summary>Something that shuts a way: nothing that is thrown goes past it.</summary>
        public bool Shuts => Kind == "bars" || Kind == "bigdoor" || Kind == "lockdoor" || Kind == "gate" || Kind == "dreamlock";

        public void Bar(bool on)
        {
            if (!barKnown) { barKnown = true; if (solid != null) barRect = solid.r; }
            if (on != (Leaves ? slid < 0.5f : sr.enabled) || sliding != null) Slide(on);
            if (on && solid == null && barRect.width > 0) solid = Solids.Add(barRect, (WorldLayer)data.layer, this);
            else if (!on && solid != null) { Solids.Remove(solid); solid = null; }
        }

        Coroutine sliding;
        float slid;                 // 0 down and shut, 1 out of the way
        /// <summary>Not a grille but a pair of doors: it turns on its hinges, and stands there open (Art/pixel/gates.py, open_pictures).</summary>
        bool Leaves { get { if (leaves == 0) leaves = Map.HasSprite(data.s + "_o4") ? 2 : 1; return leaves == 2; } }
        int leaves;
        static MaterialPropertyBlock cut;
        static readonly int CutId = Shader.PropertyToID("_Cut");

        /// <summary>A grille does not come and go: in a doorway it goes up behind the lintel, and out on the floor it goes down into its slot.
        /// (Whoever put it there before anybody could see it has it where it belongs at once.)</summary>
        void Slide(bool on)
        {
            if (sliding != null) { StopCoroutine(sliding); sliding = null; }
            bool seen = Kind == "bars" && Time.timeSinceLevelLoad > 1f && Map.Settled && sr.isVisible;
            if (!seen) { slid = on ? 0 : 1; sr.enabled = on || Leaves; At(slid); return; }
            // (the door of a house does not sink into its step: what held it shut is gone, and the door that hangs there goes in)
            if (Player.HouseDoor(this)) { slid = on ? 0 : 1; sr.enabled = on; At(0); if (!on) StreetDoor.Hold(basePos, 1.6f); return; }
            sr.enabled = true;
            sliding = StartCoroutine(Sliding(on));
        }

        System.Collections.IEnumerator Sliding(bool on)
        {
            float to = on ? 0f : 1f;
            while (!Mathf.Approximately(slid, to))
            {
                slid = Mathf.MoveTowards(slid, to, Time.deltaTime * (on ? 5.5f : Leaves ? 1.9f : 2.6f));
                At(slid);
                yield return null;
            }
            sr.enabled = on || Leaves;
            At(on ? 0 : 1);
            sliding = null;
        }

        void At(float k)
        {
            if (Leaves) { SetSprite(k < 0.02f ? data.s : data.s + "_o" + Mathf.Clamp(Mathf.CeilToInt(k * 4f), 1, 4), data.px, data.py); return; }
            // in one of the three walls that lean away from us it goes up as well: out from the room, and under the lintel (Art/pixel/room4.py)
            var lean = data.s == "bars_gap" ? Vector2.down : data.s == "bars_e" ? Vector2.right : data.s == "bars_w" ? Vector2.left : Vector2.zero;
            if (lean != Vector2.zero) { transform.position = basePos + lean * (Mathf.Round(k * 9f) / 16f); return; }
            float tall = data.py / 16f, low = basePos.y - (data.h - data.py) / 16f;
            bool up = data.s == "bars_door";
            float by = Mathf.Round(k * tall * 16f) / 16f * (up ? 1f : -1f);
            transform.position = new Vector3(basePos.x, basePos.y + by, 0);
            if (cut == null) cut = new MaterialPropertyBlock();
            sr.GetPropertyBlock(cut);
            cut.SetVector(CutId, k > 0.001f ? new Vector4(low, basePos.y + tall, 0, 0) : Vector4.zero);
            sr.SetPropertyBlock(cut);
        }

        /// <summary>Light a brazier with the Wakefire.</summary>
        public bool Ignite()
        {
            if (Kind != "brazier" || lit) return false;
            lit = true;
            var meta = Map.Current;
            PropJson litJson = null;
            // (a fire with burning pictures of its own, "<its picture>_lit_0"...: the Harbour Fire. Otherwise a fire altar's.)
            string own = data.s + "_lit_0";
            foreach (var o in meta.data.objects) if (o.s == own || (o.frames != null && o.frames.Length > 0 && o.frames[0] == own)) litJson = o;
            if (litJson == null)
                foreach (var o in meta.data.objects) if (o.s == "brazier_lit_0" || (o.frames != null && o.frames.Length > 0 && o.frames[0] == "brazier_lit_0")) litJson = o;
            if (litJson != null)
            {
                if (coldPx == int.MinValue) { coldPx = data.px; coldPy = data.py; }
                data.px = litJson.px; data.py = litJson.py;
                SetFrames(litJson.frames);
                Map.Normals(sr, litJson.frames[0] + "_lin");
            }
            // (its text, if it has one, is how far its light reaches)
            float reach = 5.5f;
            if (!string.IsNullOrEmpty(data.text)) float.TryParse(data.text, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out reach);
            if (reach < 1f) reach = 5.5f;
            float up = reach > 6f ? 1.9f : 1.1f;
            glow = LightBlob.Create(transform, basePos + new Vector2(0, up), reach, new Color(1f, 0.72f, 0.36f), reach > 6f ? 0.95f : 0.85f, true);
            glow.height = up;
            return true;
        }

        /// <summary>A clay jar bursts into shards.</summary>
        public void Shatter()
        {
            if (solid != null) Solids.Remove(solid);
            for (int i = 0; i < 12; i++)
                Fx.Spawn(basePos + new Vector2(0, 0.3f) + UnityEngine.Random.insideUnitCircle * 0.2f, UnityEngine.Random.insideUnitCircle * 3.4f, 0.4f,
                    UnityEngine.Random.Range(3f, 6f), UnityEngine.Random.Range(0.4f, 0.8f), new Color(0.72f, 0.42f, 0.3f), new Color(0.35f, 0.18f, 0.16f), 18f,
                    i % 3 == 0 ? 2 : 1);
            Destroy(gameObject);
        }

        /// <summary>A stone shoved one tile along, if nothing is in the way (World/Stone.cs). Buttons under it go down.</summary>
        public bool Slide(Vector2 dir)
        {
            var s = Stone.Of(this);
            return s && s.Shove(dir);
        }

        public void Cut()
        {
            if (solid != null) Solids.Remove(solid);
            if (Kind == "roots")
            {
                // wood, not leaves: chips and dust the length of what was cut
                var b = Bounds;
                for (int i = 0; i < 22; i++)
                {
                    var at = new Vector2(UnityEngine.Random.Range(b.xMin, b.xMax), UnityEngine.Random.Range(b.yMin, b.yMax));
                    Fx.Spawn(at, UnityEngine.Random.insideUnitCircle * 3.4f, UnityEngine.Random.Range(0.3f, 1.3f), UnityEngine.Random.Range(2f, 6f), UnityEngine.Random.Range(0.4f, 0.9f),
                        i % 3 == 0 ? new Color(0.62f, 0.47f, 0.36f) : new Color(0.36f, 0.25f, 0.24f), new Color(0.16f, 0.11f, 0.13f), 17f, i % 4 == 0 ? 2 : 1);
                }
                Fx.Dust(basePos, 6);
                if (!string.IsNullOrEmpty(data.id)) Story.Set("cut_" + data.id);
            }
            else
            {
                Fx.Leaves(basePos + new Vector2(0, 0.4f));
                if (Weathering.I && Sky.ColdAt(basePos)) Weathering.I.Shed(basePos, 0.9f);
            }
            Destroy(gameObject);
        }

        /// <summary>Gone, without a sound: it was dealt with on an earlier visit.</summary>
        public void Clear()
        {
            if (solid != null) Solids.Remove(solid);
            Destroy(gameObject);
        }

        float emberClock;
        float crestPhase = UnityEngine.Random.value * 7f;
        bool mothsMade;

        void Update()
        {
            if (shade && shadeDrawn) shade.enabled = sr.enabled;
            else if (shade)
            {
                shade.enabled = sr.enabled;
                shade.sortingOrder = sr.sortingOrder - 1;
                if (shade.sprite != sr.sprite) shade.sprite = sr.sprite;
            }
            if (frames != null)
            {
                float fps = Kind == "banner" ? 2.2f : Kind == "crest" ? 3.0f : 9f;
                frameClock += Time.deltaTime * fps;
                int f = (int)frameClock % frames.Length;
                if (Kind == "crest") { f = (int)(frameClock + crestPhase) % (frames.Length + 3); sr.enabled = f < frames.Length; f = Mathf.Min(f, frames.Length - 1); }
                sr.sprite = frames[f];
            }
            // live fire throws the odd ember up into the night
            bool fire = (Kind == "brazier" && lit) || Kind == "torch";
            if (Kind == "spirit" && !Game.Paused)
            {
                // the lamps of the dead: a cold wisp now and then, and no moth will go near
                emberClock -= Time.deltaTime;
                if (emberClock <= 0)
                {
                    emberClock = UnityEngine.Random.Range(0.5f, 1.3f);
                    Fx.Spawn(basePos + new Vector2(UnityEngine.Random.Range(-0.1f, 0.1f), 0), new Vector2(UnityEngine.Random.Range(-0.2f, 0.2f), 0.1f), 1.3f, UnityEngine.Random.Range(0.3f, 0.9f),
                        UnityEngine.Random.Range(0.6f, 1.1f), new Color(0.75f, 1f, 0.92f), new Color(0.12f, 0.45f, 0.5f), -0.6f);
                }
            }
            if (fire && !mothsMade) { mothsMade = true; TorchMoths.Add(this); }
            if (fire && !Game.Paused)
            {
                emberClock -= Time.deltaTime;
                if (emberClock <= 0)
                {
                    emberClock = UnityEngine.Random.Range(0.25f, 0.7f);
                    Fx.Embers(basePos + new Vector2(UnityEngine.Random.Range(-0.15f, 0.15f), Kind == "torch" ? 1.65f : 1.1f), 1);
                }
            }
        }
    }

    /// <summary>A pool of warm light in the light layer: stepped rings that flicker like fire.</summary>
    public class LightBlob : MonoBehaviour
    {
        public static readonly List<LightBlob> All = new List<LightBlob>();
        void OnEnable() => All.Add(this);
        void OnDisable() => All.Remove(this);
        public float radius, intensity;
        /// <summary>How high above the ground the flame burns (its position on the map is where it shows, which is that much further up the screen).</summary>
        public float height = 0.9f;
        public bool flicker;
        public Color color;
        /// <summary>A light of one world only (the sun's glow along the bed of the sea is the dream's) goes out as the ring passes.</summary>
        public WorldLayer world;
        /// <summary>Is it alight for someone standing here? (A light of the other world is not.)</summary>
        public bool Burning(Vector2 at) => world == WorldLayer.Both || !Dream.I || (world == WorldLayer.Dream) == Dream.I.IsDreamAt(at);
        MeshRenderer mr;
        MaterialPropertyBlock mpb;
        float seed;
        /// <summary>A gleam and not a fire: nothing is seen to throw a shadow in it.</summary>
        public bool quiet;
        /// <summary>It is no lamp but the moon through a window (by day the sun): a slant of light, and the window lying on the floor with its bars in it.</summary>
        public bool pane;
        public void Window()
        {
            pane = quiet = true;
            radius = 3.1f;
            intensity *= 2.1f;                                              // (a room at night has its lamps lit; it has to be seen beside them)
            if (Sky.Day) { color = new Color(1f, 0.84f, 0.55f); intensity *= 1.4f; }
            else color = new Color(0.46f, 0.72f, 1.30f);                    // (blue: on brown boards a white one only looks like a paler board)
            if (Sky.Raining || Sky.Foggy) intensity *= 0.5f;                // (behind a cloud)
            // what a bolt outside does to the room besides: dark until there is one
            glow = Create(transform.parent, transform.position, 7.5f, new Color(0.62f, 0.74f, 1f), 0f, false);
            glow.quiet = true;
            Apply(1f);
        }
        LightBlob glow;
        /// <summary>Does it throw shadows? (Everything but the small glows.)</summary>
        public bool Throws => !quiet && radius >= 1.5f && intensity > 0.14f;
        /// <summary>How much brighter than it is written down every fire burns: it has to be seen that it is what lights the place.</summary>
        public static float Boost => Lit * (1f - 0.24f * (Sky.I && Sky.Outdoors ? Sky.I.snow : 0f));      // (on snow everything is brighter already: there it would be white and nothing else)
        const float Lit = 1.45f;
        Vector2 jig;
        /// <summary>The ground under the flame (which is never quite still, and so nor are the shadows).</summary>
        public Vector2 Foot => (Vector2)transform.position - new Vector2(0, height) + jig;
        /// <summary>When it is drawn: one fire after another, each behind its own shadows (Shades). 10000: it throws none.</summary>
        public void SetOrder(int order)
        {
            if (!mr) return;
            mr.sortingOrder = order;
            var f = Foot;
            mpb.SetVector("_At", new Vector4(f.x, f.y, Mathf.Max(0.35f, height), order < 10000 ? 1f : 0f));
            mr.SetPropertyBlock(mpb);
        }

        public static LightBlob Create(Transform parent, Vector2 at, float radius, Color c, float intensity = 1f, bool flicker = true)
        {
            var go = new GameObject("Light");
            go.layer = PixelView.LightLayer;
            go.transform.SetParent(parent, false);
            go.transform.position = new Vector3(at.x, at.y, 0);
            var l = go.AddComponent<LightBlob>();
            l.radius = radius;
            l.color = c;
            l.intensity = intensity;
            l.flicker = flicker;
            go.AddComponent<MeshFilter>().sharedMesh = Map.Quad;
            l.mr = go.AddComponent<MeshRenderer>();
            l.mr.sharedMaterial = Map.LightMat;
            l.mpb = new MaterialPropertyBlock();
            l.seed = UnityEngine.Random.value * 100f;
            l.Apply(1f);
            return l;
        }

        /// <summary>How bright the light is this instant (it flickers).</summary>
        public float Now { get; private set; } = 1f;

        void Apply(float k)
        {
            Now = k;
            transform.localScale = new Vector3(radius * 2 * k, radius * 2 * k, 1);
            var c = color * (intensity * (0.85f + 0.15f * k) * Boost);
            // (a bolt outside: for as long as it burns the window is as white as the sky behind it, and the whole room is seen by it)
            if (pane)
            {
                float bolt = Sky.Outdoors ? 0f : Sky.Flash;
                if (bolt > 0.01f) c = Color.Lerp(c, new Color(0.86f, 0.93f, 1f) * 2.6f, bolt);
                if (glow) glow.intensity = 0.75f * bolt;
            }
            mpb.SetColor("_Color", c);
            mpb.SetFloat("_World", (float)world);
            mpb.SetFloat("_Pane", pane ? radius : 0f);
            mr.SetPropertyBlock(mpb);
        }

        void Update()
        {
            if (!flicker) { Apply(1); return; }
            float t = Time.time * 7f + seed;
            float k = 0.94f + Mathf.PerlinNoise(t, seed) * 0.12f;
            k = Mathf.Round(k * 16f) / 16f;
            jig = new Vector2(Mathf.PerlinNoise(t * 1.1f, seed + 7f) - 0.5f, Mathf.PerlinNoise(seed + 3f, t * 1.1f) - 0.5f) * 0.16f;
            Apply(k);
        }
    }
}
