// The cut scenes:  -wfScene cinema
//   every picture a scene asks for is there, and every one of the seven fights has a way in and a tune of its own;
//   each scene is shown whole, once: its words fit the screen, its name comes, it is over when it should be, and nothing is left behind;
//   a tap goes on to the next picture, a finger held down goes past the whole of it, and then the game goes on as if nothing had happened.
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Wakefire
{
    public static class CinemaTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["cinema"] = Run;

        static IEnumerator Until(System.Func<bool> f, float limit) { for (float w = 0; w < limit && !f(); w += Time.unscaledDeltaTime) yield return null; }

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Game.I.EnterMap("ashkel", null);
            Fade.Set(0);
            yield return new WaitForSeconds(0.6f);
            string only = Boot.Arg("-wfOnly");

            // ---------------------------------------------------------------- what there is
            var missing = new List<string>();
            var seen = new HashSet<string>();
            long bytes = 0;
            foreach (var name in CutScenes.All)
            {
                var cuts = CutScenes.Find(name);
                if (cuts == null) { missing.Add(name + " (the whole scene)"); continue; }
                foreach (var c in cuts)
                {
                    var all = c.lays.SelectMany(l => l.Everything()).ToList();
                    if (c.plate != null) all.Add("name_" + c.plate);
                    foreach (var a in all.Where(a => seen.Add(a)))
                    {
                        var b = Resources.Load<TextAsset>("Cinema/" + a);
                        if (!b) missing.Add(name + ": " + a); else bytes += b.bytes.Length;
                        b = Resources.Load<TextAsset>("Cinema/" + a + "_g");
                        if (b) bytes += b.bytes.Length;
                    }
                }
            }
            Check($"every picture is there: {seen.Count} of them, {bytes / 1024} KB in all for {CutScenes.All.Length} scenes (missing: {(missing.Count == 0 ? "none" : string.Join(", ", missing))})", missing.Count == 0);
            var fights = new[] { "bed", "piece", "herd", "roll", "bower", "bull", "king" };
            var lengths = new List<string>();
            int tunes = 0;
            foreach (var f in fights)
            {
                var a = Resources.Load<AudioClip>("Music/in_" + f); var b = Resources.Load<AudioClip>("Music/boss_" + f);
                if (a && b && a.length > 8f && b.length > 45f) tunes++;
                lengths.Add($"{f} {(a ? a.length : 0):0}+{(b ? b.length : 0):0}");
            }
            Check($"each of the seven has a way in and a tune of its own ({string.Join(", ", lengths)} seconds)", tunes == 7);

            // ---------------------------------------------------------------- each of them, whole
            Cinema.Whole = true;
            Cinema.Pace = 2.5f;
            foreach (var name in CutScenes.All)
            {
                if (only != null && !only.Split(',').Contains(name)) continue;
                var cuts = CutScenes.Find(name);
                bool over = false;
                IEnumerator Go() { yield return Cinema.Show(name); over = true; }
                t.StartCoroutine(Go());
                yield return Until(() => Cinema.I && Cinema.I.Into > 0, 8f);
                int shown = 0, before = Cinema.Changes;
                for (int i = 0; i < cuts.Length; i++)
                {
                    float when = cuts[i].plate != null ? Mathf.Min(cuts[i].time - 0.5f, cuts[i].at + 1.5f) : cuts[i].time * 0.55f;
                    yield return Until(() => over || !Cinema.I || Cinema.I.At > i || (Cinema.I.At == i && Cinema.I.Into >= when), 30f);
                    if (over || !Cinema.I || Cinema.I.At != i) break;
                    shown++;
                    yield return t.Shot($"{name}-{i}", 0f);
                }
                yield return Until(() => over, 30f);
                yield return null;
                Check($"{name}: all {cuts.Length} of its cuts were up ({shown}), it moved ({Cinema.Changes - before} times), the words fit ({Cinema.Widest} of {PixelView.I.width} across), and it ends in the dark ({Fade.Amount:0.0}) with nothing left of it ({GameObject.Find("Cinema") == null})",
                    over && shown == cuts.Length && Cinema.Changes - before >= cuts.Length * 3 && Cinema.Widest <= PixelView.I.width && Fade.Amount > 0.98f && !GameObject.Find("Cinema"));
                Fade.Set(0);
                yield return null;
            }
            Cinema.Pace = 1f;

            // ---------------------------------------------------------------- not everybody wants all of it
            {
                bool over = false;
                IEnumerator Go() { yield return Cinema.Show("prologue"); over = true; }
                t.StartCoroutine(Go());
                yield return Until(() => Cinema.I && Cinema.I.Into > 0.6f, 8f);
                int was = Cinema.I ? Cinema.I.At : -1;
                Controls.FakePress = Controls.Interact;
                yield return Until(() => !Cinema.I || Cinema.I.At > was, 2f);
                int now = Cinema.I ? Cinema.I.At : -1;
                Check($"a tap goes on to the next picture (from {was} to {now})", was == 0 && now == 1);
                yield return Until(() => Cinema.I && Cinema.I.Into > 0.2f, 4f);
                Controls.FakeHold = Controls.Interact;
                float from = Time.unscaledTime;
                yield return Until(() => over, 6f);
                Controls.FakeHold = null;
                Check($"a finger held down goes past the rest of it ({Time.unscaledTime - from:0.0} s)", over);
                Fade.Set(0);
            }
            Cinema.Whole = false;

            // ---------------------------------------------------------------- and into a fight
            foreach (var f in fights)
            {
                yield return CutScenes.Fight(f);
                Check($"{f}: out of its way in and straight into its own tune ({Music.Now})", Music.Now == "boss_" + f);
                Fade.Set(0);
            }
            Music.Play(Map.Current.data.music);
            Player.I.SetState(Player.State.Free, "idle");
            yield return new WaitForSeconds(0.5f);
            Check($"and then the game is where it was ({Game.I.CurrentMap}, {Player.I.state}, the screen lit {1 - Fade.Amount:0.0})", Game.I.CurrentMap == "ashkel" && Player.I.state == Player.State.Free && Fade.Amount < 0.02f);
            t.Note(bad == 0 ? "CINEMA OK" : $"CINEMA FAILED: {bad}");
        }
    }
}
