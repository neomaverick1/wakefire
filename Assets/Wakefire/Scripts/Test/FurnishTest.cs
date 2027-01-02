// What the halls, the hill and the country outside the walls were furnished with, walked up to. On every map he is stood
// in front of each of those things in turn, from every side there is room on, and it has to be the thing the button takes; on
// each map one of them is read to the end. And the mist: it lies on the Hill of Sleepers and in the crypt, a bank or two at a
// time, always somewhere he can see it, and it goes when the map does.   -wfScene furnish
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Wakefire
{
    public static class FurnishTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["furnish"] = Run;

        /// <summary>The picture of the world as it stands, in the game's own pixels.</summary>
        static Color32[] Look()
        {
            var rt = PixelView.I.worldRT;
            var was = RenderTexture.active;
            RenderTexture.active = rt;
            var tex = new Texture2D(rt.width, rt.height, TextureFormat.RGBA32, false);
            tex.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
            tex.Apply();
            RenderTexture.active = was;
            var px = tex.GetPixels32();
            Object.Destroy(tex);
            return px;
        }

        static int Differ(Color32[] a, Color32[] b)
        {
            int n = 0;
            for (int i = 0; i < a.Length && i < b.Length; i++)
                if (Mathf.Abs(a[i].r - b[i].r) + Mathf.Abs(a[i].g - b[i].g) + Mathf.Abs(a[i].b - b[i].b) > 6) n++;
            return n;
        }

        static readonly string[] New = { "dr_", "scarecrow", "named_boulder", "boundary_stone", "gull_post", "moon_dial", "open_grave", "bare_plinth",
                                         "grave_bench", "draped_statue", "wreath", "god_sandals", "god_cup" };
        // the maps, and how many things of ours there are to look at on each
        static readonly Dictionary<string, int> Maps = new Dictionary<string, int>
        {
            { "tomb_1", 9 }, { "tomb_2", 6 }, { "tomb_hi", 7 }, { "zig_1", 5 }, { "zig_2", 2 }, { "zig_hi", 3 }, { "zig_3", 2 }, { "crypt", 5 }, { "barrow", 4 },
            { "terraces", 2 }, { "cliffs", 2 }, { "temple_yard", 5 }, { "necro_road", 3 }, { "necropolis", 2 },
        };

        static int bad;
        static AutoTest T;
        static void Check(string what, bool ok) { T.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }

        // (the steward's own shelf is an old picture with new words: known by the words)
        static bool Ours(Prop q) => q && q.Kind == "look" && q.data.id == "say" && !string.IsNullOrEmpty(q.data.text)
                                    && (New.Any(q.data.s.StartsWith) || q.data.text.StartsWith("The steward's own shelf"));

        static bool Room(Vector2 at)
        {
            var feet = new Rect(at.x - 0.31f, at.y - 0.02f, 0.62f, 0.38f);
            return !Solids.Overlaps(feet, at) && !Player.OverPit(at);
        }

        static IEnumerator Run(AutoTest t)
        {
            T = t; bad = 0;
            Story.Set("prequel"); Story.Set("prequel_done"); Story.Set("item_sword"); Story.Set("item_shield");
            if (Story.I) Story.I.ApplyItems();
            int all = 0;
            foreach (var m in Maps)
            {
                Game.I.EnterMap(m.Key, null);
                Fade.Set(0);
                yield return new WaitForSeconds(0.3f);
                Story.Abort();
                foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);
                yield return null;
                var p = Player.I;
                p.SetState(Player.State.Free, "idle");
                var things = Map.Current.props.Where(Ours).ToList();
                Check($"{m.Key}: {things.Count} things to look at, {m.Value} expected", things.Count == m.Value);
                Prop read = null; Vector2 readAt = default; Facing readTo = Facing.Up;
                foreach (var q in things)
                {
                    var b = q.Bounds;
                    int sides = 0, takes = 0;
                    string wrong = "";
                    foreach (var f in new[] { Facing.Up, Facing.Down, Facing.Left, Facing.Right })
                    {
                        // (his feet a hand short of it, his face to it)
                        var at = f == Facing.Up ? new Vector2(b.center.x, b.yMin - 0.46f) : f == Facing.Down ? new Vector2(b.center.x, b.yMax + 0.1f)
                               : f == Facing.Left ? new Vector2(b.xMax + 0.4f, b.center.y - 0.15f) : new Vector2(b.xMin - 0.4f, b.center.y - 0.15f);
                        if (!Room(at)) continue;
                        sides++;
                        p.pos = at; p.Face(f);
                        yield return null;
                        var got = p.InFront(0.6f, Player.Acts);
                        if (got == q) { takes++; if (!read || f == Facing.Up) { read = q; readAt = at; readTo = f; } }
                        else wrong += $" {f}: {(got ? got.data.s + "/" + got.Kind : "nothing")}";
                    }
                    if (takes > 0) all++;
                    var px = new Vector2(q.data.x, q.data.y);
                    Check($"{m.Key}: {q.data.s} at {px.x},{px.y}: {takes} of the {sides} sides he can stand on{(wrong.Length > 0 ? " (" + wrong.Trim() + ")" : "")}", takes > 0);
                }
                if (read)
                {
                    p.pos = readAt;
                    DialogueBox.AutoAdvance = 0.05f;
                    // (on a floor of rooms the picture slides to the room he has turned up in, and the room may say something:
                    // let both finish, then stand him where he was)
                    for (int turn = 0; turn < 2; turn++)
                    {
                        p.pos = readAt;
                        for (float q = 0, quiet = 0; q < 14f && quiet < 0.4f; q += Time.deltaTime)
                        {
                            quiet = Rooms.Sliding || Game.Busy || (Story.I && Story.I.Running) ? 0f : quiet + Time.deltaTime;      // (still for a while, and not for one step between two rooms)
                            yield return null;
                        }
                    }
                    foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);      // (the room filled up when he came into it: a blow, and he reads nothing)
                    p.SetState(Player.State.Free, "idle");
                    p.pos = readAt; p.Face(readTo);
                    yield return null; yield return null;
                    var before = p.state; var front = p.InFront(0.6f, Player.Acts);
                    Controls.FakePress = Controls.Interact;
                    float w = 0; bool ran = false;
                    while (w < 1.2f && !ran) { ran = Story.I && Story.I.Running; w += Time.deltaTime; yield return null; }
                    w = 0;
                    while (Story.I && Story.I.Running && w < 25f) { w += Time.deltaTime; yield return null; }
                    bool done = ran && !(Story.I && Story.I.Running);
                    Check($"{m.Key}: {read.data.s} read to the end{(done ? "" : $" (it began: {ran}, it is still going on: {Story.I && Story.I.Running}; he was {before} and is {p.state}, in front of him {(front ? front.data.s : "nothing")}, busy {Game.Busy})")}", done);
                    DialogueBox.AutoAdvance = 30f;
                }
            }
            // the mist
            foreach (var (map, spawn, at) in new[] { ("necro_road", "south", new Vector2(320, 560)), ("necropolis", "south", new Vector2(384, 420)), ("crypt", "south", new Vector2(208, 180)) })
            {
                Game.I.EnterMap(map, spawn);
                Fade.Set(0);
                foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);
                Player.I.pos = Map.ToWorld(at.x, at.y);
                yield return new WaitForSeconds(3.2f);
                Story.Abort();
                var mist = Map.Current.GetComponent<Mist>();
                // (counting banks proves nothing: the picture itself, with it and without it, and twice without it for what moves by itself)
                int with = 0, without = 0;
                // (its banks come and go by chance: the best of three looks, a second and a half apart)
                for (int look = 0; mist && look < 3 && with <= 1500; look++)
                {
                    if (look > 0) yield return new WaitForSeconds(1.5f);
                    Time.timeScale = 0;
                    yield return null; yield return new WaitForEndOfFrame();
                    var a = Look();
                    mist.Hide(true);
                    yield return null; yield return new WaitForEndOfFrame();
                    var b = Look();
                    yield return null; yield return new WaitForEndOfFrame();
                    var c = Look();
                    mist.Hide(false);
                    Time.timeScale = 1;
                    int w = Differ(a, b);
                    if (w > with) { with = w; without = Differ(b, c); }
                }
                Check($"{map}: mist, {(mist ? mist.Showing : 0)} banks of it, over {with} of the picture's {PixelView.I.worldRT.width * PixelView.I.worldRT.height} pixels ({without} change by themselves)",
                    mist && mist.Showing >= 3 && with > 600 && with > without * 4);
                yield return t.Shot($"mist-{map}", 0.2f);
            }
            Game.I.EnterMap("ashkel", "south");
            Fade.Set(0);
            yield return new WaitForSeconds(0.4f);
            Check("and none of it in the city", !Map.Current.GetComponent<Mist>() && Object.FindObjectsByType<Mist>(FindObjectsSortMode.None).Length == 0);
            t.Note(bad == 0 ? $"furnish: all ok ({all} things)" : $"FURNISH FAILED: {bad}");
        }
    }
}
