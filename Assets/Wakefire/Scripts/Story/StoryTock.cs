// The Tock: wind-up and boiler-hearted people who live in a foundry inside the sea cliff, and build whatever there is a drawing for.
// They work by daylight and wind each other at sunup. There has not been a sunup for forty nights, so every one of them has run down, and stands where it
// stopped, in the middle of what it was doing and saying. That is not sleep, and nothing of it is in anybody's dream.
// Six kinds of them: a wind-kid (a key in its back), a tin-knight (a key too), a pipe-smith (a fire in its belly), a dial-clerk (a clock in its chest),
// a spring-runner (legs that want oil), and the oldest, who never quite stopped.
// What is wound goes on from the very word it had got to ("begun"), and only then sees that it is dark.
//
// How the works are got going again, each step by one of the six:
//   the kid outside, three turns                     -> it says what the door wants: three turns as well                        (on_tk_door)
//   the master smith, the Wakefire held to its grate -> it says what the boiler wants: the same                                 (wound_tock_bellows)
//   the great boiler, the Wakefire held to its door  -> steam: gears, hammers, belts                                             (tk_steam)
//   the belt over the drop, turned round             -> the weight goes over by itself, and the Guardroom's gate goes up         (on_tk_scale)
//   three of the guard, so many turns each           -> each on its own mark, and the grille goes up                             (tk_parade_done)
//   the works' clock, set by what a clerk has on it  -> a can of the good oil, and a receipt                                     (tk_clock_right, tock_oil)
//   the runner in the Shaft, oiled                   -> its springs are set, and there is a way over                             (tk_springs)
//   the oldest of them, in the Drawing Loft          -> a drawing: a shield with a spring in it                                  (tock_plan)
//   the master smith again, with the drawing, a key of the Vell's to cut the thread by, and the shield -> it is made              (item_sprung)
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public partial class Story
    {
        static readonly Color TockFire = new Color(1f, 0.62f, 0.30f), TockDeep = new Color(0.45f, 0.95f, 1f);
        const float TockPace = 2f;                       // the guard: how many tiles a turn of the key takes one of them
        readonly Dictionary<string, Vector2> tockTurns = new Dictionary<string, Vector2>();      // (how many turns in a row it has had, and when the last was)
        readonly HashSet<string> tockMarching = new HashSet<string>();

        static bool Wound(string id) => Has("wound_" + id);
        static bool Steam => Has("tk_steam");
        static Npc TockWho(string id) { foreach (var n in Npc.All) if (n && n.id == id) return n; return null; }

        /// <summary>One of them where the map has it. kind: wind, knight, smith, clerk, runner, cog. begun: what it was saying when it stopped. talk: what it says once it goes.</summary>
        Npc Tock(string id, Vector2 at, string kind, string voice, string name, string begun, System.Func<IEnumerator> talk, params Vector2[] round)
        {
            var n = Npc.Create(id, at, "tock_" + kind, Wound(id) ? "idle" : "still", WorldLayer.Waking, Facing.Down, true);
            n.voice = voice; n.snore = null;
            tockHome[id] = at;
            n.turnsToTalk = Wound(id); n.key = !Wound(id) && kind != "smith" && id != "tock_zip";
            n.talk = () => tockDown.Contains(id) ? TockAgain(n) : Wound(id) ? talk() : kind == "smith" ? TockCold(name) : kind == "runner" && id == "tock_zip" ? TockDry(n) : TockWind(n, name, voice, begun);
            if (Wound(id)) TockGoes(n, kind, round);
            tockRounds[id] = (kind, round);
            return n;
        }
        readonly Dictionary<string, Vector2> tockHome = new Dictionary<string, Vector2>();        // (where the map has it: its round is from there, wherever on it its key ran down)
        readonly Dictionary<string, (string kind, Vector2[] round)> tockRounds = new Dictionary<string, (string, Vector2[])>();

        /// <summary>It goes now, and from now on it stands and talks like anybody.</summary>
        static void TockUp(Npc n) { n.key = false; n.turnsToTalk = true; n.Settle("idle"); }
        static IEnumerator TockSpeaks(Npc n, string name, string text, string voice) { n.Play("talk", true); yield return Say(name, text, voice); n.Play("idle", true); }

        /// <summary>It goes: its light, if it has a fire or a lit eye, and its round, if it has one.</summary>
        void TockGoes(Npc n, string kind, Vector2[] round)
        {
            if (kind == "smith") LightBlob.Create(n.transform, n.pos + new Vector2(0, 0.55f), 2.6f, TockFire, 0.75f, true);
            if (kind == "cog") LightBlob.Create(n.transform, n.pos + new Vector2(0, 1.05f), 1.5f, TockDeep, 0.35f, false);
            if (round == null || round.Length == 0) return;
            if (!tockHome.TryGetValue(n.id, out var at) || Vector2.Distance(at, n.pos) > 9f) tockHome[n.id] = at = n.pos;
            n.route = new Vector2[round.Length + 1];
            n.route[0] = at;
            for (int i = 0; i < round.Length; i++) n.route[i + 1] = at + round[i];
            n.walkSpeed = kind == "wind" ? 2.3f : kind == "runner" ? 2.6f : 1.0f;
            n.pauseTime = kind == "wind" || kind == "runner" ? 0.9f : 2.4f;
        }

        /// <summary>A turn of the key in its back. Three, one after another, and it goes; let be for a while, it runs back down.</summary>
        IEnumerator TockWind(Npc n, string name, string voice, string begun)
        {
            if (!Has("tock_first"))
            {
                Set("tock_first");
                yield return Narrate("It has stopped in the middle of something, with one hand up.^It is not asleep. Nothing about it is resting. It has simply run out.| There is a key in its back, as big as its head.");
            }
            tockTurns.TryGetValue(n.id, out var had);
            int k = Time.time - had.y < 3f ? (int)had.x + 1 : 1;
            tockTurns[n.id] = new Vector2(k, Time.time);
            Sfx.Play("tock_ratchet", 0.9f, 0.03f);
            yield return TockJolt(n);
            if (k < 3) yield break;
            tockTurns.Remove(n.id);
            Set("wound_" + n.id);
            Sfx.Play("tock_wound", 0.9f, 0f);
            TockUp(n);
            yield return Wait(0.35f);
            yield return TockSpeaks(n, name, begun, voice);
            if (tockRounds.TryGetValue(n.id, out var r)) TockGoes(n, r.kind, r.round);
        }

        /// <summary>It gives a little under the key.</summary>
        static IEnumerator TockJolt(Npc n)
        {
            for (int i = 0; i < 3 && n; i++)
            {
                n.lift = i % 2 == 0 ? 1f / 16f : 0f;
                yield return Wait(0.05f);
            }
            if (n) n.lift = 0;
        }

        IEnumerator TockCold(string name)
        {
            yield return Narrate(Bump("tock_cold") == 0
                ? "A great red belly with a grate in the front of it, and nothing in the grate but ash.^There is no key in this one. It ran on something else.| The Wakefire leans toward the grate. It seems to know what the grate is for."
                : "Its grate is cold. What it wants is lighting.^You have a thing that lights what ought to be lit.");
        }

        IEnumerator TockDry(Npc n)
        {
            if (Has("tock_oil"))
            {
                yield return Narrate("You give the coils of its legs one coat of the good oil.^Then another. It has been more than a day.");
                Sfx.Play("tock_oil", 0.9f, 0f);
                yield return Wait(0.5f);
                Clear("tock_oil"); Set("wound_tock_zip"); Set("tk_springs");
                Sfx.Play("tock_spring", 1f, 0f);
                TockUp(n);
                yield return TockJolt(n);
                yield return TockSpeaks(n, "Zip", "...AND I'M OFF!| Ooh. That's the good oil. That's two coats of the good oil. Where I come from that's practically a hug.| The pads! You'll want the pads. I set them myself. Stand on one, and think of somewhere light.", "tock_kid");
                TockGoes(n, "runner", tockRounds["tock_zip"].round);
                yield break;
            }
            yield return Narrate(Bump("tock_dry") == 0
                ? "Its legs are two great coils, gone the colour of old tea. It has one foot up and its mouth open, to say something fast.^There is a key in its back, and it is wound tight. That is not what is the matter.| Rust has it. It wants oil: the good kind, not the kind on the hinges."
                : "Wound tight, and rusted fast. It wants a coat of the good oil.^The sort of thing somebody in a counting house would keep locked up, with a list.");
        }

        /// <summary>The Wakefire has been held out, and there was no bowl in front of him. Was there something of the Tock's that wanted it?</summary>
        public bool Stoke(Player p)
        {
            var at = p.pos + p.Dir * 0.8f;
            foreach (var n in Npc.All)
            {
                if (!n || !n.Present || !n.id.StartsWith("tock_") || Wound(n.id) || !tockRounds.TryGetValue(n.id, out var r) || r.kind != "smith") continue;
                if (Vector2.Distance(at, n.pos + new Vector2(0, 0.3f)) > 1.1f) continue;
                Sfx.Play("ignite");
                Fx.Embers(n.pos + new Vector2(0, 0.7f), 12);
                Run(TockLit(n), n);
                return true;
            }
            if (Steam || !Map.Current) return false;
            var b = Map.Current.Find("tk_boiler");
            if (!b || Mathf.Abs(at.x - b.basePos.x) > 1.5f || Mathf.Abs(at.y - b.basePos.y) > 1.3f) return false;
            Sfx.Play("ignite");
            Fx.Embers(b.basePos + new Vector2(0, 0.6f), 14);
            Run(TockSteam(b));
            return true;
        }

        /// <summary>His grate is lit. (Or hers: and whether the boiler is going already is for whoever holds the flame to have decided.)</summary>
        public IEnumerator TockLit(Npc n)
        {
            Set("wound_" + n.id);
            TockUp(n);
            TockGoes(n, "smith", tockRounds[n.id].round);
            Sfx.Play("tock_chuff", 1f, 0f);
            yield return Wait(0.5f);
            if (n.id == "tock_bellows")
            {
                yield return TockSpeaks(n, "Bellows", Steam ? "...AND THAT is how you hang a gate!| Now then. Where's my tea. Where's my... hang on. That's my boiler. It's GOING. Who lit my boiler?"
                                                            : "...AND THAT is how you hang a gate!| Now then. Where's my tea. Where's my boiler. WHO LET MY BOILER OUT?", "tock_big");
                yield return TockSpeaks(n, "Bellows", "Forty nights. Forty! We wind each other at sunup, lad. That's how it's done. No sunup, no winding. We'd have run down like a row of eggs.| Well. That's a proper flame you've got there. That's good work, that is. Who made it?| Never mind. " + (Steam ? "Belts are going, then. Get yourself through to the Governor if you can. Top of the works. He'll know what forty nights means. He's had some before." : "Boiler. Fire door. Hold it out. GENTLY."), "tock_big");
            }
            else
                yield return TockSpeaks(n, "Cinder", "...three, two, one, and MIND YOUR FINGERS.| You didn't mind them. You haven't got them in it. Good. That's the first rule.| The second rule is somebody light the boiler." + (Steam ? "| ...Somebody has. Good. That's all the rules." : ""), "tock_big");
        }

        IEnumerator TockSteam(Prop boiler)
        {
            yield return Narrate("The Wakefire goes in at the fire door like somebody coming home.^For a while nothing happens, loudly.");
            Sfx.Play("tock_steam", 1f, 0f);
            PixelView.I.Shake(2, 0.8f);
            yield return Wait(0.9f);
            Set("tk_steam");
            Map.Current.LightUp("tk_steam");
            LightBlob.Create(boiler.transform, boiler.basePos + new Vector2(0, -0.6f), 4.6f, TockFire, 0.9f, true);
            for (int i = 0; i < 14; i++) Fx.Dust(boiler.basePos + new Vector2(UnityEngine.Random.Range(-1.2f, 1.2f), UnityEngine.Random.Range(1.2f, 2.8f)), 1);
            Sfx.Play("tock_chuff", 1f, 0f);
            yield return Wait(0.6f);
            yield return Narrate("Then everything in the cliff takes a breath, and goes.^Over in the east wall a gate picks up its feet and gets out of the way.");
            if (Wound("tock_bellows")) yield return Say("Bellows", "HEAR THAT? No, you can't hear anything over it! That's what it's supposed to sound like!| Belts are going, then. Get yourself through to the Governor if you can. Top of the works. He'll know what forty nights means. He's had some before.", "tock_big");
        }

        bool SpawnTock(string who, Vector2 at)
        {
            switch (who)
            {
                // ---- on the beach, by their front door
                case "tock_bobbin":
                    Tock(who, at, "wind", "tock_kid", "Bobbin", "...and you can't catch ME!| Oh. You're not who was chasing me. It's gone dark. Did I win?", TalkBobbin, new Vector2(-2.6f, 0.7f), new Vector2(-0.2f, 0.9f));
                    Map.Current.StartCoroutine(TockBeat(Map.Current));          // (the map carries it: it goes on for as long as the map does, whatever story is broken off)
                    return true;
                // ---- the Front Hall
                case "tock_pip":
                    Map.Current.StartCoroutine(TockBeat(Map.Current));          // (the map carries it: it goes on for as long as the map does, whatever story is broken off)
                    Tock(who, at, "wind", "tock_kid", "Pip", "...NOT IT!| ...Who's it? Is it you? You look like it.", () => TockSays(who, "Pip", "tock_kid",
                        "Three turns is all I get before bed. Four if I've been good. I've never had four.",
                        "I can run to the boiler and back on ONE turn. Watch. You're not watching.",
                        "When there's steam you can JUMP on the flues! Out past the Counting House! Every one does a different NOTE!^Bolt says they're chimneys. Bolt's never been on one.",
                        "Bolt says no running in the hall. So I run in the hall and he says it. That's how we play."), new Vector2(4.5f, 0.5f), new Vector2(1.5f, 1.4f));
                    return true;
                case "tock_bolt":
                    Tock(who, at, "knight", "tock", "Bolt", "...HALT!| You have halted. Good.| ...How long have you been halted?", () => TockSays(who, "Bolt", "tock",
                        "State your business. Loudly. We don't hold with muttering in here. There's a whole wall full of people up the hill for muttering.",
                        "I guard the front hall. Nobody has ever got past me. Nobody has ever tried. That's how good it is.",
                        "I could guard upstairs. I've been asked. It's the stairs."));
                    return true;
                // ---- the Foundry Floor
                case "tock_bellows":
                    Tock(who, at, "smith", "tock_big", "Bellows", "", TalkBellows);
                    return true;
                case "tock_cinder":
                    Tock(who, at, "smith", "tock_big", "Cinder", "", () => TockSays(who, "Cinder", "tock_big",
                        "I do the hammers. He does the shouting. We swap on feast days.",
                        "You hit it while it's hot, and you stop when it's right. That's all there is. The rest is arms."));
                    return true;
                case "tock_skip":
                    Tock(who, at, "runner", "tock_kid", "Skip", "...COMING THROUGH, mind your backs, hot rivets, coming...| ...They've gone cold. They've gone cold in my HANDS. How slow was I?", () => TockSays(who, "Skip", "tock_kid",
                        "Parcels, rivets, messages, small children! Anywhere in the works before you've finished asking!| Ask me one. Too slow. I've been.",
                        "I did the roofs once. All of them. In a night. There was somebody sitting on one and I said evening, and he didn't say anything. Big stone fellow. Rude."), new Vector2(-4.5f, 0.4f), new Vector2(3.4f, 0.4f));
                    return true;
                // ---- the Counting House
                case "tock_quarter":
                    Tock(who, at, "clerk", "tock", "Mr. Quarter-To", "...and nine is forty, and that is the correct change, and here is your...| There was a customer here. There was a customer here one moment ago.", TalkQuarter);
                    return true;
                case "tock_penny":
                    Tock(who, at, "clerk", "tock_kid", "Penny", "...sorry, sorry, I had it a second ago...| I've still got it. I've had it the whole time. It's a receipt.", () => TockSays(who, "Penny", "tock_kid",
                        "I do the small change. He does the large change. There's hardly ever any large change.",
                        Has("tk_clock_right") ? "It went BONG. Did you hear it? It's never done that since I've been here. He cried. He says it was condensation."
                                              : "He knows what time it is. He's got it on his front. He just won't say it about the big one. He says it wouldn't be his place."));
                    return true;
                // ---- the Belt Room
                case "tock_washer":
                    Tock(who, at, "wind", "tock_kid", "Washer", "...wheeeeee...| It's stopped. Why's it stopped? Was it me?", () => TockSays(who, "Washer", "tock_kid",
                        Steam ? "If you stand on it, it goes! If you walk the other way, it ALSO goes! You just don't!" : "It isn't going. It goes when the boiler goes. Everything goes when the boiler goes.",
                        "You're not allowed to ride it. I know because I'm the one who asked."));
                    return true;
                case "tock_gasket":
                    Tock(who, at, "clerk", "tock", "Gasket", "...going the wrong way, and I shall want it in writing.| Nobody is writing. Where is everybody?", () => TockSays(who, "Gasket", "tock",
                        "Belts and complaints. Mostly complaints. That one goes the wrong way. It goes the wrong way very well.",
                        "The crank's behind me. You turn it, it goes the other way. I'd do it, but then who would I complain to?"));
                    return true;
                // ---- the Guardroom
                case "tock_clank": case "tock_rivet": case "tock_plate":
                    Guardsman(who, at);
                    return true;
                // ---- the Shaft
                case "tock_zip":
                    Tock(who, at, "runner", "tock_kid", "Zip", "", () => TockSays(who, "Zip", "tock_kid",
                        "Pad to pillar, pillar to pad! Don't look down! I looked down once. It's just more down.",
                        "You land like a sack of bolts. I mean it kindly. I love a sack of bolts."));
                    return true;
                // ---- the Drawing Loft
                case "tock_governor":
                    Set("wound_" + who);                 // (he never quite stopped)
                    Tock(who, at, "cog", "tock_old", "The Governor", "", TalkGovernor);
                    return true;
            }
            return false;
        }

        /// <summary>What one of them says: the first time the first thing, and so on; the last thing from then on.</summary>
        IEnumerator TockSays(string key, string name, string voice, params string[] lines)
        {
            int n = Mathf.Min(Bump(key), lines.Length - 1);
            yield return Say(name, lines[n], voice);
        }

        IEnumerator TalkBobbin()
        {
            if (!Has("on_tk_door"))
            {
                yield return Say("Bobbin", Bump("tock_bobbin") == 0
                    ? "That's our door! It's stopped as well. It wants three turns, same as me. Everything wants three turns, really.| The key's on the post. Don't stop in the middle. If you stop in the middle it goes all the way back and laughs at you."
                    : "Three! In a row! You did ME all right!", "tock_kid");
                yield break;
            }
            yield return TockSays("tock_bobbin_after", "Bobbin", "tock_kid",
                "You DID it! It hasn't gone round that quick since the Governor oiled it! " + (Steam ? "And I can hear them from OUT here! Everybody's so LOUD!" : "Go in, go in! Everybody's going to be so loud!"),
                "I'm the lookout. I look out. There's sand, and there's more sand, and there's a net that moves when you're not watching it.",
                "Do the hooded ones really whisper all day? Even for dinner? How do they know it's DINNER?");
        }

        IEnumerator TalkBellows()
        {
            if (!Steam) { yield return Say("Bellows", "Boiler. Fire door. Your flame. GENTLY.| If it goes bang, that's only the first time. It settles.", "tock_big"); yield break; }
            if (Has("vell_adequate") && !Has("tock_ontime")) { yield return BellowsHears(); yield break; }
            if (Has("item_sprung"))
            {
                yield return TockSays("tock_bellows_done", "Bellows", "tock_big",
                    "How's it holding? Don't tell me. I can hear it holding. That's a good ring, that is.",
                    "The Vell say our hammers rattle their bells. We say nobody up there has wound a door properly in sixty years. We've been not speaking about it, loudly, ever since.| They cut a lovely thread, mind.");
                yield break;
            }
            if (!Has("tock_plan"))
            {
                yield return TockSays("tock_bellows", "Bellows", "tock_big",
                    "Governor's at the top of the works. Past the belts, past the guard, over the Shaft. He's got a drawing for everything.| Bring me one of his drawings, and I'll make you what's on it. I don't make things that aren't drawn. That's how you get chairs with three sorts of leg.",
                    "I don't hold with riddles. If a thing's stuck, hit it, wind it, or oil it. If it's still stuck, it's finished, and it's SUPPOSED to be like that.");
                yield break;
            }
            if (!Has("item_shield"))
            {
                yield return Say("Bellows", "That's the Governor's hand, that is. A spring in a shield! Oh, that's pretty.| Where's the shield? I can't put a spring in a drawing of a shield. Come back when you've got one on your arm.", "tock_big");
                yield break;
            }
            if (!Has("vell_bentkey"))
            {
                yield return Say("Bellows", "A spring in a shield! Oh, that's pretty. I can do that. I can do all of it but the thread.| See there? That's finer than anything we cut. The hooded lot cut that fine, in the old wall, in the Lower Town. One of their keys would do to copy it from.| They won't lend you one. They'd have to LIKE you.", "tock_big");
                yield break;
            }
            yield return Say("Bellows", "That's the drawing. That's the shield. And that's... well, I'll be riveted. That's one of THEIRS. They gave you that? To hold?| Right. Nobody talk to me.", "tock_big");
            for (int i = 0; i < 4; i++) { Sfx.Play("clank", 0.9f, 0.08f); PixelView.I.Shake(1, 0.1f); Fx.Sparks(Player.I.pos + new Vector2(0.9f, 0.8f), new Color(1f, 0.82f, 0.45f), 5); yield return Wait(0.32f); }
            Sfx.Play("tock_steam", 0.7f, 0.1f);
            yield return Wait(0.5f);
            Set("item_sprung"); Clear("tock_plan");
            yield return ItemGet("mirror_shield", "Your shield has a {g}SPRING{/} in it!^Whatever hits it is sent back the way it came, and sits down.| Bellows is puffing from both chimneys at once. He is very proud.");
            yield return Say("Bellows", "Here's your key back. I've not hurt it. Tell them it's good work.| No. Don't tell them. Tell them it's ADEQUATE.", "tock_big");
        }

        IEnumerator TalkQuarter()
        {
            if (Has("ck_goes"))
            {
                yield return TockSays("tock_quarter_sent", "Mr. Quarter-To", "tock",
                    "I have written to him. The god. In triplicate.| He has not answered. I have filed him under ASLEEP.",
                    "Fair change, clean receipts, and a clock on the square that goes. I don't know when I have had such a year.");
                yield break;
            }
            if (Has("tk_clock_right"))
            {
                yield return TockSays("tock_quarter_after", "Mr. Quarter-To", "tock",
                    "It strikes. It strikes on the hour, and the hour is the hour.| There is a gentleman in the old wall who says I am early. I have written to him about it every week for sixty years. He answers late.",
                    "Fair change, clean receipts, and everything on time. It isn't a large thing to want. You would be surprised how large it is to have.");
                yield break;
            }
            yield return TockSays("tock_quarter", "Mr. Quarter-To", "tock",
                "The customer has gone. Without a receipt! I shall have to close the books on a Tuesday.| And the works' clock has been leaned on. Look at it. Just look at it. It says an hour there isn't.",
                "It can only be set once, by hand, by somebody sure. I am sure. I have never been wrong by so much as a tick. I have it on me.| But those cranks want somebody with a grip, and I hold a pen.",
                "I won't tell you the time. It isn't my place to. But I shan't button my apron, either.");
        }

        IEnumerator TalkGovernor()
        {
            int n = Bump("tock_governor");
            if (n == 0)
            {
                yield return Narrate("It is the biggest of them, and the oldest: green all over, with moss on its shoulders.^You look for the key in its back. There is one. It is turning by itself, about as fast as a flower.");
                yield return Say("The Governor", "Ah.| ...| There you are.", "tock_old");
                yield return Say("The Governor", "I never quite stop. I have got it down to one tick a day. You learn to, if you have been here since the first wheel.| I heard the boiler. Was that you? That was well lit.", "tock_old");
                yield break;
            }
            if (!Has("tock_plan") && !Has("item_sprung"))
            {
                yield return Say("The Governor", "Forty nights. I have known longer. Before there was a city there was a night that went on until somebody thought of hitting two stones together.| It is always the same with the dark. It is not strong. It is only very, very patient. So you want something that gives back what it gets.", "tock_old");
                Set("tock_plan");
                yield return ItemGet("tock_plan", "You got an {g}OLD DRAWING{/}!^A shield, seen from the side, with a great coil of a spring behind it.| In the corner, very small: {t}FOR WHOEVER IS STANDING IN FRONT.{/}");
                yield return Say("The Governor", "Bellows will make it. He will want a finer thread than he can cut, and he will be too proud to say so for a whole minute.| The chute goes down. It is quicker than stairs. It is quicker than most things.", "tock_old");
                yield break;
            }
            if (Has("ck_goes")) { yield return Say("The Governor", "I felt it start. I thought it was me.| A little past nine. So that is what comes after nine.", "tock_old"); yield break; }
            if (Has("item_sprung") && Bump("tk_gov_clock") % 2 == 1)
            {
                yield return Say("The Governor", Has("ck_going") ? "It is ticking. One, and one, and one. I have been keeping it company.| It only wants striking, now. That was never our end of it."
                                               : Has("on_ck_wind") ? "It has been wound. Three turns. I counted them.| The weight is only swinging. It wants a push, and not any push. One that gives back what it gets."
                                               : Has("ck_told") ? "It has been told. I felt the nine go by.| So now it can be wound. There is a key in its side as long as your arm. Three turns, and then it wants a push that gives back what it gets."
                                               : "It is a good clock. It stands on the {g}square{/}, where the four streets meet. There is nothing wrong with the works.| It wants winding. You cannot wind a clock that has not been told the hour. I have been meaning to mention it to somebody. I have been meaning to for some time.", "tock_old");
                yield break;
            }
            yield return Say("The Governor", Has("item_sprung")
                ? "It rings true. I can hear it from here.| You have got the two of them to make a thing together, you know. The quiet ones and the loud ones. That has not been done since the clock."
                : "Take it down to Bellows. He makes the best of anything he is shown.| Mind the first step of the chute. There is only the one.", "tock_old");
        }

        // ------------------------------------------------------------------------------ the guard, who march as far as they are wound
        static readonly string[] TockGuard = { "tock_clank", "tock_rivet", "tock_plate" };
        static string GuardName(string id) => id == "tock_clank" ? "Sergeant Clank" : id == "tock_rivet" ? "Rivet" : "Plate";

        void Guardsman(string id, Vector2 at)
        {
            bool done = Has("tk_parade_done");
            var spot = at;
            if (done) { var mk = MarkOf(id); if (mk) spot = mk.basePos + new Vector2(0, 7f / 16f); }
            var n = Npc.Create(id, spot, "tock_knight", done ? "idle" : "still", WorldLayer.Waking, Facing.Down, true);
            n.voice = "tock"; n.snore = null;
            n.turnsToTalk = done; n.key = !done;
            n.talk = () => Has("tk_parade_done") ? TalkGuard(id) : GuardTurn(n, at);
            if (done) { var mk = MarkOf(id); var w = Works.Of(mk); if (w) w.Light(true); }
        }

        static Prop MarkOf(string id) { foreach (var p in Map.Current.props) if (p && p.Kind == "mark" && p.data.who == id) return p; return null; }

        IEnumerator TalkGuard(string id)
        {
            switch (id)
            {
                case "tock_clank":
                    yield return TockSays(id, GuardName(id), "tock",
                        "GUARD PRESENT AND CORRECT!| First time we've all been on the marks at once. Don't touch anything. Don't breathe on us.",
                        "A turn is two paces. Two paces is a plate. If you can count, you can run a guardroom. If you can't, you can still stand in one.");
                    break;
                case "tock_rivet":
                    yield return TockSays(id, GuardName(id), "tock", "I had the short walk. I always get the short walk. Somebody has to be good at stopping.", "I've got a cousin in the hall. He could have been up here. It's the stairs.");
                    break;
                default:
                    yield return TockSays(id, GuardName(id), "tock", "Twelve paces! Did you see? I've never been sent twelve! I thought I'd go through the wall!", "When you hit the wall you go back and start again. It's in the manual. It's most of the manual.");
                    break;
            }
        }

        /// <summary>A turn of the key. When he leaves off turning, it sets off: two paces a turn, straight ahead of it.</summary>
        IEnumerator GuardTurn(Npc n, Vector2 from)
        {
            if (tockMarching.Contains(n.id)) yield break;
            if (!Has("tk_guard_seen"))
            {
                Set("tk_guard_seen");
                yield return Narrate("Three of the guard, in a row, run down where they stood. In the floor ahead of each there is a mark with two feet on it, and no two are as far off as each other.^Chalked on the wall, in big square letters: {t}ONE TURN, ONE PLATE OF THE FLOOR. AT THE WALL, GO BACK.{/}");
            }
            tockTurns.TryGetValue(n.id, out var had);
            int k = Time.time - had.y < 1.6f ? (int)had.x + 1 : 1;
            tockTurns[n.id] = new Vector2(k, Time.time);
            Sfx.Play("tock_ratchet", 0.9f, 0.02f);
            yield return TockJolt(n);
            if (k == 1) StartCoroutine(GuardMarch(n, from));
        }

        IEnumerator GuardMarch(Npc n, Vector2 from)
        {
            var map = Map.Current;
            // (it waits until he has left off turning: a second and a bit without another)
            while (n && Time.time - tockTurns[n.id].y < 1.15f) yield return null;
            if (!n || Map.Current != map) yield break;
            tockMarching.Add(n.id);
            float go = tockTurns[n.id].x * TockPace, step = 0;
            tockTurns.Remove(n.id);
            GuardLight(n, false);
            var room = Rooms.Of(from);
            float wall = room != null ? room.rect.xMax - 2.0f : from.x + 17f;
            bool back = false;
            n.Play("walk", true);
            while (n && Map.Current == map && (back ? n.pos.x > from.x + 0.01f : go > 0.001f))
            {
                yield return null;
                if (Game.Paused) continue;
                float d = (back ? 3.2f : 1.9f) * Time.deltaTime;
                var p = Player.I;
                var next = n.pos + new Vector2(back ? -d : Mathf.Min(d, go), 0);
                if (p && Mathf.Abs(p.pos.y - n.pos.y) < 0.6f && Mathf.Abs(p.pos.x - next.x) < 0.8f && (p.pos.x > n.pos.x) != back) continue;      // (it stops rather than walk through him)
                if (back && next.x < from.x) next.x = from.x;
                if (!back && next.x > wall)
                {
                    Sfx.Play("tock_clang", 0.9f, 0.04f); PixelView.I.Shake(1, 0.14f);
                    back = true; continue;
                }
                if (!back) go -= d;
                n.pos = next; n.Shift();
                if ((step += d) > 0.95f) { step = 0; Sfx.Play("tock_step", 0.5f, 0.06f); }
            }
            if (!n || Map.Current != map) yield break;
            n.Play("still", true);
            tockMarching.Remove(n.id);
            Sfx.Play("tock_unwind", 0.5f, 0.04f);
            GuardLight(n, true);
            if (!Has("tk_parade_done") && GuardOnMarks()) Run(GuardParade());
        }

        static bool OnMark(Npc n) { var mk = MarkOf(n.id); return mk && Mathf.Abs(n.pos.x - mk.basePos.x) < 0.3f; }
        static void GuardLight(Npc n, bool standing) { var mk = MarkOf(n.id); var w = Works.Of(mk); if (w) w.Light(standing && OnMark(n)); }
        bool GuardOnMarks()
        {
            foreach (var id in TockGuard) { var n = TockWho(id); if (!n || tockMarching.Contains(id) || !OnMark(n)) return false; }
            return true;
        }

        IEnumerator GuardParade()
        {
            foreach (var id in TockGuard) { Set("wound_" + id); var n = TockWho(id); if (n) TockUp(n); }
            Sfx.Play("tock_wound", 1f, 0f);
            yield return Wait(0.3f);
            yield return Say("Sergeant Clank", "...ATTEN-TION!| ...We are at attention. We're all at attention. In the right PLACES.| ...Nobody move.", "tock");
            Set("tk_parade_done");
        }

        // ------------------------------------------------------------------------------ the works' clock
        /// <summary>A hand of the clock has been moved. It is right when it says what a dial-clerk has on his chest: one hand at the mark before twelve, one at the mark after
        /// (which is which, nobody can see on a dial that small, and either will do).</summary>
        public void TockHands()
        {
            if (Has("tk_clock_right")) return;
            int a = Works.HandAt("tk_hand_long"), b = Works.HandAt("tk_hand_short");
            if (!((a == 7 && b == 1) || (a == 1 && b == 7))) return;
            Set("tk_clock_right");
            Run(TockStrikes());
        }

        IEnumerator TockStrikes()
        {
            yield return Wait(0.4f);
            for (int i = 0; i < 3; i++) { Sfx.Play("tock_strike", 1f, 0f); PixelView.I.Shake(1, 0.25f); yield return Wait(0.85f); }
            yield return Narrate("The works' clock strikes, and every clock in the cliff agrees with it.^A long way up the hill, behind an old wall, forty small bells rattle on their hooks, and somebody says {t}honestly.{/}");
            var q = TockWho("tock_quarter");
            if (q && !Wound("tock_quarter")) { Set("wound_tock_quarter"); TockUp(q); }
            yield return Say("Mr. Quarter-To", "That is the time. That is exactly the time.| One clock, set. By hand, by somebody sure. I make that one can of the good oil, and no change.", "tock");
            Set("tock_oil");
            yield return ItemGet("tock_oil", "You got a can of {g}THE GOOD OIL{/}!^And a receipt: {t}ONE CAN. PAID IN FULL. THANK YOU FOR BEING EXACT.{/}| The receipt is warm. He has been holding it for a while.");
            yield return Say("Mr. Quarter-To", "It is for legs. There is a young person in the Shaft who has been about to say something for forty nights. I should like to know what it is. I expect it's late.", "tock");
        }

        // ------------------------------------------------------------------------------ a wind-kid, who runs flat out until the key has run down, and then asks
        /// <summary>How long three turns last one of them, about, in seconds.</summary>
        public static float KidRuns = 26f;
        readonly HashSet<string> tockDown = new HashSet<string>();
        readonly Dictionary<string, float> tockUntil = new Dictionary<string, float>();

        void Kids()
        {
            if (Running) return;
            foreach (var n in Npc.All)
            {
                if (!n || !tockRounds.TryGetValue(n.id, out var r) || r.kind != "wind" || !Wound(n.id)) continue;
                if (!tockUntil.TryGetValue(n.id, out float until)) { tockUntil[n.id] = Time.time + KidRuns * UnityEngine.Random.Range(0.8f, 1.3f); continue; }
                if (Time.time < until) continue;
                float off = Vector2.Distance(n.pos, Player.I.pos);
                if (!tockDown.Contains(n.id))
                {
                    tockDown.Add(n.id);
                    n.route = null; n.key = true; n.turnsToTalk = false;
                    n.Settle("still");
                    tockUntil[n.id] = Time.time + 1.2f;
                    Sfx.Play("tock_unwind", Mathf.Lerp(0.5f, 0.05f, off / 9f), 0.05f);
                    continue;
                }
                // (stopped in the middle of a step, and asking whoever goes by, as loudly as it can: the first time in words, and from then on in the tune of them)
                tockUntil[n.id] = Time.time + 4.5f;
                if (off > 7f) continue;
                if (off < 4f && !Has("tock_kid_asks"))
                {
                    Set("tock_kid_asks");
                    Run(One(Say(TockKid(n.id), "THREE TURNS! Somebody! ANYBODY! Just three turns!| It's not for me. It's for my LEGS.", "tock_kid")));
                    return;
                }
                StartCoroutine(TockCalls(n));
            }
        }

        /// <summary>Every one of them as if it had just been wound. (For the test, which has no time.)</summary>
        public void KidsAgain() => tockUntil.Clear();

        static string TockKid(string id) => id == "tock_bobbin" ? "Bobbin" : id == "tock_pip" ? "Pip" : "Washer";

        static IEnumerator TockCalls(Npc n)
        {
            foreach (char c in "just.three.turns")
            {
                if (!n || (I && I.Running)) yield break;
                if (c != '.') Voice.Blip("tock_kid", c, false);
                n.lift = c == 'u' || c == 'e' ? 1f / 16f : 0f;
                yield return Wait(c == '.' ? 0.16f : 0.055f);
            }
            if (n) n.lift = 0;
        }

        /// <summary>Three more, and it is off.</summary>
        IEnumerator TockAgain(Npc n)
        {
            tockTurns.TryGetValue(n.id, out var had);
            int k = Time.time - had.y < 3f ? (int)had.x + 1 : 1;
            tockTurns[n.id] = new Vector2(k, Time.time);
            tockUntil[n.id] = Time.time + 4.5f;                     // (while somebody is at the key it holds its tongue)
            Sfx.Play("tock_ratchet", 0.9f, 0.03f);
            yield return TockJolt(n);
            if (k < 3) yield break;
            tockTurns.Remove(n.id); tockDown.Remove(n.id); tockUntil.Remove(n.id);
            Sfx.Play("tock_wound", 0.9f, 0.03f);
            TockUp(n);
            Bump("tock_kids_wound");
            TockGoes(n, "wind", tockRounds[n.id].round);
        }

        // ------------------------------------------------------------------------------ the sound of them: whoever goes, ticks
        /// <summary>How many beats the works have made, and how far the last one was behind the tune (for tests).</summary>
        public static int TockBeats; public static float TockLate;

        IEnumerator TockBeat(Map m)
        {
            float t = 0; int beat = 0, sung = -1;
            tockDown.Clear(); tockUntil.Clear(); tockTurns.Clear(); tockMarching.Clear();
            while (m && Map.Current == m)
            {
                yield return null;
                if (Game.Paused || (Dream.I && Dream.I.Dreaming) || !Player.I) continue;
                Kids();
                // (while their own tune is played the whole place goes to it, two to the second, and the steam comes on the fourth)
                if (Music.Now == "tock")
                {
                    int b = (int)(Music.At * 2f);
                    if (b == sung) continue;
                    sung = b; t = 0; beat = b % 4; TockBeats++; TockLate = Music.At - b * 0.5f;
                }
                else if ((t += Time.deltaTime) < 0.42f) continue;
                else { t = 0; beat = (beat + 1) % 4; }
                float near = 99f;
                foreach (var n in Npc.All) if (n && n.Present && n.id.StartsWith("tock_") && Wound(n.id)) near = Mathf.Min(near, Vector2.Distance(n.pos, Player.I.pos));
                if (near < 9f) Sfx.Play(beat == 3 ? "tock_chuff" : "tock_tick", Mathf.Lerp(beat == 3 ? 0.20f : 0.26f, 0.02f, near / 9f), 0.03f);
                if (Steam && beat == 1 && m.data.name == "tock_in") Sfx.Play("tock_chuff", 0.10f, 0.05f);
            }
        }

        /// <summary>What of theirs he is carrying, for his pack: its picture, its name, and what is known of it. Null when it is nothing.</summary>
        public static string[] TockCarried
        {
            get
            {
                if (Has("tock_plan")) return new[] { "tock_plan", "An Old Drawing", "A shield with a spring behind it: what hits it goes back where it came from.|Bellows, on the Foundry Floor, makes whatever is drawn." };
                if (Has("tock_oil")) return new[] { "tock_oil", "The Good Oil", "For legs. One coat each; two, if it has been a day.|Somebody in the Shaft has been about to say something for forty nights." };
                return null;
            }
        }
    }
}
