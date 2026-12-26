// Where a journey begins. A new game sets Azar down asleep in the gate square of the upper city, on the map's own
// starting spot: the arrival spot with no name. From 2.8.1 to 3.1.1 it set him down on the first arrival spot on
// the map's list instead, and the houses of the gate square had put their doors ahead of his spot on that list, so
// every new game began in the watch-house doorway. -wfScene start begins a new game and checks where he lies, that
// the opening is told there and leaves him his own man, that he can walk off the spot every way, that a journey
// saved there is picked up there, that a journey saved under those versions (which names the doorway, having been set
// down in it) is put back on the spot too, that the end of the first night (which names no spot either) comes back
// to it, and that a door asked for by name is still that door.
using System.Collections;
using System.Linq;
using UnityEngine;

namespace Wakefire
{
    public static class StartTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["start"] = Run;

        static int bad;
        static AutoTest T;
        static void Check(string what, bool ok) { T.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }

        static IEnumerator Quiet(float atLeast = 0.2f, float atMost = 40f)
        {
            float w = 0;
            while ((w < atLeast || (Story.I && Story.I.Running) || Game.Busy || Rooms.Sliding) && w < atMost) { w += Time.deltaTime; yield return null; }
        }

        /// <summary>His legs: the stick held one way for 0.6 s, and how far that took him.</summary>
        static IEnumerator Walk(Vector2 dir, System.Action<float> got)
        {
            var p = Player.I;
            Vector2 was = p.pos;
            Controls.Fake = dir;
            for (float u = 0; u < 0.6f; u += Time.deltaTime) yield return null;
            Controls.Fake = null;
            got(Vector2.Distance(was, p.pos));
        }

        static Vector2 At(MarkerJson k) => Map.ToWorld(k.x, k.y);
        static float Off(Vector2 spot) => Vector2.Distance(Player.I.pos, spot);

        static IEnumerator Run(AutoTest t)
        {
            T = t; bad = 0;
            DialogueBox.AutoAdvance = 0.12f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            var p = Player.I;
            var spots = Map.Current.data.markers.Where(k => k.kind == "spawn").ToArray();
            var own = spots.Where(k => string.IsNullOrEmpty(k.who)).ToArray();
            Check($"a new journey begins in the upper city ({Game.I.CurrentMap}); of its {spots.Length} arrival spots one has no name and is its own ({own.Length})",
                Game.I.CurrentMap == "ashkel" && own.Length == 1);
            if (own.Length != 1) { t.Note("START FAILED: no starting spot to test"); yield break; }
            Vector2 start = At(own[0]);
            var ways = spots.Where(k => !string.IsNullOrEmpty(k.who)).OrderBy(k => Vector2.Distance(start, At(k))).ToArray();
            t.Note($"note the first spot on the list is '{spots[0].who}' at {spots[0].x},{spots[0].y}: {Vector2.Distance(start, At(spots[0])):0.0} tiles from the starting spot at {own[0].x},{own[0].y}");
            Check($"he is set down on the starting spot ({Off(start):0.00} tiles from it), and no other way in is near it (the nearest, '{ways[0].who}', is {Vector2.Distance(start, At(ways[0])):0.0} tiles off)",
                Off(start) < 0.05f && Vector2.Distance(start, At(ways[0])) > 1f);

            // the opening is told where he lies
            yield return t.Shot("s00-card", 1.6f);
            float w = 0, strayed = 0; bool shot = false;
            while (Story.I.Running && w < 90f)
            {
                w += Time.deltaTime;
                strayed = Mathf.Max(strayed, Off(start));
                if (!shot && w > 24.2f) { shot = true; yield return t.Shot("s01-waking", 0); }
                yield return null;
            }
            Check($"the opening is told where he lies (he never left the spot: {strayed:0.00} tiles at most) and lets go of him ({w:0.0}s, {p.state})",
                !Story.I.Running && w < 89f && p.state == Player.State.Free && strayed < 0.05f);
            yield return t.Shot("s02-his-own-man", 0.4f);

            // and it is a place a man can walk away from
            string went = ""; int moved = 0, far = 0;
            foreach (var (dir, name) in new[] { (Vector2.down, "south"), (Vector2.left, "west"), (Vector2.right, "east"), (Vector2.up, "north") })
            {
                p.pos = start;
                yield return null;
                float d = 0;
                yield return Walk(dir, x => d = x);
                went += $"{name} {d:0.0}, "; if (d > 0.5f) moved++; if (d > 2f) far++;
            }
            Check($"he is not shut in on it: his legs take him off it every way, and well away on three sides or more ({went.TrimEnd(',', ' ')} tiles in 0.6 s)", moved == 4 && far >= 3);

            // a journey saved before he has gone anywhere keeps no spot's name, and is picked up where it began
            p.pos = start;
            yield return null;
            string kept = Game.I.CurrentSpawn;
            Save.Write(Game.I.CurrentMap, kept, quiet: true);
            Game.I.Begin(true);
            yield return Quiet(0.3f);
            Check($"a journey saved there (spot name '{kept}') is picked up there ({Game.I.CurrentMap}, {Off(start):0.00} tiles from the spot), and the opening is not told twice ({!Story.I.Running})",
                Game.I.CurrentMap == "ashkel" && string.IsNullOrEmpty(kept) && Off(start) < 0.05f && !Story.I.Running);

            // a journey begun under 2.8.1 to 3.1.1 and saved before he had gone anywhere names the watch-house door, because
            // that is where those versions set him down. He has never been indoors up here, so it is his own spot that is meant
            var door = spots.FirstOrDefault(k => k.who == "ak_watch");
            bool indoors = Story.Has("seen_ashkel_in");
            Save.Write("ashkel", "ak_watch", quiet: true);
            Game.I.Begin(true);
            yield return Quiet(0.3f);
            Check($"a journey of those versions that names the watch-house door, his never having been indoors up here ({!indoors}), is picked up on the starting spot ({Off(start):0.00} tiles from it)",
                !indoors && Off(start) < 0.05f);
            // but a man who has been in the houses of the square and came out by that door is picked up at that door
            Story.Set("seen_ashkel_in");
            Save.Write("ashkel", "ak_watch", quiet: true);
            Game.I.Begin(true);
            yield return Quiet(0.3f);
            Check($"one that names it after he has been indoors is picked up at the door ({(door != null ? Off(At(door)) : -1f):0.00} tiles from it, {Off(start):0.0} from the starting spot)",
                door != null && Off(At(door)) < 0.05f);

            // the end of the first night asks for the upper city and names no spot: chapter one opens on the same spot
            Game.I.EnterMap("lowtown", null);
            yield return Quiet(0.2f);
            var lower = Map.Current.data.markers.Where(k => k.kind == "spawn").ToArray();
            int nameless = lower.Count(k => string.IsNullOrEmpty(k.who));
            Check($"a map with no spot of its own (the lower town: {nameless} nameless of {lower.Length}) still gives its first, '{lower[0].who}' ({Off(At(lower[0])):0.00} tiles from it)",
                nameless == 0 && Off(At(lower[0])) < 0.05f);
            Game.I.EnterMap("ashkel", null);
            yield return Quiet(0.2f);
            Check($"coming back to the upper city with no spot named, as the end of the first night does, he is on the starting spot again ({Off(start):0.00} tiles)", Off(start) < 0.05f);
            Game.I.EnterMap("ashkel", "a_way_in_that_is_gone");
            yield return Quiet(0.2f);
            Check($"and so he is when the way in he asks for is no longer on the map ({Off(start):0.00} tiles)", Off(start) < 0.05f);
            Game.I.EnterMap("ashkel", "ak_watch");
            yield return Quiet(0.2f);
            Check($"asked for by name, the watch-house door is still the watch-house door ({(door != null ? Off(At(door)) : -1f):0.00} tiles from it)",
                door != null && Off(At(door)) < 0.05f);
            yield return t.Shot("s03-the-door-by-name", 0.3f);

            t.Note(bad == 0 ? "start: all ok" : $"START FAILED: {bad}");
        }
    }
}
