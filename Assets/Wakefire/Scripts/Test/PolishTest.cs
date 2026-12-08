// Small-details check: the dog by the well in both worlds, banners moving in the wind over the
// gate square, moths round the torches, and wave crests coming and going on the sea.
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public static class PolishTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["polish"] = Run;

        static Npc Find(string id) => Npc.All.Find(n => n && n.id == id);

        static IEnumerator Enter(string map, string spawn = null)
        {
            Game.I.EnterMap(map, spawn);
            Fade.Set(0);
            yield return new WaitForSeconds(0.5f);
        }

        static void Frame(Vector2 mapPx)
        {
            var v = PixelView.I;
            v.target = null;
            v.SnapTo(Map.ToWorld(mapPx.x, mapPx.y));
        }

        static IEnumerator Run(AutoTest t)
        {
            DialogueBox.AutoAdvance = 30f;
            // the dog by the well
            yield return Enter("lowtown", "north");
            var p = Player.I;
            var dog = Find("dog");
            var self = Find("dog_self");
            t.Note("dog " + (dog ? "ok" : "MISSING") + ", self " + (self ? "ok" : "MISSING"));
            p.pos = dog.pos + new Vector2(1.4f, 0);
            p.Face(Facing.Left);
            Frame(new Vector2(600, 262));
            yield return t.Shot("p1-dog-wake", 0.6f);
            Story.Run(dog.talk(), dog);
            yield return t.Shot("p2-dog-wake-talk", 2.2f);
            DialogueBox.AutoAdvance = 0.05f;
            while (Story.I.Running) yield return null;
            DialogueBox.AutoAdvance = 30f;
            Dream.I.Drowsiness = 1;
            Dream.I.Flip(p.pos, true);
            yield return t.Shot("p3-dog-dream", 1.6f);
            Story.Run(self.talk(), self);
            yield return t.Shot("p4-dog-lion", 3.2f);
            DialogueBox.AutoAdvance = 0.05f;
            while (Story.I.Running) yield return null;
            Dream.I.SetInstant(false);
            DialogueBox.AutoAdvance = 30f;
            // banners and torch moths over the gate square
            yield return Enter("ashkel", "south");
            p.pos = Map.ToWorld(480, 130);
            p.Face(Facing.Up);
            Frame(new Vector2(480, 96));
            yield return t.Shot("p5-banners-a", 0.8f);
            yield return t.Shot("p5-banners-b", 0.5f);
            // the sea
            yield return Enter("cliffs", "west");
            foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);
            p.pos = Map.ToWorld(560, 456);
            p.Face(Facing.Right);
            Frame(new Vector2(690, 400));
            yield return t.Shot("p6-sea-a", 0.8f);
            yield return t.Shot("p6-sea-b", 0.7f);
            // the pause menu, with the sound switches
            Controls.FakePress = Controls.Pause;
            yield return new WaitForSecondsRealtime(0.4f);
            t.Note("paused: " + Game.Paused);
            Settings.Toggle(true);
            yield return t.Shot("p7-pause", 0.3f);
            t.Note($"music off: volume {Music.Volume}");
            Settings.Toggle(true);
            Controls.FakePress = Controls.Pause;
            yield return new WaitForSecondsRealtime(0.3f);
            t.Note("unpaused: " + !Game.Paused + $", music back to {Music.Volume}");
            int crests = 0, moths = 0;
            foreach (var pr in Object.FindObjectsByType<Prop>(FindObjectsSortMode.None)) if (pr.Kind == "crest") crests++;
            moths = Object.FindObjectsByType<TorchMoths>(FindObjectsSortMode.None).Length;
            t.Note($"crests {crests}, moth swarms {moths}");

            // ------------------------------------------------------------------ the country round the city, dressed
            // every new thing is there, and has its own word to say
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            int Looks(params string[] sprites)
            {
                int n = 0;
                foreach (var s in sprites)
                    foreach (var pr in Map.Current.props)
                        if (pr && pr.data.s.StartsWith(s) && pr.Kind == "look" && !string.IsNullOrEmpty(pr.data.text)) { n++; break; }
                return n;
            }
            string[] beach = { "reed_hut", "net_rack_0", "net_rack_1", "skiff_up", "shore_traps", "shore_oars", "fish_line", "shore_anchors", "shore_coil", "driftwood_0", "beacon", "sea_bench", "hives", "cove_jars" };
            Check($"the sea cliffs: a fishing beach as it was left, a beacon, a bench and bees ({Looks(beach)} of {beach.Length} things to look at)", Looks(beach) == beach.Length);
            p.pos = Map.ToWorld(410, 492); p.Face(Facing.Up);
            Frame(new Vector2(400, 452));
            yield return t.Shot("p8-the-fishing-beach", 0.6f);
            p.pos = Map.ToWorld(300, 120); p.Face(Facing.Up);
            Frame(new Vector2(330, 110));
            yield return t.Shot("p9-the-clifftop", 0.5f);
            // the bench says what is scratched in it, and something else to a dreamer
            var bench = Map.Current.props.Find(q => q && q.data.s == "sea_bench");
            if (bench)
            {
                p.pos = bench.basePos + new Vector2(0, -0.7f); p.Face(Facing.Up);
                Frame(new Vector2(440, 330));
                yield return new WaitForSeconds(0.2f);
                DialogueBox.AutoAdvance = 30f;
                Controls.FakePress = Controls.Interact;
                yield return t.Shot("p10-the-bench", 2.4f);
                DialogueBox.AutoAdvance = 0.05f;
                float w = 0;
                while (Story.I.Running && w < 8f) { w += Time.deltaTime; yield return null; }
                DialogueBox.AutoAdvance = 30f;
            }
            yield return Enter("terraces", "east");
            foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);
            Story.Abort();
            string[] grove = { "harvest_ladder", "baskets_0", "baskets_1", "beating_poles", "press_cart", "oil_mill", "oil_press", "oil_jars", "incense_stand" };
            Check($"the olive terraces: a harvest stopped in the middle, and the oil works ({Looks(grove)} of {grove.Length})", Looks(grove) == grove.Length);
            p.pos = Map.ToWorld(520, 530); p.Face(Facing.Up);
            Frame(new Vector2(500, 500));
            yield return t.Shot("p11-the-harvest", 0.6f);
            p.pos = Map.ToWorld(300, 578); p.Face(Facing.Down);
            Frame(new Vector2(370, 590));
            yield return t.Shot("p12-the-oil-works", 0.5f);
            yield return Enter("temple_yard", "south");
            foreach (var e in Enemy.All.ToArray()) if (e) Object.Destroy(e.gameObject);
            Story.Abort();
            string[] yard = { "votives_0", "votives_1", "incense_stand", "temple_standard", "laver", "yard_table" };
            Check($"the temple yard: the temple's own furniture ({Looks(yard)} of {yard.Length})", Looks(yard) == yard.Length);
            p.pos = Map.ToWorld(320, 470); p.Face(Facing.Up);
            Frame(new Vector2(320, 440));
            yield return t.Shot("p13-the-outer-court", 0.6f);
            p.pos = Map.ToWorld(320, 150); p.Face(Facing.Up);
            Frame(new Vector2(320, 120));
            yield return t.Shot("p14-under-the-temple-wall", 0.5f);
            t.Note(bad == 0 ? "polish: all ok" : $"polish: {bad} FAILED");
        }
    }
}
