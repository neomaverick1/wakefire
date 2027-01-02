// Chapter three: THE SUNKEN SUN. The Horn got a god to open one eye, and it did something else
// that nobody up on the ziggurat was looking the right way to see: down in the harbour, on the
// bottom, where the sun went the evening Ninhal fell asleep and has lain ever since waiting to
// be called, a light came on. The sea has not slept since. And what does not sleep is in nobody's
// dream: nod off on a quay now and the water is not there. The bottom of it can be walked.
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public partial class Story
    {
        // ------------------------------------------------------------------ how it starts
        /// <summary>On the summit, night come down again after the Horn's one breath of morning: where the gold came up from.
        /// Runs straight on from the end of chapter two, or when a finished journey is picked up again.</summary>
        public IEnumerator ChapterThreeOpens(Npc goatHere = null)
        {
            var p = Player.I;
            Set("ch3");
            Fade.Set(1);
            Music.Play("summit");
            yield return Cinema.Show("chapter3");
            if (Dream.I.Dreaming) Dream.I.SetInstant(false);
            p.SetState(Player.State.Cutscene, "idle");
            yield return null;
            // beside the sleeping god, where the last chapter left him
            if (god)
            {
                foreach (var off in new[] { new Vector2(-2.6f, -2.2f), new Vector2(2.6f, -2.2f), new Vector2(0, -3.2f) })
                {
                    var at = god.pos + off;
                    if (Solids.Overlaps(new Rect(at - p.half, p.half * 2), at, p)) continue;
                    p.pos = at;
                    break;
                }
            }
            p.Face(Facing.Up);
            PixelView.I.SnapTo(p.pos);
            // the goat: at the south edge of the summit, with its back to all of it, looking down
            var b = Map.Current.bounds;
            var edge = new Vector2(p.pos.x + 1.5f, b.yMin + 4.4f);
            var goat = goatHere ? goatHere : Npc.Create("goat_dawn", edge, "goat", "stare", WorldLayer.Both, Facing.Down, false);
            goat.turnsToTalk = false;
            goat.pos = edge; goat.facing = Facing.Down; goat.SetIdle("stare");
            yield return Fade.In(1.0f);
            yield return Wait(0.4f);
            yield return Narrate("Night, again. It came back down over Ashkel like a blanket pulled up to the chin.");
            yield return AzarSays("Ten minutes.| I can blow it again in ten minutes.");
            yield return Wait(0.5f);
            Sfx.Play("goat");
            goat.Play("bleat", true);
            yield return Wait(0.9f);
            goat.SetIdle("stare");
            p.Face(Facing.Down);
            yield return Narrate("The goat is not looking at you, or at the Horn, or at the god.^It is standing at the edge of the summit with its back to all three, looking down.");
            yield return AzarWalks(new System.Collections.Generic.List<Vector2> { edge + new Vector2(-1.5f, 0.2f) }, edge + new Vector2(-1.5f, -3f));
            yield return Wait(0.4f);
            // what it is looking at: over the parapet, the coast a long way down in the night, and the harbour lit from underneath
            var view = PixelView.I;
            var kept = view.bounds;
            var far = FarView.Make(Map.Current);
            if (far)
            {
                view.bounds = new Rect(b.xMin, b.yMin - far.Depth, b.width, b.height + far.Depth);
                Hud.Aside = true;                       // (the whole picture, for this)
                yield return CamTo(far.Look(b), 2.6f);
                yield return Wait(0.6f);
                Sfx.Play("dawn_swell", 0.6f, 0f);
                for (float t = 0; t < 1f; t += Time.deltaTime / 2.8f) { far.glow = Mathf.SmoothStep(0, 1, t); yield return null; }
                far.glow = 1f;
                yield return Wait(0.8f);
            }
            yield return Narrate("Down in the harbour, the water is lit from underneath.^Gold. A patch of it the size of a threshing floor, a long way under the ships, going slowly round.");
            yield return AzarSays("...That's where it came up from.| Not over the hills. Out of the harbour.");
            yield return Narrate("The sun went down into the sea forty nights ago, the way it does every evening.^Nobody called it back up.| It has been lying on the bottom of the harbour ever since, asleep, in the dark, waiting to be rung for.");
            yield return Narrate("Somebody has now blown a horn at it.^It has not got up. It has put its light on.");
            // back up over the parapet, to the two of them
            if (far) { yield return CamTo(view.Clamp(p.pos, b), 1.8f); view.bounds = kept; Hud.Aside = false; }
            yield return AzarSays("That's not where that goes.");
            goat.FaceTowards(p.pos);
            p.Face(goat.pos.x > p.pos.x ? Facing.Right : Facing.Left);
            yield return Wait(0.5f);
            yield return AzarSays("You knew.| You've known for forty nights.");
            Sfx.Play("goat");
            goat.Play("bleat", true);
            yield return Wait(0.9f);
            goat.SetIdle("stare");
            // and what a lamp does, left on under a harbour
            Set("sea_awake");
            if (Sky.I) Sky.I.ease = 6f;
            Sky.Set("fog", true);
            yield return Narrate("A sea with a light on under it does not sleep.^This one is beginning to steam.| By the time you are down the stair there will be fog in every street of Ashkel.");
            yield return CamBack(1.0f);
            if (far) Destroy(far.gameObject);
            ApplyItems();
            Save.Write(Game.I.CurrentMap, null);
            if (goat && !goatHere) { /* the goat stays where it is: it will be at the bottom first */ }
            if (Sky.I) Sky.I.ease = 2.5f;
            p.SetState(Player.State.Free, "idle");
        }

        // ------------------------------------------------------------------ the sea that is not there
        /// <summary>On a map that has the sea beside it, once the sea has stopped sleeping: what he is told the first time
        /// he closes his eyes on a quay, and the first time he opens them on the bottom.</summary>
        void SetupSea(string map, Map m)
        {
            Dream.I.Flipped -= SeaFlip;
            if (m.HasBed) Dream.I.Flipped += SeaFlip;
            if (map == "harbour" && Has("on_harbour_fire") && !Has("fire_seen")) RunWhenFree(FireSeen());
            if (PixelView.I) PixelView.I.bias = Vector2.zero;
            if (map == "harbour") StartCoroutine(MoleView(m));
        }

        void SeaFlip(bool asleep)
        {
            var m = Map.Current;
            if (!asleep || !m || !m.HasBed) return;
            string map = Game.I.CurrentMap;
            if (map == "lowtown" && Bump("saw_no_sea") == 0)
            {
                // (only if he is where he can see it: on the quay, or near it)
                var p = Player.I;
                if (p && -p.pos.y * 16f > 560f)
                    RunWhenFree(One(Narrate("In the dream, the sea is not there.^A sea never sleeps at the best of times, and this one has had a light on under it since you blew that horn. What does not sleep does not dream.| "
                        + "The quay is a wall three times your height. The fishing boats are hanging off it in the air, at the height the water left them.^"
                        + "You could step off the edge, and walk under them.| You could walk a long way.")));
                else SetCount("saw_no_sea", 0);
            }
            else if (map == "harbour" && Bump("saw_no_harbour") == 0)
                RunWhenFree(One(Narrate("The harbour is not there.^Every ship in Ashkel is hanging in the air where the water held her. The one out at her anchor has her cable going straight down to it.| "
                    + "The goat is on one of them. Do not ask.")));
        }

        // ------------------------------------------------------------------ the people of the harbour
        /// <summary>Somebody asleep where he stopped (the waking world's), and himself as he is in the dream, which may be somewhere else.</summary>
        Npc Body(string id, Vector2 at, string look, string pose, string voice, System.Func<IEnumerator> wake, Facing f = Facing.Down, bool solid = true)
        {
            var body = Npc.Create(id, at, "sleeper_a", pose, WorldLayer.Waking, f, solid, look);
            body.turnsToTalk = false;
            body.voice = voice;
            body.talk = wake;
            return body;
        }

        Npc Self(string id, Vector2 at, string look, string voice, System.Func<IEnumerator> dream, Facing f = Facing.Down, string pose = "idle")
        {
            var self = Npc.Create(id + "_self", at, "sleeper_a", pose, WorldLayer.Dream, f, true, look);
            self.voice = voice;
            self.talk = dream;
            return self;
        }

        bool SpawnHarbour(string who, Vector2 at)
        {
            switch (who)
            {
                // ---- Ziru the pilot: asleep on his feet at the head of the stairs with the sounding line over the edge;
                // in the dream, out on the bottom, having a look at forty years of rocks
                case "ziru":
                    Body("ziru", at, "ziru", "sound", "man", () => One(ZiruAsleep()));
                    return true;
                case "ziru_self":
                    if (!Map.SeaAwake) return true;
                    Self("ziru", at, "ziru", "man", () => One(ZiruDream()), Facing.Left);
                    return true;
                // ---- Dudu, stroke-master of the Tireless
                case "dudu":
                    Body("dudu", at, "dudu", "mallet", "man",
                        () => One(Narrate("Dudu, stroke-master of the galley Tireless, asleep with the mallet up.^It has been up for forty nights. Sixty men are waiting for it to come down.| They are asleep too, which is as well.")));
                    Self("dudu", at + new Vector2(1.2f, 0), "dudu", "man", () => One(DuduDream()), Facing.Down);
                    return true;
                // ---- Ur-Kesh the shipwright, and the last plank
                case "urkesh":
                    Body("urkesh", at, "urkesh", "handon", "potter",
                        () => One(Narrate("Ur-Kesh the shipwright, asleep on his feet with one hand flat on the last plank.^He does that to every plank before it goes on. He says he is asking it.| This one has had forty nights to think about its answer.")),
                        Facing.Left);
                    Self("urkesh", at + new Vector2(0.4f, -1.4f), "urkesh", "potter", () => One(UrKeshDream()), Facing.Down);
                    return true;
                // ---- two dockers and a jar
                case "docker_a":
                case "docker_b":
                {
                    bool a = who == "docker_a";
                    Body(who, at, who, "carry", "man",
                        () => One(Narrate("Two dockers, asleep on their feet, with a jar the size of a child between them.^Neither will put it down first. It is a matter of principle.| It was a matter of principle before they fell asleep.")),
                        a ? Facing.Right : Facing.Left);
                    Self(who, at + new Vector2(a ? -0.9f : 0.9f, 0.3f), who, "man",
                        () => One(Say("Docker", a ? "He let go first.| In here, he let go first." : "He let go first.| ...What did the other one say?", "man", true)), a ? Facing.Right : Facing.Left);
                    return true;
                }
                // ---- the customs man
                case "customs":
                    Body("customs", at, "customs", "handon", "man",
                        () => One(Narrate("A customs man, asleep with his arm in a jar to the shoulder.^What he is looking for is in the next jar. It always is.")), Facing.Right);
                    Self("customs", at + new Vector2(-1.3f, 0), "customs", "man",
                        () => Bump("customs") == 0
                            ? One(Say("Customs Man", "Forty years of looking in other people's jars, and in here I can finally say it.| I have no idea what I am looking for.", "man", true))
                            : One(Say("Customs Man", "Anything you find on the bottom of the harbour is to be declared.| I will believe whatever you tell me. It says so on the board.", "man", true)));
                    return true;
                // ---- the rope-walker, on the mole
                case "ropewalker":
                    Body("ropewalker", at, "ropewalker", "sleep", "man",
                        () => One(Narrate("The rope-walker, asleep at the two hundred and eleventh pace of three hundred.^He walks backwards. It is that kind of job.| He has never once seen where he was going, and until now it has never mattered.")),
                        Facing.Up);
                    Self("ropewalker", at + new Vector2(0, -0.2f), "ropewalker", "man",
                        () => Bump("ropewalker") == 0
                            ? One(Say("Rope-Walker", "Two hundred and eleven.| Don't talk to me. Two hundred and eleven. I'll lose it.", "man", true))
                            : One(Say("Rope-Walker", "...Two hundred and twelve.| There. You have made me take a step. I hope you are happy.", "man", true)), Facing.Up);
                    return true;
                // ---- a sailor, in the rigging, by one hand
                case "sailor":
                {
                    var n = Npc.Create("sailor", at, "sleeper_a", "hang", WorldLayer.Both, Facing.Down, false, "sailor");
                    n.turnsToTalk = false;
                    n.lift = 5.0f;
                    n.orderBias = 3000;
                    n.snore = null;
                    n.NoShadow();
                    n.talk = null;
                    return true;
                }
                // ================================================================ indoors
                // ---- Nabu-Shum, harbour master: at his table with the stamp up; in the dream, aground in his skiff, billing the sea
                case "nabu":
                    Body("nabu", at, "nabu", "stamp", "priest",
                        () => One(Narrate(Has("pr_stamped")
                            ? "Nabu-Shum, harbour master of Ashkel, asleep on his feet at his table with the stamp up.^The tablet under it says {t}IN.{/} He has brought it down once, in his sleep, and put it up again in case there is another.| His other hand is empty."
                            : "Nabu-Shum, harbour master of Ashkel, asleep on his feet at his table with the stamp up.^Under the stamp is the Prompt's berth tablet. It only wants the one thing doing to it.| "
                            + "In his other hand is a ship the size of your thumb.")));
                    if (Has("pr_stamped")) SixthShip();
                    return true;
                case "nabu_self":
                    if (!Map.SeaAwake) return true;
                    Self("nabu", at, "nabu", "priest", () => One(NabuDream()), Facing.Left);
                    return true;
                case "master":
                    Body("master", at, "master", "sleep", "man",
                        () => One(Narrate("A ship's master, asleep on his feet across the table from the harbour master, with his purse open.^He came in to pay for one night. It has gone up thirty-nine shekels while he stood there.")),
                        Facing.Up);
                    Self("master", at + new Vector2(1.5f, 0.1f), "master", "man",
                        () => Twice("gull_master", "Master of the Gull", "man",
                            "One night, I said. In by dusk, out by dawn, one shekel.| There HAS been a dawn. It was one breath long. He says that it does not count.",
                            "I am becalmed tied to a wall. Thirty years at sea, and I am becalmed TIED TO A WALL.| I dream about wind. It is all I do in here. I have got it nearly right."), Facing.Left);
                    return true;
                // ---- the customs hall
                case "weigher":
                    Body("weigher", at, "weigher", "stamp", "clerk",
                        () => One(Narrate("The weigher, asleep with the last weight held over the pan.^He will not put it down until he is sure. He has been not sure for forty nights.")));
                    Self("weigher", at + new Vector2(-1.3f, 0.2f), "weigher", "clerk",
                        () => Twice("weigher", "Weigher", "clerk",
                            "It is under. By less than the weight of a fig.| I have a fig. But the fig is dutiable, and then it would be over.",
                            "Do not breathe on the pan."), Facing.Right);
                    return true;
                case "merchant":
                {
                    var body = Body("merchant", at, "merchant", "lie", "merchant",
                        () => One(Narrate("A merchant, asleep on his own bales with his declaration in his hand.^It says: {t}FIGS.{/} He is lying on wool.")), Facing.Down, false);
                    body.lift = 0.62f; body.orderBias = 44;
                    Self("merchant", at + new Vector2(2.2f, -0.2f), "merchant", "merchant",
                        () => Twice("merchant", "Merchant", "merchant",
                            "Figs. It says figs. I wrote it myself.| The duty on figs is one part in ten and the duty on purple wool is one part in three, and I am a man who can count.",
                            "If anybody asks, I am asleep.| I AM asleep. For once it is no word of a lie."), Facing.Left);
                    return true;
                }
                // ---- the Slack Tide
                case "landlady":
                    Body("landlady", at, "landlady", "handon", "woman",
                        () => One(Narrate("The landlady of the Slack Tide, asleep with one hand flat on the counter.^Under the hand is the slate. Nobody in this house has got at the slate in forty nights, and several have tried in their sleep.")));
                    Self("landlady", at + new Vector2(1.6f, 0), "landlady", "woman",
                        () => Twice("landlady", "Landlady", "woman",
                            "We shut when the last man goes home. That is the law, and I keep it.| Nobody has gone home. Forty nights. I never had a lock-in like it, and I cannot charge for a drop.",
                            "Those two at the table? An oar off the Tireless and a hand off the Gull. They will not tell you who is winning.| I am. They each owe me forty nights of lamp oil."));
                    return true;
                case "wrestler_a":
                case "wrestler_b":
                {
                    bool a = who == "wrestler_a";
                    Body(who, at, who, "armlock", "man",
                        () => One(Narrate("An oarsman off the Tireless and a deckhand off the Gull, asleep with their hands locked over the table.^Neither arm has moved in forty nights.| "
                            + "It is the longest bout in the history of the harbour, and nobody saw it.")), a ? Facing.Right : Facing.Left);
                    Self(who, at + new Vector2(a ? -0.4f : 0.4f, 1.5f), who, "man",
                        () => One(Say(a ? "Oarsman" : "Deckhand", a ? "I have nearly got him.| I had nearly got him forty nights ago. It is a long way from nearly."
                                                                    : "He blinked first.| We are asleep. It still counts.", "man", true)), a ? Facing.Right : Facing.Left);
                    return true;
                }
                case "teller":
                    Body("teller", at, "teller", "stamp", "potter",
                        () => One(Narrate("An old pilot by the fire, asleep with one hand up, at the best bit.^Whatever it was, it was just coming round the headland.")), Facing.Left);
                    Self("teller", at + new Vector2(-1.4f, 0.9f), "teller", "potter",
                        () => Twice("teller", "Old Pilot", "potter",
                            "...and it was THAT big. I am not saying how big. I am holding my hand up, that is how big.| You have walked in on the end. I will start again.",
                            "There is a light under the harbour, they say. Going round.| I said so forty years ago. It was a different light, and I was lying, but I said so."), Facing.Right);
                    return true;
                // ---- the shipwrights'
                case "shipboy":
                    Body("shipboy", at, "shipboy", "sleep", "child",
                        () => One(Narrate("Ur-Kesh's youngest apprentice, asleep on his feet beside the pitch with the brush in his hand.^The pitch has been just short of ready for forty nights. So has he.")));
                    Self("shipboy", at + new Vector2(-1.4f, 0.4f), "shipboy", "child",
                        () => Twice("shipboy", "Apprentice", "child",
                            "The master says a ship is never finished, it only gets launched.| I think he just cannot let one go. Do not tell him I said. Or her. She does the sums.",
                            "There is one plank left. I planed it.| If it is a hair thick he will know. He will not say. He will put his hand on it and LOOK at me."), Facing.Right);
                    return true;
                case "sailmaker":
                    Body("sailmaker", at, "sailmaker", "stitch", "woman",
                        () => One(Narrate("Ur-Kesh's daughter, asleep over the temple's new mainsail with the needle through and the thread not pulled.^The sign outside says {t}AND DAUGHTER.{/} It ought to say {t}AND FATHER.{/}")));
                    Self("sailmaker", at + new Vector2(0.2f, 1.6f), "sailmaker", "woman",
                        () => Twice("sailmaker", "Sailmaker", "woman",
                            "The temple wants the sun on it. Big, in red. I am halfway round.| I stopped when the real one did. Going on seemed like tempting something.",
                            "My father will tell you the ship is not finished. The ship was finished at the new moon.| He is on his fortieth night of not hammering in one plank. I have known him do sixty."));
                    return true;
                // ---- the keeper of the Harbour Fire
                case "keeper":
                    Body("keeper", at, "keeper", "handon", "potter",
                        () => One(Narrate(Has("on_harbour_fire")
                            ? "The keeper of the Harbour Fire, asleep on his feet with the flint in his hand and the fire he laid burning beside him.^He is smiling. He thinks it is dusk."
                            : "The keeper of the Harbour Fire, asleep on his feet with the flint in his hand.^He laid the fire at noon and stood down to wait for dusk. In fifty years he has not struck a light before dusk.| "
                              + "There has been no dusk.")), Facing.Left);
                    Self("keeper", at + new Vector2(0.3f, -1.5f), "keeper", "potter", () => One(KeeperDream()), Facing.Down);
                    return true;
                // ---- the goat, on the ship that lies out at her anchor
                case "goat_ship":
                {
                    var g = Npc.Create("goat_ship", at, "goat", "stare", WorldLayer.Both, Facing.Left, false);
                    g.turnsToTalk = false;
                    g.lift = 2.6f;
                    g.orderBias = 3000;
                    g.NoShadow();
                    g.talk = null;
                    return true;
                }
            }
            return false;
        }

        IEnumerator ZiruAsleep()
        {
            yield return Narrate("Ziru the pilot, asleep on his feet at the head of the stairs, with the sounding line paid out over the edge.^Every little while he hauls up an arm's length of it in his sleep, and says what it reads.");
            yield return Say("Ziru", "...by the mark...| two...", "man");
        }

        IEnumerator ZiruDream()
        {
            switch (Bump("ziru"))
            {
                case 0:
                    yield return Say("Ziru", "Forty years I have been bringing ships in over this.| Never seen it before.", "man", true);
                    yield return Say("Ziru", "Ugly, isn't it.", "man", true);
                    break;
                case 1:
                    yield return Say("Ziru", "That one there I always told them was two fathoms down. It is one.| Don't tell the harbour master. He bills by the fathom.", "man", true);
                    break;
                default:
                    yield return Say("Ziru", "Out past the mouth it goes down off the edge of everything. I never found bottom there with any line I own.| There is a light down it now. Going round.", "man", true);
                    yield return Say("Ziru", "I do not pilot for lights that go round.", "man", true);
                    break;
            }
        }

        IEnumerator DuduDream()
        {
            if (Bump("dudu") == 0)
            {
                yield return Say("Dudu", "I gave the order to stop. Forty nights ago. 'Oars.' Clear as you like.", "man", true);
                yield return Say("Dudu", "Somebody is still rowing.", "man", true);
            }
            else yield return Say("Dudu", "Sixty oars, and I can hear every one. I know my own crew's stroke.| What I cannot hear is the ship.", "man", true);
        }

        IEnumerator UrKeshDream()
        {
            if (Bump("urkesh") == 0)
            {
                yield return Say("Ur-Kesh", "She's finished. Look at her.| First one I ever finished. In the yard there is always one more plank.", "potter", true);
                yield return Say("Ur-Kesh", "She floats, too. On nothing. I did not design that in.", "potter", true);
            }
            else yield return Say("Ur-Kesh", "I would like to see the customer's face.| The customer is the temple. It has not got one.", "potter", true);
        }

        IEnumerator NabuDream()
        {
            if (Has("pr_stamped"))
            {
                yield return Say("Nabu-Shum", Bump("nabu_in") % 2 == 0 ? "She is in. She is in, and on the hour, and stamped.| I have written to the sea, and told it to take note."
                                                                       : "I put her on her peg myself. In my sleep, I am told.| It is the only way that I get anything done.", "priest", true);
                yield break;
            }
            if (PromptKnown) { yield return PromptIsIn(); yield break; }
            switch (Bump("nabu"))
            {
                case 0:
                    yield return Say("Nabu-Shum", "You. You are in my harbour without a berth.", "priest", true);
                    yield return Say("Nabu-Shum", "So is the sea. Forty nights it has lain in my harbour without a permit.| I have written to it.", "priest", true);
                    break;
                case 1:
                    yield return Say("Nabu-Shum", "It has not answered. I have written again, more shortly.| A shekel a night, forty nights, and it comes in and goes out TWICE A DAY. I have not begun to bill for that.", "priest", true);
                    break;
                default:
                    yield return Say("Nabu-Shum", "The Prompt is not in. She is never late. So it is not tonight yet, and I will not stamp her in until it is.", "priest", true);
                    yield return Say("Nabu-Shum", "When you see her, tell her master: berth six. And that he owes me nothing.| Yet.", "priest", true);
                    break;
            }
        }

        IEnumerator KeeperDream()
        {
            if (Has("on_harbour_fire"))
            {
                if (Bump("keeper_lit") == 0)
                {
                    yield return Say("Keeper", "That is my fire.", "potter", true);
                    yield return Say("Keeper", "...It is drawing well. I laid that. You only LIT it.| Any fool with a light can light.", "potter", true);
                }
                else yield return Say("Keeper", "She will want raking at dawn. If there is one.| If there is not, she will want feeding. The big stack. Do not touch the small one, that is tonight's.", "potter", true);
                yield break;
            }
            if (Bump("keeper") == 0)
            {
                yield return Say("Keeper", "Is it dusk?", "potter", true);
                yield return Say("Keeper", "No. You would not be asking me things if it was dusk. I do not talk at dusk. I light.", "potter", true);
            }
            else yield return Say("Keeper", "A fire is lit at dusk and raked at dawn. I have had neither, and nobody has told me which I am waiting for.| "
                + "You have a light of your own, there. I am not asking. A keeper does not ask.", "potter", true);
        }

        // ------------------------------------------------------------------ the Lead
        public void LeadComing(Lead l) =>
            Once("lead_coming", "A shadow, on the sand at your feet, getting bigger.^Ziru the pilot has sounded this harbour in his sleep for forty nights: {t}'by the mark, two.'{/} In here the lead comes all the way down.| "
                              + "It comes down wherever he is thinking of. He is thinking about whatever is moving on the bottom of his harbour.");

        public void LeadLost(Lead l) =>
            Once("lead_lost", "The line parts, and goes up out of sight like a snake up a tree.^The lead stays where it is: seven pounds of it, with the tallow still in the hollow.| "
                            + "A long way overhead a pilot says, in his sleep, a word all pilots know.");

        // ------------------------------------------------------------------ the Harbour Fire
        /// <summary>What the story has to say about things in the harbour when they are used. True if it was one of them.</summary>
        bool HarbourProp(Prop pr)
        {
            if (pr.Kind == "brazier" && pr.data != null && pr.data.id == "harbour_fire" && pr.lit && !Has("harbour_fire_lit"))
            {
                Run(FireLit(pr));
                return true;
            }
            return false;
        }

        /// <summary>The Wakefire, put to the Harbour Fire: forty nights late.</summary>
        IEnumerator FireLit(Prop fire)
        {
            var p = Player.I;
            Set("harbour_fire_lit");
            Set("on_harbour_fire");
            p.SetState(Player.State.Cutscene, "idle");
            Music.Stop();
            yield return Wait(0.5f);
            Sfx.Play("fire_catch", 1f, 0f);
            PixelView.I.Shake(1, 0.5f);
            Fx.Embers(fire.basePos + new Vector2(0, 1.6f), 26);
            yield return Wait(0.9f);
            Fx.Embers(fire.basePos + new Vector2(0, 2.0f), 18);
            Sfx.Play("secret", 1f, 0f);
            yield return Wait(0.8f);
            yield return Narrate("Forty nights of dry cedar goes up all at once.^The Harbour Fire of Ashkel is lit: forty nights late, by a watchman, off a lamp.| It does not seem to mind who.");
            yield return Narrate("Out through the windows the light goes the way it has gone every night for four hundred years: across the mouth of the harbour, as far as the rocks.^The fog backs away from it. Fog is a coward about fire.");
            yield return AzarSays("There.| Now somebody can see where they're going.");
            yield return Wait(0.4f);
            yield return Narrate("The keeper says, in his sleep: {t}'...dusk...'{/}^And smiles, and does not wake.");
            Music.Play(Map.Current.data.music);
            Save.Write(Game.I.CurrentMap, Game.I.CurrentSpawn);          // (up here, where he lit it: not down at the door of the office)
            p.SetState(Player.State.Free, "idle");
        }

        /// <summary>Near the Harbour Fire the picture leans up, so that a man at its door can see what is on top of it.</summary>
        IEnumerator MoleView(Map m)
        {
            var mk = m.Marker("spawn", "hf_door");
            var v = PixelView.I;
            if (mk == null || !v) yield break;
            Vector2 foot = Map.ToWorld(mk.x, mk.y);
            while (Map.Current == m && v)
            {
                var p = Player.I;
                float k = p ? Mathf.SmoothStep(0, 1, Mathf.InverseLerp(13f, 7f, Vector2.Distance(p.pos, foot))) : 0;
                v.bias = Vector2.Lerp(v.bias, new Vector2(0, 3.5f * k), 1f - Mathf.Exp(-2.5f * Time.deltaTime));
                yield return null;
            }
            if (v) v.bias = Vector2.zero;
        }

        /// <summary>The first time he stands on the mole with the fire burning over him: what it shows.</summary>
        IEnumerator FireSeen()
        {
            var p = Player.I;
            Set("fire_seen");
            while (Fade.Amount > 0.05f) yield return null;
            p.SetState(Player.State.Cutscene, "idle");
            yield return Wait(0.5f);
            var m = Map.Current;
            var mk = m ? m.Marker("wreck") : null;
            Vector2 there = mk != null ? Map.ToWorld(mk.x, mk.y) : p.pos + new Vector2(8f, 2f);
            yield return Narrate("From the head of the mole the Harbour Fire throws its light out over the mouth.^The fog has gone back as far as the light goes, and stopped there, and is waiting.");
            yield return CamTo(there, 2.6f);
            yield return Wait(0.5f);
            yield return Narrate("And against the outside of the breakwater, where there has never been a berth, there is a ship.^A grain ship, bow up on the stones, her stern under water.");
            yield return Narrate("Her name is on the berth board in the harbour office: {g}THE PROMPT.{/} {t}DUE TONIGHT.{/}^She came in on the hour, forty nights ago, in the dark, with no fire to steer by. She found the harbour. She found it with her bow.| "
                + "In thirty years she has never once been late. She was not late then.");
            yield return CamBack(1.6f);
            yield return AzarSays("...She was on time.");
            yield return Narrate("Beyond her, a long way down, the gold light goes slowly round.^Whatever it is, it passes right under her keel.");
            p.SetState(Player.State.Free, "idle");
        }

        /// <summary>Waking on the bottom of the sea: said once.</summary>
        bool SeaFell()
        {
            var m = Map.Current;
            if (!m || !m.HasBed || Bump("bed_falls") != 0) return false;
            Run(Narrate("You open your eyes, and the whole sea comes back at once.^It puts you down where it found you: on the last dry stone you stood on, a flame short and wet to the neck.| "
                + "It is only gone for a dreamer. Be standing on something before you wake."));
            return true;
        }
    }
}
