// The Vell (3.1.12): the small hooded people who live in the thickness of the old wall, between the upper town and the lower, and keep the quiet hours.
// Night is their working day, so they are the only people in the waking city who are awake: nobody has come to take the shift over in forty nights.
// What does not sleep is in nobody's dream: asleep, a man finds their lane dark and nobody in it.
// Six kinds of them, each with its one thing: a runner's spark, a seer's pearl, a keywright's key, a warden's lamp, a sand-teller's glass, a ringer's bell.
// (A Vell is a sheet of drawn pictures, "vell_" + its kind: it is made by Npc.Create as a plain picture, and carries a small light where its lit thing is.)
//
// Their trust is earned one kind at a time, each with what the one before gave (the four keepsakes they trade in: a wick, sand, a promise, a key):
//   the runner inside the door has three of hers late back: told that it is time, all three          -> a dry lantern wick      (vell_wick)
//   the warden of the Sunken Gate burns it: what his lamp shows across the drop was always there     -> the way over             (on_vl_bridge)
//   the Seer, over the drop, reads for a minute, paid in sand; the Hour Room has it, for two pans put down with one
//   weight (its big glass, turned, puts the weight back where it was; the pan it sat on is not told)  -> a pinch of hourglass sand (vell_sand)
//   the Seer's reading, written down                                                                  -> a quiet-hour promise     (vell_promise)
//   the oldest ringer rings once for it, and the sealed room is not sealed                            -> one ring                 (vell_rung)
//   what was sealed in it                                                                             -> a bent brass key         (vell_bentkey)
//   the Keywright cut it, and straightens it                                                          -> the master key           (vell_master)
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public partial class Story
    {
        static readonly Color VellSpark = new Color(0.45f, 0.95f, 1f), VellDusk = new Color(0.72f, 0.52f, 1f), VellPearl = new Color(0.88f, 0.9f, 1f);
        static readonly string[] VellLate = { "vell_mote", "vell_flit", "vell_fetch" };

        static int VellFound() { int k = 0; foreach (var id in VellLate) if (Has("found_" + id)) k++; return k; }
        static bool VellSeeking => Has("vell_seek") && VellFound() < VellLate.Length;
        static bool VellWeighed => Has("on_vl_pan_a") && Has("on_vl_pan_b");

        /// <summary>A runner's spark is the colour it is drawn in (Resources/Sprites/vell_orb_*).</summary>
        static Color SparkOf(string id) => id == "vell_glim" ? new Color(1f, 0.84f, 0.42f) : id == "vell_mote" ? new Color(0.50f, 1f, 0.46f) : id == "vell_flit" ? new Color(1f, 0.52f, 0.78f)
                                         : id == "vell_spark" ? new Color(0.84f, 0.92f, 1f) : id == "vell_wick" ? new Color(1f, 0.56f, 0.32f) : VellSpark;

        /// <summary>One of them, awake, where the map has it. kind: orb, seer, key, lamp, sand, bell. round: the points it walks between (from where it stands), if it walks.</summary>
        Npc Vell(string id, Vector2 at, string kind, string voice, System.Func<IEnumerator> talk, params Vector2[] round)
        {
            var n = Npc.Create(id, at, "vell_" + kind, "idle", WorldLayer.Waking, Facing.Down, true);
            n.voice = voice;
            n.snore = null;
            n.talk = talk;
            switch (kind)
            {
                case "orb": Sided.By(n, LightBlob.Create(n.transform, n.pos + new Vector2(0.52f, 0.72f), 1.7f, SparkOf(id), 0.5f, true)); break;
                case "lamp": Sided.By(n, LightBlob.Create(n.transform, n.pos + new Vector2(0.47f, 0.4f), 2.6f, VellDusk, 0.7f, true)); break;
                case "seer": Sided.By(n, LightBlob.Create(n.transform, n.pos + new Vector2(0.62f, 0.9f), 1.5f, VellPearl, 0.4f, false)); break;
            }
            if (round != null && round.Length > 0)
            {
                n.route = new Vector2[round.Length + 1];
                n.route[0] = at;
                for (int i = 0; i < round.Length; i++) n.route[i + 1] = at + round[i];
                VellPace(n);
            }
            return n;
        }

        /// <summary>How one of them goes its round: at a walk; one of the three who are late back, while it is being looked for, at a run.</summary>
        static void VellPace(Npc n)
        {
            bool late = VellSeeking && System.Array.IndexOf(VellLate, n.id) >= 0 && !Has("found_" + n.id);
            n.walkSpeed = late ? 1.9f : 0.8f;
            n.pauseTime = late ? 0.5f : 2.6f;
        }

        static Npc VellWho(string id) { foreach (var n in Npc.All) if (n && n.id == id) return n; return null; }

        /// <summary>What one of them says: the first time the first thing, and so on; the last thing from then on.</summary>
        IEnumerator VellSays(string key, string name, string voice, params string[] lines)
        {
            int n = Mathf.Min(Bump(key), lines.Length - 1);
            yield return Say(name, lines[n], voice);
        }

        /// <summary>A runner is looked at under its hood, once each: everybody tries it.</summary>
        IEnumerator VellPeek(string key, string look)
        {
            if (Has("peek_" + key)) yield break;
            Set("peek_" + key);
            Sfx.Play("vell_giggle", 0.7f, 0.06f);
            yield return Narrate(look);
        }

        /// <summary>One of the three who are late back is told that it is time.</summary>
        IEnumerator VellToldTheTime(string id, string name, string line)
        {
            Set("found_" + id);
            foreach (var late in VellLate) { var n = VellWho(late); if (n && n.route != null) VellPace(n); }
            Sfx.Play("secret", 0.5f, 0f);
            yield return Say(name, line, "vell_kid");
            if (VellFound() == VellLate.Length) yield return Narrate("That is all three of them.^Glim will want to know. Glim is the one inside the door.");
        }

        /// <summary>The hour, marked: now and then, while he is in their lane and awake, two soft notes from wherever the ringer on his round has got to.</summary>
        IEnumerator VellHours(Map m)
        {
            float wait = UnityEngine.Random.Range(9f, 16f);
            while (m && Map.Current == m)
            {
                yield return null;
                if (Game.Paused || Running || (Dream.I && Dream.I.Dreaming)) continue;
                wait -= Time.deltaTime;
                if (wait > 0) continue;
                wait = UnityEngine.Random.Range(26f, 44f);
                var ringer = VellWho("vell_round"); var p = Player.I;
                if (!ringer || !p) continue;
                float d = Vector2.Distance(ringer.pos, p.pos);
                if (d < 30f) Sfx.Play("vell_chime", Mathf.Lerp(0.55f, 0.12f, d / 30f), 0f);
            }
        }

        bool SpawnVell(string who, Vector2 at)
        {
            switch (who)
            {
                // ---- outside their door, in the orchard under the old wall
                case "vell_nook":
                    Vell(who, at, "orb", "vell_kid", TalkNook);
                    return true;
                // ---- the Doorstep
                case "vell_glim":
                    Vell(who, at, "orb", "vell_kid", TalkGlim);
                    return true;
                case "vell_mote":
                    Vell(who, at, "orb", "vell_kid", TalkMote, new Vector2(13.5f, 0f));
                    return true;
                // ---- the Lane
                case "vell_ward":
                    Vell(who, at, "key", "vell", () => VellSays(who, "Ward", "vell",
                        "Hinges oiled while you wait! Locks eased, bolts sweetened, latches taught their manners.| You have not got a door on you.| Bring one next time. I will do it for the pleasure.",
                        "A door that squeaks is a door that is shouting. We do not keep one in the whole wall.",
                        "There are forty doors up in your town that want oiling. I can hear them from here.| It is very hard on a person."));
                    return true;
                case "vell_pinch":
                    Vell(who, at, "sand", "vell", () => VellSays(who, "Pinch", "vell",
                        "Sand, by the pinch. A pinch is a minute, near enough. And we are never near enough, so: it is a minute.| No, you may not have one on account. Nobody has ever paid back a minute.",
                        "The sleepers upstairs owe us forty nights of mornings. I have it written down.| I have it written down twice, in case one of them is late.",
                        "I would sell you an hour, but I have not got one on me. They are heavier than they look.| "
                            + (Has("vell_sand") ? "You had a pinch off Half-Past, I hear. For nothing. He calls it weighing. I call it undercutting."
                                                : "If it is a pinch you are after, and not to buy: Half-Past, down the stair in the floor. He gives them away. He calls it weighing.")));
                    return true;
                case "vell_round":
                    Vell(who, at, "bell", "vell_old", () => VellSays(who, "Round", "vell_old",
                        Has("ck_goes") ? "A little past nine, and all is quiet.| ...I had to stop and think. I have not had a new one to say for forty nights."
                                       : "Nine, and all is quiet.| It has been nine for forty nights. I go on saying it. Somebody has to mark the hour, even when it is the same one.",
                        "One ring is enough for anything. Two is showing off.",
                        "I walk the lane, end to end, and say the hour at each end.| The two ends have never disagreed. I put that down to the walking."),
                        new Vector2(-6.5f, 0f), new Vector2(13.5f, 0f));
                    Map.Current.StartCoroutine(VellHours(Map.Current));
                    return true;
                case "vell_flit":
                    Vell(who, at, "orb", "vell_kid", TalkFlit, new Vector2(-13f, 0f));
                    return true;
                // ---- the Lane's End
                case "vell_gloam":
                    Vell(who, at, "lamp", "vell_stern", () => VellSays(who, "Warden Gloam", "vell_stern",
                        "The lane is clear.| It is always clear. I clear it.",
                        "Where this light falls, nothing hides. I have walked it up and down this carpet for forty nights.| Nothing has tried. I take that as thanks."),
                        new Vector2(18f, 0f));
                    return true;
                case "vell_spark":
                    Vell(who, at, "orb", "vell_kid", TalkSpark);
                    return true;
                case "vell_fetch":
                    Vell(who, at, "orb", "vell_kid", TalkFetch);
                    return true;
                // ---- the Sunken Gate
                case "vell_umber":
                    Vell(who, at, "lamp", "vell_stern", TalkUmber);
                    return true;
                case "vell_dusk":
                    Vell(who, at, "lamp", "vell_stern", () => VellSays(who, "Warden Dusk", "vell_stern",
                        "He does the talking.| ...| That was me being friendly.",
                        "...| That was me again."));
                    return true;
                // ---- the Keywright's
                case "vell_bit":
                    Vell(who, at, "key", "vell", TalkBit);
                    return true;
                case "vell_shank":
                    Vell(who, at, "key", "vell", () => VellSays(who, "Shank", "vell",
                        "I am on hinges. You start on hinges.| Forty nights on hinges. There is not a door in Ashkel I could not open without waking it.| I have no call to. I am only saying.",
                        "He says in ten years I can cut a key. A small one. For a box.| I have already picked the box."));
                    return true;
                // ---- the Bell Loft
                case "vell_tenor":
                    Vell(who, at, "bell", "vell_old", TalkTenor);
                    return true;
                case "vell_treble":
                    Vell(who, at, "bell", "vell", () => VellSays(who, "Treble", "vell",
                        "He lets me hold it. The bell. On feast days.| I have never rung it. I am saving it.",
                        "That stair goes up to the neighbours.| We do not discuss them. They do not discuss anything. They have been not discussing it since before there was a wall.",
                        "When I ring, it will be one ring, and everybody will say: that was Treble's.| I have been practising not ringing. I am very good."));
                    return true;
                // ---- the Seer's, over the drop
                case "vell_pearl":
                    Vell(who, at, "seer", "vell", TalkSeer);
                    return true;
                case "vell_veil":
                    Vell(who, at, "seer", "vell", () => VellSays(who, "Veil", "vell",
                        "I hold the cushions.| It is more than it sounds. They are very particular cushions.",
                        "She has never once been wrong. She has been early. It looks the same from outside."));
                    return true;
                // ---- behind the curtain
                case "vell_latch":
                    Vell(who, at, "key", "vell_kid", () => VellSays(who, "Latch", "vell_kid",
                        Has("vl_front") ? "We said that we were not open. We were not.| We said that we were not a shop. We are not.^We are doors."
                            : "You have come in by a door.| People come to the curtain, and are told that we are not open, and that we are not a shop.^We are not.| We are doors.",
                        "It is not far from here to the harbour. It is not far from here to anywhere.| That is all there is to us. We are what is in between.",
                        "We do not say shortcut. It sounds as if something had been left out."));
                    return true;
                // ---- the Hour Room
                case "vell_hour":
                    Map.Current.StartCoroutine(StairWaits(Map.Current));
                    Vell(who, at, "sand", "vell", TalkHalfPast);
                    return true;
                case "vell_minute":
                    Vell(who, at, "sand", "vell_kid", () => VellSays(who, "Minute", "vell_kid",
                        Has("vl_steps") || Has("vl_steps_down") ? "I turn the little glasses. He turns the big one.| That stair is the first thing that has happened down here in my lifetime. I was not late turning a single one."
                            : "I turn the little glasses. He turns the big one.| If I am ever late turning one, it will be the first thing that has happened down here in my lifetime.",
                        "There are a hundred and nine glasses in this wall. I know when every one of them runs out.| It is mostly now.",
                        Has("vell_sand") ? "One weight, two pans, and you did it. I saw.| I was not meant to be looking. I was meant to be turning the little ones. I did those after. All hundred and nine."
                            : "One weight, two pans. I am not meant to tell you. Everybody counts them twice.| Put it on one. Then talk to him. That is what the big glass is for."));
                    return true;
                // ---- the shop with no sign
                case "vell_wick":
                    Vell(who, at, "orb", "vell", () => VellSays(who, "Wick", "vell",
                        "The master key. So it is straight again.| Then the shop is open to you, and it has never been open to anybody. It has no sign. That is the shop's whole idea.| " + (Has("chest_vl_shop_chest") ? "You have had what was in the chest. That was the stock." : "Take what is in the chest. It is the stock."),
                        "I am shut. I am always shut. Being shut is the stock.| You are inside, and I am still shut. That is how good I am."));
                    return true;
            }
            return false;
        }

        IEnumerator TalkNook()
        {
            int n = Bump("vell_nook");
            if (n == 0)
            {
                yield return Say("Nook", "Shh.| ...I beg your pardon. That was loud of me.| The door is for anybody. It is only small. Mind your head going in. Mind your feet. Mind your voice.", "vell_kid");
                yield return VellPeek("vell_nook", "Somebody who comes up to your chest, hood and all, holding a spark the colour of cold water.^You bend to see the face. There is no face: two round lights, and a giggle, and then the back of the hood.");
            }
            else if (n == 1)
                yield return Say("Nook", "I am the one who stands outside. Somebody has to, in case of knocking.| There has not been any knocking. Forty nights.| I have enjoyed it very much.", "vell_kid");
            else
                yield return Say("Nook", "You are the first one up here who has looked down. The rest are asleep.| We do not hold it against them. They have never been so quiet. It is the nicest thing anybody has done for us.", "vell_kid");
        }

        // ---- the runner inside the door, and her three who are late back
        IEnumerator TalkGlim()
        {
            int n = Bump("vell_glim");
            if (n == 0)
            {
                yield return Say("Glim", "Oh! Feet.| I mean: good evening. You wiped them. Nobody wipes them. We wrote it on the board and everything.", "vell_kid");
                yield return VellPeek("vell_glim", "You lean down to see who is speaking.^Two round lights look back at you out of the dark of the hood. Then there is a giggle, and the hood is looking at the wall.");
                yield break;
            }
            if (!Has("vell_seek"))
            {
                yield return Say("Glim", "You are the one who is awake. Up top. We heard.| We are awake too, but we are meant to be. It is our shift. It has been our shift for forty nights.| Could I ask a thing? Quietly?", "vell_kid");
                yield return Say("Glim", "Three of ours are late back with their sparks. Mote, Flit and Fetch. They will be in the lane somewhere, being fast.| If you would tell each of them that Glim says it is time. I would go, but I am the one who stands inside the door.", "vell_kid");
                Set("vell_seek");
                foreach (var late in VellLate) { var r = VellWho(late); if (r && r.route != null) VellPace(r); }
                yield break;
            }
            if (VellSeeking)
            {
                string left = new[] { "One", "Two", "Three" }[VellLate.Length - VellFound() - 1];
                yield return Say("Glim", "Mote, Flit and Fetch.| " + left + " to go. No shouting. They will hear you thinking it.", "vell_kid");
                yield break;
            }
            if (!Has("vell_wick"))
            {
                yield return Say("Glim", "All three! And nobody shouted.| Here. It is the only thing I have that is all mine. I was saving it for something.| This is something.", "vell_kid");
                Set("vell_wick");
                yield return ItemGet("vell_wick", "You got a {g}DRY LANTERN WICK{/}!^Never lit. It smells, very faintly, of cold water.");
                yield break;
            }
            yield return Say("Glim", Has("on_vl_bridge")
                ? "You gave it to Warden Umber. I can tell. The far end of the lane is a different colour.| He will not say thank you. He has said it. That was it, when he did not say anything."
                : "Warden Umber has been burning his spare wick for forty nights. Do not tell him I said.| He stands at the Sunken Gate, at the far end of the carpet.", "vell_kid");
        }

        IEnumerator TalkMote()
        {
            int n = Bump("vell_mote");
            if (Has("vell_seek") && !Has("found_vell_mote"))
            {
                yield return VellToldTheTime("vell_mote", "Mote", "Glim says? ...Oh. It is time. It has been time for a while, has it not.| I was not late. I was being somewhere else, very promptly.");
                yield break;
            }
            if (n == 0)
                yield return Say("Mote", "Cannot stop. Lamp oil for the Gate, a message for the Hour Room, and somebody has to carry the dark out.| That last one was a joke. Shank told it to me.| I do not think it is a joke.", "vell_kid");
            else
            {
                yield return Say("Mote", "Still cannot stop.", "vell_kid");
                yield return VellPeek("vell_mote", "It has stopped.^You take the chance, and look in under the hood. Two lights, a giggle. {t}You looked! Everybody looks. There is nothing in here but me.{/}");
            }
        }

        IEnumerator TalkFlit()
        {
            int n = Bump("vell_flit");
            if (Has("vell_seek") && !Has("found_vell_flit"))
            {
                yield return VellToldTheTime("vell_flit", "Flit", "Excuse me. Excu... Glim says? Then it is time. Thank you. Excuse me.| I will go back the long way. It is the same way. I will go it slowly.");
                yield break;
            }
            yield return Say("Flit", n == 0 ? "Excuse me. Excuse me. Thank you. Excuse me.| I am not in a hurry. This is how we walk."
                                   : n == 1 ? "The carpet is so that nobody hears us coming. We can still hear each other. We are very good."
                                   : "Excuse me.", "vell_kid");
        }

        IEnumerator TalkSpark()
        {
            int n = Bump("vell_spark");
            if (n == 0)
                yield return Say("Spark", "It is your move.| Not you. Him. Fetch. He has been thinking about it since the night before the night before last.", "vell_kid");
            else
                yield return Say("Spark", "I am winning. I have been winning for three nights.| It is not as good as it sounds. Nothing has happened in any of them.", "vell_kid");
        }

        IEnumerator TalkFetch()
        {
            Bump("vell_fetch");
            if (Has("vell_seek") && !Has("found_vell_fetch"))
            {
                yield return VellToldTheTime("vell_fetch", "Fetch", "Time? It cannot be time. I have not been sent anywhere yet.| ...Glim says. Then it is. I will finish my move first. I will be about a night.");
                yield break;
            }
            if (!Has("peek_vell_fetch"))
            {
                yield return Say("Fetch", "I am waiting to be sent.| Nobody has sent me anywhere in nine nights. I am very fast. You would be amazed.| Nobody is ever going to know.", "vell_kid");
                yield return VellPeek("vell_fetch", "You bend to look under the hood.^There is a giggle before you are halfway down. It knew. They always know.");
            }
            else
                yield return Say("Fetch", "If you have anything that wants taking anywhere, I could take it. Anywhere.| I could take it there and bring it back. You would not even have to want it taken.", "vell_kid");
        }

        // ---- the warden of the Sunken Gate: what his lamp shows across the drop
        IEnumerator TalkUmber()
        {
            int n = Bump("vell_umber");
            if (Has("vell_wick") && !Has("on_vl_bridge"))
            {
                yield return Say("Warden Umber", "A wick. Dry.| ...I know whose this was. You will not tell her that I knew.| Stand back from the edge. Further.", "vell_stern");
                Set("on_vl_bridge");
                Sfx.Play("vell_shade", 0.9f, 0f);                       // (and what lay over it backs away: World/VellHome.cs)
                foreach (var pr in Map.Current.props)
                    if (pr && pr.Kind == "plank" && pr.data.id == "vl_bridge")
                    {
                        Pocket.Lay(pr, true);
                        Sfx.Play("plank_down", 0.8f, 0f);
                        LightBlob.Create(pr.transform, pr.basePos + new Vector2(1.6f, -1f), 2.6f, VellDusk, 0.5f, false);
                        for (int i = 0; i < 16; i++)
                            Fx.Spawn(pr.basePos + new Vector2(UnityEngine.Random.Range(0.1f, 3.1f), UnityEngine.Random.Range(-1.9f, -0.1f)), new Vector2(UnityEngine.Random.Range(-0.3f, 0.3f), UnityEngine.Random.Range(0.3f, 1.1f)),
                                0f, 0f, UnityEngine.Random.Range(0.5f, 0.9f), new Color(0.86f, 0.74f, 1f), new Color(0.42f, 0.24f, 0.8f), 0f, 1);
                    }
                yield return Wait(2.1f);
                yield return Narrate("The dark on the far side has taken a step back from his lamp, and then another, until it has its back to the wall.^Where the carpet stopped, it goes on.| It is the colour of his lamp, and you can see the dark through it.| It does not look as if it would hold a man. It looks as if it had been holding them all along.");
                yield return Say("Warden Umber", "What my lamp shows was always there. You will want to remember that, halfway over.", "vell_stern");
                yield break;
            }
            if (Has("on_vl_bridge"))
            {
                yield return Say("Warden Umber", "It holds while the lamp burns. The lamp burns while I stand here.| I was going to stand here anyway.", "vell_stern");
                yield break;
            }
            yield return Say("Warden Umber", n == 0
                ? "Stand back from the edge.| On the far side: the Seer's stair, and a room that is sealed. Neither is for walking to. That is what the dark is for."
                : n == 1 ? "My lamp shows what is there and is not seen.| It would show you a way over, if I had the wick to burn for it. I am on my spare. I have been on my spare for forty nights."
                : "Forty nights I have stood here. Before that, I stood here.| I do not say it to complain. I say it so that you know where I will be.", "vell_stern");
        }

        // ---- the Seer, over the drop: a reading is a favour, and the pearl is paid in minutes
        IEnumerator TalkSeer()
        {
            int n = Bump("vell_pearl");
            if (Has("vell_promise"))
            {
                yield return Say("The Seer", Has("vell_rung")
                    ? "One ring. I heard it through the pearl, which is not how hearing is done.| What was sealed is yours to look at. What you do with it is not in the pearl. I looked."
                    : "You have it in writing. Take it up to the Bell Loft, to the oldest of them.| He rings for nothing but quiet. That is quiet, written down. It is the only kind that keeps.", "vell");
                yield break;
            }
            if (Has("vell_sand"))
            {
                yield return Say("The Seer", "A minute. Weighed true. Still warm.| Hold still. The pearl does not like to be watched while it is paid.", "vell");
                yield return Narrate("She lets the sand run out of her hand, and it does not reach the floor.^The pearl turns once over her palm, the wrong way.");
                yield return Say("The Seer", "It says: what you are looking for is behind a door that one ring would open.| It says: the ringer rings for nothing but quiet.| It says a third thing, about a jar, that I am not going to repeat. So. I have written down the part that is useful.", "vell");
                Set("vell_promise");
                yield return ItemGet("vell_promise", "You got a {g}QUIET-HOUR PROMISE{/}!^In a small neat hand: {t}GOOD FOR ONE HOUR OF QUIET. PAYABLE TO THE BEARER. NO SHOUTING.{/}");
                yield break;
            }
            if (n == 0)
            {
                yield return Say("The Seer", "You have a question. Everybody who climbs that stair has a question.| The pearl has the answer. The pearl always has the answer.| What the pearl has not got is any idea which question it goes with.", "vell");
                yield break;
            }
            Set("vell_asked_sand");
            yield return Say("The Seer", n == 1
                ? "A riddle solved is a favour owed. That is the whole of our law, and it fits on a pearl.| So: the favour first. The pearl reads for a minute. Bring it one. A pinch of sand, weighed true, from the Hour Room."
                : "A pinch of sand from the Hour Room. Down through the floor of the lane.| Do not ask why sand. The pearl was very clear, and I did not follow it either.", "vell");
        }

        // ---- the curtain at the lane's end, and the key it has been waiting for
        IEnumerator VellCurtain()
        {
            // (from behind, by somebody who came by a door; from the lane, by somebody who has been behind it already; and from the lane)
            bool within = Curtain.Within, been = Has("vl_inside");
            if (!within) Set("vl_front");
            yield return Narrate(within ? "The back of a curtain. From in here, it is the lane that is not a shop.^{t}OH{/}, says a very small voice behind you.| {t}NOBODY HAS EVER GONE OUT BY IT BEFORE.{/}"
                : been ? "Two eyes look out of the curtain, at you, and at the key.^{t}OH{/}, says the very small voice.| {t}YOU ARE THE ONE WHO USES THE DOORS.{/}"
                : "Two eyes look out of the curtain, at the key you are carrying.^{t}OH{/}, says the very small voice.| {t}THAT IS THE ONE WE ARE FOR.{/}");
            Sfx.Play("vell_chime", 0.5f, 0f);
            Set("vl_curtain");
            Curtain.Open();
            Fx.Dust(Player.I.pos + new Vector2(-1.2f, 0.9f), 2); Fx.Dust(Player.I.pos + new Vector2(1.2f, 0.9f), 2);
            yield return Wait(0.5f);
            yield return Narrate(within ? "The curtain goes to either side by itself, and there is the lane.^{t}STILL NOT A SHOP{/}, the voice calls after you, in case you tell anybody."
                : been ? "The curtain goes to either side by itself. You have seen what is behind it.^{t}STILL NOT A SHOP{/}, says the voice, from further in."
                : "The curtain goes to either side by itself. There is a way in behind it.^{t}STILL NOT A SHOP{/}, says the voice, from further in.");
        }

        // ---- the Hour Room: one weight, two pans, and a glass that puts the weight back where it was (and does not tell the pan)
        /// <summary>The stair down to him lets go the first time somebody has come down it: behind him, when he is well off it. (Not in his sleep, and not for one who got in there some other way.)</summary>
        IEnumerator StairWaits(Map m)
        {
            bool came = false;
            while (m && Map.Current == m && !Has("vl_steps") && !Has("vl_steps_down"))
            {
                yield return null;
                var p = Player.I;
                if (!Steps.I || !p || Running || Game.Busy || Game.Paused || Rooms.Sliding || (Dream.I && Dream.I.Dreaming) || p.state != Player.State.Free || !Rooms.I || Rooms.I.current == null || Rooms.I.current.id != "vl_hour") continue;
                float off = Vector2.Distance(p.pos, Steps.I.Foot);
                if (off < 2.4f) came = true;                // (he is set down two tiles off the lowest step)
                if (!came || off < 3.2f) continue;
                Set("vl_steps_down");
                Run(StairDown());
            }
        }

        IEnumerator StairDown()
        {
            var d = Steps.I.Foot - Player.I.pos;
            Player.I.Face(Mathf.Abs(d.x) > Mathf.Abs(d.y) * 1.3f ? (d.x < 0 ? Facing.Left : Facing.Right) : Facing.Up);
            yield return Steps.I.Fall();
            yield return Wait(0.5f);
            yield return Narrate("Behind you, one step of the stair let go.| Then the others did, as if they had only been waiting to see how that went.");
            yield return Say("Half-Past", "Quarter past.| I had it down for quarter past.^Come here. Try not to touch anything.", "vell");
        }

        IEnumerator TalkHalfPast()
        {
            if (Has("vl_steps_down") && Steps.I)
            {
                yield return Say("Half-Past", "That stair has been going to come down for ninety years. I have it in the book.| What is in the book, I can do something about. Hold on to something.", "vell");
                Sfx.Play("vell_glass", 0.9f, 0f);
                PixelView.I.Shake(1, 0.25f);
                StartCoroutine(VellPlay("vl_glass", 0.11f, 4, 5, 6));
                yield return Wait(0.25f);
                yield return Steps.I.Mend();
                Clear("vl_steps_down"); Set("vl_steps");
                yield return Wait(0.3f);
                yield return Narrate("He turns the big glass over, and the steps get up off the floor.| The last to fall is the first to go.");
                yield return Say("Half-Past", "There. That is a quarter past dealt with.| You will find that you remember it. The stair does not.", "vell");
                yield break;
            }
            int n = Bump("vell_hour");
            if (VellWeighed)
            {
                if (!Has("vell_sand"))
                {
                    yield return Say("Half-Past", "Both pans down, with the one weight. So the glass is true.| Nobody from upstairs has ever weighed out a minute. They think minutes come loose.| Hold out your hand. Do not sneeze.", "vell");
                    Set("vell_sand");
                    yield return ItemGet("vell_sand", "You got a {g}PINCH OF HOURGLASS SAND{/}!^One minute, near enough. It is warm, and it will not keep still.");
                    yield break;
                }
                yield return Say("Half-Past", "You had your minute. You may not have another. There are only so many, whatever they tell you upstairs.", "vell");
                yield break;
            }
            // (the weight is anywhere but where it began, or sits on a pan: the glass is turned, and nobody has touched it)
            var here = Rooms.I ? Rooms.I.current : null;
            Stone moved = null;
            foreach (var pr in Map.Current.props)
            {
                var s = Stone.Of(pr);
                if (s && !s.Moving && Rooms.Of(s.Home) == here && (s.Seated || ((Vector2)pr.basePos - s.Home).sqrMagnitude > 0.01f)) moved = s;
            }
            if (moved)
            {
                bool sat = moved.Seated;
                yield return Say("Half-Past", sat ? "It sits. It will not come off again. That is what sitting is.| One pan down, one pan up, and no more weights. Hold on to something."
                                                  : "Ah. In the corner. Everybody finds the corner.| Hold on to something.", "vell");
                Sfx.Play("vell_glass", 0.9f, 0f);
                PixelView.I.Shake(1, 0.25f);
                moved.TurnBack();
                for (int i = 0; i < 6; i++) Fx.Dust(moved.Home + new Vector2(-0.6f + 0.24f * i, 0f), 1);
                yield return VellPlay("vl_glass", 0.11f, 4, 5, 6);
                yield return Wait(0.35f);
                yield return Narrate(sat ? "He turns the big glass over, and the weight is where it was. Nobody has touched it.^The pan it was sitting on is still down. Nobody told the pan."
                                         : "He turns the big glass over, and the weight is where it was.^Nobody has touched it.");
                yield return Say("Half-Past", sat ? "What was done is not done. What came of it is between you and the pan.| It works in this room and nowhere else. I am not greedy."
                                                  : "There. It has not happened.| It works in this room and nowhere else. I am not greedy.", "vell");
                yield break;
            }
            yield return Say("Half-Past", n == 0
                ? "You are late.| I do not know what for. Something. Everybody up there is forty nights late for everything, and you are the only one I can tell."
                : n == 1 ? "One weight, two pans. When both pans are down, the glass is true, and I can spare a pinch.| One weight, I said. Everybody counts again.| When you have got it somewhere you cannot get it back from, come and tell me."
                : "High tide was eleven minutes ago, and nobody attended. I have written to the sea.| The weight. The pans. I am not going to do it for you. I would be late.", "vell");
        }

        /// <summary>One of the big things down here, seen to do what it is for: its pictures one after another, and then as it was.</summary>
        IEnumerator VellPlay(string name, float each, params int[] pictures)
        {
            Prop p = null;
            foreach (var pr in Map.Current.props) if (pr && pr.data.s.StartsWith(name + "_")) p = pr;
            if (!p) yield break;
            foreach (int k in pictures) { p.SetSprite(name + "_" + k, p.data.px, p.data.py); yield return Wait(each); }
            p.SetSprite(name + "_0", p.data.px, p.data.py);
            if (p.data.frames != null && p.data.frames.Length > 1) p.SetFrames(p.data.frames);
        }

        // ---- the Bell Loft: one ring, for a promise of quiet
        IEnumerator TalkTenor()
        {
            int n = Bump("vell_tenor");
            if (Has("vell_promise") && !Has("vell_rung"))
            {
                yield return Say("Tenor", "A promise of quiet. Written down. Signed by a pearl.| Nobody has brought me one of these since... stand up. No, you are standing. Good. This wants standing.| One ring.", "vell_old");
                var me = VellWho("vell_tenor");
                if (me) me.Play("ring", true);
                Sfx.Play("vell_bell", 1f, 0f);
                PixelView.I.Shake(1, 0.3f);
                yield return VellPlay("vl_bell", 0.13f, 1, 1, 0, 2, 2, 0, 1, 1, 0, 2, 0);          // (the great one behind him, which nobody has touched)
                yield return Wait(0.2f);
                if (me) me.Play("idle", true);
                Set("vell_rung");
                yield return Narrate("One note.^It goes down through the floor, and along the lane, and through a grille at the far end of it.| A long way past the drop, something that has been shut for a very long time is not.");
                yield return Say("Tenor", "There. That is all it ever takes. The art is in meaning it.", "vell_old");
                yield break;
            }
            // (the clock on the square, which the three peoples built: Story/StoryClock.cs)
            if (Has("ck_goes")) { yield return Say("Tenor", "A little past nine. One has it by heart.| I find I do not mind it. It is a very well-brought-up noise.", "vell_old"); yield break; }
            if (Has("vell_master") && n % 2 == 0)
            {
                yield return Say("Tenor", Has("ck_going") ? "It has begun to tick, out on the square. One hears it from the Loft, if one holds one's breath.| Now it wants striking, and that was never our part either."
                                        : Has("on_ck_wind") ? "It has been told, and it has been wound. One hears the weight, going from side to side.| It wants a push now. We do not push."
                                        : Has("ck_told") ? "Somebody has told the clock on the square what hour it is. One heard it from the Loft.| It was nine. It is a very good hour. Now it wants winding, and that was never our part."
                                        : "You have the key that opens everything. There is a small door of ours out on the {g}square{/}, in the foot of a clock. One used to tell it the hours.| One tells the next when the last has been struck. The last has not been struck. We are waiting. One does not like to push.", "vell_old");
                yield break;
            }
            yield return Say("Tenor", Has("vell_rung")
                ? "One ring opens what is shut and shuts what is open. It is the same ring.| " + (Has("vell_bentkey") ? "So that is what it was for. A key, and a bent one. I had hoped for something quieter."
                                                                                                         : "I have rung mine for you. Go and see what it was for. I should like to know.")
                : n == 0 ? "I rang the first quiet hour this wall ever kept. I was young. The bell was younger.| Sit. Not there. That is the draught's seat."
                : n == 1 ? "I will ring for you when there is something worth a ring. There has not been, yet.| Do not take it to heart. There was not for your grandfather, either."
                : "I ring for quiet, and for nothing else. Bring me quiet and I will ring.| It is not a riddle. The Seer does riddles. I am too old.", "vell_old");
        }

        // ---- the Keywright: the key he cut, bent, and straight again
        IEnumerator TalkBit()
        {
            if (Has("item_sprung") && Has("vell_master") && !Has("vell_adequate")) { yield return BitHears(); yield break; }
            int n = Bump("vell_bit");
            if (Has("vell_bentkey") && !Has("vell_master"))
            {
                yield return Say("Bit", "That is... give that here. Gently. Gently!| I cut this. I cut this when I was Shank's age. It opens every door in the wall.| Somebody used it to open a jar.", "vell");
                Sfx.Play("clank", 0.7f, 0.1f);
                yield return Wait(0.5f);
                Sfx.Play("clank", 0.8f, 0.1f);
                yield return Wait(0.5f);
                Sfx.Play("unlock", 0.9f, 0f);
                yield return Say("Bit", "There. Straight.| It is yours to carry. We all heard the ring: the wall has made up its mind about you.| Do not open jars with it.", "vell");
                Set("vell_master");
                yield return ItemGet("vell_masterkey", "You got the {g}KEYWRIGHT'S MASTER KEY{/}!^It opens every door the Vell have ever shut.| They have asked you, very politely, to shut them again after.| There is one in the Hour Room that has never had a sign on it.");
                yield break;
            }
            yield return Say("Bit", Has("vell_master")
                ? !Has("vl_curtain") && !Has("vl_inside") && n % 2 == 0
                    ? "There are doors of ours in other people's walls, no higher than your belt. You will have walked past them.| They all come out in one place. It is at the end of the lane, and it has been telling everybody that it is not a shop."
                    : "Every lock wants to open. It is only waiting to be asked properly.| You have the thing that asks. Ask nicely."
                : n == 0 ? "A key! No. A man. Never mind, come in, mind the hot end.| I cut keys for doors that have not been built yet, on the grounds that they will be. It is steady work."
                : n == 1 ? "There is one key that opens everything in this wall. I made it. I have never been so proud, or so worried.| It went missing before the long night. I tell people it is somewhere safe.| It will be, when I find it."
                : "Every lock wants to open. It is only waiting to be asked properly.| That is the whole trade. Do not tell the others I told you.", "vell");
        }

        /// <summary>What of theirs he is carrying this moment, for his pack (their things are given on, one for the next): its picture, its name, and what is known of it. Null when it is nothing.</summary>
        public static string[] VellCarried
        {
            get
            {
                if (Has("vell_master")) return new[] { "vell_masterkey", "Keywright's Master Key", "It opens every door the Vell have ever shut.|They have asked you, very politely, to shut them again after." };
                if (Has("vell_bentkey")) return new[] { "vell_bentkey", "Bent Brass Key", "Whatever it opened last, it opened badly.|There is a keywright at the top of the first stair in the lane. He will want to see this." };
                if (Has("vell_promise") && !Has("vell_rung")) return new[] { "vell_promise", "Quiet-Hour Promise", "Good for one hour of quiet. Payable to the bearer.|The oldest ringer, up in the Bell Loft, rings for nothing else." };
                if (Has("vell_sand") && !Has("vell_promise")) return new[] { "vell_sand", "Pinch of Hourglass Sand", "One minute, near enough. It will not keep still.|The Seer's pearl is paid in minutes." };
                if (Has("vell_wick") && !Has("on_vl_bridge")) return new[] { "vell_wick", "Dry Lantern Wick", "Never lit. It smells, very faintly, of cold water.|The warden at the Sunken Gate has been burning his spare for forty nights." };
                return null;
            }
        }
    }
}
