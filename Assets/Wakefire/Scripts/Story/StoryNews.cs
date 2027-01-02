// The town hears about it. When the god has asked for his five more minutes, and again when he has asked for ten, everybody who can be met in
// the town's dream has one thing to say about it before whatever he always says: once each. The oracle sees as far as the end of the chapter he
// is in (StoryRegion.cs, TalkUmmi).
using System;
using System.Collections;
using System.Collections.Generic;

namespace Wakefire
{
    public partial class Story
    {
        /// <summary>By the key he is counted under and the name he speaks under (two people of two places may share a key): what he says after the five, and after the ten.</summary>
        public static readonly Dictionary<string, (string name, string five, string ten)> NewsWords = new Dictionary<string, (string, string, string)>
        {
            // ---- the gate square
            ["dreamer"] = ("Fishmonger", "There was an earthquake at the palace when he turned over. The east wing has come off.| We are calling it a summer house.",
                                         "We saw the sun come up, from the palace.| Well. We saw it think about it."),
            ["figseller"] = ("Fig Seller", "He asked you for five more minutes, and you let him have them for NOTHING?| Never go to market, watchman. Promise me.",
                                           "Morning! I had three customers in front of me. I said 'good morning', and then it wasn't.| You can't get custom back after a thing like that."),
            ["dur_child"] = ("Dur, age six", "I heard him! The big one! He said what I say!| ...Does it work for him too?",
                                             "There's a light on in the sea. I'm not scared of it.| I only wanted somebody to know that it was there."),
            // ---- its houses
            ["watch_a"] = ("Iddin", "Did somebody knock the board? Just then? It was a four. It was a FOUR.| ...He turned over. Of course he did. He isn't even playing.",
                                   "It was light! I saw the board! It was a FOUR!| ...It's a one now. Nobody touch anything."),
            ["watch_b"] = ("Hadad", "He stirred, and I was already standing.| If anybody asks. I was already standing.",
                                    "For one breath I was relieved.| Not BY anybody. I was just relieved."),
            ["watch_c"] = ("Watchman", "If HE can have five more minutes, I want five more minutes. I want them in the book.",
                                       "That was it, wasn't it? That was my rest day.| That one breath."),
            ["prisoner"] = ("Prisoner", "He turned over, and the whole lock-up jumped a foot to the left.| A year with a spoon. He did it with his ELBOW.",
                                        "I saw daylight. All the way down the hole. I got a good look at it.| I think I'll stop where I am."),
            ["ilubani"] = ("Ilu-Bani", "When he moved, the box moved. I have had it open and counted it twice.| It is all there. It was never all there before. I don't like it.",
                                       "There was sunlight on the box. For one breath anybody could have seen it.| I have been lying across it since."),
            ["servant"] = ("Servant", "'Five more minutes', and not a soul raised his voice to him.| I have been in the wrong service.",
                                      "Morning came. I had the tray halfway up the stair. Then it went.| He will say that the milk is cold."),
            ["wife"] = ("Lady Belit", "'Five more minutes.' They all say it. I think that somebody teaches them.",
                                      "I heard him, downstairs. For one breath he was awake, and he said 'the CEDAR'.| Then it was night again. I was quite glad of it."),
            ["master"] = ("The Master", "'Five more minutes.' I have had that from better boys than him.| He may stand in the corner of the sky until he is sorry.",
                                        "'Ten more minutes.' It is the same excuse, with a larger number in it.| At least somebody has been doing his arithmetic."),
            ["lampseller"] = ("Lamp Seller", "He stirred, and I thought: that's it. Sunrise. I'm ruined.| Then he went back to sleep. I have never felt so close to a god.",
                                             "One breath of sun. ONE. I have gone grey.| And now there is a fog, and nobody can find his own feet without a lamp. I take it back. I take back everything."),
            // ---- the lower town
            ["hesha"] = ("Hesha", "He turned over, up there. Did you feel it?| Every loaf in here slid to one side. They're all looking at the temple now.",
                                  "It ROSE! All of it, all at once! I had forty nights of bread for as long as it takes to breathe in.| ...And then out. I don't want to talk about it."),
            ["kesh"] = ("Kesh", "I heard it. Every pot, off the shelf, at once. The boy says that it was the GOD.| I have asked him to put that in writing.",
                                "It got light, and I had a look at that shelf.| I have had a word with the god about it. I have had several with the boy."),
            ["taxman"] = ("Tax Collector", "Five more minutes, he told you? Five minutes of whose?| I have put them down as owed.",
                                           "Ten more, on top of the five. That is fifteen minutes he is behind.| They always start small."),
            ["flourboy"] = ("Baker's Boy", "Did he wake up? Can I stop guarding it now?| ...He went back to sleep? Then so did the goat. I'd better not.",
                                           "It went white outside. All of it. I thought it was the flour.| I thought it had got OUT."),
            ["lover"] = ("Young Man", "When he turned over, she turned over. She said a name.| It wasn't mine. But it had some of the same letters in it.",
                                      "There's a fog out there now, and she can't see me for it.| She couldn't see me before. But now it's nobody's fault."),
            ["dog"] = ("Dog", "Something big rolled over in the sky, and I barked at it.| From behind the well. It still counts.",
                              "There's a light on under the sea. I dug down to have a look.| It was the wrong hole. It's a good hole, though."),
            // ---- its houses
            ["urbau"] = ("Urbau", "Five more? MINUTES? I wasn't counting minutes. Now I shall have to start again.",
                                  "Ten. On top of five. On top of forty nights.| ...Hold up some of your fingers. I have run out."),
            ["granny"] = ("Grandmother", "'Five more minutes.' My husband said that every morning for forty years.| I never once let him have them. You see what happens.",
                                         "That was a morning, that was. A short one. I have had longer ones and done less with them.| Bring it back, and we'll do it properly."),
            ["cat"] = ("Cat", "Something turned over. I opened one eye.| You're welcome.",
                              "The sun came in, found the bed, and left.| We understood each other."),
            ["alewife"] = ("Alewife", "He turned over, and every jar in the house rang.| One of them is ringing still. I think that it's empty. I think I know who.",
                                      "It got light, and I said 'we're closed'. It got dark, and I said 'we're open'.| One breath. I have never had to be so quick."),
            ["drinker_b"] = ("Regular", "'Five more minutes.' I have said that at closing time every night for twenty years.| I never thought anybody was LISTENING.",
                                        "I saw the sun come up, and I swore I would never touch another drop.| ...It went down again? Oh, good."),
            ["potboy"] = ("Apprentice", "The ground jumped, and they all came off the shelf. ALL of them. And nobody could say it was me!| It was the best night of my life.",
                                        "It got light, and I could see how many I've broken.| I liked it better before."),
            ["clerk"] = ("Clerk", "Five more minutes. Is that rest, or is it absence?| They go on different tablets.",
                                  "One morning. One breath long. Not announced. Not applied for.| I can't tax it, and I can't send it back."),
            ["oldfisher"] = ("Old Fisherman", "He turned over. I had it through the floor before anybody.| You don't get that in a bed.",
                                              "The sun's in the harbour. I could have told them that. I watched it go in.| Nobody asks a man on a floor."),
            // ---- the sea cliffs
            ["abunur"] = ("Abu-Nur", "Every fish in the cove said it at the same moment he did. 'Five more minutes.'| I have never been so close to giving it up.",
                                     "There's a light on under the harbour. Thirty years I've fished over the top of that.| I never once thought to knock."),
        };

        /// <summary>How far the town's news has got: nothing yet, the five minutes, the ten.</summary>
        public static int News => Has("chapter2_done") ? 2 : Has("chapter_done") ? 1 : 0;

        /// <summary>He has heard what happened up there, and has something to say about it before anything else: once after each.</summary>
        bool NewsHeard(string key, string name, out string word)
        {
            word = null;
            int k = News;
            if (k == 0 || Has("news" + k + "_" + key) || !NewsWords.TryGetValue(key, out var w) || w.name != name) return false;
            Set("news" + k + "_" + key);
            word = k == 2 ? w.ten : w.five;
            return true;
        }

        /// <summary>What the oracle sees once he has been up there: as far as the end of the chapter he is in, and never the stairs in the middle of it. Nothing of this in the
        /// first chapter (null). asked: how often he has come to her about it.</summary>
        public static string[] UmmiSees(int asked)
        {
            if (News == 2)
                return Has("item_anchor") ? new[] { asked % 2 == 0 ? "You have something now that stays where it is put. Hold on to it.| I see a good deal coming that does not."
                                                                   : "It gets bigger after this. Bring a coat.| No. Bring snacks. The snacks are very clear." }
                     : Has("on_harbour_fire") ? new[] { asked % 2 == 0 ? Has("pr_told") ? "She knows that she is in, now. I heard the log shut.| Her master has a chest, and there is something in it for you. " + (Has("dead_pr_bower") ? "He said so himself." : "There is a noise forward that he would like seen to first.")
                                                                                          : "You lit it. I saw the light, and then I saw what the light was on.| There is a ship leaning on the end of the harbour who has been waiting forty nights to be told that she is in. Go and be polite to her."
                                                                       : Has("on_pr_brow") ? "You have put a plank out for her, so there is a way into her awake.| I had not seen that coming. I was looking at the snacks."
                                                                       : "There is no way into her awake. I have looked at it from both sides.| Lie down first. You are good at that." }
                     : asked == 0 ? new[] { "Ten more minutes. He is getting no better at it.| So let him lie. Go and get the other one up.",
                                            "The sun went down into the {g}harbour{/} forty nights ago, the way it does, and nobody called it back. Now it has put its light on.",
                                            "You know the {g}fish stairs{/}, at the edge of this town? Three steps, and then the sea.| That is awake." }
                     : new[] { "Down for the sun.| I used to say 'down for snacks'. I was hungry, and I had only seen the first half of it." };
            if (News == 1)
            {
                const string key = "The gate up there wants a key. The High Priest is lying on it.| He knows. He's sorry.";
                if (Has("item_horn")) return new[] { "You have it. I can hear you not blowing it.| Top of the {g}ziggurat{/}. And stand well back. He wakes up elbows first." };
                if (asked == 0)
                {
                    const string five = "Five more minutes. I know. I have been saying it in my sleep for forty nights, and nobody wrote it down.",
                                 king = "Only one thing ever got him up: a horn, at sunrise. A king had it buried with him.| That is up on the {g}Hill of Sleepers{/}, above the terraces. Mind the queue.";
                    return Has("item_hillkey") ? new[] { five, Has("queue_passed") ? king.Replace(" Mind the queue.", "") : king } : new[] { five, king, key };
                }
                return new[] { Has("item_hillkey") ? "Up the hill for the horn. Down the hill with the horn.| I see both ends of it quite clearly. I never see the middle. I am told that the middle is stairs." : key };
            }
            return null;
        }

        /// <summary>...and what she says in her sleep, from then on: mostly about snacks. (What she says in the first chapter: TalkUmmiAsleep.)</summary>
        static string[] UmmiMumbles => News == 2 ? new[]
        {
            "It's only resting...| it put its light on...| they always put a light on...",
            "Heave...| and heave...| there's nobody on the oars, you know...",
            "Snacks...| fish, this time...| so much fish...",
        }
        : new[]
        {
            "Mind the queue...| it's longer than it looks...| so is the hill...",
            "Four hundred years...| and not a wink...| somebody should sing to him...| and bring him a snack...",
            "Ten more minutes...| no, that's later...| forget I said that...",
        };

        /// <summary>What he has to say about it, if it is news to him; or else what he always says.</summary>
        IEnumerator Or(string key, string name, string voice, Func<IEnumerator> always)
        {
            if (NewsHeard(key, name, out string word)) yield return Say(name, word, voice, true);
            else yield return always();
        }
    }
}
