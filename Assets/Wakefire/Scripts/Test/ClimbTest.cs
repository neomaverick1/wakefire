// Every ladder and every stair along a wall, up and down again:  -wfScene climb  (-wfMap <map>: one map's; -wfPart 1/2)
// A hand that has hold of a rung is on that rung and stays there until it lets go; the same for a foot on a tread; he gets to
// the top and to the bottom, and he can turn round half way. Pictures of him on the way (-wfPics: many of them, for a film strip).
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public static class ClimbTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["climb"] = Run;

        static IEnumerator Run(AutoTest t)
        {
            DialogueBox.AutoAdvance = 0.05f;
            ExitTest.OpenAll();
            var part = (Boot.Arg("-wfPart") ?? "1/1").Split('/');
            int mine = int.Parse(part[0]) - 1, of = int.Parse(part[1]), k = 0, bad = 0, n = 0;
            bool film = Boot.Flag("-wfPics");
            if (film) Time.captureFramerate = 24;            // (three frames from one picture to the next: an eighth of a second, however slowly they are drawn)
            foreach (var map in ExitTest.Maps)
            {
                if (Boot.Arg("-wfMap") != null && Boot.Arg("-wfMap") != map) continue;
                var text = Resources.Load<TextAsset>("Maps/" + map);
                if (!text || !text.text.Contains("\"rail\"")) continue;
                if (k++ % of != mine) continue;
                Game.I.EnterMap(map);
                Fade.Set(0);
                yield return new WaitForSeconds(0.4f);
                foreach (var mk in System.Array.FindAll(Map.Current.data.markers, m => m.kind == "rail"))
                    foreach (bool up in new[] { true, false })
                    {
                        foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);
                        var p = Player.I;
                        for (float w = 0; w < 10f && (Game.Busy || (Story.I && Story.I.Running)); w += Time.deltaTime) yield return null;
                        p.DropRail(); p.SetState(Player.State.Free, "idle");
                        var end = p.RailEnd(mk, up);
                        p.pos = end; p.transform.position = new Vector3(end.x, end.y, 0);
                        PixelView.I.SnapTo(end);
                        yield return new WaitForSeconds(0.25f);
                        string what = $"{map}: {mk.id}, {(up ? "up" : "down")}";
                        Vector2 dir = mk.who == "ladder" ? (up ? Vector2.up : Vector2.down) : up ? new Vector2(Mathf.Sign(mk.w), 0) : new Vector2(-Mathf.Sign(mk.w), 0);
                        Climb.Watch();
                        float took = 0; bool on = false; int shot = 0; float lift = 0;
                        for (float w = 0; w < 7f; w += Time.deltaTime)
                        {
                            Controls.Fake = p.state == Player.State.Free && !on || p.OnRail ? dir : Vector2.zero;
                            yield return null;
                            if (p.OnRail) { on = true; took += Time.deltaTime; }
                            else if (on) break;
                            if (film && p.OnRail && shot < 60)
                            {
                                var c = PixelView.I.world.WorldToViewportPoint(p.transform.position);
                                t.Note($"at {mk.id}-{(up ? "up" : "dn")}-{shot:00} {c.x * PixelView.I.width:0} {(1 - c.y) * PixelView.Height:0}");
                                yield return t.Shot($"{mk.id}-{(up ? "up" : "dn")}-{shot:00}"); shot++;
                            }
                            else if (p.OnRail && shot == 0 && took > 0.7f) { shot++; yield return t.Shot($"{mk.id}-{(up ? "up" : "dn")}"); }
                        }
                        Controls.Fake = Vector2.zero;
                        yield return null;
                        var want = p.RailEnd(mk, !up);
                        lift = Vector2.Distance(p.pos, want);
                        n++;
                        bool ok = on && lift < 0.5f && Climb.Slipped < 0.09f && Climb.Short < 0.12f;
                        if (!ok) bad++;
                        t.Note($"{(ok ? "ok  " : "FAIL")} {what}: {took:0.0} s, {lift:0.00} tiles from the end of it; a hand or foot that has hold moves {Climb.Slipped * 16f:0.0} pixels at most, and is {Climb.Short * 16f:0.0} off its hold at most ({Climb.Taken} holds; hands {Climb.SlipOf[0] * 16f:0.0} {Climb.SlipOf[1] * 16f:0.0} off {Climb.ShortOf[0] * 16f:0.0} {Climb.ShortOf[1] * 16f:0.0}, feet {Climb.SlipOf[2] * 16f:0.0} {Climb.SlipOf[3] * 16f:0.0} off {Climb.ShortOf[2] * 16f:0.0} {Climb.ShortOf[3] * 16f:0.0}; reach {Climb.NearOf[0]:0.00}-{Climb.FarOf[0]:0.00} {Climb.NearOf[1]:0.00}-{Climb.FarOf[1]:0.00} {Climb.NearOf[2]:0.00}-{Climb.FarOf[2]:0.00} {Climb.NearOf[3]:0.00}-{Climb.FarOf[3]:0.00})");
                    }
            }
            t.Note($"{n - bad} of {n} climbs good");
            t.Note(bad == 0 && n > 0 ? "CLIMB OK" : "CLIMB FAILED");
        }
    }
}
