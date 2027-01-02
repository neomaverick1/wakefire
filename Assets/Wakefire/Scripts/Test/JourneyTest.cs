// The ready-made journey:  -wfScene journey
//   the title screen offers "Start at Chapter Three"; chosen, it puts the journey in one of the three and play begins
//   on the summit with the chapter's opening scene (which sets the sea and the fog going); he has everything the first
//   two chapters give (every item, the life of every vessel, a full purse); the way down from the summit through the
//   ziggurat, the yard and the temple gate is open to him; and none of the old places starts a scene at him that a man
//   who had really been through them would not be shown.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;
using UnityEngine.UI;

namespace Wakefire
{
    public static class JourneyTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["journey"] = Run;

        static Vector2 At() => SeaTest.At();

        static Touchscreen ts;
        /// <summary>A finger down on the glass there, and up again.</summary>
        static IEnumerator Tap(Vector2 at, int id)
        {
            InputSystem.QueueStateEvent(ts, new TouchState { touchId = id, phase = UnityEngine.InputSystem.TouchPhase.Began, position = at });
            yield return null; yield return null;
            InputSystem.QueueStateEvent(ts, new TouchState { touchId = id, phase = UnityEngine.InputSystem.TouchPhase.Ended, position = at });
            yield return AutoTest.Real(0.4f);
        }
        static bool In(string map, string spawn) => Game.I.CurrentMap == map && Game.I.CurrentSpawn == spawn;

        /// <summary>Walk south until he is out of this place. Rooms slide as he crosses from one to the next: he keeps
        /// walking. And this is about doors, not fights: whatever comes back in the old halls is taken out of his way.</summary>
        static IEnumerator Down(string from, float seconds, System.Func<bool> until = null)
        {
            for (float w = 0; w < seconds && Game.I.CurrentMap == from; w += Time.deltaTime)
            {
                foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);
                Controls.Fake = Player.I.state == Player.State.Free && !Game.Busy ? Vector2.down : Vector2.zero;
                if (until != null && until()) break;
                yield return null;
            }
            Controls.Fake = Vector2.zero;
            yield return SeaTest.Scene(0.8f);
        }

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            Story.SkyQuiet = false;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            // a journey of the player's own in the first of the three, so that the ready-made one has to leave it alone
            Story.GiveKit();
            Save.Write("ashkel", null, quiet: true);
            var mine = PlayerPrefs.GetString("wakefire_file_1", "");

            // ================================================================== the title offers it
            Title.Show();
            Fade.Set(0);
            yield return AutoTest.Real(0.9f);
            var lines = Title.I ? string.Join(" | ", Title.I.Lines) : "";
            Check("the title offers it: " + lines, lines.Contains(Title.ReadyLine) && lines.Contains("Erase a journey") && lines.Contains("2 Begin a new journey"));
            yield return t.Shot("j0-title");
            var ready = Save.Ready(Title.ReadyName);
            Check($"the journey that comes with the game can be read ({(ready != null ? ready.flags.Length : 0)} flags, at {(ready != null ? ready.map : "nowhere")})", ready != null && ready.flags.Length > 100 && ready.map == "zig_3");

            // ================================================================== chosen, with a finger, as on a phone
            InputSystem.settings.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus;         // (the build machine's window never has focus)
            ts = Touchscreen.current ?? InputSystem.AddDevice<Touchscreen>();
            foreach (var d in InputSystem.devices) if (!d.enabled) InputSystem.EnableDevice(d);
            yield return Tap(Title.I.ScreenOf(Title.ReadyLine), 21);
            string asked = Title.I ? Title.I.Head : "";
            Check($"a tap on the line asks which journey (\"{asked}\"; under them: {(Title.I ? string.Join(" | ", Title.I.Lines) : "")})", asked == "Chapter Three: into which journey?" && Title.I.Lines[Title.I.Lines.Length - 1] == "Never mind");
            yield return t.Shot("j0b-into-which-journey");
            // the first journey is somebody's: it asks before it takes it, and "Keep it" keeps it
            yield return Tap(Title.I.ScreenOf("1"), 22);
            string sure = Title.I ? Title.I.Head : "";
            yield return t.Shot("j0c-it-asks-first");
            yield return Tap(Title.I.ScreenOf("Keep it"), 23);
            Check($"a journey that is in use is not taken without asking (\"{sure}\"), and \"Keep it\" keeps it ({PlayerPrefs.GetString("wakefire_file_1", "") == mine}; back to \"{(Title.I ? Title.I.Head : "")}\")",
                sure == "Chapter Three will replace journey 1." && Title.I && Title.I.Head == "Chapter Three: into which journey?" && PlayerPrefs.GetString("wakefire_file_1", "") == mine);
            // an empty one it takes at once
            DialogueBox.AutoAdvance = 0.45f;
            yield return Tap(Title.I.ScreenOf("2"), 24);
            InputSystem.RemoveDevice(ts);
            yield return AutoTest.Real(1.0f);
            var kept = Save.Read(1);
            Check($"it is in the second journey ({(kept != null ? Save.Chapter(kept) + "; " + Save.Describe(kept) : "nothing")}), and the first is as it was ({PlayerPrefs.GetString("wakefire_file_1", "") == mine})",
                kept != null && Save.Chapter(kept).StartsWith("Chapter Three") && Save.Slot == 1 && PlayerPrefs.GetString("wakefire_file_1", "") == mine);
            // the opening plays by itself: pictures of it as it goes
            bool began = false;
            for (int i = 0; i < 18; i++)
            {
                yield return AutoTest.Real(i == 0 ? 1.6f : 3.2f);
                began |= Story.I.Running;
                if (i < 12) yield return t.Shot("j1-opening-" + i);
                if (began && !Story.I.Running && !Game.Busy) break;
                if (i == 11) DialogueBox.AutoAdvance = 0.1f;
            }
            DialogueBox.AutoAdvance = 0.1f;
            yield return SeaTest.Scene(1.0f, 120f);
            var p = Player.I;
            Check($"the opening of chapter three played ({began}) and left him on the summit, free ({Game.I.CurrentMap}, {p.state}); the sea is awake ({Story.Has("sea_awake")}), the fog is down ({Story.Has("sky_fog")})",
                began && Game.I.CurrentMap == "zig_3" && p.state == Player.State.Free && Story.Has("ch3") && Story.Has("sea_awake") && Story.Has("sky_fog") && Title.I == null);
            yield return t.Shot("j2-after-the-opening", 0.3f);

            // ================================================================== the proper gear
            var missing = new List<string>();
            foreach (var f in new[] { "item_sword", "item_wakefire", "item_shield", "item_oil", "item_lamp", "item_pocket", "item_wheel", "item_horn",
                                      "item_map_crypt", "item_map_zig", "item_map_barrow", "item_map_tomb", "chapter_done", "chapter2_done" })
                if (!Story.Has(f)) missing.Add(f);
            Check($"he has everything the first two chapters give (missing: {(missing.Count == 0 ? "nothing" : string.Join(", ", missing))})", missing.Count == 0);
            Check($"life {p.health.hp} of {p.health.max}; {p.coins} shekels; {p.keys} keys; the Wakefire on the item button ({Items.Chosen}); {Story.Count("vessels")} vessels",
                p.health.max == 6 + 2 + 2 * Story.Count("vessels") && p.health.max >= 30 && p.health.hp == p.health.max && p.coins > 500 && p.keys == 0 && Items.Chosen == "wakefire");
            int flames = 0; var rows = new HashSet<int>();
            foreach (var im in Object.FindObjectsByType<Image>(FindObjectsSortMode.None))
                if (im && im.name == "flame" && im.gameObject.activeInHierarchy) { flames++; rows.Add(Mathf.RoundToInt(((RectTransform)im.transform).anchoredPosition.y)); }
            Check($"the screen shows his life as {flames} flames in {rows.Count} rows", flames == p.health.max / 2 && rows.Count == 2);

            // ================================================================== the way down is open
            yield return SeaTest.Put(240, 340, Facing.Down);
            yield return Down("zig_3", 5f);
            Check($"off the summit by its stair ({Game.I.CurrentMap}/{Game.I.CurrentSpawn})", In("zig_hi", "top"));
            yield return Down("zig_hi", 24f);
            Check($"down the top floor, three rooms of it, through its bars ({Game.I.CurrentMap}/{Game.I.CurrentSpawn}; at {At().x:0},{At().y:0})", In("zig_2", "top"));
            yield return Down("zig_2", 8f, () => At().y > 540);
            Check($"past the herdsman's gate (at {At().x:0},{At().y:0})", Game.I.CurrentMap == "zig_2" && At().y > 512);
            yield return HarbourTest.PutIn(1040, 468, Facing.Down);
            yield return Down("zig_2", 8f);
            Check($"through the second floor's lock ({Game.I.CurrentMap}/{Game.I.CurrentSpawn})", In("zig_1", "top"));
            yield return Down("zig_1", 24f);
            Check($"down the first floor, through its lock, and out of the ziggurat ({Game.I.CurrentMap}/{Game.I.CurrentSpawn}; at {At().x:0},{At().y:0})", In("temple_yard", "door"));
            yield return Down("temple_yard", 20f);
            var gate = Map.Current ? Map.Current.Find("temple_gate") : null;
            Check($"over the yard's bridge and out by the temple gate, which stands open ({Game.I.CurrentMap}/{Game.I.CurrentSpawn}; at {At().x:0},{At().y:0}; gate barred: {(gate ? gate.solid != null : true)})",
                In("ashkel", "gate") && gate && gate.solid == null);
            yield return t.Shot("j3-the-square", 0.4f);

            // ================================================================== the old places keep quiet
            var loud = new List<string>();
            var shut = new List<string>();
            int locks = 0;
            foreach (var map in new[] { "ashkel", "ashkel_in", "lowtown", "lowtown_in", "terraces", "cliffs", "temple_yard", "zig_1", "zig_2", "zig_hi", "crypt",
                                        "necro_road", "necro_road_in", "necropolis", "necropolis_in", "barrow", "tomb_1", "tomb_2", "tomb_hi", "tomb_3" })
            {
                Game.I.EnterMap(map, null);
                Fade.Set(0);
                p.SetState(Player.State.Free, "idle");
                bool ran = false;
                for (float w = 0; w < 1.3f; w += Time.deltaTime) { ran |= Story.I.Running; yield return null; }
                if (ran) loud.Add(map);
                // ...and stand open: not a lock, a door of bars or a walled-up doorway of the first two chapters left shut
                foreach (var pr in Map.Current.props)
                {
                    if (!pr || pr.data == null || string.IsNullOrEmpty(pr.data.id)) continue;
                    string k = pr.Kind;
                    bool door = k == "lockdoor" || k == "bigdoor" || k == "dreamlock" || k == "crack" || k == "bars" || k == "open";
                    if (!door || pr.data.id == "sea_gate" || pr.data.id == "sea_gate_t" || pr.data.id == "tk_front") continue;      // (the sea gate is chapter three's own, and the front door in the cliff is the Tock's)
                    locks++;
                    if (pr.solid != null && !shut.Contains(map + "/" + pr.data.id)) shut.Add(map + "/" + pr.data.id);
                }
                Story.Abort();
                p.SetState(Player.State.Free, "idle");
                foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);
                yield return null;
            }
            Check($"none of the old places starts a scene at him on arrival (those that did: {(loud.Count == 0 ? "none" : string.Join(", ", loud))})", loud.Count == 0);
            Check($"and every door of theirs stands open: {locks} locks, bars and walled-up doorways (still shut: {(shut.Count == 0 ? "none" : string.Join(", ", shut))})", locks > 40 && shut.Count == 0);
            // the errands are run, and the sky is clear of everything but chapter three's fog
            Check($"the rain is danced out and the cold after it (raining {Sky.Raining}, cold {Sky.Cold}, fog {Sky.Foggy}); Kessi's drumstick is in his pack ({Story.Has("item_drumstick")}); the figs are delivered ({Story.Has("figs_given")})",
                !Sky.Raining && !Sky.Cold && Sky.Foggy && Story.Has("rain_done") && Story.Has("cold_done") && Story.Has("item_drumstick") && Story.Has("figs_given") && Story.Has("kesh_sold"));
            t.Note(bad == 0 ? "journey: all ok" : $"journey: {bad} FAILED");
        }
    }
}
