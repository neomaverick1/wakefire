// WF_TEST=tunes: the three homes and the clock, listened to. Each home plays a tune of its own, awake and asleep, and it comes out of the speakers; the Tock's works and the weight of the
// clock go in step with what is played; and when the clock's minute is over the town has its own tune back. In real time: it is measured against the music, not against the game's own clock.
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public static class TunesTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["tunes"] = Run;

        static float Rms(float[] a)
        {
            double s = 0;
            foreach (var v in a) s += v * v;
            return a.Length == 0 ? 0 : Mathf.Sqrt((float)(s / a.Length));
        }

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            var ears = Object.FindObjectsByType<AudioListener>(FindObjectsSortMode.None);
            Check($"somebody is listening: {ears.Length}", ears.Length == 1);
            var tap = ears[0].gameObject.AddComponent<SoundTap>();
            yield return SeaTest.Enter("lowtown", null);
            yield return new WaitForSeconds(2f); tap.Take(); yield return new WaitForSeconds(4f);
            float town = Rms(tap.Take());
            Check($"the town, to go by: {Music.Now}, {town:0.000}", Music.Now == "town" && town > 0.005f);

            // ------------------------------------------------ nobody has been left without
            string without = ""; int places = 0;
            foreach (var file in Resources.LoadAll<TextAsset>("Maps"))
            {
                var m = JsonUtility.FromJson<MapJson>(file.text);
                if (m == null || string.IsNullOrEmpty(m.name)) continue;
                places++;
                if (string.IsNullOrEmpty(m.music) || !Resources.Load<AudioClip>("Music/" + m.music)) without += m.name + " (no tune) ";
                else if (Music.AmbienceFor(m.music) == null || !Resources.Load<AudioClip>("Audio/amb_" + Music.AmbienceFor(m.music))) without += m.name + " (nothing under its tune) ";
            }
            Check($"{places} places, and every one has a tune and something to be heard under it: {(without == "" ? "yes" : "not " + without)}", places > 20 && without == "");

            foreach (var (map, tune) in new[] { ("vell_in", "vell"), ("tock_in", "tock"), ("roofs", "rook") })
            {
                yield return SeaTest.Enter(map, null);
                yield return new WaitForSeconds(9f); tap.Take();          // (past the bars that only open the door)
                float from = Music.At; yield return new WaitForSeconds(4f);
                float loud = Rms(tap.Take());
                Check($"{map}: a tune of its own ({Music.Now}), and it goes on ({from:0.0} to {Music.At:0.0} s), {loud:0.000} beside the town's {town:0.000}", Music.Now == tune && Music.At > from + 3f && loud > town * 0.35f && loud < town * 2.5f);
                Dream.I.SetInstant(true); yield return new WaitForSeconds(1.5f); tap.Take();
                yield return new WaitForSeconds(5f); float low = Rms(tap.Take());
                Check($"{map}: and asleep the place goes on by itself, {low:0.000}", Music.Now == tune && low > town * 0.08f && low < loud * 1.6f);
                Dream.I.SetInstant(false); yield return new WaitForSeconds(0.3f);
            }

            // ------------------------------------------------ the works keep time
            yield return SeaTest.Enter("tock_in", null);
            yield return new WaitForSeconds(1f);
            int beats = Story.TockBeats; float at = Music.At; yield return new WaitForSeconds(6f);
            float want = (Music.At - at) * 2f; beats = Story.TockBeats - beats;
            Check($"the works go to the tune: {beats} beats where it has {want:0.0}, and the last of them {Story.TockLate:0.00} s behind it", Mathf.Abs(beats - want) <= 1.5f && Story.TockLate < 0.12f);

            // ------------------------------------------------ and the flues blow on the fourth beat of it, all seven at once; and where he stands on one, he goes, and the next time as well
            Story.Set("tk_steam");
            {
                var r = Rooms.I.Find("tk_flues"); var me = Player.I;
                me.pos = new Vector2(r.rect.xMin + 368 / 16f, r.rect.yMax - 133 / 16f); Rooms.I.Jump(me.pos); PixelView.I.SnapTo(me.pos); me.SetState(Player.State.Free, "idle"); me.Face(Facing.Left);
                yield return new WaitForSeconds(1f);
                int blown = Works.Blown, leaps = 0, notes = 0; float from = Music.At, latest = 0, out_ = 0; bool held = false;
                for (float w = 0; w < 9f; w += Time.unscaledDeltaTime)
                {
                    yield return null;
                    bool now = me.state == Player.State.Held;
                    if (now && !held) { leaps++; out_ = Mathf.Max(out_, Mathf.Abs(Mathf.Repeat(Music.At * 2f + 2f, 4f) - 1f) * 0.5f); me.Face(leaps == 1 ? Facing.Up : Facing.Left); }
                    if (Works.Blown > blown + notes) { notes = Works.Blown - blown; latest = Mathf.Max(latest, Works.BlownLate); }
                    held = now;
                }
                float bars = (Music.At - from) / 2f;
                Check($"the flues blow on the fourth beat: {notes} times in {bars:0.0} bars, never more than {latest:0.00} s behind it", Mathf.Abs(notes - bars) <= 1.01f && latest < 0.12f);
                Check($"and every time he goes with it: {leaps} leaps, {out_:0.00} s off the beat at the most", leaps >= notes - 1 && leaps >= 3 && out_ < 0.16f);
                yield return t.Shot("tunes_flues", 0f);
            }

            // ------------------------------------------------ and so does the clock
            foreach (var f in new[] { "ck_told", "ck_hours", "on_ck_wind", "ck_wound_said", "ck_going", "ck_goes" }) Story.Set(f);
            yield return SeaTest.Enter("lowtown", null);
            var c = TownClock.I;
            Player.I.pos = c.Foot + new Vector2(0, -1.2f); PixelView.I.SnapTo(Player.I.pos); Player.I.SetState(Player.State.Free, "idle");
            yield return new WaitForSeconds(0.5f);
            Music.Play("clock", false, true, "town");
            yield return new WaitForSeconds(2.5f);
            int ticks = 0; float worst = 0, was = c.Out;
            for (float w = 0; w < 8f; w += Time.unscaledDeltaTime)
            {
                yield return null;
                float x = c.Out;
                if ((was < 0) != (x < 0)) { ticks++; worst = Mathf.Max(worst, Mathf.Abs(Mathf.Repeat(Music.At + 0.5f, 1f) - 0.5f)); }
                was = x;
            }
            Check($"the clock ticks where its tune does: {ticks} ticks in eight seconds, the furthest {worst:0.00} s from a whole one ({Music.Now}, {Music.At:0.0} s)", ticks >= 7 && ticks <= 9 && worst < 0.13f && Music.Now == "clock");
            yield return t.Shot("tunes_clock", 0f);
            Music.Ahead(Resources.Load<AudioClip>("Music/clock").length - Music.At - 1.5f);
            yield return new WaitForSeconds(0.5f);
            Check($"it is at its end ({Music.At:0.0} s), and still the clock's ({Music.Now})", Music.Now == "clock");
            yield return new WaitForSeconds(2.5f);
            Check($"and then the town has its own tune back: {Music.Now}, {Music.At:0.0} s into it", Music.Now == "town" && Music.At < 2.5f);
            t.Note(bad == 0 ? "TUNES OK" : $"TUNES: {bad} WRONG");
            DialogueBox.AutoAdvance = 0;
        }
    }
}
