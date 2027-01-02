// What a thing says once he has done something about it himself. The maps carry the words as they are on the
// first day; here are the lines in them that stop being so, what it is that stops them, and what is so instead.
// A door that is shut and a door that opens go through here too. (Scene order goes down the whole list.)
using UnityEngine;

namespace Wakefire
{
    public partial class Story
    {
        /// <summary>One line: the deed (a flag; with a map in front, in that map alone; with # in front, a count that is no longer nought; *birds, no bird of the king's in sight),
        /// the words in the map, and the words after it.</summary>
        public struct After { public string deed, was, now; }

        const string Rope = "A post, and a rope as thick as your wrist made fast to it.^The rope goes out over the drop to the top of the drawbridge. Cut it and the bridge comes down.| It is a long way out for a blade. Not for something thrown.",
                     RopeEnd = "A post, and two turns of a rope as thick as your wrist.^The rest of it went down with the bridge.";

        public static readonly After[] Afters =
        {
            // Ashkel, and the harbour
            new After { deed = "figs_given", was = "She has not eaten a fig in forty years. She says she is keeping them.", now = "She has eaten one fig in forty years. It was not one of these." },
            new After { deed = "sisters_heard", was = "The sisters who weave here have not spoken to each other in nine years, or to the street in ten.",
                        now = "The sisters who weave here had not spoken to each other in nine years. They have now, by way of a watchman.| It was mostly about a selvedge." },
            new After { deed = "on_hf_bar", was = "The door at the foot of it is barred on the inside.", now = "The door at the foot of it is open. Nobody has come out to ask who did that." },
            new After { deed = "on_harbour_fire", was = "There was no dusk. He is still waiting for it, with the flint in his hand.", now = "There is room under it for two more words. You leave them to him." },
            // the ziggurat
            new After { deed = "on_z1_disc", was = "The sun is on the wall, and dull. Nothing is handing anything to anything.", now = "The sun is on the wall, and lit. You stood between the two of them and passed it on." },
            // the hill: its doors and its houses, once the dead are asleep
            new After { deed = "on_np_five_latch", was = "The bar is across the door on the inside.", now = "The bar was across the door on the inside, until you lifted it." },
            new After { deed = "chapter2_done", was = "Shut. From inside: knocking. Three knocks, a wait, three knocks.^He does not want to be let out. He is making sure that somebody is there.",
                        now = "Shut, and quiet.^There used to be knocking in there: somebody making sure that there was somebody out here. He has stopped wondering." },
            new After { deed = "chapter2_done", was = "The knocking stops.^Then, very quickly, a great many bolts.", now = "Nobody knocks back.^The bolts were never shot. He had been hoping that somebody would just come in." },
            new After { deed = "chapter2_done", was = "He is watching you.", now = "Not a sound from the coffin." },
            new After { deed = "chapter2_done", was = "Whoever is inside has had enough of the dark, and is not opening the door to any more of it.", now = "Through the door comes snoring, and it is the work of a professional." },
            new After { deed = "chapter2_done", was = "Inside, a bar is lifted.| {g}'That's more like it,'{/} says somebody.", now = "Inside, the snoring gets up, lifts a bar, and lies down again." },
            new After { deed = "chapter2_done", was = "He has not put his head on any of them. He is saving them.", now = "There is one gone from the top. He has started on them." },
            new After { deed = "chapter2_done", was = "Number nine is being read.", now = "Number nine has gone to bed with him." },
            new After { deed = "chapter2_done", was = "Through it, in whispers: an argument about whose turn it is to lie on the left.^Nobody is coming to the door until that is settled.",
                        now = "Through it: two people snoring, and taking turns.^Whatever they used to argue about, it has been settled." },
            new After { deed = "chapter2_done", was = "The argument has moved on to who left it open.", now = "Nobody wakes to say whose fault that is." },
            new After { deed = "chapter2_done", was = "{g}'We bolted that,'{/} she says.| {g}'We did,'{/} he says.", now = "Neither of them wakes." },
            // the three who built a clock
            new After { deed = "ck_goes", was = "Across the corner somebody has written: {t}NEVER AGAIN.{/}", now = "Across the corner somebody has written {t}NEVER AGAIN{/}, and somebody has been back since, and put a question mark after it." },
            // the king's tomb
            new After { deed = "#bearer_off", was = "Nobody has ever been relieved.", now = "Nobody had ever been relieved. You have seen to one." },
            new After { deed = "tomb_2/on_t2_bridge", was = Rope, now = RopeEnd },
            new After { deed = "tomb_hi/on_t3_bridge", was = Rope, now = RopeEnd },
            new After { deed = "*birds", was = " The old bird does not look round. It has heard gongs.", now = "" },
        };

        static bool Done(string deed)
        {
            if (deed[0] == '#') return Count(deed.Substring(1)) > 0;
            if (deed[0] == '*') return !Enemy.All.Exists(e => e is Vulture);
            int cut = deed.IndexOf('/');
            return cut < 0 ? Has(deed) : Game.I.CurrentMap == deed.Substring(0, cut) && Has(deed.Substring(cut + 1));
        }

        /// <summary>...and the lines that are not so in the dream. Only the sleepers are in it: the three peoples are awake, and the dead do not dream, so nobody of theirs is there behind a door.</summary>
        public static readonly After[] Dreamt =
        {
            new After { was = "On the other side of it there is an eye.| Neither of you says anything about it.", now = "There is no eye on the other side of it. Everybody in there is awake, so the dream hasn't got them." },
            new After { was = "A house. The light in it goes out as you come near, so as not to seem to be in.^Then it comes on again, so as not to seem rude.", now = "A house, and the light in it is on.^In the dream there is nobody in to put it out." },
            new After { was = "A curtain. There is somebody behind it.^{t}WE ARE NOT OPEN{/}, says a very small voice.| You had not asked.^{t}WE ARE NOT A SHOP{/}, it says.", now = "A curtain. In the dream there is nobody behind it, and nobody to say what it is not." },
            new After { was = "On the other side of it somebody is counting, very quietly, and has just got to you.", now = "In the dream there is nobody behind it. Whoever lives there is not asleep." },
            new After { was = "Behind the door a great many things are ticking. While you listen, one of them stops.", now = "Behind the door there is not a sound. Whoever works there is not asleep, or you would meet them here." },
            new After { was = "A long way down somebody is singing to a furnace. The furnace knows the chorus.", now = "In the dream nobody is singing. The furnace is doing the chorus by itself." },
            new After { was = "The window is looking at you. It blinks. It goes down about a hand, and pretends to be a pipe.", now = "In the dream nobody is looking out of it. You look in. It goes down a long way, and round a corner." },
            new After { was = "He is watching you.", now = "In the dream there is nobody here to mind. The dead don't dream." },
            new After { was = "Number nine is being read.", now = "Number nine is lying open. The dead don't dream, so nobody is reading it." },
            new After { was = "Shut. From inside: knocking. Three knocks, a wait, three knocks.^He does not want to be let out. He is making sure that somebody is there.", now = "Shut, and quiet.^In the dream there is nobody behind it to knock. The dead don't dream." },
            new After { was = "Whoever is inside has had enough of the dark, and is not opening the door to any more of it.", now = "In the dream there is nobody inside to mind the dark. The dead don't dream." },
            // (what is said when a door of theirs opens: they hear it all the same, awake)
            new After { was = "The knocking stops.^Then, very quickly, a great many bolts.", now = "Awake, somebody has heard it.^Then, very quickly, a great many bolts." },
            new After { was = "Inside, a bar is lifted.| {g}'That's more like it,'{/} says somebody.", now = "Awake, somebody has seen it, and lifts a bar." },
            new After { was = "{g}'We bolted that,'{/} she says.| {g}'We did,'{/} he says.^It is the first thing they have agreed on since the funeral.", now = "Nobody says a word. The dead don't dream, so nobody is here to see who did it." },
            new After { was = "The argument has moved on to who left it open.", now = "Awake, the argument has moved on to who left it open." },
            new After { was = "^He watches it go. He has the look of a man whose filing has been disturbed.", now = "" },
        };
        public static string ByDream(string say) { foreach (var a in Dreamt) say = say.Replace(a.was, a.now); return say; }
        /// <summary>The words of a thing as it is at this moment: in the dream or under this weather, and after all he has done.</summary>
        public static string AsItIs(string say, bool dream, Prop pr = null) => ByDeed(dream ? ByDream(say) : ByWeather(say), pr);
        /// <summary>...and of something that opens: by where he stands.</summary>
        public static string ByNow(string say) => AsItIs(say, Dream.I && Player.I && Dream.I.IsDreamAt(Player.I.pos));

        /// <summary>A perch of the king's birds, once the bird that called it its own is down.</summary>
        public static bool EmptyPerch(Prop pr) => pr && pr.data.s == "perch" && !Enemy.All.Exists(e => e is Vulture v && Vector2.Distance(v.Home, pr.basePos) < 1.5f);

        /// <summary>The words of a thing (and of which thing, where it is one of several), as they are by now.</summary>
        public static string ByDeed(string say, Prop pr = null)
        {
            foreach (var a in Afters) if (say.Contains(a.was) && Done(a.deed)) say = say.Replace(a.was, a.now);
            return EmptyPerch(pr) ? say.Replace("Whatever sits on it is not small, and has not been fed.", "Whatever sat on it was not small, and had not been fed.") : say;
        }
    }
}
