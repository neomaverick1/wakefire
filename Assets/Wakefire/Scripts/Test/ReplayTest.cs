// After chapter two's dawn the story goes straight on into chapter three. When that opening is over Azar must be free
// to walk (not frozen in the last cutscene). And from the title both a new game and Continue must leave him free as
// well, with the right pockets.
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public static class ReplayTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["replay"] = Run;

        static IEnumerator Run(AutoTest t)
        {
            DialogueBox.AutoAdvance = 0.05f;
            foreach (var f in new[] { "item_shield", "bull_seen", "bull_dead", "chapter_done", "ch2", "item_hillkey", "king_done", "item_horn" }) Story.Set(f);
            Game.I.EnterMap("zig_3", "south");
            Story.Abort();              // the summit would start the dawn by itself; this run starts it by hand
            Fade.Set(0);
            var p = Player.I;
            p.coins = 77; p.keys = 2;
            yield return new WaitForSeconds(0.5f);
            p.pos = Map.ToWorld(240, 200);
            Story.Run(Story.I.Dawn());
            float w = 0;
            bool began = false;
            while (w < 300f)
            {
                w += Time.deltaTime;
                began |= Story.I.Running;
                if (began && w > 5f && !Story.I.Running && !Game.Busy) break;
                yield return null;
            }
            bool opened = Story.Has("chapter2_done") && Story.Has("ch3") && !Story.I.Running && p.state == Player.State.Free && Game.I.CurrentMap == "zig_3";
            t.Note($"the dawn, and straight on into chapter three, which leaves him free on the summit: {(opened ? "ok" : "FAILED")} ({w:0}s, state {p.state}, {Game.I.CurrentMap})");
            yield return t.Shot("r1-chapter-three", 0.5f);
            var x0 = p.pos;
            Controls.Fake = Vector2.up;
            yield return new WaitForSeconds(0.5f);
            Controls.Fake = Vector2.zero;
            t.Note($"and he can walk: {((p.pos - x0).magnitude > 0.5f ? "ok" : "FAILED")} (moved {(p.pos - x0).magnitude:0.0})");
            // the title, over that: a new game from it
            Title.Show();
            Fade.Set(0);
            yield return new WaitForSecondsRealtime(0.6f);
            t.Note($"the title comes up: {(Title.I ? "ok" : "FAILED")}");
            yield return t.Shot("r2-title", 0.3f);
            if (Title.I) { Title.I.gameObject.SetActive(false); Object.Destroy(Title.I.gameObject); }
            yield return null;
            Game.I.Begin(false);
            w = 0;
            while (Story.I.Running && w < 60f) { w += Time.deltaTime; yield return null; }
            t.Note($"intro took {w:0.0}s, running={Story.I.Running} state={p.state} dialog={(DialogueBox.I ? DialogueBox.I.Busy : false)} busy={Game.Busy}");
            yield return new WaitForSeconds(0.3f);
            x0 = p.pos;
            Controls.Fake = Vector2.down;
            yield return new WaitForSeconds(0.5f);
            Controls.Fake = Vector2.zero;
            t.Note($"new game: map={Game.I.CurrentMap} coins={p.coins} keys={p.keys} hp={p.health.hp}/{p.health.max} shield={p.hasShield} moved={(p.pos - x0).magnitude:0.0} state={p.state}");
            bool ok = Game.I.CurrentMap == "ashkel" && p.coins == 0 && p.keys == 0 && !p.hasShield && (p.pos - x0).magnitude > 0.5f;
            t.Note("new game clean and playable: " + (ok ? "ok" : "FAILED"));
            // and Continue from the save the ending wrote
            Save.Write("zig_3", null);
            Game.I.Begin(true);
            yield return new WaitForSeconds(0.6f);
            x0 = p.pos;
            Controls.Fake = Vector2.up;
            yield return new WaitForSeconds(0.5f);
            Controls.Fake = Vector2.zero;
            t.Note($"continue: map={Game.I.CurrentMap} moved={(p.pos - x0).magnitude:0.0} state={p.state}");
            Save.Clear();
        }
    }
}
