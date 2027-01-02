// Small things put right: -wfScene mends tries the three that no other scene walks over. The Sleeper's Anchor thrown at a creature with a wall
// in between (it has to come down at his feet, and not on the far side of it), and hauled in again from where it was thrown, wherever what it held
// has got to; who starts where on the olive terraces (nobody inside anybody else); and one long frame with the screen dark, which is one frame, and
// not that much time gone by in the dark.
using System.Collections;
using System.Linq;
using UnityEngine;

namespace Wakefire
{
    public static class MendsTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["mends"] = Run;

        /// <summary>Into a place, with everything that lives there in it.</summary>
        static IEnumerator Enter(string map, string spawn)
        {
            Game.I.EnterMap(map, spawn);
            Story.Abort();
            Fade.Set(0);
            var p = Player.I;
            p.SetState(Player.State.Free, "idle");
            p.health.hp = p.health.max;
            yield return null; yield return null;
        }

        static IEnumerator Press()
        {
            for (float w = 0; w < 15f && (Game.Busy || (Story.I && Story.I.Running)); w += Time.deltaTime) yield return null;
            Controls.FakePress = Controls.Item;
            yield return new WaitForSeconds(0.4f);
            yield return SeaTest.Scene(0.8f);
        }

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            DialogueBox.AutoAdvance = 0.05f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            Story.Set("item_anchor");

            // ---- the anchor, a crab, and a wall between
            yield return Enter("cliffs", "west");
            Items.Chosen = "anchor";
            Story.I.ApplyItems();
            var p = Player.I;
            Enemy.Frozen = true;
            Enemy crab = null; var stand = Vector2.zero; var face = Facing.Right;
            foreach (var e in Enemy.All.Where(e => e is Crab).ToArray())
            {
                foreach (var side in new[] { -1f, 1f })
                {
                    var at = e.pos + new Vector2(1.15f * side, 0);
                    if (Solids.Overlaps(new Rect(at - p.half, p.half * 2), at, p) || Player.OverPit(at)) continue;
                    if (Enemy.All.Any(o => o && o != e && Vector2.Distance(o.pos, e.pos) < 2.5f)) continue;
                    crab = e; stand = at; face = side < 0 ? Facing.Right : Facing.Left;
                    break;
                }
                if (crab) break;
            }
            Check($"a crab with free sand beside it ({(crab ? crab.name : "none")})", crab);
            if (crab)
            {
                void Stand(Vector2 at) { p.pos = at; p.Face(face); p.SetState(Player.State.Free, "idle"); p.health.hp = p.health.max; }
                var mid = (stand + crab.pos) * 0.5f;
                var wall = Solids.Add(new Rect(mid.x - 0.1f, mid.y - 1.2f, 0.2f, 2.4f));
                Stand(stand); yield return null;
                yield return Press();
                Check($"thrown with a wall between: it does not go through ({!Anchor.Holding(crab)}); it is down at his feet ({(Anchor.I ? Vector2.Distance(Anchor.I.pos, p.pos) : 99f):0.0} tiles off)",
                      Anchor.DownHere && Anchor.I && !Anchor.Holding(crab) && Vector2.Distance(Anchor.I.pos, p.pos) < 0.8f);
                yield return Press();
                Check($"and it comes up again ({!Anchor.Down})", !Anchor.Down);
                Solids.Remove(wall);
                var stool = Solids.Add(new Rect(mid.x - 0.1f, mid.y - 1.2f, 0.2f, 2.4f), WorldLayer.Both, p);          // (something that is no wall: it has an owner)
                Stand(stand); yield return null;
                yield return Press();
                Check($"over a thing that is no wall it goes ({Anchor.Holding(crab)})", Anchor.Holding(crab));
                Stand(stand); yield return null;
                yield return Press();
                Check($"and comes back ({!Anchor.Down})", !Anchor.Down);
                Solids.Remove(stool);
                Stand(stand); yield return null;
                yield return Press();
                Check($"with nothing between it holds the crab ({Anchor.Holding(crab)})", Anchor.Holding(crab));
                var was = crab.pos;
                crab.pos = was + new Vector2(0, 3f); yield return null; yield return null;
                float off = Anchor.I ? Vector2.Distance(Anchor.I.pos, p.pos) : 0;
                Stand(stand + new Vector2(0, -2f)); yield return null;
                yield return Press();
                Check($"from somewhere else it stays where it is ({Anchor.Down})", Anchor.Down);
                Stand(stand); yield return null;
                yield return Press();
                Check($"from the spot it left his hand it comes back to him, {off:0.0} tiles away as it is ({!Anchor.Down})", off > 1.7f && !Anchor.Down);
                crab.pos = was;
            }
            Enemy.Frozen = false;

            // ---- nobody starts inside anybody else
            yield return Enter("terraces", "east");
            {
                var l = Enemy.All.Where(e => e).ToList();
                float near = 99f; string who = "";
                for (int i = 0; i < l.Count; i++)
                    for (int j = i + 1; j < l.Count; j++)
                    {
                        float d = Vector2.Distance(l[i].home, l[j].home);
                        if (d < near) { near = d; who = l[i].name + " and " + l[j].name; }
                    }
                int stuck = l.Count(e => Solids.Overlaps(new Rect(e.home - e.half, e.half * 2), e.home));
                Check($"on the terraces {l.Count} of them, the nearest two {near:0.0} tiles apart ({who}), {stuck} in something solid", l.Count >= 12 && near >= 1f && stuck == 0);
            }

            // ---- one long frame in the dark
            Story.Abort();
            p.SetState(Player.State.Free, "idle");
            Enemy.Frozen = true;
            yield return null;
            Fade.Set(1);
            yield return null;
            System.Threading.Thread.Sleep(1500);
            yield return null; yield return null; yield return null;
            float still = Fade.Amount, took = 0;
            for (; took < 5f && Fade.Amount > 0.5f; took += Time.unscaledDeltaTime) yield return null;
            Check($"one long frame is not time in the dark (the dark stays, {still:0.00}); a dark that nobody holds lifts by itself ({took:0.0} s)", still > 0.98f && Fade.Amount <= 0.5f);
            Fade.Set(0);
            Enemy.Frozen = false;
            t.Note(bad == 0 ? "mends: all ok" : $"MENDS FAILED: {bad}");
        }
    }
}
