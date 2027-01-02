// The Rook: granite people who sit on the roofs. They sat down when the wall was new, and they get up when a storm bell is struck (World/Roofs.cs has the rule of it).
// They hardly ever say anything, and think standing perfectly still together is a conversation: so the button only looks at them, and what they say they say to somebody who
// has stood still beside them for a couple of breaths.
//
// How the oldest of them is come to:
//   the watchman's hut, its door bricked up: the biggest of them pushed in front of it, as stone, and the bell struck       -> a bronze rod        (rook_rod)
//   ...set in the third socket, by the stair                                                                                 -> a third pole        (rk_rod_set)
//   the warden of the gate: ten breaths on the two hollows in front of him, whatever comes down                             -> the gate            (rk_gate_open)
//   what the watch over there has in a chest, and calls evidence                                                            -> a herald's bell     (rook_clapper)
//   ...given back to the one it was taken from: he flies                                                                                           (rk_belled)
//   the hour ended while he is on the third pole, and the bell struck again: the bolt comes down it                         -> no more fog         (rk_fog_gone)
//   the oldest, under the spire                                                                                             -> patience            (item_patience)
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public partial class Story
    {
        static readonly Rect NoGap = new Rect(0, 0, 0, 0);
        static Rect OnMap(float x0, float y0, float x1, float y1) { Vector2 a = Map.ToWorld(x0, y1), b = Map.ToWorld(x1, y0); return new Rect(a, b - a); }

        /// <summary>One of them, where the map has it. kind: crawler, monk, warden, brute, herald, elder. stone: what there is to see of it while it is one.</summary>
        Roofs.One Rook(string id, Vector2 at, string kind, string stone, params Vector2[] ledges)
        {
            var n = Npc.Create(id, at, "rook_" + kind, "stone", WorldLayer.Waking, Facing.Down, true);
            n.voice = kind == "elder" ? "rook_old" : kind == "crawler" ? "rook_small" : "rook"; n.snore = null;
            n.turnsToTalk = false; n.statue = true;
            n.talk = () => RookLookedAt(id, stone);
            return Roofs.I.Put(n, kind, ledges);
        }

        bool SpawnRook(string who, Vector2 at)
        {
            if (!who.StartsWith("rook_")) return false;
            if (!Roofs.I || Roofs.I.gameObject != Map.Current.gameObject) Roofs.Begin(Map.Current);
            switch (who)
            {
                case "rook_nib":
                    Rook(who, at, "crawler", "A gargoyle, sitting on the edge of the roof and looking over it" + (Has("sky_rain") ? ", in the rain, as if it had paid for the seat." : ". Whoever carved it carved the rain on it as well.") + "^You would swear it was facing the other way when you came up the ladder.");
                    return true;
                case "rook_corbel":
                    {
                        var o = Rook(who, at, "crawler", "A gargoyle, crouched as if it were about to jump. It has been about to jump for a very long time.", at, Map.ToWorld(260, 394), Map.ToWorld(540, 394));
                        o.gaps = new[] { NoGap, OnMap(248, 368, 272, 400), OnMap(528, 368, 552, 400) };
                        return true;
                    }
                case "rook_finial":
                    {
                        var o = Rook(who, at, "herald", "A gargoyle with its wings out, on top of a pole. Bronze bells hang all round its collar, green with weather.^There are gaps for nine. There are eight.", at, Map.ToWorld(296, 438), Map.ToWorld(448, 326));
                        o.high = 2.2f; o.n.lift = o.high;
                        return true;
                    }
                case "rook_gable":
                    Rook(who, at, "monk", "A gargoyle, sitting on its heels with its hands together. There is a bird's nest in its lap.^The nest is very old, and very tidy.");
                    return true;
                case "rook_lintel":
                    if (Has("rk_wall_down")) RookLintel(Map.ToWorld(110, 366), false);
                    return true;
                case "rook_eave":
                    Rook(who, at, "warden", "A gargoyle in armour, with a long axe, by a gate. The armour is real. So is the axe.^In the slab in front of it there are two hollows, side by side.");
                    return true;
                case "rook_buttress":
                    Rook(who, at, "warden", "Another one in armour. This one is looking the other way, out over the roofs.^Somebody has hung a small lamp on its elbow, a long time ago, and it has let them.");
                    return true;
                case "rook_gutter":
                    Rook(who, at, "crawler", "A gargoyle, bent over a chest with its chin on its claws.^It looks like a cat that has been told to guard something, and has thought about it, and is going to.");
                    return true;
                case "rook_keystone":
                    Rook(who, at, "elder", "The oldest thing on the roof, and one of the roofs is older than the city. Moss has got as far as its eyebrows.^It is leaning on a staff with a small iron spire on top of it. It is the same spire as the one behind it. The staff looks older.");
                    return true;
            }
            return false;
        }

        /// <summary>The biggest of them, once he has done what he is for.</summary>
        public void RookLintel(Vector2 at, bool awake)
        {
            var o = Rook("rook_lintel", at, "brute", "The biggest of them, sitting beside what used to be a wall. There is brick dust on his knuckles.^He looks as if he were asleep after dinner.");
            if (awake) o.n.Settle("idle");
        }

        /// <summary>The button, in front of one of them: it is looked at. Awake, it looks back.</summary>
        IEnumerator RookLookedAt(string id, string stone)
        {
            if (id == "rook_finial" && Has("rk_belled")) stone = stone.Replace("There are eight.", "There are nine.");
            if (!Roofs.StormHour) { yield return Narrate(stone); yield break; }
            int n = Bump("rk_button");
            yield return Narrate(n == 0 ? "It looks at you. It goes on looking at you. It does not seem to mind how long.^Then it looks at your feet, which you have just moved."
                               : n == 1 ? "It waits. You have the feeling that whatever it is waiting for, it is not something you do.^It is something you stop doing."
                                        : "Its eyes go to your feet.^(They talk to people who {g}stand still{/}.)");
        }

        IEnumerator RookLine(Npc n, string name, string text)
        {
            n.anim.Play("talk", n.facing, true);
            yield return Say(name, text, n.voice);
            if (n) n.anim.Play("idle", n.facing, true);
        }

        // ------------------------------------------------------------------------------ what they say to somebody who stands still
        public IEnumerator RookSays(Roofs.One o)
        {
            var n = o.n;
            int k = Bump("says_" + o.id);
            switch (o.id)
            {
                case "rook_nib":
                    if (k == 0) yield return RookLine(n, "Nib", "You stood still.| People who come up here mostly walk about.");
                    else if (k == 1) yield return RookLine(n, "Nib", "I watch the road. There's a road down there. I've watched it since it was a path.^Nothing's happened on it yet.| I think it's about to.");
                    else { yield return RookLine(n, "Nib", "Ring her, and we're up. Ring her again, and we're down. Where we stop, we stop.| That's all of it. That's a long talk, for me."); o.spokenOut = true; }
                    break;
                case "rook_corbel":
                    if (k == 0) yield return RookLine(n, "Corbel", "Chimney. West. East. Chimney. West. East.| I like to keep moving.");
                    else { yield return RookLine(n, "Corbel", k % 2 == 1 ? "You can walk on me when I'm down. I don't mind.| Nobody's ever asked. They go round. There isn't a round." : "Stop me wherever you like. I'm comfortable anywhere. It's a gift."); o.spokenOut = true; }
                    break;
                case "rook_finial": yield return RookHerald(o); break;
                case "rook_gable": yield return RookMonk(o, k); break;
                case "rook_lintel":
                    if (k == 0) yield return RookLine(n, "Lintel", "One.| It was one punch.");
                    else { yield return RookLine(n, "Lintel", k % 2 == 1 ? "They say, mind how you go. They say, gently.| I say, where." : "Is there another wall?| No. Don't make one up to be kind."); o.spokenOut = true; }
                    break;
                case "rook_eave":
                    if (Has("rk_gate_open"))
                    {
                        yield return RookLine(n, "Warden Eave", k % 3 == 0 ? "You stood well.| I have told nobody. There is nobody to tell."
                                                                     : k % 3 == 1 ? "The gate is open. I am still holding it. That is a different thing from holding it shut. It took some learning."
                                                                                  : "You are looking at my lichen. This patch was a hundred years on one watch. That one was three hundred.| It won't grow on anybody who fidgets. So it is worth wearing.");
                        o.spokenOut = true;
                    }
                    else
                    {
                        yield return RookLine(n, "Warden Eave", Has("rk_told_feet") ? "There. Ten breaths. As we do it." : "Nobody goes over who can't keep still. It's a narrow roof.| There are two hollows in that slab. Those are my feet, from before I moved up.^Stand in them. Ten breaths. As we do it.");
                        Set("rk_told_feet"); o.spokenOut = true;
                    }
                    break;
                case "rook_buttress":
                    yield return RookLine(n, "Warden Buttress", k == 0 ? "There is a warden on the other side of that gate. Four hundred years, and we have never met.| I hear he is good."
                                                              : Has("rk_gate_open") ? "So that is what he looks like.| ...Shorter." : "He knocked, once. I knocked back. That was a good century.");
                    if (k > 0) o.spokenOut = true;
                    break;
                case "rook_gutter":
                    yield return RookLine(n, "Gutter", Has("chest_rk_gate_chest") ? "You took it. Good. It was ticking me off. It was RINGING me off." : k == 0 ? "Evidence.| There was a noise. It was this. So we put it in here, and then there wasn't." : "You can have it. I've stopped being sure what it's evidence of.");
                    if (k > 0) o.spokenOut = true;
                    break;
                case "rook_keystone": yield return RookElder(o, k); break;
                default: o.spokenOut = true; break;
            }
        }

        IEnumerator RookHerald(Roofs.One o)
        {
            var n = o.n;
            if (Has("rk_belled"))
            {
                if (Has("ck_goes") && Bump("rk_finial_nine") % 2 == 0) { yield return RookLine(n, "Finial", "I've got an hour now. Nine. I do it every night.| It's the best one. It's got as many in it as I have."); o.spokenOut = true; yield break; }
                yield return RookLine(n, "Finial", Has("rk_fog_gone") ? "Did you see it? Down the pole, through the feet, and out at the ears.| I felt that in my BELLS." : Has("rk_rod_set") ? "A third pole! I'd forgotten what the middle felt like.| When she's struck, whatever's coming down comes down where I am. I don't steer. I only stand there." : "Two poles. There used to be a third, by the stair. The best one. You could see the whole sky from it.| The watchman took the rod in, one winter, and then somebody bricked up the watchman's.");
                o.spokenOut = true; yield break;
            }
            if (Has("rook_clapper"))
            {
                yield return Narrate("You hold up the little bronze bell.^For somebody who can stand still for three days, he takes it very quickly.");
                Sfx.Play("vell_bell", 0.9f, 0f); yield return Wait(0.5f);
                Clear("rook_clapper"); Set("rk_belled");
                yield return RookLine(n, "Finial", "There. THERE. That's me. That's what I sound like!| A herald nobody hears coming is only a large bat. I have been a large bat for forty nights.");
                o.spokenOut = true; yield break;
            }
            int k = Bump("rk_finial_wants");
            yield return RookLine(n, "Finial", k == 0 ? "Listen.| ...No. That's the trouble. You should have heard something. Third from the left.^There's a bell gone off my collar, and I don't fly without it. It wouldn't be fair on people."
                                                    : "The watch has it. Over the bridge, other side of the gate. They heard a noise, and it was mine.| I'd go and ask. But they'd hear me not coming.");
            if (k > 0) o.spokenOut = true;
        }

        IEnumerator RookMonk(Roofs.One o, int k)
        {
            var n = o.n;
            if (k == 0) { yield return RookLine(n, "Gable", "You have a question.| It isn't ripe."); yield break; }
            if (k == 1) { yield return RookLine(n, "Gable", "Everybody down there shut their eyes, and somebody is keeping what they saw.| We don't shut ours. We only stop using them. There is less to take."); yield break; }
            if (!Has("rk_monk_lost"))
            {
                if (k == 2) { yield return RookLine(n, "Gable", "We'll play a game. Whoever moves first has lost.| I played the hill, once. It was close."); Set("rk_monk_game"); yield break; }
                Set("rk_monk_lost");
                yield return Narrate("You look at him. He looks at you. Rain runs down his nose, and stops at the end of it, and thinks about it.");
                Sfx.Play("rook_beads", 0.9f, 0f);
                yield return Wait(0.5f);
                yield return Narrate("A bead clicks.");
                yield return RookLine(n, "Gable", "...| That was the bead.| No. Fair is fair. The bead is mine. You have beaten me, and I have only ever been beaten by a hill.");
                yield return GiveItem("vessel");
                o.spokenOut = true; yield break;
            }
            yield return RookLine(n, "Gable", k % 2 == 0 ? "The birds left in the spring that didn't come. I am keeping it for them.| They will want the same lap. They always do." : "I have been thinking about your question. Ask it again when there is a morning. It will have gone.");
            o.spokenOut = true;
        }

        IEnumerator RookElder(Roofs.One o, int k)
        {
            var n = o.n;
            if (!Has("item_patience"))
            {
                int j = Bump("rk_elder");
                if (j == 0) { yield return RookLine(n, "Keystone", "I remember the first bridge. It was a plank.| I remember the first tower. It was two planks."); yield break; }
                if (j == 1) { yield return RookLine(n, "Keystone", "Before that there was only weather.| It was better weather."); yield break; }
                yield return RookLine(n, "Keystone", "You came up through the fog, and stood in front of me, and said nothing.| Do you know how long it is since anybody said nothing to me?");
                Set("item_patience");
                yield return ItemGet("rook_feather", "You got {g}PATIENCE{/}! It looks like a feather, and weighs as much as a doorstep.^{g}Stand still{/} for a breath, and you are stone: nothing hurts you, and nothing looks at you twice. Move, and you are you again.");
                yield return RookLine(n, "Keystone", "It is only a small one. It is all anybody needs. Everything that comes at you in the dark is in a hurry.");
                o.spokenOut = true; yield break;
            }
            if (Has("ck_goes") && k % 2 == 0) { yield return RookLine(n, "Keystone", "I heard a nine.| It was a good nine."); o.spokenOut = true; yield break; }
            if (k % 3 == 2 && !Has("ck_goes")) { yield return RookLine(n, "Keystone", Has("ck_going") ? "There is a clock on the {g}square{/}, with a place on top for one of us.| It has begun to tick. So it wants striking. There is a slab for that, with two hollows in it. You would want to be heavier than you are."
                : "There is a clock on the {g}square{/}, with a place on top for one of us. When it ticked, we struck it.| Then it did not tick. So we did not strike. We are still not striking it. We are very good at it."); o.spokenOut = true; yield break; }
            yield return RookLine(n, "Keystone", k % 3 == 0 ? "This night is not new. I have sat through longer ones.| They all end the same way. Somebody gets up."
                : Has("ck_goes") ? "You had the three of us in one place.| Nothing fell off. I had expected something to fall off."
                : "The quiet ones are under the wall. The loud ones are under the cliff. We are on top of everybody.| If you ever get the three of us in one place, hold on to your helmet.");
            o.spokenOut = true;
        }

        // ------------------------------------------------------------------------------ what happens up there, the first time it does
        public IEnumerator RookFirst()
        {
            yield return Wait(0.6f);
            yield return Narrate("The bell goes on and on. " + (Has("sky_rain") ? "It was raining already. Now it is raining on purpose." : "Clouds come over the " + (Sky.Day ? "sun" : "moon") + " as if they had been sent for.")
                                 + "^All along the roofs, in the rain, small orange lights come on, two by two.| They are eyes.");
        }
        public IEnumerator RookPunched() { yield return Narrate("It was one punch.^Behind where the bricks were there is a small dark room, and a chest in it that nobody has opened since before your grandfather."); }
        public IEnumerator RookFogGone()
        {
            yield return Narrate("The bolt comes down the pole, and through him, and out into the fog, and for as long as a blink you can see every stair.^When you have finished blinking there is no fog.");
            yield return Say("Finial", "...Ha.| Ha! Did anybody else SEE that?", "rook");
        }
        public IEnumerator RookMoved() { yield return Say("Warden Eave", "You moved.| From the beginning.", "rook"); }
        public IEnumerator RookPassed() { yield return Say("Warden Eave", "...| You stand like a wall.| That was a compliment. I give one a year. Go through.", "rook"); }

        /// <summary>The socket by the stair, with nothing in it.</summary>
        public IEnumerator RookSocket()
        {
            if (Has("rk_rod_set")) { yield return Narrate("The rod stands up out of its socket as if it had never been away.^It hums, very slightly, whenever a cloud goes over."); yield break; }
            if (!Has("rook_rod")) { yield return Narrate("A stone socket on the edge of the roof, like the ones the other two poles stand in. There is nothing in it but " + (Sky.Raining ? "rain" : Sky.Cold ? "snow" : "dust") + ".^The stone round it is black, in a star. Whatever stood here used to be hit by things."); yield break; }
            Clear("rook_rod"); Set("rk_rod_set");
            Sfx.Play("rook_thud", 1f, 0f); PixelView.I.Shake(1, 0.15f);
            var r = Map.Current.Find("rk_rod"); if (r) r.sr.enabled = true;
            yield return Wait(0.3f);
            yield return Narrate("You let the rod down into its socket. It goes in with a sound like a full stop.^That makes three.");
        }

        /// <summary>One of them on a roof or a wall in one of the towns, being a statue (World/Sitter.cs).</summary>
        public IEnumerator SitterLooked(bool open)
        {
            if (open) yield return Narrate("The gargoyle's eyes are open.^They are the colour of coals, and they are looking at your feet.");
            else if (Has("rk_first_hour")) yield return Narrate("One of the Rook, a long way from home, being a statue.^It is very good at it. You say nothing. You think it is pleased.");
            else yield return Narrate(Bump("sitter_seen") == 0 ? "A gargoyle, being no trouble to anybody.^You walk this round every night. You do not remember a gargoyle." : "A gargoyle. You have seen this one before.^Not here.");
        }

        /// <summary>What of theirs he is carrying, for his pack. Null when it is nothing.</summary>
        public static string[] RookCarried
        {
            get
            {
                if (Has("rook_rod")) return new[] { "rook_rod", "A Bronze Rod", "As tall as two of you, with a bent tip and a bar worn by toes.|There is an empty socket up on the roofs, by the stair." };
                if (Has("rook_clapper")) return new[] { "rook_clapper", "Somebody's Bell", "Very small, very old, and louder than it looks.|It belongs on a collar, third from the left." };
                if (Has("item_patience")) return new[] { "rook_feather", "Patience", "Stand still for a breath, and you are stone: nothing hurts you, and nothing looks at you twice.|Move, and you are you again." };
                return null;
            }
        }
    }
}
