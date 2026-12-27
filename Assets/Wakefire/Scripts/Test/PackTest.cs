// The item page of the pack:  -wfScene pack
//   everything Azar can ever carry has a box of its own (nothing shares, nothing falls off the end),
//   everything the page can be asked to say fits where the words go, the cursor walks every box,
//   and choosing one puts it on the item button.
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public static class PackTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["pack"] = Run;

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            // everything there is to carry, all at once
            foreach (var f in new[] { "item_shield", "item_pocket", "item_wheel", "item_horn", "chapter_done", "chapter2_done", "item_oil", "item_lamp", "bigkey", "ghostkey", "item_hillkey",
                                      "item_figs", "item_drumstick", "item_map_crypt", "item_map_zig", "item_map_barrow", "item_map_tomb", "item_fork_zig", "pocket_goat", "item_anchor", "item_map_prompt" }) Story.Set(f);
            Story.SetCount("vessels", 3);
            Story.I.ApplyItems();
            Game.I.EnterMap("zig_1", null);          // (inside its own house, so the fork is in the pack too)
            Fade.Set(0);
            yield return new WaitForSeconds(0.6f);

            Pause.TestDo = "open";
            yield return new WaitForSecondsRealtime(0.4f);
            int want = Items.Usable.Length + Items.Kept.Length;
            Check($"a box for every thing: {Pause.BoxCount} boxes for {want} things", Pause.BoxCount == want);
            int held = 0;
            foreach (var d in Items.Usable) if (d.have()) held++;
            foreach (var d in Items.Kept) if (d.have()) held++;
            Check($"he is carrying all of it for this: {held} of {want}", held == want);
            var longs = Pause.TooLong();
            foreach (var l in longs) t.Note("     too long: " + l);
            Check("everything the page can say fits where the words go", longs.Count == 0);
            yield return t.Shot("k0-the-pack", 0.2f);

            // the cursor on each kind of thing
            int horn = System.Array.FindIndex(Items.Usable, d => d.id == "horn"), fork = System.Array.FindIndex(Items.Usable, d => d.id == "fork");
            Pause.TestDo = "cell " + fork;
            yield return new WaitForSecondsRealtime(0.3f);
            yield return t.Shot("k1-the-fork", 0.2f);
            Pause.TestDo = "cell " + horn;
            yield return new WaitForSecondsRealtime(0.3f);
            yield return t.Shot("k2-the-horn", 0.2f);
            int scrolls = Items.Usable.Length + System.Array.FindIndex(Items.Kept, d => d.id == "scrolls");
            Pause.TestDo = "cell " + scrolls;
            yield return new WaitForSecondsRealtime(0.3f);
            yield return t.Shot("k3-the-scrolls", 0.2f);
            int ghost = Items.Usable.Length + System.Array.FindIndex(Items.Kept, d => d.id == "ghostkey");
            Pause.TestDo = "cell " + ghost;
            yield return new WaitForSecondsRealtime(0.3f);
            yield return t.Shot("k4-the-ghost-key", 0.2f);

            // the pages to either side of it, in the same frame
            Pause.TestDo = "page 0";
            yield return new WaitForSecondsRealtime(0.6f);
            yield return t.Shot("k6-the-journeys", 0.2f);
            Pause.TestDo = "page 2";
            yield return new WaitForSecondsRealtime(0.6f);
            yield return t.Shot("k7-the-plan", 0.2f);
            Pause.TestDo = "page 1";
            yield return new WaitForSecondsRealtime(0.6f);

            // choosing: the horn goes on the button, and the page says so
            Pause.TestDo = "item horn";
            yield return new WaitForSecondsRealtime(0.3f);
            Check("the horn goes on the item button from its own box", Items.Current != null && Items.Current.id == "horn");
            Pause.TestDo = "item wakefire";
            yield return new WaitForSecondsRealtime(0.2f);
            Pause.TestDo = "close";
            yield return new WaitForSecondsRealtime(0.4f);

            // with next to nothing: the same page on the first night
            Story.ResetAll();
            Story.Set("prequel");
            Story.I.ApplyItems();
            Pause.TestDo = "open";
            yield return new WaitForSecondsRealtime(0.4f);
            yield return t.Shot("k5-a-watchmans-pockets", 0.2f);
            Pause.TestDo = "close";
            yield return new WaitForSecondsRealtime(0.3f);
            t.Note(bad == 0 ? "pack: all ok" : $"pack: {bad} FAILED");
        }
    }
}
