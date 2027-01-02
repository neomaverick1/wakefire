// Who plays the bad dreams of Ashkel. Most of them have no stock body: a bell on three legs,
// a flame on its wick, a net. A Stay-Up is a man, of whom only the shadow is ever drawn.
using UnityEngine;

namespace Wakefire
{
    public static partial class ModelDefs
    {
        static void Dreams()
        {
            // the Snuffer: it rears for most of a second and comes down in an eighth of one
            var snuffer = Built(1.33f, a => SnufferProp.Make(a));
            snuffer.Time("idle", 3f, 4);
            snuffer.Time("walk", 8f, 8);
            snuffer.Time("sniff", 6f, 4);
            snuffer.Time("rear", 10f, 7, once: true);
            snuffer.Time("drop", 30f, 4, once: true);
            snuffer.Time("cover", 3f, 4);
            snuffer.Time("rise", 10f, 6, once: true);
            snuffer.Time("tipped", 3f, 4);
            snuffer.Time("up", 10f, 7, once: true);
            Add("snuffer", snuffer);

            // a Wick
            var wick = Built(1.33f, a => WickProp.Make(a));
            wick.Time("idle", 6f, 4);
            wick.Time("walk", 8f, 4);
            wick.Time("dart", 10f, 7, once: true);
            wick.Time("leap", 10f, 4, once: true);
            Add("wick", wick);

            // the Dragnet, and a net that is only a net (no money in it)
            foreach (var (name, live) in new[] { ("dragnet", true), ("net", false) })
            {
                bool l = live;
                var net = Built(1.33f, a => DragnetProp.Make(a, l));
                net.Time("flat", 2f, 2);
                net.Time("rise", 8f, 6, once: true);
                net.Time("cast", 12f, 6, once: true);
                net.Time("spent", 2f, 2);
                net.Time("creep", 8f, 8);
                net.Time("wrap", 6f, 4);
                Add(name, net);
            }

            // a Stay-Up: somebody's shadow. It goes low, the way a shadow lies, and it reaches.
            var stay = Human(1.6f, m => { Cast.Person("sleeper_a")(m); Cast.Slits(m); });
            stay.Own("idle", "Zombie_Idle_Loop", speed: 0.6f, fade: 0.25f);
            var creep = stay.Fit("walk", "Zombie_Walk_Fwd_Loop", loop: true, fade: 0.18f);
            creep.fps = 8f / 1.333f; creep.frames = 8; creep.stride = 0.62f * stay.scale; creep.paceMax = 3.5f;
            stay.Own("grip", "Zombie_Scratch", 0.20f, 1.10f, speed: 0.8f, fade: 0.08f);
            Add("stayup", stay);

            // the Sleeping Watch: a man of the watch, as Azar is, asleep on his feet with his arms out
            var watch = Human(1.40f, Cast.NightWatch);
            watch.Own("arrest", "Interact", loop: false, fade: 0.10f);
            Add("watchman", watch);

            // the Debt: nobody at all, in fired clay. It holds the sum out the way a man holds a torch up.
            var debt = Human(1.50f, Debt.Dress);
            debt.Own("bill", "Idle_Torch_Loop", fade: 0.15f);
            debt.Own("slam", "Sword_Regular_C", 0.20f, 1.00f, loop: false, fade: 0.06f);
            debt.Own("yes", "Yes", loop: false, fade: 0.10f);
            Add("debt", debt);

            // the Underbed's arm: all elbows, on the floor, and as long as four men are tall. It has two squares of the
            // stage each way to lie in.
            var reach = Built(1.33f, a => ReachProp.Make(a), 2);
            reach.Time("idle", 8f, 8);
            Add("reach", reach);

            // ...and the bed all the rest of it is under
            var bedstead = Built(1.33f, a => BedProp.Make(a), 2);
            bedstead.Time("idle", 8f, 8);
            Add("bedstead", bedstead);

            // the temple's rain-dancer: asleep on one leg with the cane upright; the cane tipped; and, in the dream, dancing
            var dancer = Human(1.46f, Cast.RainDancer);
            dancer.Own("onefoot", "Idle_Loop", speed: 0.5f).With(Gesture.OneLeg);
            dancer.Own("pour", "Idle_Loop", speed: 0.5f).With((m, n) => { Gesture.OneLeg(m, n); Gesture.Tipped(m, n); });
            dancer.Own("dance", "Idle_Loop").With(Gesture.RainStep);
            dancer.Own("beat", "Idle_Torch_Loop", fade: 0.12f).With((m, n) => Gesture.Knee(m, 1f));
            Add("raindancer", dancer);

            // the Seal: a barrel of lapis that rolls by itself. Two tiles from cap to cap.
            var seal = Built(1f, a => SealProp.Make(a), 2);
            seal.Time("idle", 8f, 8);
            Add("seal", seal);

            // ...and what it prints: a spearman of unfired clay, as deep as a thumbnail (the game flattens him)
            var print = Human(1.46f, Cast.PrintMan);
            print.Own("thrust", "Spell_Simple_Shoot", loop: false, fade: 0.05f).With(Gesture.Level);
            Add("print", print);
        }
    }
}
