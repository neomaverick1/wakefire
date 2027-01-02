// WF_TEST=clock: the clock on the Lower Town's square, from the first look at it to the three of them going home, done with the controls: the small door shut and then open, the hand
// that follows him round, the hour called wrong, asked of the dream, and called right; the key before its time and after it; the weight against a plain shield and against one with a
// spring in it; the slab under a man and under a man of stone; the hammer before its time and after it; what comes of it; and that it all still stands when he comes back.
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public static class ClockTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["clock"] = Run;

        static void Set(Vector2 at, Facing f)
        {
            var p = Player.I;
            p.DropRail();
            p.pos = at; p.transform.position = new Vector3(at.x, at.y, 0);
            PixelView.I.SnapTo(at);
            p.Face(f);
            p.SetState(Player.State.Free, "idle");
        }

        static IEnumerator Out(float atMost = 90f)
        {
            float w = 0;
            while (Story.I.Running && w < atMost)
            {
                w += Time.unscaledDeltaTime;
                Controls.FakePress = DialogueBox.I && DialogueBox.I.Busy ? Controls.Interact : null;
                yield return null;
            }
            Controls.FakePress = null;
            if (Story.I.Running) Story.Abort();
            yield return null; yield return null;
        }

        static IEnumerator Press(float wait = 0.25f)
        {
            Controls.FakePress = Controls.Interact; yield return null; Controls.FakePress = null;
            yield return new WaitForSeconds(wait);
        }

        static IEnumerator Turns(int n) { for (int i = 0; i < n; i++) yield return Press(0.3f); }

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            int errors = 0;
            void Heard(string msg, string trace, LogType type) { if (type == LogType.Exception || type == LogType.Error) errors++; }
            Application.logMessageReceived += Heard;
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            foreach (var f in new[] { "vell_master", "item_sprung", "item_patience" }) Story.Clear(f);
            Story.Set("item_shield"); Story.Set("item_wakefire"); Story.I.ApplyItems();
            var p = Player.I;
            yield return SeaTest.Enter("lowtown", null);
            Dream.I.SetInstant(false);
            var c = TownClock.I;
            Check("it stands on the square", c);
            if (!c) { t.Note("CLOCK: 1 WRONG"); yield break; }
            var at = c.Foot; Vector2 front = at + new Vector2(0, -0.75f), left = at + new Vector2(-1.0f, -0.7f), right = at + new Vector2(1.0f, -0.85f);

            // ------------------------------------------------ looked at, and its small door
            Set(front, Facing.Up); yield return null; yield return null;
            Check($"the button looks at it: {p.Action}", p.Action == Player.Act.Look);
            yield return t.Shot("clock_stands", 0.2f);
            yield return Press(); Check("and it has something to say", DialogueBox.I && DialogueBox.I.Busy); yield return Out();
            Check($"its hand hangs straight down: {c.Hour}", c.Hour == 6);
            Set(at + new Vector2(-3.2f, -0.2f), Facing.Right); yield return new WaitForSeconds(0.9f);
            Check($"and does not care where he is: {c.Hour}", c.Hour == 6);
            Set(left, Facing.Up); yield return null; yield return null;
            yield return Press(); yield return Out();
            Check("without the master key the small door stays shut", !Story.Has("ck_hours"));
            Story.Set("vell_master");
            Set(left, Facing.Up); yield return null; yield return null;
            yield return Press(); yield return Out();
            Check("with it, it opens", Story.Has("ck_hours"));
            {
                int was = Story.Count("ck_look"); Story.SetCount("ck_look", 0); string first = ""; DialogueBox.Spoken = s => first += s;
                Set(front, Facing.Up); yield return null; yield return null; yield return Press(); yield return Out(); DialogueBox.Spoken = null; Story.SetCount("ck_look", Mathf.Max(1, was));
                Check($"looked at for the first time with its door open, it points at him: {first}", first.Contains("pointing at you") && !first.Contains("straight down"));
            }

            // ------------------------------------------------ told
            int follows = 0;
            foreach (int k in new[] { 3, 5, 8, 10 })
            {
                Set(c.StoneAt(k), Facing.Down); yield return new WaitForSeconds(1.0f);
                if (c.Hour == k) follows++; else t.Note($"     on the {k} it points at {c.Hour}");
            }
            Check($"the hand follows him round: {follows} of 4", follows == 4);
            Set(c.StoneAt(4), Facing.Down); yield return new WaitForSeconds(0.9f);
            Check($"on a stone the button calls: {p.Action}", p.Action == Player.Act.Talk);
            yield return t.Shot("clock_four", 0.1f);
            yield return Press(); yield return Out();
            Check("four is not the hour", !Story.Has("ck_told"));
            Set(front, Facing.Up); Dream.I.SetInstant(true); yield return new WaitForSeconds(0.4f);
            yield return t.Shot("clock_dream", 0.2f);
            yield return Press(0.3f); string said = DialogueBox.I && DialogueBox.I.Busy ? "said" : "nothing"; yield return Out();
            Check($"in the dream it goes, and says so: {said}", said == "said");
            Dream.I.SetInstant(false); yield return new WaitForSeconds(0.3f);

            // (wound before it is told: it lets go again)
            Set(right, Facing.Up); yield return null; yield return null;
            Check($"the key wants turning: {p.Action}", p.Action == Player.Act.Turn);
            yield return Turns(3); yield return new WaitForSeconds(0.5f); yield return Out();
            Check("wound before it has been told, it lets go of it", !Story.Has("on_ck_wind"));
            yield return new WaitForSeconds(2.8f);

            Set(c.StoneAt(9), Facing.Down); yield return new WaitForSeconds(0.9f);
            yield return Press(); yield return Out();
            Check($"nine is the hour: the hand stands at {c.Hour}", Story.Has("ck_told") && c.Hour == 9);
            Set(c.StoneAt(3), Facing.Down); yield return new WaitForSeconds(0.9f);
            Check($"and stays there: {c.Hour}", c.Hour == 9 && p.Action != Player.Act.Talk);

            // ------------------------------------------------ the hammer before its time, and the slab under a man
            Set(c.StoneAt(6), Facing.Down); yield return new WaitForSeconds(1.3f); yield return Out();
            Check("a man is too light for the slab", Story.Has("ck_too_light") && !c.Down);
            Story.Set("item_patience");
            Set(c.StoneAt(6), Facing.Down); yield return new WaitForSeconds(3.2f);
            Check($"a man of stone is not: {p.Patient}", c.Down);
            Controls.Fake = Vector2.down; yield return new WaitForSeconds(0.3f); Controls.Fake = Vector2.zero; yield return new WaitForSeconds(1.2f); yield return Out();
            Check("struck before its time, it is only a noise", !Story.Has("ck_goes") && !c.Down);

            // ------------------------------------------------ wound
            Set(right, Facing.Up); yield return null; yield return null;
            yield return Turns(3); yield return new WaitForSeconds(1.0f); yield return Out();
            Check("three turns, and this time it holds them", Story.Has("on_ck_wind"));
            Set(at + new Vector2(0, -0.8f), Facing.Up); yield return null; yield return null;
            Check($"in front of the weight the button is his shield: {p.Action}", p.Action == Player.Act.Guard);
            IEnumerator Guard(float s, System.Func<bool> until)
            {
                Controls.FakePress = Controls.Interact; Controls.FakeHold = Controls.Interact; yield return null; Controls.FakePress = null;
                for (float w = 0; w < s && !until(); w += Time.deltaTime) yield return null;
                Controls.FakeHold = null; yield return null;
            }
            yield return Guard(4f, () => Story.Has("ck_only_stops")); yield return Out();
            Check("a plain shield only stops it", Story.Has("ck_only_stops") && !Story.Has("ck_going"));
            Story.Set("item_sprung");
            Set(at + new Vector2(0, -0.8f), Facing.Up); yield return null; yield return null;
            bool shot = false; float began = Time.time;
            Controls.FakePress = Controls.Interact; Controls.FakeHold = Controls.Interact; yield return null; Controls.FakePress = null;
            for (float w = 0; w < 9f && !Story.Has("ck_going"); w += Time.deltaTime) { if (!shot && c.Swing > 0.7f) { shot = true; yield return t.Shot("clock_push", 0f); } yield return null; }
            Controls.FakeHold = null; yield return null;
            t.Note($"     pushed for {Time.time - began:0.0} s, swinging {c.Swing:0.00}");
            yield return new WaitForSeconds(0.3f); yield return Out();
            Check("one with a spring in it gets it going", Story.Has("ck_going"));

            // ------------------------------------------------ struck
            Set(c.StoneAt(6), Facing.Down); yield return new WaitForSeconds(3.0f);
            Check("the slab goes down again", c.Down);
            yield return t.Shot("clock_slab", 0.1f);
            Controls.Fake = Vector2.down; yield return new WaitForSeconds(0.25f); Controls.Fake = Vector2.zero;
            for (float w = 0; w < 3f && !Story.Has("ck_goes"); w += Time.deltaTime) yield return null;
            Check("and the hammer comes down on the hour", Story.Has("ck_goes"));
            string told = ""; DialogueBox.Spoken = s => told += s; float struckAt = Time.realtimeSinceStartup;
            int before = Story.Count("vessels"); bool rained = false, three = false, seen = false, face = false, turned = false;
            for (float w = 0; w < 150f && Story.I.Running; w += Time.unscaledDeltaTime)
            {
                Controls.FakePress = DialogueBox.I && DialogueBox.I.Busy ? Controls.Interact : null;
                rained |= Sky.Raining;
                int n = 0; foreach (var who in Npc.All) if (who && who.id.Contains("_ck_")) n++;
                if (n == 3 && !three) { three = true; began = Time.time; }
                if (three && Time.time - began > 4f) foreach (var who in Npc.All) if (who && who.id == "tock_ck_quarter" && who.anim.sr.flipX && who.anim.anim != "walk") turned = true;
                if (three && !seen && Time.time - began > 4.5f) { seen = true; Controls.FakePress = null; yield return t.Shot("clock_three", 0f); }
                if (three && !face && PixelView.I.focus.y > at.y + 6f) { face = true; Controls.FakePress = null; yield return t.Shot("clock_god", 0f); }
                yield return null;
            }
            Controls.FakePress = null;
            Check($"the three of them have come ({three}), in the rain ({rained})", three && rained);
            Check("and whoever stands to the right of it looks left, at it", turned);
            int left_ = 0; foreach (var who in Npc.All) if (who && who.id.Contains("_ck_")) left_++;
            Check($"and gone home again: {left_}, and the rain they came in with them: {Sky.Raining}", left_ == 0 && Sky.Raining == Story.Has("sky_rain") && !Story.I.Running);
            Check($"a flame vessel from all three: {before} and now {Story.Count("vessels")}", Story.Count("vessels") == before + 1);
            Check($"he is let go: {p.state}", p.state == Player.State.Free);
            Check($"in the first minute anybody has agreed on, three tunes are one ({Resources.Load<AudioClip>("Music/clock").length:0.0} s, heard: {Music.Heard.Contains("clock")}), and nothing cuts it short ({Music.Now}, {Time.realtimeSinceStartup - struckAt:0} s by the clock)", Music.Heard.Contains("clock") && (Music.Now == "clock" || Time.realtimeSinceStartup - struckAt > 55f));

            DialogueBox.Spoken = null;
            Check($"what is said of the rain is so (raining already: {Story.Has("sky_rain")})", told.Contains(Story.Has("sky_rain") ? "It is raining already." : "It begins to rain.") && told.Contains("comes down on top of the clock"));

            // ------------------------------------------------ and the next nights
            int who_ = 0;
            for (int i = 0; i < 4; i++)
            {
                yield return SeaTest.Enter("lowtown", null); c = TownClock.I;
                foreach (var g in Npc.All) if (g && g.id.Contains("_ck_")) { who_++; if (i == 1 || i == 2) { Set(g.pos + new Vector2(0, -0.8f), Facing.Up); yield return null; yield return null; yield return Press(); yield return Out(); } }
                if (i == 3) { Set(at + new Vector2(0, -2.2f), Facing.Up); yield return new WaitForSeconds(0.6f); yield return t.Shot("clock_goes", 0.1f); }
            }
            Check($"it still goes when he comes back, at {c.Hour}, and on three nights of four somebody has come to hear it: {who_}", c && c.Hour == 9 && who_ == 3 && c.Swing > 0.5f);
            Check($"and the town has its own tune back: {Music.Now}", Music.Now == "town");
            Set(front, Facing.Up); yield return null; yield return null;
            yield return Press(); Check("and it has something else to say", DialogueBox.I && DialogueBox.I.Busy); yield return Out();

            // ------------------------------------------------ somebody asleep in the town has heard it: once
            yield return SeaTest.Enter("lowtown_in", null);
            Npc gran = null; foreach (var who in Npc.All) if (who && who.talk != null && who.id.StartsWith("granny") && who.layer == WorldLayer.Dream) gran = who;
            bool word = false;
            if (gran)
            {
                Rooms.I.Jump(gran.pos); Set(gran.pos + new Vector2(0, -0.9f), Facing.Up); Dream.I.SetInstant(true); yield return new WaitForSeconds(0.4f);
                Story.Run(gran.talk(), gran); yield return Out(); word = Story.Has("ck_word_granny");
                Dream.I.SetInstant(false);
            }
            Check($"and the town has heard it in its sleep: {(gran ? gran.id : "nobody")}", word);

            // ------------------------------------------------ and up on the ziggurat somebody has begun to count
            foreach (var f in new[] { "bull_seen", "bull_dead", "chapter_done", "chapter2_done", "ch3" }) Story.Set(f);
            yield return SeaTest.Enter("zig_3", null); yield return new WaitForSeconds(0.5f);
            Npc nin = null; foreach (var who in Npc.All) if (who && who.id == "ninhal") nin = who;
            if (nin) { Story.Run(nin.talk(), nin); yield return Out(); }
            Check($"the god has begun to count: {Story.Count("ck_god")}", nin && Story.Count("ck_god") == 1);

            Application.logMessageReceived -= Heard;
            Check($"nothing went wrong on the way: {errors} errors", errors == 0);
            t.Note(bad == 0 ? "CLOCK OK" : $"CLOCK: {bad} WRONG");
            DialogueBox.AutoAdvance = 0;
        }
    }
}
