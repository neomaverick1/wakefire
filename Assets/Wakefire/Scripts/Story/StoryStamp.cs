// "You may tell the harbour master that the Prompt is in." So says her master, in the dream he is still awake in; and the harbour master says that she is not, and that he will
// not stamp her in until she is. He went down for a minute, forty nights ago, to stamp one thing. Somebody can go and tell him. It settles the one man's night, and the other's,
// and a ship the size of a thumb goes on to her peg.
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public partial class Story
    {
        /// <summary>He has it from her master that she is in, and may say so.</summary>
        static bool PromptKnown => Count("pr_master") > 0 || Has("item_anchor");

        IEnumerator PromptIsIn()
        {
            const string who = "Nabu-Shum";
            if (Bump("nabu") == 0)          // (they have not met: whom he has been billing has to be said first)
            {
                yield return Say(who, "You. You are in my harbour without a berth.", "priest", true);
                yield return Say(who, "So is the sea. Forty nights it has lain in my harbour without a permit, at a shekel a night.| I have written to it.", "priest", true);
            }
            yield return AzarSays("The Prompt is in.");
            yield return Say(who, "She is not. I would have seen her. I have had the stamp up for...| ...Who says so?", "priest", true);
            yield return AzarSays("Her master. It's in the log. 'Entered harbour at dusk precisely.'");
            yield return Say(who, "...PRECISELY.| With no fire to steer by?", "priest", true);
            yield return AzarSays("He's writing to somebody about that.");
            yield return Say(who, "He would. That's him.", "priest", true);
            yield return Narrate("He looks at the stamp as if somebody had only just put it into his hand.^Then he brings it down.");
            Sfx.Play("plate_down", 1f, 0f);
            PixelView.I.Shake(2, 0.3f);
            yield return Wait(0.6f);
            yield return Narrate("It is not a loud noise.^It goes all the way round the harbour, and comes back.");
            yield return Say(who, "{g}THE PROMPT. IN.{/}| On the hour. I never doubted it. I shall want that written down as well.", "priest", true);
            yield return Say(who, "...Then it is SHE who has lain here for forty nights, at a shekel a night. And I have been billing the sea.^I owe the sea forty shekels.| I have never owed ANYBODY.", "priest", true);
            yield return Say(who, "You are going that way. Take it. Quickly. Before I count it.", "priest", true);
            Player.I.coins += 40;
            Sfx.Play("coin_big", 0.9f, 0.02f);
            yield return AzarSays("I'll see that it gets there.");
            yield return Say(who, "Berth six. Tell her master.", "priest", true);
            Set("pr_stamped");
        }

        IEnumerator MasterHears()
        {
            const string who = "Master Igmil";
            yield return AzarSays("Berth six. He's stamped you in. On the hour.");
            yield return Say(who, "Berth six?| I am IN berth six. I am also in five, and some of the wall.", "man", true);
            yield return Say(who, "...On the hour, though. He put that? He stamped it?", "man", true);
            yield return AzarSays("On the hour.");
            yield return Narrate("He shuts the log.^It is the first time in forty nights that there has been nothing to put in it.");
            yield return Say(who, "Then I was not late.| Thank you, watchman. I had begun to wonder.", "man", true);
            Set("pr_told");
        }

        /// <summary>What there is to read and to look at in the harbour office, once she is stamped in.</summary>
        public static string OnceStamped(string s, string say)
        {
            if (say.Contains("{t}THE PROMPT. DUE TONIGHT.{/}"))
                return say.Substring(0, say.IndexOf("| Six:", System.StringComparison.Ordinal)) + "| Six: {t}THE PROMPT. IN.{/}^And under it, in the same hand, a good deal smaller: {t}ON THE HOUR.{/}";
            if (s == "in_rack_berths") return "The berth book. One tablet for every night a ship has lain in Ashkel.^Forty of them say the same five ships, at a shekel a night each.| The one on top is new, and it says six. The hand is beautiful.";
            if (s == "in_harbour_model") return "The harbour, on a table, in wood, with a ship the size of your thumb on every berth.^The sixth is on her peg.| Nobody has been up here. You look at her for a while. She has been put down very carefully, by somebody with his eyes shut.";
            if (say.StartsWith("The harbour master's bed.")) return say + "| It is stamped. He has not come up yet.";
            return say;
        }

        void SixthShip()
        {
            foreach (var pr in Map.Current.props)
                if (pr && pr.data != null && pr.data.s == "in_harbour_model")
                {
                    pr.sr.sprite = Map.GetSprite("in_harbour_model_6", pr.data.px, pr.data.py);
                    Map.Normals(pr.sr, "in_harbour_model_6_lin");
                }
        }
    }
}
