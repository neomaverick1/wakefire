// WF_TEST=sitters: one of the stone people in every town, on every place it may sit: it is there, it is up where its feet should be, the button
// says there is something to look at from below (or from beside it, on a roof), and it is never twice running in the same place.
// A picture of each. WF_ARGS=town,town... for some of them.
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Wakefire
{
    public static class SitterTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["sitters"] = Run;

        static void Set(Vector2 at, Facing f)
        {
            var p = Player.I;
            p.DropRail();
            p.pos = at; p.transform.position = new Vector3(at.x, at.y, 0);
            PixelView.I.SnapTo(at);
            p.Face(f);
            p.SetState(Player.State.Free, "idle");
        }

        static IEnumerator Out()
        {
            float w = 0;
            while (Story.I.Running && w < 20f)
            {
                w += Time.unscaledDeltaTime;
                Controls.FakePress = DialogueBox.I && DialogueBox.I.Busy ? Controls.Interact : null;
                yield return null;
            }
            Controls.FakePress = null;
            if (Story.I.Running) Story.Abort();
            yield return null;
        }

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            int errors = 0;
            void Heard(string msg, string trace, LogType type) { if (type == LogType.Exception || type == LogType.Error) errors++; }
            Application.logMessageReceived += Heard;
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            var p = Player.I;
            var only = (System.Environment.GetEnvironmentVariable("WF_ARGS") ?? "").Split(',').Where(s => s.Length > 0).ToArray();
            foreach (var town in Sitter.Perches)
            {
                if (only.Length > 0 && !only.Contains(town.Key)) continue;
                for (int k = 0; k < town.Value.Length; k++)
                {
                    Sitter.Want = k;
                    yield return SeaTest.Enter(town.Key, null);
                    yield return new WaitForSeconds(0.5f);
                    Story.Abort(); Dream.I.SetInstant(false);                // (some places have something to say to whoever comes in)
                    yield return new WaitForSeconds(0.3f); yield return Out();
                    var c = town.Value[k]; var s = Sitter.I;
                    bool there = s && s.n && s.perch == k && Vector2.Distance(s.n.pos, Map.ToWorld(c.x, c.y)) < 0.01f;
                    Check($"{town.Key} {k}: a {c.kind} sits there, in stone", there && s.n.anim.anim == "stone");
                    if (!there) continue;
                    // from below a roof he looks up, from behind a low wall down, and on a roof he walks up to it from the north of it
                    bool roof = c.up > 0 && c.front == 0; var from = s.n.pos + (roof ? new Vector2(0, -1.4f) : new Vector2(0, 1.6f));
                    Set(from, roof ? Facing.Up : Facing.Down);
                    yield return new WaitForSeconds(0.3f);
                    if (Story.I.Running) { yield return Out(); Set(from, roof ? Facing.Up : Facing.Down); }      // (somebody near there has something to say first)
                    var dir = roof ? Vector2.up : Vector2.down;
                    for (float w = 0; w < 0.9f; w += Time.deltaTime) { Controls.Fake = dir; yield return null; }
                    Controls.Fake = Vector2.zero; yield return new WaitForSeconds(0.15f);
                    Check($"{town.Key} {k}: he can get to where it is looked at from ({p.pos.x * 16f:0},{-p.pos.y * 16f:0}), and the button says so: {p.Action}", p.Action == Player.Act.Look && Mathf.Abs(p.pos.x - s.n.pos.x) < 0.3f);
                    yield return t.Shot($"sit_{town.Key}_{k}", 0.1f);
                    Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null;
                    yield return new WaitForSeconds(0.25f);
                    Check($"{town.Key} {k}: and it is looked at", DialogueBox.I && DialogueBox.I.Busy);
                    yield return Out();
                }
                // never twice running in the same place
                Sitter.Want = -1; int was = -1; bool twice = false;
                for (int i = 0; i < 5; i++) { yield return SeaTest.Enter(town.Key, null); if (Sitter.I) { twice |= Sitter.I.perch == was; was = Sitter.I.perch; } }
                Check($"{town.Key}: five times in, and never the same place twice running", was >= 0 && !twice);
            }
            Sitter.Want = -1;
            Application.logMessageReceived -= Heard;
            Check($"nothing went wrong on the way: {errors} errors", errors == 0);
            t.Note(bad == 0 ? "SITTERS OK" : $"SITTERS: {bad} WRONG");
            DialogueBox.AutoAdvance = 0;
        }
    }
}
