// The Prompt of Dilmun, wrecked on the mole of Ashkel forty nights ago, at dusk precisely: what
// her rooms say the first time, her crew where they stopped and where they think they are, the
// Best Bower and the two bitts, the night she settles, the master's sea chest, and the brow that
// has to be fetched out of a dream before anybody can go ashore.
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public partial class Story
    {
        Map promptMap;

        void SetupPrompt(Map m)
        {
            promptMap = m;
            Rooms.Entered -= PromptRoom;
            Rooms.Entered += PromptRoom;
            // the hole she was holed by: there until she settles on it
            var plug = m.Find("pr_plug");
            if (plug && !Has("dead_pr_bower")) plug.Bar(false);
            if (Rooms.I && Rooms.I.current != null) PromptRoom(Rooms.I.current);
        }

        void PromptRoom(Room r)
        {
            if (!Game.I || !Map.Current || Game.I.CurrentMap != "prompt") return;
            bool dream = Dream.I && Dream.I.Dreaming;
            if (r.id == "fore")
            {
                // made fast, the Bower is where it was left, on as much cable as it was left
                if (Has("dead_pr_bower") && !Bower.Current)
                    Bower.Lying(new Vector2(Count("pr_bower_x") / 100f, Count("pr_bower_y") / 100f), Count("pr_bower_turns"));
                if (!Has("dead_pr_bower")) return;              // (it has the foredeck, and its own music when it moves)
            }
            Music.Play(Map.Current.data.music);
            switch (r.id)
            {
                case "hold":
                    if (Bump("pr_hold_seen") == 0)
                        RunWhenFree(One(Narrate(dream
                            ? "Inside her. The hole you came in by was made by the mole of Ashkel, forty nights ago, at dusk.^Barley, in jars and in sacks, as far as the light goes. In the dream she has not shipped a drop.| "
                              + "Awake, this hold is full of the sea. Look for what would stand out of it."
                            : "Inside her, on a heap of barley that has set as hard as the bottom.^The rest of the hold is the sea.")));
                    break;
                case "after":
                    if (Bump("pr_after_seen") == 0)
                        RunWhenFree(One(Narrate(dream
                            ? "Her afterdeck, under the awning.^Awake, the sea comes over it to the knee and then to the neck. Here it is a dry evening, and she is making five knots."
                            : "Her afterdeck, what there is of it above the sea: one corner, and a hatch.")));
                    break;
                case "waist":
                    if (Bump("pr_waist_seen") == 0)
                        RunWhenFree(One(Narrate("The waist of her. Dry, with your eyes open or shut: her bow is up on the stones.^Her crew are here, where they stopped.| "
                            + "They are all facing forward. Something forward was worth looking at.")));
                    break;
                case "forehold":
                    if (!dream && !Has("pr_jars_held") && Bump("pr_forehold_seen") == 0)
                        RunWhenFree(One(Narrate("The fore hold.^Three of her great jars are out of the rack, and going from one side of her to the other with the lift of the sea.| "
                            + "A jar that size does not break. It is not going to stop for a night watchman, either.")));
                    break;
                case "tier":
                    if (Bump("pr_tier_seen") == 0)
                        RunWhenFree(One(Narrate("The cable tier, in the eyes of her: where the anchor cable lives.^It is not at home. All eighteen fathoms have gone up through the deck, and what you can see of it is as tight as a bowstring.| "
                            + "It moves, now and then. Something up there is walking about on the end of it.")));
                    break;
                case "cabin":
                    if (Bump("pr_cabin_seen") == 0)
                        RunWhenFree(One(Narrate(dream
                            ? "The master's cabin.^Everything in it is squared off to the finger: the table, the tablets on the table, the stylus beside the tablets."
                            : "The master's cabin, from the one corner of it that is still air.^Everything in it is squared off to the finger. Including, now, the sea.")));
                    break;
            }
        }

        // ------------------------------------------------------------------ her people
        bool SpawnPrompt(string who, Vector2 at)
        {
            switch (who)
            {
                // ---- the cook, and the lentils
                case "pr_cook":
                    Body("pr_cook", at, "pr_cook", "handon", "man",
                        () => One(Narrate("The cook, asleep on his feet with one hand on the pot.^He was told the master would eat when she was alongside, and not before.| The pot is full to the brim. Of sea.")), Facing.Left);
                    Self("pr_cook", at + new Vector2(0.2f, -0.9f), "pr_cook", "man",
                        () => Bump("pr_cook") == 0
                            ? One(Say("Cook", "Lentils. They're done.| They have been done a little while. The master eats when the cargo is ashore, and not one breath before, so I am keeping them hot.^"
                                + "It feels like forty nights. It is the lentils. They do that to time.", "man", true))
                            : One(Say("Cook", "You can't have any. They are the master's.| ...They're all the master's. He doesn't eat a great deal. That is how I come to be this shape.", "man", true)));
                    return true;
                // ---- the lookout, who came down with the mast
                case "pr_lookout":
                    Body("pr_lookout", at, "shipboy", "lie", "child",
                        () => One(Narrate("The lookout, asleep in the folds of the sail he came down in.^He sang out the mole when it was one ship's length off.| It is the last thing he did. It was, to be fair, the only thing he was asked to do.")),
                        Facing.Down, false);
                    return true;
                case "pr_lookout_self":
                    Self("pr_lookout", at, "shipboy", "child",
                        () => Bump("pr_lookout") == 0
                            ? One(Say("Lookout", "I'm supposed to be up there.| Somebody has taken the top half of the mast. I only looked away for a moment.^Don't tell the master.", "child", true))
                            : One(Say("Lookout", Has("on_harbour_fire")
                                ? "Fire on the mole! Dead ahead! There, I've said it.| I have been wanting to say that for the longest time."
                                : "No fire on the mole. I'd have sung out. I've got very good eyes.| That's why they put me at the top of the mast. When there was a top.", "child", true)), Facing.Up);
                    return true;
                // ---- the mate, and the brow
                case "pr_mate":
                    Body("pr_mate", at, "pr_mate", "carry", "man",
                        () => One(Narrate("The mate, asleep on his feet with his arms out in front of him.^He was carrying something as broad as a door. He is not carrying it now.| His arms have not been told.")), Facing.Right);
                    Self("pr_mate", at + new Vector2(-1.1f, -0.2f), "pr_mate", "man", () => One(MateDream()), Facing.Right);
                    return true;
                // ---- the helmsman
                case "pr_helm":
                    Body("pr_helm", at, "sailor", "sleep", "man",
                        () => One(Narrate("The helmsman, asleep on his feet at the break of the awning.^He put her helm dead straight, and lashed it, and came forward to see what the shouting was about.| "
                            + "It is the straightest anybody has ever steered into a breakwater.")), Facing.Up);
                    return true;
                case "pr_helm_self":
                    Self("pr_helm", at, "sailor", "man",
                        () => One(Say("Helmsman", "Steady as she goes.| I have had her steady as she goes for, oh, a good while now.^She is very steady.", "man", true)), Facing.Up, "handon");
                    return true;
                // ---- the master
                case "pr_master":
                    Body("pr_master", at, "pr_master", "handon", "man",
                        () => One(Narrate("The master of the Prompt, asleep on his feet beside his sea chest.^Thirty years on the Dilmun run, and never once late.| He has not been late this time, either. Ask him.")), Facing.Left);
                    return true;
                case "pr_master_self":
                    Self("pr_master", at, "pr_master", "man", () => One(MasterDream()), Facing.Down);
                    return true;
            }
            return false;
        }

        IEnumerator MateDream()
        {
            const string who = "Mate";
            if (Has("on_pr_brow"))
            {
                yield return Say(who, "Brow's out. I can feel it. Thirty years, and I can feel a brow go home in its shoes from anywhere in the ship.| Whoever did that has the makings of a mate.", "man", true);
                yield break;
            }
            if (Bump("pr_mate") == 0)
                yield return Say(who, "The brow is the plank we go ashore on. Out at dusk, in at dawn. Thirty years, and never a foot wet.^I put her out this evening the same as ever. Starboard gangway, forward.| "
                    + "And there was no quay under the end of her. She went down between the ship and the stones, and very nearly took me along.", "man", true);
            else
                yield return Say(who, "She's lying under the bow, starboard side, on the stones. I could see her from the rail where it's stove in.| It is a long way down, and there's no way back up.^"
                    + "I wouldn't go down there, myself. Not unless I knew for certain where I was going to wake up.", "man", true);
        }

        IEnumerator MasterDream()
        {
            const string who = "Master Igmil";
            if (Has("pr_stamped") && !Has("pr_told")) { yield return MasterHears(); yield break; }
            if (Has("item_anchor"))
            {
                yield return Say(who, Has("on_pr_brow")
                    ? "Brow out, and nobody has gone ashore without my leave. Good.| You have my leave. It was you that put it out."
                    : "The night ferrymen swear by them. Set it down where you would like to wake. That is all there is to it.| "
                      + "It is how I should get ashore, if I were going ashore. I am not going ashore. The cargo is not ashore.", "man", true);
                yield break;
            }
            if (Has("dead_pr_bower"))
            {
                yield return Say(who, "She has stopped working on her cable. Good. A man could not hear himself write.^...You? You made my best bower fast? By hand?| "
                    + "Then there is something in my chest you will have more use for than I ever did. Aft, in the corner. Take it.^"
                    + "I have never needed one. I have always known exactly where I was going to wake.", "man", true);
                yield break;
            }
            if (Bump("pr_master") == 0)
                yield return Say(who, "Dusk, as near as makes no difference. You may tell the harbour master that the Prompt is in.| No fire on the mole. I shall be writing to somebody about that.^"
                    + "The cargo goes ashore at first light, and then I shall turn in. Not before. Thirty years, and I have never once been...| What is that noise, forward?", "man", true);
            else
                yield return Say(who, "Something is at my best bower. I can hear the cable working on the bitts.| I would go forward and see to it, but I am entering the log.^"
                    + "{t}ENTERED HARBOUR AT DUSK PRECISELY.{/}| There. It is written down now.", "man", true);
        }

        // ------------------------------------------------------------------ what there is to look at
        bool PromptProp(Prop pr)
        {
            if (pr.Kind != "look" || pr.data == null || pr.data.id != "pr_bitt") return false;
            Run(Narrate(Has("dead_pr_bower")
                ? "A bitt, with every fathom of her best cable round it and its neighbour.^It is the neatest belay on the coast, and nobody who knows how to do it did it."
                : "One of her two bitts: an oak log set down through the deck to her keel, for making a cable fast to.^A turn round this, and a turn round the other, and whatever is on the end of the cable stays where it is.| "
                  + "Nobody had the time, forty nights ago."));
            return true;
        }

        // ------------------------------------------------------------------ the Best Bower
        public void BowerWakes(Bower b) { if (!Running) Run(BowerWakesScene(b)); }

        IEnumerator BowerWakesScene(Bower b)
        {
            var p = Player.I;
            p.SetState(Player.State.Cutscene, "idle");
            Music.Stop();
            bool first = Bump("pr_bower_seen") == 0;
            if (first)
            {
                yield return CamTo(b.pos + new Vector2(0, 1.2f), 0.9f);
                yield return Wait(0.3f);
                yield return Narrate("Her best bower: the heaviest anchor she owns. A stone as tall as a man, on a cable as thick as your wrist.^They let it go forty nights ago, four lengths from the mole, to stop her.| "
                    + "It did not stop her. Nobody has told it.");
                Sfx.Play("bower_creak", 0.9f, 0f);
                PixelView.I.Shake(1, 0.3f);
                yield return Wait(0.5f);
                yield return Narrate("It turns, the way a weathervane turns.^You are the only thing on this deck that is not already made fast.");
                yield return CamBack(0.6f);
            }
            yield return WayIn("bower", first);
            Sfx.Play("bower_rise", 1f, 0f);
            PixelView.I.Shake(2, 0.3f);
            if (b) b.Begin();
            p.SetState(Player.State.Free, "idle");
        }

        /// <summary>The first time he tries a blade on it.</summary>
        public void BowerRings()
        {
            if (Bump("pr_bower_rang") != 0) return;
            RunWhenFree(One(Narrate("Your blade rings off it, and your arm goes dead to the elbow.^It is a stone that was made to be dropped on the bottom of the sea and not notice.| "
                + "But it is on a cable. And there are two bitts on this deck, for doing the one thing that is ever done about a cable.")));
        }

        /// <summary>Its cable has taken a turn (how many it has now, the most it has had).</summary>
        public void BowerTurn(int turns)
        {
            if (turns == 1 && Bump("pr_bower_turn1") == 0)
                RunWhenFree(One(Narrate("The cable takes a turn round the bitt, and bites.^That is how a thing is made fast: a turn, and a turn, until there is no cable left for it to argue with.| "
                    + "Led back the way it came, a turn comes off again. A cable does not mind which way it is led.")));
        }

        public void BowerFast(Bower b) => RunWhenFree(BowerFastScene(b));

        IEnumerator BowerFastScene(Bower b)
        {
            var p = Player.I;
            p.SetState(Player.State.Cutscene, "idle");
            Music.Stop();
            SetCount("pr_bower_x", Mathf.RoundToInt(b.pos.x * 100f));
            SetCount("pr_bower_y", Mathf.RoundToInt(b.pos.y * 100f));
            SetCount("pr_bower_turns", b.Code);
            Set("dead_pr_bower");
            Rooms.Slain(b);
            yield return CamTo(b.pos + new Vector2(0, 1.0f), 0.7f);
            for (int i = 0; i < 2; i++)
            {
                Sfx.Play("bower_creak", 1f, 0.05f);
                PixelView.I.Shake(2, 0.25f);
                yield return Wait(0.7f);
            }
            Sfx.Play("bower_slam", 0.8f, 0f);
            PixelView.I.Shake(3, 0.3f);
            Fx.Dust(b.pos + new Vector2(-0.7f, 0), 5); Fx.Dust(b.pos + new Vector2(0.7f, 0), 5);
            yield return Wait(0.6f);
            yield return Narrate("The cable comes up hard on the bitt, and there is no more of it.^The Best Bower leans on it once, with everything it has.| "
                + "Then it lies down. It is made fast. After forty nights, it is holding something.");
            // she settles
            Sfx.Play("stone_door", 1f, 0f);
            PixelView.I.Shake(3, 1.3f);
            yield return Wait(1.3f);
            Sfx.Play("jar_knock", 1f, 0f);
            PixelView.I.Shake(4, 0.4f);
            var plug = Map.Current ? Map.Current.Find("pr_plug") : null;
            if (plug) plug.Bar(true);
            yield return Wait(0.5f);
            yield return Narrate("It has been hauling her against the stones all this time. She stops working.^She settles by the stern, slowly, the way somebody sits down who has been standing for forty nights.| "
                + "Aft, a door that has been jammed in its frame is not. Below, the hole she was holed by goes under her own barley.");
            yield return CamBack(0.6f);
            Music.Play(Map.Current ? Map.Current.data.music : "sea");
            Save.Write(Game.I.CurrentMap, Game.I.CurrentSpawn);
            p.SetState(Player.State.Free, "idle");
        }

        // ------------------------------------------------------------------ Holdfasts, jars
        public void HoldfastHasHim()
        {
            if (Bump("pr_holdfast_has") != 0) return;
            RunWhenFree(One(Narrate("Something has you by the ankle.^A stone the size of a loaf, with two wooden teeth and a fathom of rope: one of her lost anchors. It felt you run.| "
                + "It is not trying to hurt you. It is trying to hold you, which is the only thing it was ever made for.^A blade will knock it off. Going slowly, it would never have known you were there.")));
        }

        public void HoldfastsHaveEachOther()
        {
            if (Bump("pr_holdfast_pair") != 0) return;
            RunWhenFree(One(Narrate("Two of them have hold of each other.^Neither is going to be the first to let go. It is a matter of principle.| They can be left to it.")));
        }

        /// <summary>A jar has stopped: are they all stopped? (The master's stores answer to the hold being still.)</summary>
        public void JarsTally()
        {
            if (Has("pr_jars_held") || !Game.I || Game.I.CurrentMap != "prompt") return;
            int jars = 0;
            foreach (var e in Enemy.All)
            {
                if (!(e is LooseJar j) || !j) continue;
                jars++;
                if (!j.Stopped) return;
            }
            if (jars < 3) return;
            Set("pr_jars_held");
            Sfx.Play("secret", 0.9f, 0f);
        }

        // ------------------------------------------------------------------ the brow
        /// <summary>The brow is in its shoes: she is made fast to the mole.</summary>
        public void BrowOut()
        {
            RunWhenFree(One(Narrate("The brow goes home in its two bronze shoes, and its far end comes down on the mole.^It is a plank that broke forty nights ago, fetched whole out of a man's sleep, and it is taking your weight.| "
                + "Nobody is to tell the mate how it was done. He has standards.")));
        }

        // ------------------------------------------------------------------ the Sleeper's Anchor
        public static string AnchorText =>
            "You got the {g}SLEEPER'S ANCHOR{/}!^A stone no bigger than a loaf, shod in bronze, on a coil of rope. The night ferrymen carried one.| "
          + "Sleep drifts, and they liked to wake where they had left themselves.";

        public static string LessonAnchor(bool touch) =>
            "Press " + ItemName + " to set it down where you stand. Beside it, the same button takes it up again.^"
          + "Nod off, and a gold line runs from you back to it. Wake, anywhere, and you wake where it lies.| "
          + "Facing something a step away that will not keep still, the same button throws it: what it lands on stays where it is.";
    }
}
