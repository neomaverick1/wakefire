// The clock three peoples built and none of them wound (World/TownClock.cs has how it is got to go).
// Each of them was waiting for the one before: the hooded people told it the next hour when it had struck the last; the wind-up people wound it when it had been told; the stone
// people struck it when they heard it tick. One night somebody was a moment late.
// It is what the god is asked about in the end: he wanted five minutes, and there was nobody in the city to count them.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public partial class Story
    {
        static readonly string[] HourNames = { "", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve" };

        bool ClockProp(Prop pr)
        {
            if (pr.Kind != "look" || pr.data == null || pr.data.id == null || !pr.data.id.StartsWith("ck_")) return false;
            Run(pr.data.id == "ck_door" ? ClockDoor() : ClockLooked());
            return true;
        }

        IEnumerator ClockLooked()
        {
            if (Dream.I.IsDreamAt(Player.I.pos))
            {
                yield return Narrate("In the dream it has never stopped. There is a light behind its face, and the long gold weight goes from side to side like somebody thinking.^Its hand stands at {g}nine{/}. It looks very sure.");
                yield break;
            }
            if (Has("ck_goes"))
            {
                yield return Narrate(Sky.Day ? "It says a little past nine, in broad daylight.^It doesn't say nine of what. It seems to think that is your business."
                                             : "It says a little past nine.^It is the only thing in Ashkel that is getting any later.");
                yield break;
            }
            if (Has("ck_going")) { yield return Narrate("It ticks. It ticks very well. The hand stays where it is, as if it were waiting to be allowed.^{g}THEN IT IS STRUCK.{/} A chain runs down the corner of it and into the ground, and comes up under a slab with two hollows in it."); yield break; }
            if (Has("ck_told")) { yield return Narrate("The hand stands at nine. Nothing else about it has moved.^{g}THEN IT IS WOUND.{/} There is a key in its side as long as your arm."); yield break; }
            int n = Bump("ck_look");
            if (n == 0) yield return Narrate("A clock, as tall as a house, in the middle of the square. You walk round it every night.^You have never once seen it go. "
                                             + (Has("ck_hours") ? "Its one hand is pointing at you." : "Its one hand hangs straight down, like a hand."));
            else if (n == 1) yield return Narrate("There is writing round its foot. Along the front, small and neat: {t}THE HOURS IN THIS CLOCK ARE CORRECT.{/}^Down one side, punched in, with square corners: {t}NOTHING WRONG WITH THE WORKS.{/}| "
                                                + "And up the other, scratched, with something like a claw: {t}WE WERE NOT TOLD IT WAS TIME.{/}");
            else if (n % 2 == 0) yield return Narrate("On its step, worn nearly flat: {g}FIRST IT IS TOLD. THEN IT IS WOUND. THEN IT IS STRUCK.{/}^And under that, three times over, in three different hands: {t}NOT BY US.{/}");
            else if (Has("ck_hours")) yield return Narrate("The hand points at you. You move. It points at you.^It wants to be told the hour, and it has found a watchman. You call the hour every night of your life. It has only got to be the right one.");
            else yield return Narrate("There is a door in its foot, about as high as your knee. There is a key in its side. There is a slab in front of it with two hollows.^Somebody went to a great deal of trouble to need three people.");
        }

        IEnumerator ClockDoor()
        {
            if (Has("ck_hours")) { yield return Narrate("Twelve small bells on twelve hooks, in order, and not a speck of dust.^{g}The ninth{/} is still moving, a very little."); yield break; }
            if (!Has("vell_master"))
            {
                yield return Narrate(Count("vell_nook") > 0 ? "A door about as high as your knee, painted the colour of plums. You have seen that gold mark before, under the wall.^It is locked. It is locked extremely politely."
                                                     : "A door about as high as your knee, painted the colour of plums, with a small gold mark on it.^It is locked. You have walked past it every night for years, and taken it for a cupboard.");
                yield break;
            }
            Sfx.Play("unlock", 0.8f, 0.02f);
            yield return Wait(0.35f);
            Set("ck_hours");
            var d = Map.Current.Find("ck_door"); if (d) d.SetSprite("ck_door_1", d.data.px, d.data.py);
            Sfx.Play("vell_chime", 0.9f, 0f);
            yield return Narrate("The master key goes in as if it had been expected.^Behind the door are twelve small bells on twelve hooks, in order. Somebody has been here to dust them, every night, and has never said so to anybody. {g}The ninth{/} is still moving, a very little.");
            Sfx.Play("ck_click", 0.9f, 0f);
            yield return Wait(0.3f);
            yield return Narrate("Something over your head goes {t}click{/}. The hand comes up off its six, shivers, and goes round until it is pointing straight at you.");
        }

        /// <summary>He stands on one of the twelve stones and calls the hour, as he does every night.</summary>
        public IEnumerator ClockCalled(int k)
        {
            if (k < 1 || k > 12) yield break;
            yield return AzarSays($"{HourNames[k]}, and all's well!");
            if (k != TownClock.Right)
            {
                Sfx.Play("ck_hour_" + (k - 1), 0.8f, 0f);
                yield return Wait(0.45f);
                int n = Bump("ck_wrong"); string name = HourNames[k].ToLowerInvariant();
                yield return Narrate(n == 0 ? $"One small bell rings, politely, and stops.^It isn't {name}. The hand waits a moment, so as not to be rude, and goes back to looking at you."
                                   : n == 1 ? $"It isn't {name} either.^Behind the small door eleven bells say nothing, in order."
                                            : $"Not {name}.^There is a clock in the {{g}}dream{{/}} as well, and that one has never stopped. It might be worth asking what it says.");
                yield break;
            }
            for (int i = 0; i < 9; i++) { Sfx.Play("ck_hour_" + i, 0.75f, 0f); yield return Wait(i == 8 ? 0.7f : 0.14f); }
            Set("ck_told");
            if (TownClock.I) TownClock.I.Tell();
            yield return Narrate("Nine bells, one after the other, and after the ninth a small, pleased silence.^The hand stands at nine as if it had never stood anywhere else.");
            yield return AzarSays("Nothing's well.| But it's nine.");
        }

        public IEnumerator ClockUntold()
        {
            yield return Wait(0.3f);
            yield return Narrate("Three turns. It holds them for as long as you can hold your breath, and then lets go of them all at once.^It doesn't know what hour to start from.");
        }

        public IEnumerator ClockWound()
        {
            yield return Wait(0.8f);
            yield return Narrate(Has("item_sprung")
                ? "The weight comes loose, and swings: a hand to the left, a hand to the right, a bit less every time.^It wants a push. Not a push from you. A push that {g}gives back what it gets{/}."
                : "The weight comes loose, and swings: a hand to the left, a hand to the right, a bit less every time.^It wants a push. You give it one. It isn't the sort it wants.");
        }

        public IEnumerator ClockStopped()
        {
            yield return Narrate("The weight comes up against your shield, and hangs there, and has to be let go again.^A shield only stops things. This wants one that {g}pushes back{/}.");
        }

        public IEnumerator ClockGoing()
        {
            yield return Wait(0.9f);
            yield return Narrate("The shield sends it back, and it comes again, harder, and the shield sends it back. After the third time it doesn't need you.^{t}TICK,{/} says the clock, a long way up. It sounds surprised.");
        }

        public IEnumerator ClockTooLight()
        {
            yield return Narrate("You stand in the two hollows. Nothing happens.^They were worn by somebody a good deal heavier than you. About as heavy, say, as a {g}gargoyle{/}.");
        }

        public IEnumerator ClockStruckTooSoon()
        {
            yield return Wait(0.9f);
            yield return Narrate(!Has("ck_told") ? "The hammer comes down. It is a fine loud noise, and it doesn't mean anything.^Nobody has told the clock what hour it is striking."
                               : !Has("on_ck_wind") ? "The hammer comes down. A very good nine, for one stroke of it, and then nothing takes it any further.^Nobody has wound it."
                                                    : "The hammer comes down. Inside the clock something nearly goes.^The weight is only swinging. It isn't ticking.");
        }

        // ------------------------------------------------------------------------------ the three of them, in one place
        IEnumerator Walks(Npc n, Vector2 to, float speed)
        {
            n.facing = to.x < n.pos.x ? Facing.Left : Facing.Right;
            n.anim.Play("walk", n.facing, true);
            while (n && Vector2.Distance(n.pos, to) > 0.05f) { n.pos = Vector2.MoveTowards(n.pos, to, speed * Time.deltaTime); yield return null; }
            if (n) n.Settle("idle");
        }

        IEnumerator Lands(Npc n, float high)
        {
            Sfx.Play("rook_wings", 0.9f, 0f);
            n.anim.Play("idle", Facing.Down, true);
            for (float t = 0; t < 1f; t += Time.deltaTime / 0.9f) { n.lift = Mathf.Lerp(high + 8f, high, t * t); yield return null; }
            n.lift = high;
            Sfx.Play("rook_land", 1f, 0f); PixelView.I.Shake(2, 0.2f);
        }

        IEnumerator ClockLine(Npc n, string name, string text)
        {
            n.anim.Play("talk", n.facing, true);
            yield return Say(name, text, n.voice);
            if (n) n.Settle("idle");
        }

        static Npc ClockGuest(string id, Vector2 at, string sheet, string voice)
        {
            var n = Npc.Create(id, at, sheet, "idle", WorldLayer.Waking, Facing.Down, false);
            n.voice = voice; n.snore = null; n.turnsToTalk = false;
            return n;
        }

        public IEnumerator ClockStruck(TownClock c)
        {
            var p = Player.I; var foot = c.Foot;
            Set("ck_goes"); Clear("ck_look");
            p.Face(Facing.Up);
            p.SetState(Player.State.Cutscene, "idle");
            c.Light();
            Music.Duck(0.25f, 9f);
            yield return Wait(1.3f);
            yield return Narrate("The first stroke of nine goes out over the roofs, and under the wall, and down the cliff.^A long way below you, and a long way above you, a great many people stop what they are doing, to listen.");
            c.Strike(false); Sky.Ensure(); Sky.StormHour = true; Sky.I.ease = 0.8f;
            yield return Wait(1.1f);
            yield return CamTo(foot + new Vector2(0, 3.4f), 0.8f);
            var fin = ClockGuest("rook_ck_finial", foot + new Vector2(0, -0.06f), "rook_herald", "rook");
            fin.lift = 20f; fin.orderBias = 8;
            foreach (var sr in fin.GetComponentsInChildren<SpriteRenderer>()) if (sr != fin.anim.sr) Destroy(sr.gameObject);
            yield return Lands(fin, 7.35f);
            c.Strike(false);
            yield return Narrate((Has("sky_rain") ? "It is raining already. Nobody had to ring for it." : "It begins to rain. Nobody rang for it.") + "^Something with wings comes down on top of the clock, and the clock doesn't mind. There is a place for it there.");
            yield return CamTo(foot + new Vector2(0, 1.2f), 0.8f);
            c.Strike(false);
            var ten = ClockGuest("vell_ck_tenor", foot + new Vector2(-9.0f, 0.5f), "vell_bell", "vell_old");
            var quart = ClockGuest("tock_ck_quarter", foot + new Vector2(9.0f, 0.5f), "tock_clerk", "tock");
            bool there = false;
            IEnumerator Both(Npc n, Vector2 to, float s) { yield return Walks(n, to, s); there = true; }
            StartCoroutine(Both(ten, foot + new Vector2(-2.9f, 0.5f), 2.1f));
            yield return Walks(quart, foot + new Vector2(2.9f, 0.5f), 2.1f);
            for (float w = 0; !there && w < 4f; w += Time.deltaTime) yield return null;
            yield return ClockLine(ten, "Tenor", "Who has told it?| Somebody has told it the hour. One heard it from the Loft. It was said quite loudly.");
            yield return ClockLine(quart, "Mr. Quarter-To", "Who's WOUND it? It can't be wound. I've got it down here as not wound. I've had it down as not wound for forty nights!");
            yield return ClockLine(fin, "Finial", "It's been STRUCK. Did you hear it? I felt that in all nine.");
            yield return Wait(0.5f);
            yield return Narrate("They have seen each other.^Nobody says anything. It is a different sort of silence from the ones each of them is used to.");
            yield return ClockLine(quart, "Mr. Quarter-To", "...We were waiting for it to be told. You can't wind a thing that hasn't been told. You don't know how much.");
            yield return ClockLine(ten, "Tenor", "We were waiting for it to be struck. One does not tell the next hour until they have finished with the last.");
            yield return ClockLine(fin, "Finial", "We were waiting for it to tick. We hear it tick, we hit it. That's the whole of the job.");
            yield return Wait(0.6f);
            yield return Narrate("There is a pause. It is about forty nights long.");
            yield return ClockLine(quart, "Mr. Quarter-To", "Then it was nobody's fault.| I haven't got a column for that.");
            yield return AzarSays("I only wanted to know what time it is.");
            yield return CamTo(foot + new Vector2(0, 3.4f), 0.9f);
            Sfx.Play("ck_tick", 1f, 0f);
            yield return Wait(0.9f);
            Sfx.Play("ck_tick", 1f, 0f);
            yield return Wait(0.7f);
            yield return ClockLine(ten, "Tenor", "It is one minute past nine.");
            yield return ClockLine(quart, "Mr. Quarter-To", "One minute past. I make it the same.");
            yield return ClockLine(fin, "Finial", "I make it wet.");
            // (the tunes of the three homes, which are a minute long each, and were one tune all the time)
            Music.Play("clock", false, true, Map.Current ? Map.Current.data.music : null);
            yield return Narrate("It is the first minute in forty nights that anybody in Ashkel has agreed on.^Tenor is humming. So is Mr. Quarter-To. So, a good deal lower, is Finial. Each of them is humming what they always hum.^It is one song. Nobody had ever told them.");
            // and somebody else has heard it as well
            yield return CamTo(foot + new Vector2(0, 9.5f), 1.4f);
            PixelView.I.Shake(2, 1.3f);
            Sfx.Play("god_rumble");
            yield return Wait(0.9f);
            yield return Say("Ninhal", Has("chapter2_done") ? "...that was never...| ten...| minutes..." : "...that was never...| five...| minutes...", "god");
            yield return Wait(0.4f);
            yield return CamTo(foot + new Vector2(0, 1.2f), 1.2f);
            yield return ClockLine(quart, "Mr. Quarter-To", "He's right, you know. It was one.| I'll let him know. In writing.");
            yield return ClockLine(ten, "Tenor", "The watchman ought to have something. From all of us.");
            yield return Narrate("They go into a huddle, which is a thing none of them has ever been in. They have to agree on something.^It takes them the whole of the second minute.");
            yield return CamBack(0.6f);
            yield return GiveItem("vessel");
            p.SetState(Player.State.Cutscene, "idle");
            yield return ClockLine(fin, "Finial", "Same again tomorrow?");
            yield return ClockLine(ten, "Tenor", "If there is one.");
            yield return ClockLine(quart, "Mr. Quarter-To", "I'll put it down as a maybe.");
            // each of them goes home the way they came
            Sky.StormHour = false; Sky.I.ease = 1.6f;
            Sfx.Play("rook_wings", 0.9f, 0f);
            StartCoroutine(Walks(ten, foot + new Vector2(-10.5f, 0.5f), 2.9f));
            StartCoroutine(Walks(quart, foot + new Vector2(10.5f, 0.5f), 2.9f));
            for (float t = 0; t < 1f; t += Time.deltaTime / 1.1f) { if (fin) fin.lift = Mathf.Lerp(7.35f, 20f, t * t); yield return null; }
            if (fin) { Npc.All.Remove(fin); Destroy(fin.gameObject); }
            yield return Wait(1.6f);
            foreach (var n in new[] { ten, quart }) if (n) { Npc.All.Remove(n); Destroy(n.gameObject); }
            yield return Narrate("The clock goes on.^After a while you notice that you are breathing in step with it.");
            p.SetState(Player.State.Free, "idle");
            if (Game.I && Game.I.CurrentMap != null) Save.Write(Game.I.CurrentMap, Game.I.CurrentSpawn);
        }

        // ------------------------------------------------------------------------------ and up on the ziggurat
        /// <summary>Somebody is counting his minutes now, and it has got into his sleep.</summary>
        IEnumerator GodCounts()
        {
            yield return Narrate("His lips are moving. You bend as close as you dare.");
            yield return Say("Ninhal", "...one...", "god");
            yield return Wait(1.1f);
            yield return Say("Ninhal", "...one...", "god");
            yield return Narrate("He has started to count them.^He keeps losing his place.");
        }

        // ------------------------------------------------------------------------------ and everybody in town who hears it in his sleep, once
        static readonly Dictionary<string, string> ClockWords = new Dictionary<string, string>
        {
            ["urbau"] = "Nine? So that is how long I have been counting.| ...No. That can't be right. I had got as far as forty.",
            ["granny"] = "Is that a clock? About time.| I have been waiting to say that since I was married.",
            ["alewife"] = "Past nine? I shut at nine.| I have never been so open in my life.",
            ["drinker_b"] = "There's a ticking.| I thought it was me. I've been expecting something to start.",
            ["potboy"] = "It went BONG, and I dropped one. In my SLEEP.| She'll still count it.",
            ["clerk"] = "A clock. In working order. On a public square.| There will be a form for that.",
            ["oldfisher"] = "Tide's late.| I couldn't have told you that yesterday.",
            ["watch_a"] = "Nine? You called it? By yourself?| ...I'd have called it. I was going to. I was resting my voice.",
            ["watch_b"] = "If it's gone nine, my watch is over.| Wake me when somebody comes to take it.",
            ["wife"] = "I dreamed of a bell, and for once it was not the door.",
            ["lampseller"] = "A light behind its face! All night!| Who is paying for the OIL?",
            ["servant"] = "Gone nine. The master takes his milk at nine.| Forty nights of milk.",
            ["prisoner"] = "I'd been keeping count on the wall. In scratches.| That thing has put me out of work.",
            ["landlady"] = "That'll be the one on the square. You can hear it down here when the wind is right.| When it stopped it still owed me for three jars. I have not forgotten.",
            ["teller"] = "I've steered by stars, and I've steered by smells.| I never had one that came out and TOLD you.",
        };

        /// <summary>Somebody has heard it, and has something to say about that before anything else: once.</summary>
        bool ClockHeard(string key, out string word)
        {
            word = null;
            if (!Has("ck_goes") || Has("ck_word_" + key) || !ClockWords.TryGetValue(key, out word)) return false;
            Set("ck_word_" + key);
            return true;
        }

        // ------------------------------------------------------------------------------ and now and then, afterwards, one of them
        /// <summary>It goes: on some nights somebody has come to hear it.</summary>
        public void ClockVisitor(Map m)
        {
            if (!TownClock.I || !Has("ck_goes")) return;
            int k = Bump("ck_visits") % 4; if (k == 0) return;
            var foot = TownClock.I.Foot;
            if (k == 1)
            {
                var n = ClockGuest("vell_ck_tenor", foot + new Vector2(-2.9f, 0.5f), "vell_bell", "vell_old");
                n.facing = Facing.Right; n.Settle("idle");                      // (each of them looks at the clock)
                n.talk = () => ClockSays(n, "Tenor", "ck_say_ten",
                    "One hears it quite well from the Loft. One hears it better from here.| Do not tell Treble.",
                    "It is loud. I have thought about it, and I have decided that it is the right sort of loud.",
                    "It was I who dusted them, you know. The bells. Nobody asked me to. One does not like to think of them waiting, and dusty.",
                    "What we hum is the top of something, it turns out.| One had always thought it left a good deal of room.");
            }
            else if (k == 2)
            {
                var n = ClockGuest("tock_ck_quarter", foot + new Vector2(2.9f, 0.5f), "tock_clerk", "tock");
                n.facing = Facing.Left; n.Settle("idle");
                n.talk = () => ClockSays(n, "Mr. Quarter-To", "ck_say_quart",
                    Has("chapter2_done") ? "He asked for five. Then he asked for ten more. I've started a page for him." : "He asked for five minutes. I've started a page for him. It's a long page. I've had to rule more lines.",
                    "Forty nights, and then the minutes since. I've put the nights under SUNDRIES.",
                    "I made a new column. NOBODY'S FAULT. It's filled up remarkably.",
                    "Turns out we've had the middle of a song, all these years. I've put the rest of it down as RETURNED.");
            }
            else
            {
                var n = ClockGuest("rook_ck_finial", foot + new Vector2(0, -0.06f), "rook_herald", "rook");
                n.lift = 7.35f; n.orderBias = 8;
                foreach (var sr in n.GetComponentsInChildren<SpriteRenderer>()) if (sr != n.anim.sr) Destroy(sr.gameObject);
            }
        }

        IEnumerator ClockSays(Npc n, string name, string key, params string[] lines)
        {
            int k = Bump(key) % lines.Length;
            yield return ClockLine(n, name, lines[k]);
        }
    }
}
