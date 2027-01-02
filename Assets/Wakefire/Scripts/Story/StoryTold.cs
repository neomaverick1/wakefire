// Messages that were given to him and had nowhere to go. A great-grandmother on the hill asks for a small boy to be told that there is nothing in the dark; a smith under the cliff
// asks for the keywright in the old wall to be told that the work is adequate, which between those two peoples is the warmest word in sixty years; a grandmother has something to say about
// an oven; the day watch would like its captain to know that it held the watch house; and two sisters, back to back for nine years, each have
// something for the other. Each of them gets there now, and is answered.
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public partial class Story
    {
        // ------------------------------------------------------------------------------ the day watch held the watch house
        IEnumerator WatchTold()
        {
            const string who = "Dur, age six";
            yield return AzarSays("The day watch held the watch house, captain.");
            yield return Say(who, "I'm SIX.", "child", true);
            yield return AzarSays("They wanted you to know.");
            yield return Say(who, "Were they asleep?", "child", true);
            yield return AzarSays("They asked me to leave that part out.");
            yield return Say(who, "...Was anybody asleep STANDING UP?", "child", true);
            yield return AzarSays("One of them.");
            yield return Say(who, "HE can be captain after me.", "child", true);
            Set("watch_told");
        }

        // ------------------------------------------------------------------------------ the dark has no teeth
        IEnumerator DurTold()
        {
            const string who = "Dur, age six";
            yield return AzarSays("I met your great-grandmother. Up on the hill.");
            yield return Say(who, "She's DEAD.", "child", true);
            yield return AzarSays("She mentioned it.| She says there's nothing in the dark. She's looked.");
            yield return Say(who, "...ALL of it?", "child", true);
            yield return AzarSays("A hundred years of it.");
            yield return Say(who, "Then what about the teeth?", "child", true);
            yield return AzarSays("She made them up. So that somebody would come in for his supper.");
            yield return Narrate("He thinks about that for a long time.^Then he takes one step away from the fire, backwards, to see what the dark will do about it.| It doesn't do anything.");
            yield return Say(who, "...What was for supper?", "child", true);
            Set("dur_told");
        }

        /// <summary>...and ever after.</summary>
        IEnumerator DurBrave()
        {
            const string who = "Dur, age six";
            if (Has("braziers") && LitBraziers() < 3)
                yield return Say(who, "The fires went out again. I had a look, and there's nothing in it.| There IS something in it. It's got legs. But it hasn't got TEETH.", "child", true);
            else
                yield return Say(who, Bump("dur_brave") % 2 == 0 ? "I went all the way round the square. In the DARK.| I held on to the wall, but that was so the wall wouldn't mind."
                                                                 : "Don't tell the captain. He'd be so cross.| ...You can tell him about the teeth, though. He ought to know.", "child", true);
        }

        // ------------------------------------------------------------------------------ the oven is too hot
        IEnumerator OvenTold()
        {
            yield return AzarSays("Your grandmother says that the oven is too hot.");
            yield return Say("Hesha", "She's ASLEEP. She has been asleep for forty nights. How is she STILL...| ...Is it?", "baker", true);
            yield return Narrate("She opens the oven door, about a hand, and looks in.^It is. A little.");
            yield return Say("Hesha", "Don't you dare tell her.", "baker", true);
            Set("oven_told");
        }

        // ------------------------------------------------------------------------------ two sisters, back to back
        IEnumerator ElderSister()
        {
            const string who = "Elder Sister";
            if (Has("sisters_heard")) { yield return Say(who, "She undid four rows. I HEARD her.| Three would have done.", "baker", true); yield break; }
            if (Has("sister_said")) { yield return Say(who, "Well? It's fourteen steps.| I have never counted them.", "baker", true); yield break; }
            if (Count("sister_b") == 0) { yield return Say(who, "Tell my sister her selvedge is crooked.| No. Don't tell her anything. We don't speak.", "baker", true); yield break; }
            yield return AzarSays("Your sister said nothing.");
            yield return Say(who, "...In those words?", "baker", true);
            yield return AzarSays("In those words.");
            yield return Say(who, "Nine years ago I said 'what did you say?', and she said 'I said nothing'.| And I said 'FINE'.", "baker", true);
            yield return AzarSays("And then?");
            yield return Say(who, "That was it. That was the quarrel.^...Tell her that her selvedge is crooked.| This time, do tell her.", "baker", true);
            Set("sister_said");
        }

        IEnumerator YoungerSister()
        {
            const string who = "Younger Sister";
            if (Has("sisters_heard")) { yield return Say(who, "Tell my sister...| No. She knows.", "oracle", true); yield break; }
            if (!Has("sister_said")) { Bump("sister_b"); yield return Say(who, "Tell my sister I said nothing.| Use those words. She'll know what I mean.", "oracle", true); yield break; }
            yield return AzarSays("Your sister says that your selvedge is crooked.");
            yield return Say(who, "It is NOT.", "oracle", true);
            yield return Narrate("She looks.^She undoes three rows, and then a fourth, so that nobody can say it was three.");
            yield return Say(who, "...You can tell her that I heard.", "oracle", true);
            yield return AzarSays("She's right behind you.");
            yield return Say(who, "Don't be ridiculous. We don't speak.", "oracle", true);
            for (int i = 0; i < 3; i++)                                     // (a shuttle across, and the comb after it: two looms, and one sound)
            {
                Sfx.Play("ck_tick", 0.5f, 0.02f); yield return Wait(0.22f);
                Sfx.Play("piece_down", 0.35f, 0.02f); yield return Wait(0.3f);
            }
            yield return Narrate("Both looms start again. They are in step, thread for thread.^They have been in step for nine years. Nobody has ever mentioned it.");
            Set("sisters_heard");
        }

        /// <summary>The stool on the line between them, in the dream.</summary>
        public static string Stool(string say) => Has("sisters_heard") ? "The stool, exactly on the line.^In here there is a cushion on it. Half of it is red.| The seam is crooked. Nobody has said so." : say;

        // ------------------------------------------------------------------------------ and the key is adequate
        IEnumerator BitHears()
        {
            yield return AzarSays("The Tock cut a thread from your key. The smith says that it's good work.| No. I'm not to tell you that. It's adequate.");
            yield return Say("Bit", "...Adequate.| One of THEM said that?", "vell");
            yield return AzarSays("Loudly.");
            yield return Narrate("The file goes down. The hood is put straight. The file is picked up again, by the wrong end.");
            yield return Say("Bit", "Sixty years of hammering, down there, and not one word.| You may tell the smith that we can hear the rivets from here.^...You may say that they are on time.", "vell");
            Set("vell_adequate");
        }

        IEnumerator BellowsHears()
        {
            yield return AzarSays("Whoever cut that key can hear your rivets, all the way up in the wall.| I'm to say that they're on time.");
            yield return Say("Bellows", "ON TIME?| They SAID that? Them? Out LOUD?", "tock_big");
            yield return AzarSays("Quietly.");
            yield return Say("Bellows", "CINDER! CINDER! THEY SAY WE'RE ON TIME!| ...Sixty years I've been hitting this thing as hard as I can, in case anybody was listening.", "tock_big");
            Sfx.Play("tock_steam", 0.8f, 0.05f);
            PixelView.I.Shake(2, 0.4f);
            Set("tock_ontime");
        }
    }
}
