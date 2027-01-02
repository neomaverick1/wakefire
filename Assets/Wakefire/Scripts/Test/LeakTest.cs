// Going into a place must not cost memory that leaving it does not give back: a game that is all doorways would
// otherwise fill a phone in an evening. This run goes round a ring of places several times and counts what the
// engine is holding after each round: textures, meshes, materials, objects, and the memory itself.
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Profiling;

namespace Wakefire
{
    public static class LeakTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["leak"] = Run;

        struct Held { public int tex, rt, sprite, mesh, mat, go, clip, shader; public long texBytes, meshBytes, total, mono, rss; }

        /// <summary>What the whole program has of the machine's memory, in bytes (Linux and Android say so in /proc; elsewhere 0).</summary>
        static long Rss()
        {
            try
            {
                foreach (var line in System.IO.File.ReadAllLines("/proc/self/status"))
                    if (line.StartsWith("VmRSS:")) return long.Parse(System.Text.RegularExpressions.Regex.Match(line, "[0-9]+").Value) * 1024L;
            }
            catch (System.Exception) { }
            return 0;
        }

        static Held Count()
        {
            var h = new Held();
            foreach (var t in Resources.FindObjectsOfTypeAll<Texture2D>()) { h.tex++; h.texBytes += Profiler.GetRuntimeMemorySizeLong(t); }
            foreach (var t in Resources.FindObjectsOfTypeAll<RenderTexture>()) { h.rt++; h.texBytes += Profiler.GetRuntimeMemorySizeLong(t); }
            foreach (var m in Resources.FindObjectsOfTypeAll<Mesh>()) { h.mesh++; h.meshBytes += Profiler.GetRuntimeMemorySizeLong(m); }
            h.sprite = Resources.FindObjectsOfTypeAll<Sprite>().Length;
            h.mat = Resources.FindObjectsOfTypeAll<Material>().Length;
            h.go = Resources.FindObjectsOfTypeAll<GameObject>().Length;
            h.clip = Resources.FindObjectsOfTypeAll<AudioClip>().Length;
            h.shader = Resources.FindObjectsOfTypeAll<Shader>().Length;
            h.total = Profiler.GetTotalAllocatedMemoryLong();
            h.mono = Profiler.GetMonoUsedSizeLong();
            h.rss = Rss();
            return h;
        }

        static string Say(Held h) => $"textures {h.tex} (+{h.rt} drawn-to) {h.texBytes >> 20} MB, sprites {h.sprite}, meshes {h.mesh} {h.meshBytes >> 20} MB, materials {h.mat}, objects {h.go}, sounds {h.clip}, " +
                                     $"held {h.total >> 20} MB, scripts' heap {h.mono >> 20} MB, the whole program {h.rss >> 20} MB";

        static IEnumerator Run(AutoTest t)
        {
            int bad = 0;
            void Check(string what, bool ok) { t.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
            DialogueBox.AutoAdvance = 0.05f;
            Story.DreamsQuiet = true;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            foreach (var f in new[] { "prequel", "prequel_done", "key", "gate_open", "item_sword", "item_wakefire", "item_oil", "chapter_done", "ch2", "item_hillkey", "hill_gate", "chapter2_done", "item_horn", "ch3", "sea_awake", "sky_fog", "on_sea_gate" })
                Story.Set(f);
            Story.I.ApplyItems();
            string[] ring = { "ashkel", "ashkel_in", "lowtown", "lowtown_in", "vell_in", "tock_in", "roofs", "harbour", "harbour_in", "prompt", "terraces", "necropolis", "tomb_1", "zig_hi" };
            var rounds = new List<Held>();
            int sweeps0 = Tidy.Sweeps;
            for (int r = 0; r < 5; r++)
            {
                foreach (var map in ring)
                {
                    Game.I.EnterMap(map);
                    Fade.Set(0);
                    yield return new WaitForSeconds(0.35f);
                    if (Story.I.Running) Story.Abort();
                }
                yield return new WaitForSeconds(0.3f);
                var h = Count();
                rounds.Add(h);
                t.Note($"round {r + 1}: {Say(h)}");
            }
            // the first round loads every picture for the first time; after that, a round is the same places again
            Held a = rounds[1], b = rounds[4];
            int entries = 3 * ring.Length;
            float mb = (b.rss - a.rss) / (1024f * 1024f) / entries;
            Check($"the game tidies up after itself as he goes: asked {Tidy.Sweeps - sweeps0} times in {5 * ring.Length} changes of place", Tidy.Sweeps - sweeps0 >= 4 * ring.Length);
            Check($"three more rounds of the same places hold no more pictures than before ({a.tex} -> {b.tex})", b.tex - a.tex <= 40);
            Check($"nor meshes ({a.mesh} -> {b.mesh}; {a.meshBytes >> 20} -> {b.meshBytes >> 20} MB), nor materials ({a.mat} -> {b.mat}), nor objects ({a.go} -> {b.go})",
                b.mesh - a.mesh <= 60 && b.mat - a.mat <= 150 && b.go - a.go <= 80);
            Check($"and going into a place costs next to nothing that is kept ({mb:0.00} MB a time; the whole program {a.rss >> 20} -> {b.rss >> 20} MB over {entries} places)", mb < 1.0f);

            // ---- and what lights the place he is in is still there after a sweep
            Game.I.EnterMap("ashkel");
            Fade.Set(0);
            yield return new WaitForSeconds(0.6f);
            int lit = 0, lost = 0;
            var block = new MaterialPropertyBlock();
            foreach (var pr in Map.Current.props)
            {
                if (!pr || !pr.sr) continue;
                pr.sr.GetPropertyBlock(block);
                if (block.GetFloat("_HasNormal") < 0.5f) continue;
                lit++;
                if (!block.GetTexture("_NormalTex")) lost++;
            }
            Check($"after the sweep every thing in the square still has the picture its light falls by ({lit} of them, {lost} lost)", lit > 40 && lost == 0);
            yield return t.Shot("l1-the-square-after-sweeps", 0.3f);

            // ---- inside one place: a dungeon builds the keepers of a room as he comes to it, and puts them away behind him
            Game.I.EnterMap("tomb_1");
            Fade.Set(0);
            yield return new WaitForSeconds(0.5f);
            var before = Count();
            int sweeps1 = Tidy.Sweeps, jumps = 0;
            var rs = new List<Vector2>();
            foreach (var mk in Map.Current.data.markers) if (mk.kind == "room") rs.Add(Map.ToWorld(mk.x + mk.w / 2f, mk.y + mk.h / 2f));
            for (int k = 0; k < 4; k++)
                foreach (var c in rs)
                {
                    Player.I.pos = c;
                    Rooms.I.Jump(c);
                    jumps++;
                    yield return new WaitForSeconds(0.12f);
                    if (Story.I.Running) Story.Abort();
                    Player.I.health.hp = Player.I.health.max;
                }
            yield return new WaitForSeconds(0.5f);
            var after = Count();
            Check($"{jumps} rooms of the tomb gone through without leaving it: it tidied up {Tidy.Sweeps - sweeps1} times on the way, and holds {before.mesh} -> {after.mesh} meshes, {before.mat} -> {after.mat} materials " +
                  $"(the whole program {before.rss >> 20} -> {after.rss >> 20} MB)", after.mesh - before.mesh < 400 && (after.rss - before.rss) < (150L << 20));
            // ---- what the graphics chip of a cheap phone cannot take, and what nobody would ever see
            int wide = 0, spare = 0; var models = new HashSet<string>(ModelDefs.All());
            foreach (var p in Resources.FindObjectsOfTypeAll<Texture>())
            {
                if (p.width > 4096 || p.height > 4096) { wide++; t.Note($"     {p.name}: {p.width} x {p.height}"); }
                if (p is Texture2D && models.Contains(p.name) && p.width >= 80) { spare++; t.Note($"     the old sheet of {p.name}: {p.width} x {p.height}"); }
            }
            Check($"no picture is wider or higher than 4096 dots ({wide} are), and no old sheet of anybody who has a model is loaded ({spare} are; {models.Count} have one)", wide == 0 && spare == 0);
            t.Note(bad == 0 ? "leak: all ok" : $"leak: {bad} FAILED");
        }
    }
}
