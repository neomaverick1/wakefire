// What the weather does to a place, beyond the picture of it falling (that is WFWeather.shader's): it lays the snow over the ground
// and the wet into the stones (both painted beforehand, map by map: Art/pixel/weather.py), keeps the snow off a low fire, takes the
// prints of whoever walks in it and fills them in again, lets them see their breath, settles on anybody who does not move, slides
// off a tree now and then, and goes up in spray under a running sandal. It decides nothing: the story says what the weather is.
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public class Weathering : MonoBehaviour
    {
        public static Weathering I;

        SpriteRenderer ground;
        string map;
        int laid;                                   // 1 = the snow is loaded, 2 = the wet is
        Color32[] quarter; int qw, qh;              // both at a quarter of the size: r = white, g = puddle, b = water, a = hard
        Texture2D snow, snowShape, wet, blades;             // (held on to here: a picture only a renderer's own properties point at is not "in use", and is tidied away)
        static MaterialPropertyBlock block;

        public static void Setup(Map m, string name, SpriteRenderer ground)
        {
            I = null;
            if (!Sky.Open(name)) return;
            var w = m.gameObject.AddComponent<Weathering>();
            w.ground = ground; w.map = name;
            I = w;
            // (the tufts and the flowers, that the wind goes through)
            w.blades = Resources.Load<Texture2D>($"Maps/{name}_blades");
            if (w.blades && ground)
            {
                if (block == null) block = new MaterialPropertyBlock();
                ground.GetPropertyBlock(block);
                block.SetTexture("_BladeTex", w.blades); block.SetFloat("_Blades", 1f);
                ground.SetPropertyBlock(block);
            }
            w.Lay();
        }

        void OnDestroy()
        {
            if (I == this) I = null;
            Shader.SetGlobalVectorArray(HearthsId, new Vector4[4]);
        }

        // ------------------------------------------------------------------------------ the ground
        /// <summary>Brings in whichever of the two grounds the sky is asking for, the first time it asks.</summary>
        void Lay()
        {
            int want = laid;
            if (Sky.Cold) want |= 1;
            if (Sky.Raining || (Sky.I && Sky.I.rained > 0.05f)) want |= 2;
            if (want == laid || !ground) return;
            if (block == null) block = new MaterialPropertyBlock();
            ground.GetPropertyBlock(block);
            if ((want & 1) != 0 && (laid & 1) == 0)
            {
                snow = Resources.Load<Texture2D>($"Maps/{map}_snow"); snowShape = Resources.Load<Texture2D>($"Maps/{map}_snow_lin");
                if (snow && snowShape) { block.SetTexture("_SnowTex", snow); block.SetTexture("_SnowNormal", snowShape); } else want &= ~1;
            }
            if ((want & 2) != 0 && (laid & 2) == 0)
            {
                wet = Resources.Load<Texture2D>($"Maps/{map}_wet_lin");
                if (wet) block.SetTexture("_WetTex", wet); else want &= ~2;
            }
            block.SetFloat("_Laid", want);
            ground.SetPropertyBlock(block);
            laid = want;
            if (quarter == null)
            {
                var t = Resources.Load<Texture2D>($"Maps/{map}_deep_lin");
                if (t) { quarter = t.GetPixels32(); qw = t.width; qh = t.height; }
            }
        }

        Color32 At(Vector2 p)
        {
            if (quarter == null) return default;
            int x = Mathf.FloorToInt(p.x * 4f), y = qh - 1 - Mathf.FloorToInt(-p.y * 4f);
            return x < 0 || y < 0 || x >= qw || y >= qh ? default : quarter[y * qw + x];
        }

        /// <summary>Is there snow to walk in here (not a bare patch of paving, not ice)?</summary>
        public static bool Snowy(Vector2 p) { if (!I || !Sky.I || Sky.I.snow < 0.6f || !Sky.ColdAt(p)) return false; var c = I.At(p); return c.r > 110 && c.b < 128; }
        /// <summary>Is there a puddle here by now?</summary>
        public static bool Pooled(Vector2 p) => I && Sky.I && Sky.I.rained > 0.45f && Sky.WetAt(p) && I.At(p).g > 100;

        // ------------------------------------------------------------------------------ prints
        class Print { public SpriteRenderer sr; public float age, life, deep; public bool on; }
        readonly List<Print> prints = new List<Print>();
        int next;
        const int MostPrints = 220;
        /// <summary>How many prints there are in the snow just now.</summary>
        public int Prints { get { int n = 0; foreach (var p in prints) if (p.on) n++; return n; } }

        /// <summary>One foot down in the snow. `way` = the way he is going, `left` = which foot.</summary>
        void Tread(Vector2 at, Vector2 way, bool left, float deep, bool small)
        {
            Print p;
            if (prints.Count < MostPrints)
            {
                var go = new GameObject("print");
                go.transform.SetParent(transform, false);
                p = new Print { sr = go.AddComponent<SpriteRenderer>() };
                p.sr.sharedMaterial = Fx.Veil;
                p.sr.sortingOrder = -31994;
                prints.Add(p);
            }
            else { p = prints[next]; next = (next + 1) % MostPrints; }
            bool across = Mathf.Abs(way.x) > Mathf.Abs(way.y);
            var side = new Vector2(-way.y, way.x) * (left ? 1f : -1f) * (small ? 0.06f : 0.10f);
            if (across) side = new Vector2(0, (left ? 1f : -1f) * (small ? 0.03f : 0.065f));
            p.sr.sprite = Map.GetSprite((small ? "print_s" : "print_") + (across ? "x" : "y"), 3, 3);
            p.sr.flipX = across ? way.x < 0 : left; p.sr.flipY = !across && way.y < 0;
            var q = at + side;
            p.sr.transform.position = new Vector3(Mathf.Round(q.x * 16f) / 16f, Mathf.Round(q.y * 16f) / 16f, 0);
            p.on = true; p.age = 0; p.life = small ? 26f : 42f; p.deep = deep;
            p.sr.enabled = true;
        }

        class Walker { public Vector2 last; public bool left; public float seen; }
        readonly Dictionary<Object, Walker> walkers = new Dictionary<Object, Walker>();

        /// <summary>Somebody in the picture has moved: a print for every stride of it.</summary>
        void Follow(Object who, Vector2 pos, float stride, bool small)
        {
            if (!walkers.TryGetValue(who, out var w)) { walkers[who] = new Walker { last = pos, seen = Time.time }; return; }
            w.seen = Time.time;
            var d = pos - w.last;
            float far = d.magnitude;
            if (far > 2.5f) { w.last = pos; return; }          // (put somewhere else, not walked)
            if (far < stride) return;
            w.last = pos; w.left = !w.left;
            if (Snowy(pos)) Tread(pos, d / far, w.left, 1f, small);
        }

        // ------------------------------------------------------------------------------ puffs (breath, powder, spray)
        class Puff { public SpriteRenderer sr; public string name; public int frames, shown; public Vector2 pos, vel; public float age, life, alpha, z; public bool on, front; }
        readonly List<Puff> puffs = new List<Puff>();

        /// <summary>One small cloud that opens, drifts and is gone. `front` = in front of whatever is at the same place.</summary>
        void Blow(string name, int frames, Vector2 at, float z, Vector2 vel, float life, float alpha, bool front = true, bool flip = false)
        {
            Puff p = null;
            foreach (var q in puffs) if (!q.on) { p = q; break; }
            if (p == null)
            {
                if (puffs.Count > 60) return;
                var go = new GameObject("puff");
                go.transform.SetParent(transform, false);
                p = new Puff { sr = go.AddComponent<SpriteRenderer>() };
                p.sr.sharedMaterial = Fx.Veil;
                puffs.Add(p);
            }
            p.on = true; p.name = name; p.frames = frames; p.shown = -1; p.pos = at; p.z = z; p.vel = vel; p.age = 0; p.life = life; p.alpha = alpha; p.front = front;
            p.sr.flipX = flip; p.sr.enabled = true;
        }

        void Puffs(float dt)
        {
            foreach (var p in puffs)
            {
                if (!p.on) continue;
                p.age += dt;
                if (p.age >= p.life) { p.on = false; p.sr.enabled = false; continue; }
                float k = p.age / p.life;
                int f = Mathf.Min(p.frames - 1, (int)(k * p.frames));
                if (f != p.shown) { p.shown = f; p.sr.sprite = Map.GetSprite($"{p.name}_{f}", 8, 8); }
                p.pos += p.vel * dt + new Vector2((Sky.I ? Sky.I.windNow : 0f) * 0.9f * dt * k, 0);
                p.vel *= 1f - 1.6f * dt;
                p.sr.color = new Color(1, 1, 1, p.alpha * Mathf.Round((k < 0.25f ? 1f : 1f - (k - 0.25f) / 0.75f) * 6f) / 6f);
                p.sr.transform.position = new Vector3(Mathf.Round(p.pos.x * 16f) / 16f, Mathf.Round((p.pos.y + p.z) * 16f) / 16f, 0);
                p.sr.sortingOrder = Map.Order(p.pos.y) + (p.front ? 3 : -2);
            }
        }

        /// <summary>Something has just raised dust here. In the snow it is snow that goes up, in the rain water. True if it was.</summary>
        public static bool Kick(Vector2 at, int n)
        {
            if (!I) return false;
            if (Snowy(at)) { I.Powder(at, n); return true; }
            if (Sky.WetAt(at) && Sky.I && Sky.I.rain > 0.4f) { I.Spray(at, n); return true; }
            return false;
        }

        void Powder(Vector2 at, int n)
        {
            for (int i = 0; i < Mathf.Min(n * 2, 14); i++)
                Fx.Spawn(at + new Vector2(Random.Range(-0.22f, 0.22f), Random.Range(-0.05f, 0.05f)), new Vector2(Random.Range(-1.5f, 1.5f), Random.Range(-0.4f, 0.5f)), 0.05f, Random.Range(0.8f, 2.4f),
                    Random.Range(0.28f, 0.55f), new Color(0.90f, 0.95f, 1f, 1f), new Color(0.62f, 0.72f, 0.90f, 0.95f), 9f, i % 5 == 0 ? 2 : 1);
            if (n >= 2) for (int i = 0; i < Mathf.Min(1 + n / 3, 4); i++)
                Blow("powder", 4, at + new Vector2(Random.Range(-0.3f, 0.3f), Random.Range(-0.05f, 0.08f)), 0.12f, new Vector2(Random.Range(-0.6f, 0.6f), 0.12f), Random.Range(0.45f, 0.75f), 0.75f, i % 2 == 0, Random.value < 0.5f);
            else if (Random.value < 0.5f) Blow("powder", 4, at, 0.05f, new Vector2(Random.Range(-0.3f, 0.3f), 0.1f), 0.4f, 0.5f, false, Random.value < 0.5f);
        }

        void Spray(Vector2 at, int n)
        {
            bool pool = Pooled(at);
            if (pool) Blow("crown", 5, at + new Vector2(Random.Range(-0.05f, 0.05f), 0), 0.12f, Vector2.zero, 0.34f, 0.95f, false, Random.value < 0.5f);
            for (int i = 0; i < Mathf.Min(pool ? 4 + n * 2 : 2 + n, 16); i++)
                Fx.Spawn(at + new Vector2(Random.Range(-0.16f, 0.16f), 0), new Vector2(Random.Range(-1.4f, 1.4f), Random.Range(-0.3f, 0.3f)), 0.05f, Random.Range(1.2f, pool ? 3.1f : 2.2f),
                    Random.Range(0.18f, 0.34f), new Color(0.72f, 0.82f, 0.98f, 1f), new Color(0.36f, 0.46f, 0.66f, 0.8f), 18f);
        }

        // ------------------------------------------------------------------------------ breath, and snow on somebody who stands still
        float mine = 1.2f, still, tree = 3f, sweep;
        readonly Dictionary<Npc, float> theirs = new Dictionary<Npc, float>();
        static readonly int SettledId = Shader.PropertyToID("_Settled");
        static MaterialPropertyBlock body;

        static void Settle(SpriteRenderer sr, float k)
        {
            if (!sr) return;
            if (body == null) body = new MaterialPropertyBlock();
            sr.GetPropertyBlock(body);
            body.SetFloat(SettledId, k);
            sr.SetPropertyBlock(body);
        }

        /// <summary>How much snow lies on him (0..1): it gathers while he stands, and one step has it off him.</summary>
        public float OnHim { get; private set; }

        void Him(Player p, float dt)
        {
            bool cold = Sky.ColdAt(p.pos) && Sky.I.snow > 0.5f;
            bool moving = (p.pos - was).sqrMagnitude > 0.00004f;
            was = p.pos;
            still = moving ? 0f : still + dt;
            float want = cold && still > 3.5f ? 1f : 0f, had = OnHim;
            OnHim = Mathf.MoveTowards(OnHim, want, dt * (want > 0 ? 1f / 16f : 6f));
            if (had > 0.3f && moving && cold)
            {
                // it comes off him in one go
                for (int i = 0; i < 12; i++)
                    Fx.Spawn(p.pos + new Vector2(Random.Range(-0.35f, 0.35f), 0), new Vector2(Random.Range(-1.4f, 1.4f), Random.Range(-0.3f, 0.3f)), Random.Range(0.9f, 1.7f), Random.Range(0f, 1.2f),
                        Random.Range(0.35f, 0.6f), new Color(0.95f, 0.98f, 1f), new Color(0.70f, 0.80f, 0.95f), 10f, i % 4 == 0 ? 2 : 1);
                Blow("powder", 4, p.pos, 1.1f, new Vector2(0, 0.1f), 0.5f, 0.7f);
                OnHim = 0;
            }
            if (had != OnHim || OnHim > 0) Settle(p.anim ? p.anim.sr : null, OnHim * 0.9f);
            if (!cold || (Story.I && Story.I.Running)) return;
            if ((mine -= dt * (moving ? 1.5f : 1f)) > 0) return;
            mine = 2.3f;
            var d = p.Dir;
            Breathe(p.pos + new Vector2(d.x * 0.42f, d.y < 0 ? -0.02f : 0), 1.36f, d, d.y > 0);
        }
        Vector2 was;

        void Breathe(Vector2 at, float z, Vector2 way, bool behind)
        {
            Blow("breath", 5, at, z, new Vector2(way.x * 0.75f, way.y * 0.12f + 0.16f), 1.25f, 0.62f, !behind, way.x < 0 || (way.x == 0 && Random.value < 0.5f));
        }

        void Them(float dt, Vector2 eye)
        {
            bool cold = Sky.I.snow > 0.5f && Sky.Cold;
            foreach (var n in Npc.All)
            {
                if (!n || n.ghost || n.layer != WorldLayer.Waking || !n.anim) continue;
                bool walks = n.route != null && n.route.Length > 1;
                float want = cold && !walks ? Sky.I.snow : 0f;
                if (!theirs.TryGetValue(n, out float c)) { c = Random.Range(0.4f, 3f); }
                bool near = Mathf.Abs(n.pos.x - eye.x) < 13f && Mathf.Abs(n.pos.y - eye.y) < 9f;
                if (near && n.anim.model) Settle(n.anim.sr, want);
                if (cold && near && (c -= dt) <= 0)
                {
                    c = Random.Range(2.9f, 4.1f);
                    if (n.anim.model && n.Present && Sky.ColdAt(n.pos))
                    {
                        float tall = n.anim.model.def.scale * 1.36f;
                        var way = n.facing == Facing.Left ? Vector2.left : n.facing == Facing.Right ? Vector2.right : Vector2.zero;
                        if (n.anim.anim == "lie") Breathe(n.pos + new Vector2(0.78f, 0), 0.42f, Vector2.right * 0.4f, false);
                        else Breathe(n.pos + new Vector2(way.x * 0.3f, 0), n.anim.anim == "cower" ? tall * 0.5f : tall + n.lift, way, n.facing == Facing.Up);
                    }
                }
                theirs[n] = c;
                if (walks && near && cold) Follow(n, n.pos, 0.40f, false);
            }
        }

        /// <summary>A tree in the picture has more on it than it can hold.</summary>
        void Trees(float dt, Vector2 eye)
        {
            if ((tree -= dt * (1f + 2f * Mathf.Abs(Sky.I.windNow))) > 0) return;
            tree = Random.Range(2.4f, 5.5f);
            var m = Map.Current;
            if (!m) return;
            Prop pick = null; int n = 0;
            foreach (var p in m.props)
                if (p && p.Leafy && Mathf.Abs(p.basePos.x - eye.x) < 10f && Mathf.Abs(p.basePos.y - eye.y) < 6f && Random.Range(0, ++n) == 0) pick = p;
            if (pick) Shed(pick.basePos, pick.data.h / 16f);
        }

        /// <summary>A load of snow comes off a tree or a bush and lands at the foot of it.</summary>
        public void Shed(Vector2 foot, float tall)
        {
            float x = Random.Range(-0.45f, 0.45f) * Mathf.Min(tall, 2f) * 0.6f, top = Mathf.Max(0.5f, tall * 0.62f);
            for (int i = 0; i < 16; i++)
                Fx.Spawn(foot + new Vector2(x + Random.Range(-0.35f, 0.35f), -0.12f), new Vector2(Random.Range(-0.25f, 0.25f), 0), top + Random.Range(-0.25f, 0.35f), Random.Range(-0.4f, 0.2f),
                    Random.Range(0.55f, 0.95f), new Color(0.95f, 0.98f, 1f), new Color(0.72f, 0.82f, 0.96f), 7f, i % 3 == 0 ? 2 : 1);
            Blow("powder", 4, foot + new Vector2(x, -0.12f), top, new Vector2(0, -0.5f), 0.8f, 0.7f);
            Blow("powder", 4, foot + new Vector2(x + 0.2f, -0.14f), 0.2f, new Vector2(0.3f, 0.05f), 1.1f, 0.6f);
        }

        // ------------------------------------------------------------------------------ low fires
        static readonly int HearthsId = Shader.PropertyToID("_WF_Hearths");
        static readonly Vector4[] hearths = new Vector4[4];

        void Hearths(Vector2 eye)
        {
            int n = 0;
            for (int i = 0; i < 4; i++) hearths[i] = Vector4.zero;
            foreach (var l in LightBlob.All)
            {
                if (!l || n >= 4 || l.height > 1.15f || l.radius < 4.1f || l.world == WorldLayer.Dream || l.color.r < l.color.b * 1.3f || l.intensity < 0.3f || !l.transform.IsChildOf(transform)) continue;
                Vector2 p = (Vector2)l.transform.position - new Vector2(0, l.height);
                if (Mathf.Abs(p.x - eye.x) > 13f || Mathf.Abs(p.y - eye.y) > 9f) continue;
                hearths[n++] = new Vector4(p.x, p.y, 0.35f + l.radius * 0.17f, 0);
            }
            Shader.SetGlobalVectorArray(HearthsId, hearths);
        }

        void LateUpdate()
        {
            if (Game.Paused || !Sky.I) return;
            Lay();
            float dt = Time.deltaTime;
            Puffs(dt);
            foreach (var p in prints)
            {
                if (!p.on) continue;
                p.age += dt * (Sky.Cold ? 1f + Mathf.Abs(Sky.I.windNow) : 12f);
                if (p.age >= p.life) { p.on = false; p.sr.enabled = false; continue; }
                float k = p.age / p.life;
                p.sr.color = new Color(1, 1, 1, p.deep * Mathf.Round((1f - k * k) * 8f) / 8f);
            }
            var him = Player.I;
            if (him) Him(him, dt);
            if (Sky.I.snow < 0.01f && !Sky.Cold) { if (walkers.Count > 0) walkers.Clear(); return; }
            var v = PixelView.I;
            var eye = v ? v.focus : him ? him.pos : Vector2.zero;
            Hearths(eye);
            Them(dt, eye);
            Trees(dt, eye);
            if (him) Follow(him, him.pos, 0.44f, false);
            foreach (var e in Enemy.All)
                if (e && e.Treads && e.Present && Mathf.Abs(e.pos.x - eye.x) < 13f && Mathf.Abs(e.pos.y - eye.y) < 9f) Follow(e, e.pos, 0.34f, true);
            if ((sweep -= dt) <= 0)
            {
                sweep = 5f;
                var gone = new List<Object>();
                foreach (var w in walkers) if (!w.Key || Time.time - w.Value.seen > 8f) gone.Add(w.Key);
                foreach (var g in gone) walkers.Remove(g);
                var left = new List<Npc>();
                foreach (var n in theirs.Keys) if (!n) left.Add(n);
                foreach (var n in left) theirs.Remove(n);
            }
        }
    }
}
