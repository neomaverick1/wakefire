// The town hears about it: -wfScene news goes round everybody in the town's dream once the god has asked for his five more minutes, and again once he has asked for ten, and
// hears whether each of them has his one thing to say about it, once, and after that what he always says. Then what the oracle sees at every turn of the story, which is how a
// man who has lost the thread finds it again: it must never be what she saw in the chapter before.
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Wakefire
{
    public static class NewsTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["news"] = Run;

        static readonly string[] Town = { "ashkel", "ashkel_in", "lowtown", "lowtown_in", "cliffs" };
        static int errors, spoke;
        static readonly List<string> stuck = new List<string>();

        /// <summary>He has his say, start to finish.</summary>
        static IEnumerator Talk(string map, Npc n)
        {
            Story.Run(n.talk(), n);
            float w = 0;
            while (Story.I.Running && w < 30f)
            {
                w += Time.unscaledDeltaTime;
                Controls.FakePress = DialogueBox.I && DialogueBox.I.Busy ? Controls.Interact : null;
                yield return null;
            }
            Controls.FakePress = null;
            if (Story.I.Running) { stuck.Add(map + "/" + n.id); Story.Abort(); }
            spoke++;
            yield return null;
        }

        static int Heard(int k) => Story.Flags.Count(f => f.StartsWith("news" + k + "_"));

        // ---- where a box ends
        /// <summary>Every text that lies in the maps, and what the town has to say: a box may end in the middle of a sentence only when that sentence is longer than a box.</summary>
        static (int texts, int boxes, int cut, string first) BoxesEnd(int view)
        {
            var all = new List<string>();
            foreach (var m in Resources.LoadAll<TextAsset>("Maps"))
                foreach (System.Text.RegularExpressions.Match x in System.Text.RegularExpressions.Regex.Matches(m.text, "\"(?:text|say)\": ?\"((?:[^\"\\\\]|\\\\.)*)\""))
                    foreach (var half in x.Groups[1].Value.Replace("\\n", "\n").Replace("\\\"", "\"").Split(new[] { "~~" }, System.StringSplitOptions.None)) all.Add(half);
            foreach (var w in Story.NewsWords.Values) { all.Add(w.five); all.Add(w.ten); }
            int boxes = 0, cut = 0; string first = "";
            foreach (var text in all)
                foreach (var part in text.Split('^'))
                {
                    var b = DialogueBox.Boxes(part, view);
                    boxes += b.Count;
                    for (int k = 0; k + 1 < b.Count; k++)
                    {
                        string s = b[k].TrimEnd('\'', '"', ')', ' ');
                        if (s.EndsWith(".") || s.EndsWith("!") || s.EndsWith("?")) continue;
                        // (cut: then the sentence it stands in has to be too long for a box of its own)
                        if (DialogueBox.Boxes(b[k] + " " + b[k + 1].Split('.')[0] + ".", view).Count > 1 && b[k].Count(c => c == '.') == 0) continue;
                        cut++; if (first == "") first = b[k];
                    }
                }
            return (all.Count, boxes, cut, first);
        }

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            foreach (int view in new[] { 320, 400 })
            {
                var (texts, boxes, cut, first) = BoxesEnd(view);
                Check($"{texts} texts of the maps and the town in {boxes} boxes, {view} wide: {cut} end in the middle of a sentence that would have gone into one {first}", texts > 400 && cut == 0);
            }
            void Log(string msg, string trace, LogType type) { if (type == LogType.Exception || type == LogType.Error) errors++; }
            errors = spoke = 0; stuck.Clear();
            Application.logMessageReceived += Log;
            DialogueBox.AutoAdvance = 0.05f;
            Story.DreamsQuiet = true;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            foreach (var f in new[] { "prequel", "prequel_done", "key", "braziers", "item_oil", "kesh_sold" }) Story.Set(f);
            Check($"in the first chapter there is no news ({Story.News}), and the oracle sees what she always saw", Story.News == 0 && Story.UmmiSees(0) == null);
            for (int k = 1; k <= 2; k++)
            {
                foreach (var f in k == 1 ? new[] { "chapter_done", "ch2", "item_hillkey" } : new[] { "item_horn", "chapter2_done", "ch3", "sea_awake" }) Story.Set(f);
                foreach (var map in Town)
                {
                    yield return SeaTest.Enter(map, null);
                    foreach (var n in Npc.All.ToArray()) if (n && n.talk != null && n.layer == WorldLayer.Dream) yield return Talk(map, n);
                }
                var not = Story.NewsWords.Keys.Where(x => !Story.Has("news" + k + "_" + x)).ToArray();
                Check($"after the {(k == 1 ? "five" : "ten")} more minutes {Heard(k)} of {Story.NewsWords.Count} in the town's dream have something to say about it (not: {(not.Length == 0 ? "none" : string.Join(", ", not))})", not.Length == 0);
                int had = Heard(k);
                yield return SeaTest.Enter("lowtown_in", null);
                foreach (var n in Npc.All.ToArray()) if (n && n.talk != null && n.layer == WorldLayer.Dream) yield return Talk("lowtown_in", n);
                Check($"and each of them once ({had}, then {Heard(k)})", Heard(k) == had);
            }
            Check($"{spoke} speeches, {errors} errors (never finished: {(stuck.Count == 0 ? "none" : string.Join(", ", stuck))})", spoke > 60 && errors == 0 && stuck.Count == 0);

            // ---- the oracle
            {
                var seen = new List<string>(); string at = "";
                void Sees(string where, string has, params string[] not)
                {
                    for (int a = 0; a < 2; a++)
                    {
                        string s = string.Join(" / ", Story.UmmiSees(a) ?? new[] { "nothing" });
                        if (a == 0 && (!s.Contains(has) || not.Any(x => s.Contains(x)))) at += where + ": " + s + "  ";
                        seen.Add(s);
                    }
                }
                foreach (var f in new[] { "item_hillkey", "item_horn", "chapter2_done", "ch3", "sea_awake" }) Story.Clear(f);
                Sees("no key", "High Priest", "harbour"); Story.Set("item_hillkey");
                Sees("the hill", "Hill of Sleepers", "High Priest", "harbour"); Story.Set("item_horn");
                Sees("the horn", "ziggurat", "Hill of Sleepers"); foreach (var f in new[] { "chapter2_done", "ch3", "sea_awake" }) Story.Set(f);
                Sees("the sea", "fish stairs", "ziggurat", "Hill of Sleepers"); Story.Set("on_harbour_fire");
                Sees("the ship", "ship", "fish stairs"); Story.Set("item_anchor");
                Sees("the anchor", "stays where it is put", "ship");
                Check($"the oracle sees another thing at each of six turns of the story ({seen.Distinct().Count()} different things in {seen.Count}); wrong: {(at == "" ? "none" : at)}", at == "" && seen.Distinct().Count() >= 9 && !seen.Contains("nothing"));
            }
            // ---- two messages that get there
            {
                Npc Who(string id) { foreach (var n in Npc.All) if (n && n.id == id) return n; return null; }
                Story.SetCount("gran", 1); Story.SetCount("watch_b", 2);
                yield return SeaTest.Enter("ashkel", null);
                foreach (var id in new[] { "square_0", "square_1", "square_2" }) { var b = Map.Current.Find(id); if (b && !b.lit) b.Ignite(); }
                var dur = Who("dur_child");
                if (dur) { yield return Talk("ashkel", dur); yield return Talk("ashkel", dur); yield return Talk("ashkel", dur); yield return Talk("ashkel", dur); }
                Check($"Dur, age six, hears that the day watch held the watch house ({Story.Has("watch_told")})", dur && Story.Has("watch_told"));
                Check($"Dur, age six, hears that there is nothing in the dark ({Story.Has("dur_told")}), and is brave ever after ({Story.Count("dur_brave")})", dur && Story.Has("dur_told") && Story.Count("dur_brave") > 0);
                Story.SetCount("granny", 2);
                yield return SeaTest.Enter("lowtown", null);
                var hesha = Who("hesha_self");
                if (hesha) { yield return Talk("lowtown", hesha); yield return Talk("lowtown", hesha); }
                Check($"Hesha hears what her grandmother thinks of the oven ({Story.Has("oven_told")})", hesha && Story.Has("oven_told"));
                yield return SeaTest.Enter("lowtown_in", null);
                var old = Who("sister_a_self"); var young = Who("sister_b_self");
                if (old && young) { yield return Talk("lowtown_in", old); yield return Talk("lowtown_in", young); yield return Talk("lowtown_in", old); yield return Talk("lowtown_in", old); yield return Talk("lowtown_in", young); yield return Talk("lowtown_in", old); yield return Talk("lowtown_in", young); }
                Check($"two sisters have each told the other something ({Story.Has("sister_said")}, {Story.Has("sisters_heard")})", old && young && Story.Has("sisters_heard"));
                Check("...and there is a cushion on the stool between them", Map.Current.props.Exists(p => p && p.data != null && p.data.s == "in_stool_line" && p.data.id == "say") && Story.Stool("").Contains("crooked"));
                foreach (var f in new[] { "item_sprung", "vell_master", "vell_trust", "tk_steam", "wound_tock_bellows" }) Story.Set(f);
                yield return SeaTest.Enter("vell_in", null);
                var bit = Who("vell_bit");
                bool there = bit;
                if (bit) yield return Talk("vell_in", bit);
                yield return SeaTest.Enter("tock_in", null);
                var smith = Who("tock_bellows");
                if (smith) yield return Talk("tock_in", smith);
                Check($"the keywright hears that the key is adequate ({Story.Has("vell_adequate")}), and the smith that the rivets are on time ({Story.Has("tock_ontime")}); {errors} errors", there && smith && Story.Has("vell_adequate") && Story.Has("tock_ontime") && errors == 0);
            }

            // ---- and that the Prompt is in
            {
                Npc Who(string id) { foreach (var n in Npc.All) if (n && n.id == id) return n; return null; }
                foreach (var f in new[] { "item_anchor", "pr_stamped", "pr_told" }) Story.Clear(f);
                Story.SetCount("pr_master", 0); Story.Set("fire_seen");
                yield return SeaTest.Enter("harbour", null);
                var nabu = Who("nabu_self"); int c0 = Player.I.coins;
                if (nabu) yield return Talk("harbour", nabu);
                Check($"the harbour master, not told anything, stamps nothing ({Story.Has("pr_stamped")})", nabu && !Story.Has("pr_stamped") && Player.I.coins == c0);
                Story.SetCount("pr_master", 1);
                if (nabu) { yield return Talk("harbour", nabu); yield return Talk("harbour", nabu); }
                Check($"told that she is in, by a man who has it from her master, he brings the stamp down ({Story.Has("pr_stamped")}) and pays the sea's forty shekels back, once ({c0} -> {Player.I.coins})", Story.Has("pr_stamped") && Player.I.coins == c0 + 40);
                yield return SeaTest.Enter("harbour_in", null);
                string model = "", board = "", was = "";
                foreach (var pr in Map.Current.props)
                    if (pr && pr.data != null && !string.IsNullOrEmpty(pr.data.text))
                    {
                        if (pr.data.s == "in_harbour_model") model = pr.sr.sprite.texture.name;
                        if (pr.data.text.Contains("DUE TONIGHT")) { was = pr.data.text; board = Story.OnceStamped(pr.data.s, pr.data.text); }
                    }
                Check($"the sixth ship is on her peg ({model}), and the board says so", model == "in_harbour_model_6" && was != "" && board.Contains("THE PROMPT. IN.") && !board.Contains("TONIGHT") && board.Split('{').Length == board.Split('}').Length);
                yield return SeaTest.Enter("prompt", null);
                var master = Who("pr_master_self");
                if (master) yield return Talk("prompt", master);
                Check($"and her master hears that he was not late ({Story.Has("pr_told")}); {errors} errors", master && Story.Has("pr_told") && errors == 0);
            }
            Application.logMessageReceived -= Log;
            t.Note(bad == 0 ? "news: all ok" : $"NEWS FAILED: {bad}");
        }
    }
}
