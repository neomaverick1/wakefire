// What somebody says who is met when the thing he talks about is done already: -wfScene order. A player goes up the hill before he talks to the generals, opens the chest before he hears whose it
// was, and finds the drummer's stick before he has been told that one is wanted. Each row: a place, who, what is done by then, how often he has spoken, what he has to say now, and what
// must not be. (An empty "done" is the other way about: the thing is not done yet, and he does not speak of it as if it were.)
using System.Collections;
using System.Linq;
using UnityEngine;

namespace Wakefire
{
    public static class OrderTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["order"] = Run;

        static readonly (string map, string who, string done, string counts, string now, string not)[] Rows =
        {
            ("lowtown", "ummi_self", "item_oil,yard_bridge", "", "You let the bridge down.", "road of moonlight"),
            ("necro_road", "namtar", "met_namtar,queue_passed", "namtar=1", "You dreamed past the queue.", "You cannot push in."),
            ("necro_road", "namtar", "met_namtar,queue_passed,king_door", "namtar=1", "So you had all three of him.", "Three stones."),
            ("lowtown", "ummi_self", "item_lamp", "ummi=0", "So you looked twice.", "for anyone who looks twice"),
            ("lowtown", "ummi_self", "item_lamp", "ummi=1", "You have had the west.", "West for the lamp."),
            ("necropolis", "general_a", "dead_bw_piece,name_tar", "generals=0,generals_piece=1", "We saw the altars catch.", "It's his move."),
            ("necropolis", "general_b", "king_door", "generals=0", "it picks my turn", "His name is on three stones"),
            ("necropolis", "general_a", "king_door", "generals=2,generals_barrow=1", "never once asked us in", "Lowest first."),
            ("necropolis", "poet", "king_door", "poet=0", "You said the king's name to his door.", "Start at the bottom."),
            ("tomb_2", "robber_c_self", "door_t2_seal", "dadu=1", "So Kuri CAN read.", "Four fires for the big door."),
            ("necro_road_in", "t_proud", "chest_nr_high", "t_proud=2", "You had what was in the chest.", "Take what is in the chest."),
            ("necropolis_in", "t_rich", "chest_np_feast", "t_rich=2", "You took something for the road.", "Take something for the road."),
            ("ashkel_in", "hound_self", "", "", "I heard you on the stair.", "lift the bar"),
            ("ashkel_in", "hound_self", "on_ak_merchant_latch", "", "I heard you lift the bar.", "nothing at all"),
            ("lowtown_in", "potboy_self", "door_pt_crack", "potboy=1", "Now it has got a door.", "still soft"),
            ("terraces", "rain_dancer_self", "rain_begun,sky_rain,item_drumstick", "ubar=0", "You are holding it like a spoon.", "You see the difficulty."),
            ("lowtown", "ummi_self", "chapter_done,item_hillkey,queue_passed", "", "above the terraces.", "Mind the queue."),
            ("lowtown", "ummi_self", "chapter_done,chapter2_done,ch3,sea_awake,on_harbour_fire,pr_stamped,pr_told", "ummi_ten=2", "I heard the log shut.", "to be told that she is in"),
            ("lowtown", "ummi_self", "chapter_done,chapter2_done,ch3,sea_awake,on_harbour_fire,on_pr_brow", "ummi_ten=1", "there is a way into her awake", "There is no way into her awake"),
            ("vell_in", "vell_pinch", "vell_sand", "vell_pinch=2", "I call it undercutting.", "He gives them away."),
            ("vell_in", "vell_minute", "vell_sand", "vell_minute=2", "and you did it. I saw.", "Put it on one."),
            ("vell_in", "vell_wick", "vell_master,chest_vl_shop_chest", "vell_wick=0", "That was the stock.", "Take what is in the chest."),
            ("vell_in", "vell_tenor", "vell_promise,vell_rung,vell_bentkey", "vell_tenor=1", "A key, and a bent one.", "Go and see what it was for."),
            ("cliffs", "tock_bobbin", "wound_tock_bobbin,on_tk_door,tk_steam", "tock_bobbin_after=0", "Everybody's so LOUD!", "Go in, go in!"),
            ("vell_in", "vell_tenor", "vell_promise,vell_rung,vell_bentkey,vell_master,ck_told", "vell_tenor=2", "Somebody has told the clock", "We are waiting."),
            ("vell_in", "vell_tenor", "vell_promise,vell_rung,vell_bentkey,vell_master,ck_told,on_ck_wind", "vell_tenor=2", "We do not push.", "Now it wants winding"),
            ("vell_in", "vell_tenor", "vell_promise,vell_rung,vell_bentkey,vell_master,ck_told,on_ck_wind,ck_going", "vell_tenor=2", "Now it wants striking", "Now it wants winding"),
            ("tock_in", "tock_governor", "item_sprung,tk_steam,ck_told,on_ck_wind", "tock_governor=1,tk_gov_clock=1", "The weight is only swinging.", "So now it can be wound."),
            ("tock_in", "tock_governor", "item_sprung,tk_steam,ck_told", "tock_governor=1,tk_gov_clock=1", "So now it can be wound.", "that has not been told the hour"),
            ("tock_in", "tock_governor", "item_sprung,tk_steam,ck_told,ck_going", "tock_governor=1,tk_gov_clock=1", "It only wants striking, now.", "It wants winding."),
        };

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0, errors = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            void Log(string msg, string trace, LogType type) { if (type == LogType.Exception || type == LogType.Error) errors++; }
            Application.logMessageReceived += Log;
            DialogueBox.AutoAdvance = 0.05f;
            Story.DreamsQuiet = true;
            string told = ""; DialogueBox.Spoken = s => told += s + " ";
            IEnumerator Said()
            {
                float w = 0;
                while (Story.I.Running && w < 40f) { w += Time.unscaledDeltaTime; Controls.FakePress = DialogueBox.I && DialogueBox.I.Busy ? Controls.Interact : null; yield return null; }
                Controls.FakePress = null;
                if (Story.I.Running) Story.Abort();
            }
            foreach (var r in Rows)
            {
                Save.ClearAll(); Save.Use(0); Game.I.Begin(false); Story.Abort(); Story.GiveKit();
                foreach (var f in r.done.Split(',')) if (f != "") Story.Set(f);
                foreach (var c in r.counts.Split(',')) if (c != "") Story.SetCount(c.Split('=')[0], int.Parse(c.Split('=')[1]));
                yield return SeaTest.Enter(r.map, null);
                var n = Npc.All.FirstOrDefault(q => q && q.id == r.who && q.talk != null);
                told = "";
                if (n) { Story.Run(n.talk(), n); yield return Said(); }
                Check($"{r.who} ({(r.done == "" ? "nothing done yet" : r.done)}): {(n ? told.Substring(0, Mathf.Min(110, told.Length)) : "is not there")}", n && told.Contains(r.now) && !told.Contains(r.not));
            }
            // the oldest of the Rook, who does not talk to a button: on the clock, once it ticks
            {
                Save.ClearAll(); Save.Use(0); Game.I.Begin(false); Story.Abort(); Story.GiveKit();
                foreach (var f in new[] { "item_patience", "ck_told", "ck_going" }) Story.Set(f);
                Story.SetCount("says_rook_keystone", 2);
                yield return SeaTest.Enter("roofs", null);
                var o = Roofs.I ? Roofs.I.Find("rook_keystone") : null; told = "";
                if (o != null) { Story.Run(Story.I.RookSays(o)); yield return Said(); }
                Check($"rook_keystone (the clock ticks): {told}", told.Contains("It has begun to tick.") && !told.Contains("Then it did not tick."));
                Story.Set("ck_goes");
                foreach (int k in new[] { 5, 7, 11 })
                {
                    Story.SetCount("says_rook_keystone", k); told = "";
                    if (o != null) { Story.Run(Story.I.RookSays(o)); yield return Said(); }
                    Check($"rook_keystone (the clock goes, {k}): {told}", told.Contains("You had the three of us in one place.") && !told.Contains("It has begun to tick.") && !told.Contains("If you ever get"));
                }
            }
            // the king's fork, in the hands of somebody who never found the temple's
            foreach (bool both in new[] { false, true })
            {
                Save.ClearAll(); Save.Use(0); Game.I.Begin(false); Story.Abort(); Story.GiveKit();
                if (both) Story.Set("item_fork_zig");
                yield return SeaTest.Enter("tomb_1", null);
                told = ""; Story.Run(Story.GiveItem("fork_tomb")); yield return Said();
                Check($"the king's fork says what it does ({(both ? "he has" : "he has not")} the temple's): {told.Substring(0, Mathf.Min(90, told.Length))}", both == told.Contains("the lapis one") && both != told.Contains("the higher it hums"));
            }
            // the list of what a thing says once he has done something about it (StorySince.cs): every line of it is in a map, and is told as it is written there until the deed, and otherwise after it
            {
                Save.ClearAll(); Save.Use(0); Game.I.Begin(false); Story.Abort(); Story.GiveKit();
                yield return SeaTest.Enter("lowtown", null);
                var words = new System.Collections.Generic.List<string>();
                foreach (var file in Resources.LoadAll<TextAsset>("Maps"))
                {
                    var m = JsonUtility.FromJson<MapJson>(file.text);
                    if (m != null && m.objects != null) foreach (var q in m.objects) foreach (var w in new[] { q.text, q.who, q.say }) if (!string.IsNullOrEmpty(w)) words.Add(w);
                }
                int good = 0;
                foreach (var a in Story.Afters)
                {
                    int cut = a.deed.IndexOf('/');
                    if (cut > 0) yield return SeaTest.Enter(a.deed.Substring(0, cut), null);
                    string flag = a.deed.TrimStart('#').Substring(cut + 1), said = words.Find(w => w.Contains(a.was)) ?? "";
                    var bird = a.deed[0] == '*' ? Vulture.Spawn(Player.I.pos + Vector2.up * 5f) : null;
                    string first = Story.ByDeed(said);
                    if (bird) { Object.Destroy(bird.gameObject); yield return null; yield return null; }
                    else if (a.deed[0] == '#') Story.SetCount(flag, 1); else Story.Set(flag);
                    string then = Story.ByDeed(said), slept = Story.AsItIs(said, true);
                    if (a.deed[0] == '#') Story.SetCount(flag, 0); else if (a.deed[0] != '*') Story.Clear(flag);
                    bool ok = said != "" && first == said && !then.Contains(a.was) && then.Contains(a.now) && !slept.Contains(a.was);
                    if (ok) good++; else Check($"{a.deed}: {(said == "" ? "no such words in any map: " + a.was : then)}", false);
                }
                Check($"{good} of {Story.Afters.Length} lines on the things of the world change with what he has done", good == Story.Afters.Length && good >= 20);
                int there = Story.Dreamt.Count(a => words.Exists(w => w.Contains(a.was) && Story.ByDream(w).Contains(a.now) && !Story.ByDream(w).Contains(a.was)));
                Check($"{there} of {Story.Dreamt.Length} lines are told otherwise in the dream", there == Story.Dreamt.Length && there >= 16);
                Story.Clear("cold_done"); string stick = Items.Find("drumstick").About; Story.Set("cold_done"); string after2 = Items.Find("drumstick").About; Story.Clear("cold_done");
                Check($"the drumstick, before its drum and after: {after2}", stick.Contains("is waiting for it") && after2.Contains("one rain and one snow") && !after2.Contains("waiting"));
            }
            // ...and one of them at its own door, with his own hand: the one who knocks, before the dead are asleep and after it
            foreach (bool asleep in new[] { false, true })
            {
                Save.ClearAll(); Save.Use(0); Game.I.Begin(false); Story.Abort(); Story.GiveKit();
                if (asleep) foreach (var f in new[] { "chapter2_done", "ch3" }) Story.Set(f);
                yield return SeaTest.Enter("necropolis", null);
                yield return Said();
                yield return SeaTest.Put(123, 535, Facing.Up);
                told = ""; Controls.FakePress = Controls.Interact; yield return null; yield return null; Controls.FakePress = null; yield return null;
                yield return Said();
                Check($"the door that knocks{(asleep ? ", once he sleeps" : "")}: {told}", asleep ? told.Contains("He has stopped wondering.") && !told.Contains("Three knocks") : told.Contains("Three knocks, a wait, three knocks."));
            }
            // ...and at a curtain in the Vell's town, awake and in the dream
            {
                Save.ClearAll(); Save.Use(0); Game.I.Begin(false); Story.Abort(); Story.GiveKit();
                yield return SeaTest.Enter("vell_in", null);
                yield return Said();
                foreach (bool asleep in new[] { false, true })
                {
                    if (asleep) yield return SeaTest.Sleep(true);
                    told = "";
                    // (coming into another room he is walked in at its edge: so he is put there again once he is in it)
                    for (int go = 0; go < 3 && !told.StartsWith("A curtain"); go++)
                    {
                        yield return SeaTest.Put(1040, 514, Facing.Up);
                        yield return SeaTest.Scene(1f);
                        yield return Said();
                        told = ""; Controls.FakePress = Controls.Interact; yield return null; yield return null; Controls.FakePress = null; yield return null;
                        yield return Said();
                    }
                    Check($"a curtain in the town in the wall{(asleep ? ", in the dream" : "")}: {told}", asleep ? told.Contains("nobody to say what it is not") && !told.Contains("small voice") : told.Contains("says a very small voice"));
                }
            }
            // the oracle, every other time: where somebody lives whom he has not met yet
            {
                Save.ClearAll(); Save.Use(0); Game.I.Begin(false); Story.Abort(); Story.GiveKit();
                yield return SeaTest.Enter("lowtown", null);
                foreach (var f in new[] { "seen_vell_in", "seen_tock_in", "seen_roofs", "wound_tock_bobbin", "on_tk_door" }) Story.Clear(f);
                var u = Npc.All.FirstOrDefault(q => q && q.id == "ummi_self" && q.talk != null);
                foreach (var (been, word) in new[] { ("", "old wall"), ("seen_vell_in", "beach"), ("wound_tock_bobbin", "beach"), ("on_tk_door", "beach"), ("seen_tock_in", "roofs"), ("seen_roofs", "nothing") })
                {
                    if (been != "") Story.Set(been);
                    told = ""; for (int k = 0; u && k < 2; k++) { Story.Run(u.talk(), u); yield return Said(); }
                    int n = new[] { "{g}old wall", "{g}beach", "{g}roofs" }.Count(w => told.Contains(w));
                    Check($"asked twice{(been == "" ? "" : ", with " + been)}, the oracle points to: {word}", u && (word == "nothing" ? n == 0 : n == 1 && told.Contains("{g}" + word))
                        && told.Contains("stopped in the middle of a word") == (been == "seen_vell_in") && told.Contains("There is a door beside him") == (been == "wound_tock_bobbin") && told.Contains("stands open") == (been == "on_tk_door"));
                }
            }
            // and what crosses a dark drop, before and after he has something that does
            yield return SeaTest.Enter("tomb_2", null);
            string before = Story.TombDrop; Story.Set("item_wheel"); string after = Story.TombDrop;
            Check($"a fall in the tomb speaks of the Sun Wheel only to somebody who has it: {before}", !before.Contains("Wheel") && after.Contains("Sun Wheel"));
            DialogueBox.Spoken = null;
            Application.logMessageReceived -= Log;
            Check($"nothing went wrong on the way: {errors} errors", errors == 0);
            t.Note(bad == 0 ? "ORDER OK" : $"ORDER: {bad} WRONG");
            DialogueBox.AutoAdvance = 0;
        }
    }
}
