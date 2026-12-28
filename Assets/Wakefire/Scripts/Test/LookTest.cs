// A look round for the build machine: -wfScene look -wfLook "lowtown:480,330;lowtown:600,250;ashkel:480,200:dream"
// stands Azar at each spot in turn (map pixels) and photographs it, awake or in the dream.
// -wfFlags "sea_awake,sky_fog": the story as it stands with those flags set (so a place can be looked at as a later chapter leaves it).
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public static class LookTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["look"] = Run;

        static IEnumerator Run(AutoTest t)
        {
            var g = Game.I;
            string spec = Boot.Arg("-wfLook") ?? "lowtown:480,330";
            foreach (var f in (Boot.Arg("-wfFlags") ?? "").Split(',')) if (f.Trim().Length > 0) Story.Set(f.Trim());
            if (Story.I) Story.I.ApplyItems();
            // -wfWind -0.8: the wind held at that for every picture (the weather leans with it); -wfWalk: he comes to each spot on foot, from eight steps off
            if (float.TryParse(Boot.Arg("-wfWind") ?? "", System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float held)) Sky.Held = held;
            string last = null;
            int n = 0;
            foreach (var item in spec.Split(';'))
            {
                var parts = item.Split(':');
                if (parts.Length < 2) continue;
                var xy = parts[1].Split(',');
                float x = float.Parse(xy[0], System.Globalization.CultureInfo.InvariantCulture), y = float.Parse(xy[1], System.Globalization.CultureInfo.InvariantCulture);
                if (parts[0] != last)
                {
                    g.EnterMap(parts[0], null);
                    if (Sky.I) Sky.I.Snap();
                    Fade.Set(0);
                    last = parts[0];
                    yield return new WaitForSeconds(0.4f);
                }
                var p = Player.I;
                bool asleep = parts.Length > 2 && parts[2] == "dream";
                Dream.I.Drowsiness = 1;
                Dream.I.SetInstant(asleep);
                // -wfGhost: he is not there at all, so nothing pushes him out of a wall the picture is centred on
                if (Boot.Flag("-wfGhost")) p.enabled = false;
                p.pos = Map.ToWorld(x, y);
                p.transform.position = new Vector3(p.pos.x, p.pos.y, 0);
                p.Face(Facing.Down);
                g.View.SnapTo(p.pos);
                if (Boot.Flag("-wfWalk"))
                {
                    var to = p.pos;
                    for (float far = 6f; far > 0; far -= 4.5f * Time.deltaTime)
                    {
                        p.pos = to + new Vector2(-far, Mathf.Sin(far * 0.9f) * 0.8f);
                        p.Face(Facing.Right); p.anim.Play("run", Facing.Right);
                        g.View.SnapTo(to);
                        yield return null;
                    }
                    p.pos = to; p.Face(Facing.Down); p.anim.Play("idle", Facing.Down);
                }
                yield return new WaitForSeconds(0.5f);
                g.View.SnapTo(p.pos);
                if (asleep)
                {
                    Dream.I.Drowsiness = 1;
                    if (!Dream.I.Dreaming) Dream.I.SetInstant(true);
                    yield return new WaitForSeconds(0.6f);
                }
                // standing somewhere can set a scene going; this is a look, not a playthrough
                if (Story.I && Story.I.Running) { Story.Abort(); p.SetState(Player.State.Free, "idle"); yield return new WaitForSeconds(0.2f); }
                if (Boot.Flag("-wfBare") && Hud.I) Hud.I.gameObject.SetActive(false);
                // -wfGhost: the place without him in it (for a picture of a whole town, taken a screen at a time)
                if (Boot.Flag("-wfGhost"))
                {
                    foreach (var sr in p.GetComponentsInChildren<SpriteRenderer>()) sr.enabled = false;
                    if (p.anim.model) p.anim.model.gameObject.SetActive(false);
                    if (p.lantern) p.lantern.gameObject.SetActive(false);
                    foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);
                    // (nor the mist, which would not meet itself where one screen is laid against the next)
                    Sky.Cloudless = true;
                    var mist = Map.Current ? Map.Current.GetComponent<Mist>() : null;
                    if (mist) mist.Hide(true);
                    yield return null;
                }
                // -wfHush: whatever the place has to say is let go, and its name off the picture, before the picture is taken
                if (Boot.Flag("-wfHush"))
                    for (int q = 0; q < 12; q++)
                    {
                        if (Story.I && Story.I.Running) { Story.Abort(); p.SetState(Player.State.Free, "idle"); }
                        yield return new WaitForSeconds(0.25f);
                    }
                // -wfMapPage: the page with the map, and not the place
                if (Boot.Flag("-wfMapPage"))
                {
                    Pause.TestDo = "open"; yield return AutoTest.Real(0.6f);
                    Pause.TestDo = "page 2"; yield return AutoTest.Real(1.2f);
                    yield return t.Shot($"{n:00}-map-page", 0.2f);
                    Pause.TestDo = "close"; yield return AutoTest.Real(0.4f);
                }
                // -wfBoltAt 0.12: the bolt stands still at that moment of its life
                if (float.TryParse(Boot.Arg("-wfBoltAt") ?? "", System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float stopped)) Sky.BoltAt = stopped;
                // -wfStrike 0.1: a bolt that near (0 overhead, 1 far off), a moment before the picture; -wfFrames 6: that many pictures a tenth of a second apart
                if (float.TryParse(Boot.Arg("-wfStrike") ?? "", System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float off)) { if (Sky.Outdoors) Sky.I.Strike(off, 0.62f); else Sky.I.StrikeOutside(off); yield return new WaitForSeconds(0.12f); }
                if (int.TryParse(Boot.Arg("-wfFrames") ?? "", out int many) && many > 1)
                    for (int f = 1; f < many; f++) yield return t.Shot($"{n:00}-{parts[0]}-{(int)x}-{(int)y}-f{f}", 0.1f);
                yield return t.Shot($"{n:00}-{parts[0]}-{(int)x}-{(int)y}", Boot.Arg("-wfStrike") != null ? 0f : 0.4f);
                n++;
            }
        }
    }
}
