// The sea that is not in the dream:  -wfScene sea
//   until the Horn, the dream has its sea like everybody's: asleep on the Lower Town's quay there is water, and no way
//   down. After it there is none: he leans on the edge and comes down on the bottom; waking there is waking under the
//   sea (a flame, and back to the last dry stone); the way up is the fish stairs. West along the bottom is the
//   harbour: he arrives still asleep, goes round the end of the land, up the watermen's stairs, wakes on the quay,
//   and lifts the bar of the Sea Gate from inside. A journey saved down there is picked up dry.
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public static class SeaTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["sea"] = Run;

        /// <summary>Where he is, in the map's own pixels.</summary>
        internal static Vector2 At() { var p = Player.I.pos; return new Vector2(p.x * 16f, -p.y * 16f); }

        internal static IEnumerator Scene(float atLeast = 0.4f, float atMost = 40f)
        {
            float w = 0;
            while ((w < atLeast || (Story.I && Story.I.Running) || Game.Busy) && w < atMost) { w += Time.deltaTime; yield return null; }
        }

        internal static IEnumerator Put(float x, float y, Facing face)
        {
            var p = Player.I;
            var at = Map.ToWorld(x, y);
            p.pos = at;
            p.transform.position = new Vector3(at.x, at.y, 0);
            PixelView.I.SnapTo(at);
            p.Face(face);
            p.SetState(Player.State.Free, "idle");
            yield return Scene(0.25f);
        }

        internal static IEnumerator Walk(Vector2 dir, float seconds, System.Func<bool> until = null, float settle = 0.25f)
        {
            var p = Player.I;
            for (float w = 0; w < seconds; w += Time.deltaTime)
            {
                Controls.Fake = p.state == Player.State.Free ? dir : Vector2.zero;
                if (until != null && until()) break;
                yield return null;
            }
            Controls.Fake = Vector2.zero;
            yield return new WaitForSeconds(settle);
        }

        internal static IEnumerator Sleep(bool on)
        {
            var p = Player.I;
            if (on) { Dream.I.Drowsiness = 1; Dream.I.Seconds = 9999; Dream.I.Flip(p.pos, true); yield return new WaitForSeconds(1.3f); }
            else { Dream.I.Flip(p.pos, false); yield return new WaitForSeconds(1.3f); Dream.I.SetInstant(false); Story.I.ApplyItems(); Dream.I.Drowsiness = 1; }
            yield return Scene(0.2f);
        }

        internal static IEnumerator Enter(string map, string spawn)
        {
            Game.I.EnterMap(map, spawn);
            Story.Abort();
            Fade.Set(0);
            Player.I.SetState(Player.State.Free, "idle");
            foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);
            yield return new WaitForSeconds(0.5f);
            yield return Scene(0.2f);
        }

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            foreach (var f in new[] { "item_oil", "item_pocket", "chapter_done", "chapter2_done", "item_horn", "ch2" }) Story.Set(f);
            // (this is about the sea and its bed: the pilot's leads, which fall on whoever walks it, have a test of their own)
            for (int k = 0; k < 3; k++) Story.Set("dead_hb_lead" + k);
            Story.I.ApplyItems();
            var p = Player.I;
            const float Quay = 688f;

            // ================================================================== before the Horn: the dream has a sea
            yield return Enter("lowtown", "north");
            yield return Put(300, Quay - 14, Facing.Down);
            yield return Sleep(true);
            Check($"before the Horn the dream has no bed under it ({Map.Current.HasBed})", !Map.Current.HasBed);
            yield return Walk(Vector2.down, 1.2f);
            Check($"...and asleep on the quay the sea is still a wall of water (y {At().y:0})", At().y < Quay - 4);
            yield return t.Shot("s0-before-the-horn-asleep", 0.2f);
            yield return Sleep(false);

            // ================================================================== after it
            Story.Set("ch3"); Story.Set("sea_awake"); Sky.Set("fog", true);
            yield return Enter("lowtown", "north");
            if (Sky.I) Sky.I.Snap();
            yield return Put(300, Quay - 14, Facing.Down);
            Check($"after it, the map has its bed ({Map.Current.HasBed}), and there is fog ({(Sky.I ? Sky.I.fog : -1):0.0})", Map.Current.HasBed && Sky.I && Sky.I.fog > 0.9f);
            yield return Walk(Vector2.down, 0.8f);
            Check($"awake the sea is a wall of water still (y {At().y:0})", At().y < Quay - 4);
            yield return t.Shot("s1-the-quay-awake-in-the-fog", 0.3f);
            int hp = p.health.hp;
            yield return Sleep(true);
            yield return Scene(0.5f);
            Check($"the first time he closes his eyes there, he is told what he is looking at ({Story.Count("saw_no_sea")})", Story.Count("saw_no_sea") == 1);
            yield return t.Shot("s2-the-quay-asleep", 0.3f);
            bool hopped = false;
            yield return Walk(Vector2.down, 2.5f, () => { hopped |= p.Hopping; return hopped && !p.Hopping && p.state == Player.State.Free; });
            Check($"asleep, he leans on the edge of the quay and comes down on the bottom of the sea (hopped {hopped}, y {At().y:0}, life {hp} -> {p.health.hp})",
                hopped && At().y > Quay + 48 && p.health.hp == hp);
            yield return t.Shot("s3-on-the-bottom", 0.3f);
            // waking down there
            Vector2 was = At();
            int falls = Story.Count("bed_falls");
            yield return Sleep(false);
            yield return Scene(1.2f);
            Check($"waking down there is waking under the sea: a flame ({hp} -> {p.health.hp}), and back on the last dry stone (y {was.y:0} -> {At().y:0}), and he is told so once ({Story.Count("bed_falls") - falls})",
                p.health.hp == hp - 1 && At().y < Quay - 4 && Story.Count("bed_falls") == falls + 1);
            yield return new WaitForSeconds(1.0f);
            int hp2 = p.health.hp;
            yield return new WaitForSeconds(1.0f);
            Check($"...once, not over and over (life {hp2} -> {p.health.hp}, {p.state})", p.health.hp == hp2 && p.state == Player.State.Free);
            p.health.hp = p.health.max; hp = p.health.hp;
            // ...and from anywhere along it: a clear stretch of kerb, and from behind another mooring post
            foreach (var (x, what) in new[] { (360f, "a clear stretch of the kerb"), (238f, "behind a mooring post") })
            {
                yield return Put(x, Quay - 16, Facing.Down);
                yield return Sleep(true);
                hopped = false;
                yield return Walk(Vector2.down, 2.5f, () => { hopped |= p.Hopping; return hopped && !p.Hopping && p.state == Player.State.Free; });
                Check($"the same from {what} (hopped {hopped}, y {At().y:0})", hopped && At().y > Quay + 48);
                yield return Put(x, Quay - 16, Facing.Down);
                yield return Sleep(false);
                yield return Scene(0.3f);
            }
            p.health.hp = p.health.max; hp = p.health.hp;

            // ================================================================== the fish stairs: down them and up them
            yield return Put(120, Quay - 14, Facing.Down);
            yield return Sleep(true);
            yield return Walk(Vector2.down, 3.0f, () => At().y > Quay + 100);
            Check($"down the fish stairs to the bottom (y {At().y:0})", At().y > Quay + 96);
            yield return t.Shot("s4-the-foot-of-the-fish-stairs", 0.3f);
            yield return Walk(Vector2.up, 3.0f, () => At().y < Quay - 10);
            Check($"and up them again (y {At().y:0})", At().y < Quay - 8);
            // ================================================================== west along the bottom
            yield return Walk(Vector2.down, 3.0f, () => At().y > Quay + 104);
            yield return Walk(Vector2.left, 6.0f, () => Game.I.CurrentMap == "harbour" || Game.Busy);
            yield return Scene(0.6f);
            Check($"west along the bottom is the harbour ({Game.I.CurrentMap}); he arrives asleep ({Dream.I.Dreaming}) and on the bottom of it (at {At().x:0},{At().y:0}; life {p.health.hp})",
                Game.I.CurrentMap == "harbour" && Dream.I.Dreaming && At().x > 760 && p.health.hp == hp);
            yield return t.Shot("s5-the-harbour-from-the-bottom", 0.3f);
            // a journey saved down here is picked up on dry stone
            var saved = Save.Read();
            Check($"the journey was saved at this way in ({(saved != null ? saved.map + "/" + saved.spawn : "none")})", saved != null && saved.map == "harbour");
            // round the end of the land and up the watermen's stairs
            yield return Walk(Vector2.left, 3.0f, () => At().x < 734);
            yield return Walk(Vector2.down, 6.0f, () => At().y > 424);
            yield return t.Shot("s6-under-the-quay", 0.3f);
            yield return Walk(Vector2.left, 3.0f, () => At().x < 669);
            yield return Walk(Vector2.up, 6.0f, () => At().y < 290);
            Check($"round the end of the land and up the watermen's stairs to the quay (at {At().x:0},{At().y:0})", At().y < 296 && At().x > 640 && At().x < 700);
            yield return Sleep(false);
            yield return Scene(0.8f);
            Check($"and he wakes there with dry feet (life {hp} -> {p.health.hp}, y {At().y:0})", p.health.hp == hp && At().y < 296);
            yield return t.Shot("s7-the-harbour-quay-awake", 0.3f);

            // ================================================================== the Sea Gate
            yield return Put(656, 57, Facing.Up);
            Controls.FakePress = Controls.Interact;
            yield return new WaitForSeconds(0.4f);
            yield return Scene(0.6f);
            Check($"the bar of the Sea Gate lifts from this side ({Story.Has("on_sea_gate")})", Story.Has("on_sea_gate"));
            yield return t.Shot("s8-the-sea-gate-unbarred", 0.3f);
            yield return Walk(Vector2.up, 4.0f, () => Game.I.CurrentMap == "terraces" || Game.Busy);
            yield return Scene(0.6f);
            Check($"and through it are the olive terraces ({Game.I.CurrentMap})", Game.I.CurrentMap == "terraces");
            yield return t.Shot("s9-the-sea-gate-from-the-terraces", 0.3f);
            yield return Walk(Vector2.down, 4.0f, () => Game.I.CurrentMap == "harbour" || Game.Busy);
            yield return Scene(0.6f);
            Check($"and back down through it, the harbour ({Game.I.CurrentMap})", Game.I.CurrentMap == "harbour");

            // ================================================================== under a ship
            yield return Put(420, 280, Facing.Down);
            yield return Sleep(true);
            yield return Scene(0.5f);
            yield return Put(404, 548, Facing.Down);
            Check($"asleep, the bottom of the harbour under a ship is ground like any other ({p.state}, at {At().x:0},{At().y:0})", p.state == Player.State.Free);
            yield return t.Shot("s10-under-a-ship", 0.4f);
            yield return Put(520, 470, Facing.Down);
            yield return t.Shot("s11-the-bottom-of-the-harbour", 0.4f);
            yield return Put(250, 640, Facing.Down);
            yield return t.Shot("s12-the-old-ribs", 0.4f);
            yield return Put(700, 700, Facing.Down);
            yield return t.Shot("s13-the-mouth-and-the-shelf", 0.4f);
            yield return Put(420, 280, Facing.Down);
            yield return Sleep(false);

            // ================================================================== picked up again
            if (saved != null)
            {
                Game.I.Begin(saved);
                Story.Abort();
                Fade.Set(0);
                yield return new WaitForSeconds(0.6f);
                yield return Scene(0.4f);
                hp = p.health.hp;
                yield return new WaitForSeconds(1.5f);
                Check($"the journey saved on the bottom is picked up awake, on dry stone ({Game.I.CurrentMap} at {At().x:0},{At().y:0}; life {hp} -> {p.health.hp}; asleep {Dream.I.Dreaming})",
                    Game.I.CurrentMap == "harbour" && !Dream.I.Dreaming && At().y < 300 && p.health.hp == hp);
            }
            t.Note(bad == 0 ? "sea: all ok" : $"sea: {bad} FAILED");
        }
    }
}
