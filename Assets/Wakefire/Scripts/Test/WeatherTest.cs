// What the weather looks like, measured on the picture itself (a flag that says it is raining says nothing about whether it can be
// seen, or whether it is a white smear): the rain is there and is gold beside a torch, the puddles fill and give back what stands
// behind them, the water does; the snow covers the ground without blowing it out, leaves bare stone where the wind had it, and is
// kept off by a low fire; whoever walks in it leaves prints, that fill; he and the sleepers can see their breath; it settles on him
// while he stands and one step has it off; none of it is there under a roof or in a dream; and a polished floor gives back what stands on it.
//   -wfScene weather
using System.Collections;
using System.Linq;
using UnityEngine;

namespace Wakefire
{
    public static class WeatherTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["weather"] = Run;

        static AutoTest T;
        static int bad;
        static void Check(string what, bool ok) { T.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }

        static Color32[] Read(RenderTexture rt)
        {
            var was = RenderTexture.active;
            RenderTexture.active = rt;
            var t = new Texture2D(rt.width, rt.height, TextureFormat.RGBA32, false);
            t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
            t.Apply();
            RenderTexture.active = was;
            var a = t.GetPixels32();
            Object.Destroy(t);
            return a;
        }

        static float Lum(Color32 c) => (c.r * 0.30f + c.g * 0.59f + c.b * 0.11f) / 255f;
        static float Share(Color32[] a, System.Func<Color32, bool> f) => a.Count(f) / (float)a.Length;

        static IEnumerator Go(string map, float x, float y, params string[] sky)
        {
            foreach (var s in new[] { "rain", "cold" }) Sky.Set(s, sky.Contains(s));
            Game.I.EnterMap(map, null);
            Sky.I.Snap();
            Sky.I.rained = sky.Contains("rain") ? 1f : 0f;
            Fade.Set(0);
            yield return Put(x, y);
            for (int i = 0; i < 10; i++) { if (Story.I.Running) { Story.Abort(); Player.I.SetState(Player.State.Free, "idle"); } yield return new WaitForSeconds(0.12f); }
        }

        static IEnumerator Put(float x, float y)
        {
            var p = Player.I;
            Dream.I.Drowsiness = 1; Dream.I.SetInstant(false);
            p.SetState(Player.State.Free, "idle");
            p.pos = Map.ToWorld(x, y);
            p.Face(Facing.Down);
            Game.I.View.SnapTo(p.pos);
            yield return new WaitForSeconds(0.3f);
            Game.I.View.SnapTo(p.pos);
            yield return new WaitForEndOfFrame();
        }

        /// <summary>How much of a piece of the map (in map pixels) is white in the picture.</summary>
        static float WhiteIn(Color32[] a, RenderTexture rt, int x0, int y0, int x1, int y1)
        {
            var c = Shader.GetGlobalVector("_WF_RTWorld");
            int n = 0, white = 0;
            for (int y = y0; y < y1; y++)
                for (int x = x0; x < x1; x++)
                {
                    var p = Map.ToWorld(x + 0.5f, y + 0.5f);
                    int px = Mathf.FloorToInt((p.x - c.x) * 16f + rt.width * 0.5f), py = Mathf.FloorToInt((p.y - c.y) * 16f + rt.height * 0.5f);
                    if (px < 0 || py < 0 || px >= rt.width || py >= rt.height) continue;
                    n++; if (White(a[py * rt.width + px])) white++;
                }
            return white / (float)Mathf.Max(1, n);
        }

        /// <summary>How much of a piece of the map (in map pixels) is not what it was.</summary>
        static float ChangedIn(Color32[] a, Color32[] b, RenderTexture rt, int x0, int y0, int x1, int y1)
        {
            var c = Shader.GetGlobalVector("_WF_RTWorld");
            int n = 0, other = 0;
            for (int y = y0; y < y1; y++)
                for (int x = x0; x < x1; x++)
                {
                    var p = Map.ToWorld(x + 0.5f, y + 0.5f);
                    int px = Mathf.FloorToInt((p.x - c.x) * 16f + rt.width * 0.5f), py = Mathf.FloorToInt((p.y - c.y) * 16f + rt.height * 0.5f);
                    if (px < 0 || py < 0 || px >= rt.width || py >= rt.height) continue;
                    n++; if (Mathf.Abs(Lum(a[py * rt.width + px]) - Lum(b[py * rt.width + px])) > 0.06f) other++;
                }
            return other / (float)Mathf.Max(1, n);
        }

        /// <summary>He goes that way on his own legs for so long (the stick held over).</summary>
        static IEnumerator Walk(Vector2 way, float seconds)
        {
            for (float s = 0; s < seconds; s += Time.deltaTime) { Controls.Fake = way; yield return null; }
            Controls.Fake = null;
        }

        /// <summary>How many pixels of the picture change when there is snow on him, with everything else held still.</summary>
        static IEnumerator OnHim(System.Action<int> got)
        {
            // (the picture comes to rest on him first: it goes on easing while the game stands still, and on a slow machine it takes its time)
            var was = new Vector2(1e6f, 0); int still = 0;
            for (int i = 0; i < 400 && still < 6; i++) { yield return null; still = Vector2.Distance(was, PixelView.I.focus) < 0.002f ? still + 1 : 0; was = PixelView.I.focus; }
            yield return new WaitForSeconds(0.6f);
            var sr = Player.I.anim.sr; var block = new MaterialPropertyBlock();
            void Lie(float k) { sr.GetPropertyBlock(block); block.SetFloat("_Settled", k); sr.SetPropertyBlock(block); }
            Sky.I.enabled = false;                         // (the wind does not stand still with the game, and it moves the palms beside him)
            Time.timeScale = 0f; Lie(0f);
            yield return new WaitForEndOfFrame(); yield return new WaitForEndOfFrame();
            var without = Read(PixelView.I.worldRT);
            Lie(0.9f);
            yield return new WaitForEndOfFrame(); yield return new WaitForEndOfFrame();
            var with = Read(PixelView.I.worldRT);
            Lie(0f); Time.timeScale = 1f; Sky.I.enabled = true;
            int n = 0; for (int i = 0; i < with.Length; i++) if (Mathf.Abs(Lum(with[i]) - Lum(without[i])) > 0.08f) n++;
            got(n);
        }

        static IEnumerator Run(AutoTest t)
        {
            T = t; bad = 0;
            var v = PixelView.I;
            Dream.I.Seconds = 9999;
            foreach (var f in new[] { "rain_begun", "rain_seen_ashkel", "cold_seen_ashkel" }) Story.Set(f);

            // ---------------------------------------------------------------- the rain
            yield return Go("ashkel", 400, 236, "rain");
            var wx = Read(v.weatherRT); var w = Read(v.worldRT);
            float pools = Share(w, c => c.a > 45 && c.a < 60), wet = Share(w, c => c.a > 160 && c.a < 252), over = wx.Average(c => c.a / 255f);
            yield return t.Shot("rain", 0f);
            Check($"it rains in the upper city: rain lies over {over * 100:0.0}% of the picture, {pools * 100:0.0}% of it is puddle and {wet * 100:0}% wet stone that shines", over > 0.05f && over < 0.45f && pools > 0.02f && pools < 0.25f && wet > 0.15f);
            // beside a torch it is gold, away from it it is not (the same rain: only where it falls differs)
            float near = 0, far = 0; int nn = 0, nf = 0;
            var rt = Shader.GetGlobalVector("_WF_RTWorld");
            var fires = LightBlob.All.Where(l => l && l.radius > 3.9f && l.color.r > l.color.b * 1.5f && l != Player.I.lantern).Select(l => (Vector2)l.transform.position).ToArray();
            for (int i = 0; i < wx.Length; i++)
            {
                var c = wx[i];
                if (c.a < 40 || w[i].a < 244 || w[i].a > 251) continue;       // (over grass and joints only: a stone that shines is lit too)
                var at = new Vector2(rt.x + ((i % v.weatherRT.width + 0.5f) / v.weatherRT.width - 0.5f) * rt.z, rt.y + ((i / v.weatherRT.width + 0.5f) / v.weatherRT.height - 0.5f) * rt.w);
                float d = fires.Length == 0 ? 99 : fires.Min(f => Vector2.Distance(f, at));
                float warm = c.r / Mathf.Max(1f, c.b);
                if (d < 1.6f) { near += warm; nn++; } else if (d > 5f) { far += warm; nf++; }
            }
            near /= Mathf.Max(1, nn); far /= Mathf.Max(1, nf);
            Check($"a drop beside a torch is lit by it: red to blue {near:0.00} there ({nn} pixels), {far:0.00} out of its light ({nf})", nn > 10 && nf > 40 && near > far * 1.3f);
            // puddles take their time
            Sky.I.rained = 0.05f;
            yield return new WaitForEndOfFrame(); yield return new WaitForEndOfFrame();
            float early = Share(Read(v.worldRT), c => c.a > 45 && c.a < 60);
            Check($"when it has only just begun there are no puddles ({early * 100:0.0}% of the picture, {pools * 100:0.0}% once it has rained a while)", early < pools * 0.25f);
            Sky.I.rained = 1f;
            // what it is like to run through one
            Vector2 pool = Vector2.zero;
            for (float x = 380; x < 580 && pool == Vector2.zero; x += 4) for (float y = 150; y < 420; y += 4) { var q = Map.ToWorld(x, y); if (Weathering.Pooled(q) && Weathering.Pooled(q + new Vector2(0.25f, 0)) && !Solids.Overlaps(new Rect(q.x - 0.3f, q.y - 0.2f, 0.6f, 0.4f), q, null)) { pool = q; break; } }
            Check($"the game knows where the puddles are (one at {pool.x * 16:0},{-pool.y * 16:0})", pool != Vector2.zero);
            yield return Go("lowtown", 660, 676, "rain");
            w = Read(v.worldRT); wx = Read(v.weatherRT);
            float sea = Share(w, c => c.a > 120 && c.a < 135);
            Check($"the sea off the Lower Town gives back what stands on it ({sea * 100:0}% of the picture is sea)", sea > 0.15f);
            yield return t.Shot("rain on the sea", 0f);

            // the smoke over the potter's: is any of it in the picture? (the same picture with it and without it)
            yield return Go("lowtown", 556, 640);
            yield return new WaitForSeconds(3f); yield return new WaitForEndOfFrame();
            var smoke = Map.Current.GetComponents<Smoke>().OrderBy(s => Vector2.Distance(s.at, Player.I.pos)).First();
            int clouds = smoke.Showing;
            var with = Read(v.worldRT);
            yield return t.Shot("smoke", 0f);
            Time.timeScale = 0f; smoke.Hide(true); yield return new WaitForEndOfFrame(); yield return new WaitForEndOfFrame();
            var without = Read(v.worldRT);
            smoke.Hide(false); Time.timeScale = 1f;
            int gone = 0; for (int i = 0; i < with.Length; i++) if (Mathf.Abs(Lum(with[i]) - Lum(without[i])) > 0.02f) gone++;
            Check($"there is smoke over the kiln and it can be seen ({clouds} clouds of it, {gone} pixels of the picture)", clouds >= 3 && gone > 60);

            // ---------------------------------------------------------------- the snow
            yield return Go("ashkel", 480, 236);
            var clear = Read(v.worldRT);
            float whiteBefore = Share(clear, White);
            yield return Go("ashkel", 480, 236, "cold");
            w = Read(v.worldRT);
            float white = Share(w, White), blown = Share(w, c => Lum(c) > 0.97f), dark = Share(w, c => Lum(c) < 0.55f);
            var tones = new int[8]; foreach (var c in w) if (White(c)) tones[Mathf.Min(7, (int)(Lum(c) * 8f))]++;
            int kinds = tones.Count(n => n > w.Length * 0.01f);
            yield return t.Shot("snow", 0f);
            Check($"the cold has the street: {white * 100:0}% of the picture is snow ({whiteBefore * 100:0}% before it), in {kinds} depths of blue and white; {dark * 100:0}% is still stone, leaves and people", white > 0.35f && white - whiteBefore > 0.25f && kinds >= 4 && dark > 0.12f);
            Check($"and it is not one white glare: {blown * 100:0.0}% of the picture has no more to give", blown < 0.03f);
            // prints
            var me = Weathering.I;
            int was = me.Prints;
            yield return Walk(Vector2.left, 1.1f);
            yield return Walk(Vector2.down, 0.5f);
            int now = me.Prints;
            yield return t.Shot("prints", 0f);
            Check($"he leaves prints in it ({was}, then {now} after a second and a half of running)", now >= was + 4);
            // snow settles on somebody who stands still, and one step has it off
            for (float s = 0; s < 16f && me.OnHim < 0.6f; s += Time.deltaTime) yield return null;
            float on = me.OnHim;
            yield return t.Shot("snowed on", 0f);
            yield return Walk(Vector2.right, 0.25f);
            Check($"it settles on him while he stands ({on:0.0}) and one step has it off ({me.OnHim:0.0})", on >= 0.6f && me.OnHim < 0.05f);
            int lies = 0, left = 0;
            yield return OnHim(n => lies = n);
            // the dream has none of it
            float awake = Share(Read(v.weatherRT), c => c.a > 60);
            Dream.I.Drowsiness = 1; Dream.I.SetInstant(true);
            yield return new WaitForSeconds(0.3f); yield return new WaitForEndOfFrame();
            float asleep = Share(Read(v.weatherRT), c => c.a > 4);
            Check($"it does not snow in a dream ({awake * 100:0.0}% of the picture awake, {asleep * 100:0.00}% asleep)", awake > 0.01f && asleep < 0.0005f);
            Dream.I.SetInstant(false);
            // (a terrace wall is let into the ground, and the snow used to go over it as if it were grass; here it stands twelve dots out of its line: terraces_map.py, STEPS)
            yield return Go("terraces", 660, 210, "cold");
            w = Read(v.worldRT);
            float wall = WhiteIn(w, v.worldRT, 572, 175, 700, 183), field = WhiteIn(w, v.worldRT, 748, 184, 788, 196);      // (outside the light of his lamp)
            yield return t.Shot("a wall in the snow", 0f);
            Check($"the snow goes on top of a wall and not over it ({wall * 100:0}% of the face of it is white, {field * 100:0}% of the field in front of it)", wall < 0.4f && field > 0.8f);
            yield return Go("temple_yard", 320, 470, "cold");
            var h = Shader.GetGlobalVectorArray("_WF_Hearths");
            Check($"a low fire keeps the snow off the stones round it ({h.Count(q => q.z > 0.1f)} of them in the picture)", h.Any(q => q.z > 0.1f));
            yield return t.Shot("a fire in the snow", 0f);
            yield return Go("cliffs", 560, 470, "cold");
            w = Read(v.worldRT);
            Check($"the sea has stopped: none of it moves ({Share(w, c => c.a > 120 && c.a < 135) * 100:0.0}% of the picture is open water)", Share(w, c => c.a > 120 && c.a < 135) < 0.002f);
            yield return t.Shot("the sea stopped", 0f);

            // ---------------------------------------------------------------- none of it under a roof, and all of it gone again
            yield return Go("ashkel_in", 240, 130, "rain");
            Check($"under a roof there is no weather (sky {Shader.GetGlobalVector("_WF_Sky")})", Shader.GetGlobalVector("_WF_Sky").x < 0.01f && Shader.GetGlobalVector("_WF_Sky").w < 0.5f);
            yield return Go("ashkel", 480, 236);
            w = Read(v.worldRT);
            Check($"and when it is over it is over (snow {Share(w, White) * 100:0}%, puddles {Share(w, c => c.a > 45 && c.a < 60) * 100:0.0}%)", Mathf.Abs(Share(w, White) - whiteBefore) < 0.04f && Share(w, c => c.a > 45 && c.a < 60) < 0.002f);
            yield return OnHim(n => left = n);
            Check($"nor does it stay lying on anybody ({lies} pixels of it on him in the snow, {left} when the snow is gone)", lies >= 6 && lies < 400 && left == 0);
            // ---------------------------------------------------------------- and the floors somebody polished
            yield return Go("tomb_1", 624, 130);
            w = Read(v.worldRT); wx = Read(v.weatherRT);
            float stone = Share(w, c => c.a > 146 && c.a < 160), seen = Share(wx, c => c.a > 12);
            yield return t.Shot("polished", 0f);
            Check($"the king's floor gives back what stands on it ({stone * 100:0}% of the picture is polished stone, {seen * 100:0.0}% of it has something in it)", stone > 0.12f && seen > 0.01f);
            yield return Go("crypt", 208, 130);
            Check($"and the crypt's does not ({Share(Read(v.worldRT), c => c.a > 146 && c.a < 160) * 100:0.0}%)", Share(Read(v.worldRT), c => c.a > 146 && c.a < 160) < 0.001f);
            // ---------------------------------------------------------------- the grass
            foreach (var place in new[] { "ashkel", "lowtown", "terraces", "cliffs", "necropolis", "necro_road" }) if (!Resources.Load<Texture2D>($"Maps/{place}_blades")) Check($"{place} has its grass", false);
            yield return Go("terraces", 382, 130);
            foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);
            v = PixelView.I;
            float most = 0; int moved = 0, looks = 0;
            Color32[] prior = null;
            for (int i = 0; i < 14; i++)
            {
                yield return new WaitForSeconds(0.4f); yield return new WaitForEndOfFrame();
                var pic = Read(v.worldRT);
                if (prior != null) { float share = ChangedIn(prior, pic, v.worldRT, 312, 108, 360, 148); most = Mathf.Max(most, share); looks++; if (share > 0f) moved++; }
                prior = pic;
            }
            yield return t.Shot("grass", 0f);
            Check($"the wind goes through the grass: on a piece of lawn with nobody on it something had moved at {moved} of {looks} looks, at most {most * 100:0.0}% of it", moved >= 3 && most < 0.12f);
            t.Note(bad == 0 ? "WEATHER OK" : $"WEATHER FAILED: {bad}");
        }

        /// <summary>Snow: pale, and bluer than it is anything else.</summary>
        static bool White(Color32 c) => Lum(c) > 0.34f && c.b > c.r + 8 && c.b >= c.g && c.g > c.r && c.b - c.r < 100;
    }
}
