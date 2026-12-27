// Who plays the people of the harbour. All of them are the same body as the rest of Ashkel in
// other clothes; what is their own is how each of them was standing when the sleep came down.
using UnityEngine;

namespace Wakefire
{
    public static partial class ModelDefs
    {
        static void Harbour()
        {
            // the pilot's sounding lead, which in the dream comes all the way down
            var lead = Built(1.33f, a => LeadProp.Make(a));
            lead.Time("idle", 8f, 8);
            Add("lead", lead);

            foreach (var who in new[] { "nabu", "ziru", "dudu", "urkesh", "docker_a", "docker_b", "customs", "ropewalker", "sailor", "keeper", "fishwife",
                                       "master", "weigher", "merchant", "landlady", "wrestler_a", "wrestler_b", "teller", "shipboy", "sailmaker",
                                       "pr_master", "pr_mate", "pr_cook" })
            {
                var d = Human(who == "dudu" ? 1.46f : who == "shipboy" ? 0.98f : 1.33f * Cast.Tall(who), Cast.Person(who));
                d.Own("stamp", "Idle_Loop", speed: 0.5f).With(Gesture.StampUp);
                d.Own("mallet", "Idle_Loop", speed: 0.5f).With(Gesture.MalletUp);
                d.Own("hang", "Idle_Loop", speed: 0.4f).With(Gesture.HangOn);
                d.Own("carry", "Idle_Loop", speed: 0.5f).With(Gesture.Lugging);
                d.Own("sound", "Idle_Loop", speed: 0.5f).With(Gesture.Sounding);
                d.Own("handon", "Idle_Loop", speed: 0.5f).With(Gesture.HandOn);
                d.Own("armlock", "Idle_Loop", speed: 0.5f).With(Gesture.ArmLock);
                d.Own("stitch", "Idle_Loop", speed: 0.5f).With(Gesture.Stitching);
                Add(who, Cast.Manner(d, who));
            }
        }
    }
}
