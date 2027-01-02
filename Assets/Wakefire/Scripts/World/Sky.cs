// The sky over the whole world. Light and weather are a state of the story, not of a place: when
// it rains it rains on every street of Ashkel, on the cliffs and on the Hill of Sleepers alike,
// because somewhere one man is asleep on his feet with a rain stick in his hand. Under a roof
// there is no weather, only the sound of it on the roof. And it does not rain in a dream.
using UnityEngine;

namespace Wakefire
{
    public class Sky : MonoBehaviour
    {
        public static Sky I;

        // ---- what the story says (flags, so a journey remembers its weather)
        public static bool Raining => Story.Has("sky_rain") || StormHour;
        /// <summary>A storm bell has been struck on the roofs (World/Roofs.cs): a storm of its own, for as long as its hour lasts, whatever the rest of the night is doing.</summary>
        public static bool StormHour;
        public static bool Cold => Story.Has("sky_cold");
        public static bool Day => Story.Has("sky_day");
        /// <summary>The harbour is simmering over a sun with its light on: sea fog, in every street, until the sun leaves the bottom.</summary>
        public static bool Foggy => Story.Has("sky_fog");

        /// <summary>How much of it: all there is; or, in the harbour once the Harbour Fire is burning, what a fire that size leaves.</summary>
        public static float FogWanted => !Foggy || !Game.I ? 0f
            : Game.I.CurrentMap == "zig_3" ? 0f                                               // (it lies in the streets: the summit stands up out of it)
            : Story.Has("on_harbour_fire") && Game.I.CurrentMap == "harbour" ? 0.3f : 1f;

        /// <summary>0..1, eased: how much of each is in the picture this instant.</summary>
        public float rain, snow, day, fog;
        /// <summary>For a scene that wants the weather to arrive in its own time (seconds to come or go).</summary>
        public float ease = 2.5f;

        static readonly System.Collections.Generic.HashSet<string> OpenMaps = new System.Collections.Generic.HashSet<string>
            { "ashkel", "lowtown", "cliffs", "terraces", "temple_yard", "necro_road", "necropolis", "zig_3", "harbour", "roofs" };

        /// <summary>Is there sky over this place? (The streets, the terraces, the cliffs, the hill, the yard, the summit.)</summary>
        public static bool Open(string map) => map != null && OpenMaps.Contains(map);
        public static bool Outdoors => Game.I && Open(Game.I.CurrentMap);
        /// <summary>Is rain coming down on this piece of ground? (Outdoors, and awake.)</summary>
        public static bool WetAt(Vector2 at) => Raining && Outdoors && !(Dream.I && Dream.I.IsDreamAt(at));
        /// <summary>...or is it under the cold?</summary>
        public static bool ColdAt(Vector2 at) => Cold && Outdoors && !(Dream.I && Dream.I.IsDreamAt(at));

        static readonly Color Moonlit = new Color(0.92f, 0.93f, 1.03f);       // (a moon you can see colours by: a field is green and a roof is red)

        /// <summary>How far the wind has blown so far, in pixels of the picture: what drifts goes by this, so that it slows and
        /// turns with a gust instead of jumping.</summary>
        float blown;
        /// <summary>Is there anything for the weather's picture to show (WFWeather)? There always is under the open sky (clouds going
        /// over, the sea giving back what stands on it); under a roof only where there is water, or a floor somebody polished.</summary>
        public static bool InPicture => !Title.I && Game.I && (Outdoors || Map.HasWater || Map.Polish > 0f);
        /// <summary>x = how much the clouds shade the ground (there are none to be seen in the rain, and little of them by day),
        /// y = how much water gives back, z = how much a polished floor does.</summary>
        public static Vector4 Air => new Vector4(Outdoors && I && !Cloudless ? (1f - I.rain) * (1f - 0.55f * I.snow) * (1f - 0.35f * I.day) * (1f - 0.8f * I.fog) : 0f, 1f, Map.Polish, 0);
        bool mine, jump = true;
        AudioSource wet, roof, wind, stone, puddle, leaves, sea;
        float thunderIn = 20f, drip;
        // ---- the storm
        /// <summary>The lightning this frame (0..1), the wind (−1..1), and how long it has rained (0..1: puddles).</summary>
        public float flash, windNow, rained;
        public float boltSeed = 37f;
        // ---- the bolt itself: grown fresh each strike as a tree of line segments in picture fractions (0..1)
        public const int Segs = 48;
        readonly Vector4[] bolt = new Vector4[Segs];
        int segCount;
        float boltAge = 99f, boltDist, boltSide;      // age in seconds; how far off (0 overhead, 1 far); where across the picture it came down
        Vector2 boltWorld; bool boltGrounded;

        /// <summary>A strike, now: `dist` 0 is overhead, 1 the far side of the sky. For the tests.</summary>
        public void Strike(float dist, float side = -1f)
        {
            boltDist = dist;
            boltSide = side < 0 ? Random.Range(0.1f, 0.9f) : side;
            boltAge = 0f;
            segCount = 0;
            boltGrounded = dist < 0.3f;
            // the main channel: from the top, down to its reach, crooked at every step, leaning a little one way
            float reach = Mathf.Lerp(0.95f, 0.35f, dist) * Random.Range(0.8f, 1f);
            float lean = Random.Range(-0.25f, 0.25f);
            Grow(new Vector2(boltSide, 1f), reach, lean, 0.0f, 0, Random.Range(1, 5));
            // where it came down in the world, for the sparks
            var rt = Shader.GetGlobalVector("_WF_RTWorld");
            boltWorld = new Vector2(rt.x + boltSide * rt.z, rt.y + (1f - reach) * rt.w);
            Sfx.Play("lightning_snap", Mathf.Lerp(0.7f, 0.1f, dist), 0.1f);
            thunder.Add((Time.unscaledTime + Mathf.Lerp(0.2f, 3.5f, dist), Mathf.Lerp(1f, 0.4f, dist), dist < 0.35f ? 0 : dist < 0.7f ? 1 : 2));
            if (dist < 0.35f && PixelView.I) PixelView.I.Shake(Mathf.Lerp(3f, 1f, dist / 0.35f), 0.35f);
            if (boltGrounded)
            {
                Fx.Sparks(boltWorld, new Color(0.85f, 0.9f, 1f), 14);
                Fx.Embers(boltWorld, 6);
                for (int i = 0; i < 6; i++)
                    Fx.Spawn(boltWorld + new Vector2(Random.Range(-0.3f, 0.3f), 0), new Vector2(Random.Range(-0.5f, 0.5f), 0.1f), 0.2f, Random.Range(0.8f, 2f), Random.Range(0.8f, 1.6f),
                        new Color(0.5f, 0.5f, 0.55f, 0.8f), new Color(0.25f, 0.25f, 0.3f, 0f), -0.5f, 2);
            }
        }

        /// <summary>A bolt somewhere outside while he is under a roof: nothing is seen of it but what comes in at the windows
        /// (LightBlob.Window), and then its thunder is heard.</summary>
        public void StrikeOutside(float dist)
        {
            boltAge = 0f; boltDist = dist; boltSeed = Random.Range(1f, 999f); segCount = 0;
            thunder.Add((Time.unscaledTime + Mathf.Lerp(0.3f, 3.5f, dist), Mathf.Lerp(0.8f, 0.35f, dist), dist < 0.5f ? 1 : 2));
        }

        /// <summary>Grows one channel of the bolt downward from `from`, with `forks` forks off it that grow their own.</summary>
        void Grow(Vector2 from, float reach, float lean, float thin, int depth, int forks)
        {
            float y = from.y, x = from.x;
            float stepY = Random.Range(0.045f, 0.075f);
            int steps = 0;
            while (y > 1f - reach && segCount < Segs && steps++ < 40)
            {
                float ny = y - stepY * Random.Range(0.7f, 1.3f);
                float nx = x + lean * stepY + Random.Range(-0.035f, 0.035f) * (1f + depth * 0.5f);
                bolt[segCount++] = new Vector4(x, y, nx, ny);
                if (forks > 0 && Random.value < 0.22f && depth < 2 && segCount < Segs - 6)
                {
                    forks--;
                    float side = Random.value < 0.5f ? -1f : 1f;
                    Grow(new Vector2(nx, ny), (ny - (1f - reach)) * Random.Range(0.25f, 0.6f) + (1f - ny), lean + side * Random.Range(0.25f, 0.6f), thin + 0.5f, depth + 1, depth == 0 ? 1 : 0);
                }
                x = nx; y = ny;
            }
        }

        /// <summary>How bright the bolt is at this age: a thin leader, then the blaze, then two or three re-strikes, then out.</summary>
        static float Blaze(float age, float seed)
        {
            if (age < 0.1f) return 0.35f;                                    // the leader feeling its way down
            float a = age - 0.1f;
            float b = Mathf.Exp(-a * 5f);                                    // the main stroke dying
            // re-strikes: the channel lights again, a little weaker, twice or three times
            float r1 = Mathf.Exp(-Mathf.Abs(a - 0.22f) * 40f) * 0.85f;
            float r2 = Mathf.Exp(-Mathf.Abs(a - 0.38f) * 40f) * 0.65f;
            float r3 = seed > 0.5f ? Mathf.Exp(-Mathf.Abs(a - 0.55f) * 40f) * 0.5f : 0f;
            return Mathf.Max(b, r1, r2, r3) * (a < 0.65f ? 1f : Mathf.Max(0f, 1f - (a - 0.65f) * 6f));
        }
        float windTo, gustIn = 6f, boltIn = 14f;
        /// <summary>The wind held still at one strength, and no clouds going over (for pictures that are to be laid side by side; nothing
        /// in the game does either).</summary>
        public static float? Held;
        public static float? BoltAt;
        public static bool Cloudless;
        float castFlip;
        /// <summary>Thunder on its way: when it arrives, and how loud.</summary>
        readonly System.Collections.Generic.List<(float at, float loud, int kind)> thunder = new System.Collections.Generic.List<(float, float, int)>();
        public static readonly Vector2 MoonCast = new Vector2(0.66f, 0.40f);
        public static float Flash => I ? I.flash : 0f;
        string wasMap;

        public static void Ensure()
        {
            if (I) return;
            var go = new GameObject("Sky");
            DontDestroyOnLoad(go);
            I = go.AddComponent<Sky>();
            I.wet = I.Loop("rain_loop");
            I.roof = I.Loop("rain_roof_loop");
            I.wind = I.Loop("wind_loop");
            I.stone = I.Loop("rain_stone");
            I.puddle = I.Loop("rain_puddle");
            I.leaves = I.Loop("rain_leaves");
            I.sea = I.Loop("rain_sea");
            Shader.SetGlobalVector("_WF_Cast", Cast());
        }

        AudioSource Loop(string name)
        {
            var s = gameObject.AddComponent<AudioSource>();
            s.clip = Sfx.Clip(name);
            s.loop = true; s.playOnAwake = false; s.volume = 0f;
            return s;
        }

        /// <summary>The story changes the weather. Nothing else does.</summary>
        public static void Set(string what, bool on)
        {
            Ensure();
            if (on) Story.Set("sky_" + what); else Story.Clear("sky_" + what);
        }

        /// <summary>No easing: the picture is already what the story says (a journey loaded, a test).</summary>
        public void Snap()
        {
            rain = Raining ? 1 : 0; snow = Cold ? 1 : 0; day = Day ? 1 : 0; fog = FogWanted;
            if (Raining) rained = 1f;          // (it has been raining here all along: the puddles are full)
            mine = false; jump = true;
        }

        /// <summary>The light the sky gives a street this instant.</summary>
        public Color Light()
        {
            var night = Moonlit;
            var noon = new Color(1.12f, 1.05f, 0.93f);
            var c = Color.Lerp(night, noon, day);
            // rain: lower, and greyer
            c = Color.Lerp(c, new Color(c.r * 0.66f, c.g * 0.72f, c.b * 0.84f), rain);
            // snow on the ground gives the night back some of its light, and it is a blue one (not so much that a torch no longer
            // counts for anything beside it), and takes the warmth out of the day
            c = Color.Lerp(c, Color.Lerp(new Color(0.75f, 0.82f, 1.02f), new Color(1.06f, 1.08f, 1.12f), day), snow);
            // fog: the moon is in it somewhere. Everything is a little lighter than it was and has no colour to speak of.
            // (The morning burns it off: under the Horn's sun there is none.)
            float fg = fog * (1f - day);
            float grey = c.r * 0.30f + c.g * 0.59f + c.b * 0.11f;
            c = Color.Lerp(c, new Color(grey * 1.02f + 0.03f, grey * 1.05f + 0.04f, grey * 1.10f + 0.05f), fg * 0.7f);
            return c;
        }

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            // (behind the title the world stands still, and so does its weather)
            bool open = Outdoors && !Title.I;
            string map = Game.I && !Title.I ? Game.I.CurrentMap : null;
            if (map != wasMap) { wasMap = map; Snap(); }
            float step = dt / Mathf.Max(0.05f, ease);
            rain = Mathf.MoveTowards(rain, Raining ? 1 : 0, step);
            snow = Mathf.MoveTowards(snow, Cold ? 1 : 0, step);
            day = Mathf.MoveTowards(day, Day ? 1 : 0, step);
            fog = Mathf.MoveTowards(fog, FogWanted, step);
            Shader.SetGlobalVector("_WF_Sky", new Vector4(open ? rain : 0, open ? snow : 0, day, open ? 1 : 0));
            // x = how much fog lies in the street (none by day, none under a roof), y = the wind, z = the clock it drifts by
            Shader.SetGlobalVector("_WF_Fog", new Vector4(open ? fog * (1f - day) : 0, windNow, Time.time, 0));
            Storm(dt, open);

            // the light of a street is the sky's to give; a room gives its own. Anything that borrows the light for a
            // moment (a Snuffer coming down, the dawn) hands it back as it found it, and then it is the sky's again.
            var v = PixelView.I;
            if (v && open)
            {
                var want = Light();
                if (PixelView.Lent) mine = false;
                else if (mine || jump) { v.ambient = want; mine = true; jump = false; }
                else { v.ambient = Color.Lerp(v.ambient, want, 1f - Mathf.Exp(-7f * dt)); mine = Near(v.ambient, want); }
            }
            else mine = false;

            // the sound of it: on the street, or on the roof
            float loud = Sfx.Volume * (Game.Paused ? 0.4f : 1f);
            bool dreaming = Dream.I && Dream.I.Dreaming;
            Fade(wet, open && !dreaming ? rain * 0.55f * loud : 0f, dt);
            Fade(roof, !open && map != null && Raining && !dreaming && Sheltered(map) ? 0.34f * loud : 0f, dt);
            Fade(wind, open && !dreaming ? snow * 0.5f * loud : 0f, dt);
            // the rain by place: stone in the streets, leaves on the terraces, the sea at the cliffs, puddles once it has gone on
            float r = open && !dreaming ? rain * loud : 0f;
            bool terr = map == "terraces" || map == "necropolis", shore = map == "cliffs" || map == "harbour";
            Fade(stone, r * (terr ? 0.25f : shore ? 0.3f : 0.6f), dt);
            Fade(leaves, r * (terr ? 0.6f : 0.15f), dt);
            Fade(sea, r * (shore ? 0.7f : 0f), dt);
            Fade(puddle, r * rained * 0.5f, dt);
        }

        float leafIn;
        /// <summary>What the wind takes off the trees goes along with it, as many as there is wind.</summary>
        void Leaves(float dt, bool open)
        {
            float w = Mathf.Abs(windNow);
            if (!open || w < 0.2f || snow > 0.3f || !PixelView.I || !Map.Current || Game.Paused) return;
            if ((leafIn -= dt * w) > 0) return;
            leafIn = Random.Range(0.05f, 0.30f);
            Vector2 eye = PixelView.I.focus;
            float wide = PixelView.I.width / 32f + 3f;
            Prop from = null;
            int n = 0;
            foreach (var p in Map.Current.props)
                if (p && p.Leafy && Mathf.Abs(p.basePos.x - eye.x) < wide && Mathf.Abs(p.basePos.y - eye.y) < 7f && Random.Range(0, ++n) == 0) from = p;
            if (from) Fx.Blown(from.basePos + new Vector2(Random.Range(-0.8f, 0.8f), 0.1f), windNow);
        }

        /// <summary>Gusts, puddles filling, lightning and its thunder. A bolt lights the whole world white for two frames
        /// and throws every shadow the other way; the thunder arrives as late as the bolt was far.</summary>
        void Storm(float dt, bool open)
        {
            bool dreaming = Dream.I && Dream.I.Dreaming;
            // (under the roof of a house it goes on: the rain is heard on it, and a bolt comes in at the windows)
            bool housed = !open && !Title.I && Raining && !dreaming && Game.I && Game.I.CurrentMap != null && Sheltered(Game.I.CurrentMap);
            bool storm = housed || open && rain > 0.9f && !dreaming;
            // puddles: they take a minute to gather and an age to go
            rained = Mathf.MoveTowards(rained, Raining ? 1f : 0f, dt * (Raining ? 1f / 50f : 1f / 120f));
            // wind: gusts come and go, lean the rain, the trees and the shadows of the trees
            if ((gustIn -= dt) <= 0)
            {
                gustIn = Random.Range(4f, 11f);
                if (open && (rain > 0.5f || snow > 0.5f) && !dreaming)
                {
                    windTo = Random.Range(0.4f, 1f) * (Random.value < 0.6f ? -1f : 1f);
                    Sfx.Play("gust" + Random.Range(0, 3), (0.3f + 0.4f * Mathf.Abs(windTo)) * (snow > 0.5f ? 1.2f : 0.8f), 0.1f);
                }
                // (and on a night with nothing else in the air, now and then a breath of it that takes the leaves along)
                else if (open && !dreaming && Random.value < 0.7f) windTo = Random.Range(0.24f, 0.52f) * (Random.value < 0.6f ? -1f : 1f);
                else windTo = 0f;
            }
            Leaves(dt, open && !dreaming);
            if (Mathf.Abs(windNow - windTo) < 0.05f && Mathf.Abs(windTo) > 0.1f && gustIn < 3f) windTo = 0f;      // the gust dies before the next
            windNow = Mathf.MoveTowards(windNow, windTo, dt * 0.9f);
            if (Held.HasValue) windNow = windTo = Held.Value;
            blown = Mathf.Repeat(blown + (windNow * 46f + (snow > 0.5f ? 5f : 0f)) * dt + 20000f, 40000f) - 20000f;
            // lightning
            flash = Mathf.MoveTowards(flash, 0f, dt * 8f);
            if (storm && !(Story.I && Story.I.Running) && (boltIn -= dt) <= 0)
            {
                boltIn = Random.Range(8f, 22f);
                boltSeed = Random.Range(1f, 999f);
                if (open) Strike(Random.value); else StrikeOutside(Random.value);
            }
            // the bolt's life: the flash the world sees follows it, weaker for a far one
            boltAge += dt;
            if (BoltAt.HasValue) boltAge = BoltAt.Value;
            float bl = boltAge < 0.9f ? Blaze(boltAge, boltSeed % 1f) : 0f;
            flash = Mathf.Max(flash, bl * Mathf.Lerp(1f, 0.4f, boltDist));
            castFlip = open && bl > 0.3f ? 0.05f : 0f;
            Shader.SetGlobalVectorArray("_WF_Bolt", bolt);
            Shader.SetGlobalVector("_WF_Strike", new Vector4(bl, boltSide, boltDist, segCount));
            for (int i = thunder.Count - 1; i >= 0; i--)
                if (Time.unscaledTime >= thunder[i].at)
                {
                    var th = thunder[i]; thunder.RemoveAt(i);
                    string clip = th.kind == 0 ? "thunder_near" + Random.Range(0, 3) : th.kind == 1 ? "thunder_mid" + Random.Range(0, 3) : (Random.value < 0.5f ? "thunder_far" : "thunder_far2");
                    Sfx.Play(clip, th.loud * (open ? 1f : 0.7f), 0.06f);
                    if (th.kind == 0 && open && PixelView.I) PixelView.I.Shake(3f, 0.6f);
                }
            // the shadows: thrown the other way while the bolt lights the world, back to the moon's the frame after
            // (they swing away from where it struck: a bolt on the left throws them right)
            if (castFlip > 0) { castFlip -= dt; float sw = (boltSide - 0.5f) * -1.6f; Shader.SetGlobalVector("_WF_Cast", new Vector4(sw, -0.3f, 0, 0)); }
            else Shader.SetGlobalVector("_WF_Cast", Cast());
            Shader.SetGlobalVector("_WF_Storm", new Vector4(open ? flash : 0f, windNow, rained, blown));
        }

        /// <summary>Which way a figure's shadow falls: away from the moon. In the dream it swings, slowly, as if somebody had pushed the moon.</summary>
        static Vector4 Cast()
        {
            float d = Dream.I ? Dream.I.Amount : 0f;
            return new Vector4(Mathf.Lerp(MoonCast.x, Mathf.Sin(Time.time * 0.42f) * 1.15f, d), MoonCast.y, 0, 0);
        }

        /// <summary>Houses have roofs for the rain to be heard on. A tomb is under a hill: nothing is heard there.</summary>
        static bool Sheltered(string map) => map.EndsWith("_in");

        static bool Near(Color a, Color b) => Mathf.Abs(a.r - b.r) + Mathf.Abs(a.g - b.g) + Mathf.Abs(a.b - b.b) < 0.012f;

        static void Fade(AudioSource s, float to, float dt)
        {
            if (!s || !s.clip) return;
            s.volume = Mathf.MoveTowards(s.volume, to, dt * 0.6f);
            if (s.volume > 0.001f && !s.isPlaying) s.Play();
            else if (s.volume <= 0.001f && s.isPlaying) s.Stop();
        }
    }
}
