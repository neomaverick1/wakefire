// A picture of every way in and out, with him standing in front of it, for looking at them side by side:  -wfScene doorshots
// (-wfMap <map>, -wfPart 1/3; -wfThrough: and three more of each, of him going through it)
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public static class DoorShots
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["doorshots"] = Run;

        static IEnumerator Run(AutoTest t)
        {
            DialogueBox.AutoAdvance = 0.05f;
            ExitTest.OpenAll();
            var part = (Boot.Arg("-wfPart") ?? "1/1").Split('/');
            int mine = int.Parse(part[0]) - 1, of = int.Parse(part[1]), k = 0;
            bool through = Boot.Flag("-wfThrough");
            foreach (var map in ExitTest.Maps)
            {
                if (Boot.Arg("-wfMap") != null ? Boot.Arg("-wfMap") != map : k++ % of != mine) continue;
                Game.I.EnterMap(map);
                foreach (var ex in System.Array.FindAll(Map.Current.data.markers, m => m.kind == "exit" || m.kind == "warp"))
                {
                    Game.I.EnterMap(map);
                    Fade.Set(0);
                    var dir = ExitTest.WayIn(map, ex, out var inside);
                    var p = Player.I;
                    bool asleep = ex.who == "@dream" || (Map.Current.HasBed && Player.OverPit(Map.ToWorld(inside.x, inside.y)));
                    Dream.I.Drowsiness = 1; Dream.I.SetInstant(asleep);
                    var at = Map.ToWorld(inside.x, inside.y) - dir * 0.7f;
                    if (Solids.Overlaps(new Rect(at - p.half, p.half * 2), at, p)) at = Map.ToWorld(inside.x, inside.y);
                    p.pos = at; p.transform.position = new Vector3(at.x, at.y, 0);
                    p.SetState(Player.State.Free, "idle");
                    if (Rooms.I) Rooms.I.Jump(at);
                    PixelView.I.SnapTo(at);
                    yield return null; yield return null;
                    for (float s = 0; s < 15f && (Rooms.Sliding || Game.Busy || (Story.I && Story.I.Running)); s += Time.deltaTime) yield return null;
                    p.pos = at; p.Face(dir.y > 0.5f ? Facing.Up : dir.y < -0.5f ? Facing.Down : dir.x > 0 ? Facing.Right : Facing.Left);
                    PixelView.I.SnapTo(at);
                    yield return new WaitForSeconds(0.5f);
                    string name = $"{map}--{ex.kind}-{ex.id}-{ex.text}".Replace(" ", "_").Replace("/", "_");
                    var c = PixelView.I.world.WorldToViewportPoint(p.transform.position);
                    t.Note($"at {name} {c.x * PixelView.I.width:0} {(1 - c.y) * PixelView.Height:0}");
                    yield return t.Shot(name);
                    if (!through) continue;
                    int here = Game.Passed;
                    for (int i = 0; i < 3; i++)
                    {
                        for (float s = 0; s < 0.13f; s += Time.deltaTime) { Controls.Fake = dir; yield return null; }
                        yield return t.Shot($"{name}-{i}");
                    }
                    for (float s = 0; s < 2f && Game.Passed == here; s += Time.deltaTime) { Controls.Fake = dir; yield return null; }
                    Controls.Fake = Vector2.zero;
                    for (int i = 0; i < 3; i++) { for (float s = 0; s < 0.17f; s += Time.deltaTime) yield return null; yield return t.Shot($"{name}-out{i}"); }
                    for (float s = 0; s < 4f && Game.Busy; s += Time.deltaTime) yield return null;
                }
                t.Note("ok   " + map);
            }
            t.Note("DOORS SHOT");
        }
    }
}
