// What each cut scene is made of: which pictures, which way they go by, what is heard, and when the name comes. (Core of it: Story/Cinema.cs.)
// The seven fights keep one time between them, because their music does: cuts at 0, 3 and 6 seconds, the name at 9, out just after 13.
using System.Collections;
using UnityEngine;
using Lay = Wakefire.Cinema.Lay;
using Cut = Wakefire.Cinema.Cut;

namespace Wakefire
{
    public static class CutScenes
    {
        static Lay L(string art, float ax, float ay, float bx, float by, float glow = 1f) => new Lay { art = new[] { art }, a = new Vector2(ax, ay), b = new Vector2(bx, by), glow = glow };
        static Lay Run(string art, int n, float ax, float ay, float bx, float by, float glow = 1f)
        {
            var names = new string[n];
            for (int i = 0; i < n; i++) names[i] = art + "_" + i;
            return new Lay { art = names, a = new Vector2(ax, ay), b = new Vector2(bx, by), glow = glow };
        }
        /// <summary>Whatever burns in it, by itself, over the picture it burns in: four pictures of fire, and round again.</summary>
        static Lay Fire(string art, float ax, float ay, float bx, float by) => Run(art, 4, ax, ay, bx, by).Frames(9f, 0f, true);
        /// <summary>The lamps on the great stair: each pair of them burns until it goes out, from the bottom up.</summary>
        static Lay Lamps(float ax, float ay, float bx, float by, float first, float each)
        {
            const float Rate = 9f;
            var names = new string[64];
            for (int i = 0; i < names.Length; i++)
            {
                float t = i / Rate;
                int gone = t < first ? 0 : Mathf.Min(4, 1 + (int)((t - first) / each));
                names[i] = gone < 4 ? $"stair{gone}_{i % 4}" : "none";
            }
            return new Lay { art = names, a = new Vector2(ax, ay), b = new Vector2(bx, by) }.Frames(Rate);
        }
        static Cut C(float time, params Lay[] lays) => new Cut { time = time, lays = lays };
        /// <summary>...and his feet are heard in it.</summary>
        static Cut Steps(Cut c, float each, int n) { for (int i = 0; i < n; i++) c.Hear(0.05f + i * each, "step_grass" + i % 2, 0.55f); return c; }

        /// <summary>Everything there is, for the test that looks at all of it.</summary>
        public static readonly string[] All = { "prologue", "chapter1", "end1", "chapter2", "end2", "chapter3", "bed", "piece", "herd", "roll", "bower", "bull", "king" };

        public static Cut[] Find(string name)
        {
            switch (name)
            {
                // ------------------------------------------------------------------ how it begins
                case "prologue": return new[]
                {
                    C(6.4f, L("city", 0, -52, 0, 54)).Say("Ashkel. An ordinary night.").Air("motes"),
                    C(6.4f, L("god_b", 36, 0, -36, 0), Run("god", 6, 36, 0, -36, 0).Frames(2.2f, 0f, true)).Say("On top of the ziggurat, Ninhal, god of the sky,\nlay down. Only for a moment.").Air("motes").Hear(1.2f, "god_rumble", 0.35f).Hear(4.2f, "snore", 0.55f),
                    C(7.0f, Run("stair", 5, 0, 5, 0, -5).Frames(0.85f, 1.4f), Lamps(0, 5, 0, -5, 1.4f, 1f / 0.85f)).Say("His sleep came down the steps and through the streets,\nand everyone awake in Ashkel breathed it in.").Air("sleep")
                        .Hear(0.2f, "dream_in", 0.45f).Hear(1.4f, "fizzle", 0.6f).Hear(2.58f, "fizzle", 0.6f).Hear(3.75f, "fizzle", 0.6f).Hear(4.93f, "fizzle", 0.6f),
                    C(5.6f, L("post_b", -14, 0, 12, 0), Fire("post_l", -14, 0, 12, 0), Run("post", 6, -14, 0, 12, 0).Frames(2.4f, 0f, true)).Say("It had no use for the one man\nwho was already asleep.").Air("motes").Hear(1.6f, "snore_small", 0.8f).Hear(4.2f, "snore_small", 0.8f),
                };
                case "chapter1": return new[]
                {
                    C(2.8f, L("carry_b", 8, 0, -8, 0), Fire("carry_l", 8, 0, -8, 0)).Air("embers").Hear(0.1f, "fire_catch", 0.4f),
                    // (the ground goes by under him as fast as he walks; the trees in front of him go by faster, and the city hardly at all)
                    Steps(C(5.7f, L("walk_far", 12, 0, -12, 0), L("walk_mid", 110, 0, -110, 0), L("walk_l", -16, 0, 16, 0), Run("walk", 8, -16, 0, 16, 0).Frames(5.6f, 0f, true), L("walk_near", 290, 0, -290, 0)).Say("He carried the flame back down to the gate.").Air("embers"), 0.714f, 8),
                    C(6.4f, L("watch_b", 26, 0, -26, 0), Fire("watch_l", 26, 0, -26, 0), Run("watch", 6, 26, 0, -26, 0).Frames(2.4f, 0f, true)).Say("He lit the watch-fire. He walked his rounds.\nHe waited for somebody to wake up.").Air("embers").Hear(0.1f, "ignite", 0.5f),
                    C(4.6f, L("watchc_b", -8, 0, 8, 0), Fire("watchc_l", -8, 0, 8, 0), Run("watchc", 6, -8, 0, 8, 0).Frames(2.4f, 0f, true)).Say("Forty nights later, he was still waiting.").Air("embers"),
                    C(6.6f, L("cityd", 0, 54, 0, -50)).Air("motes").Name("ch1", 2.6f, null, "CHAPTER ONE").Hear(2.6f, "piece_down", 0.8f),
                };
                case "end1": return new[]
                {
                    C(6.4f, L("godh_b", 18, 0, -18, 0), Run("godh", 6, 18, 0, -18, 0).Frames(2.2f, 0f, true)).Say("Ninhal still sleeps.\nBut now somebody knows why.").Air("motes").Head("END OF CHAPTER ONE").Hear(1.4f, "god_rumble", 0.35f),
                };
                case "end2": return new[]
                {
                    C(5.6f, L("hilld", 30, 0, -30, 0)).Say("The dead are asleep.\nThe living are thinking about it.").Air("fog").Head("END OF CHAPTER TWO"),
                    C(6.2f, L("gode_b", 18, 0, -18, 0), Run("gode", 6, 18, 0, -18, 0).Frames(2.2f, 0f, true)).Say("Ninhal has asked for ten more minutes.\nAzar has a horn, and all night.").Air("motes"),
                };
                case "chapter2": return new[]
                {
                    C(4.6f, L("hill_b", 34, 0, -34, 0), Run("hill", 6, 34, 0, -34, 0).Frames(3f, 0f, true)).Air("fog").Hear(1.0f, "ghost_sigh", 0.5f),
                    C(6.2f, Run("grave", 10, -6, 0, 6, 0).Frames(7f, 0.7f)).Air("fog").Name("ch2", 2.4f, null, "CHAPTER TWO").Hear(0.6f, "stone_grind0", 0.9f).Hear(1.3f, "stone_grind1", 0.8f).Hear(2.0f, "reach_tap", 0.9f).Hear(2.4f, "piece_down", 0.8f),
                };
                case "chapter3": return new[]
                {
                    C(4.8f, L("sea_b", 34, 0, -34, 0), Run("sea", 6, 34, 0, -34, 0).Frames(3.6f, 0f, true)).Air("fog").Hear(0.6f, "bower_creak", 0.4f),
                    C(6.4f, Run("sun", 6, 0, -16, 0, 12).Frames(3f, 0f, true)).Air("deep").Name("ch3", 2.4f, null, "CHAPTER THREE").Hear(0.2f, "dawn_swell", 0.6f).Hear(2.4f, "piece_down", 0.8f),
                };
                // ------------------------------------------------------------------ the seven fights
                case "bed": return new[]
                {
                    C(3.0f, L("bed0_b", 9, 3, -9, -3), Fire("bed0_l", 9, 3, -9, -3), L("bed0", 14, 4, -14, -4)).Air("dust"),
                    C(3.0f, L("bed1_b", 0, 3, 0, -2), L("bed1_f", 0, 6, 0, -4), Run("bed1", 8, 0, 6, 0, -4).Frames(6.2f, 0.35f).Then("bed1_i", 6, 8f)).Air("dust").Hit(1.6f, 1.2f),
                    C(3.0f, L("bedf_b", 3, 0, -3, 0), Fire("bedf_l", 3, 0, -3, 0), L("bedf_m", 6, 0, -6, 0), Run("bedf_a", 6, 6, 0, -6, 0).Frames(8f, 0f, true), Run("bedf", 3, 12, 0, -12, 0).Frames(5f, 0f, true)).Air("dust"),
                    C(4.2f, L("bed2_b", 0, 0, 0, 2), Run("bed2", 6, 0, -2, 0, 6).Frames(13f).Then("bed2_i", 6, 6f)).Air("dust").Name("bed", 0f, "Keeper of four hundred years of left sandals."),
                };
                case "piece": return new[]
                {
                    C(3.0f, L("piece0_b", 0, 16, 0, -16), Run("piece0", 4, 0, 16, 0, -16).Frames(2.6f, 1.4f)).Air("dust"),
                    C(3.0f, L("piece1_b", 7, 0, -7, 0), Fire("piece1_l", 7, 0, -7, 0), Run("piece1", 7, 9, 0, -9, 0).Frames(6f, 0.25f).Then("piece1_i", 6, 4.5f), Run("piece1_f", 5, 13, 0, -13, 0).Frames(7f, 1.6f).Then("piece1_g", 6, 6f)).Air("dust").Hit(1.8f, 1.4f),
                    C(3.0f, L("piecef_b", -3, 0, 3, 0), Fire("piecef_l", -3, 0, 3, 0), Run("piecef_a", 6, -5, 0, 5, 0).Frames(4.5f, 0f, true), Run("piecef_m", 6, -6, 0, 6, 0).Frames(6f, 0f, true), Run("piecef", 3, -12, 0, 12, 0).Frames(5f, 0f, true)).Air("dust"),
                    C(4.2f, L("piece2_b", -4, 0, 4, 0), Fire("piece2_l", -4, 0, 4, 0), Run("piece2_h", 6, -6, 0, 6, 0).Frames(4.5f, 0f, true), Run("piece2", 4, -9, 0, 9, 0).Frames(14f, 0.02f).Then("piece2_i", 6, 6f)).Air("embers").Name("piece", 0f, "Three hundred and ninety-one years unbeaten."),
                };
                case "herd": return new[]
                {
                    C(3.0f, L("herd0_b", 0, 56, 0, -46), Run("herd0", 4, 0, 66, 0, -58).Frames(5f, 2.0f)).Air("motes"),
                    C(3.0f, Run("herd1_b", 5, 12, 0, -12, 0).Frames(7f, 0.6f), Run("herd1", 5, 20, 0, -20, 0).Frames(7f, 0.6f)).Air("stir").Hit(0.7f, 1.4f),
                    C(3.0f, L("herdf_b", 3, 0, -3, 0), Run("herdf_m", 6, 6, 0, -6, 0).Frames(4f, 0f, true), Run("herdf", 3, 12, 0, -12, 0).Frames(5f, 0f, true)).Air("embers"),
                    C(4.2f, L("herd2_b", 4, 0, -4, 0), Run("herd2", 4, 9, 0, -9, 0).Frames(14f, 0.03f).Then("herd2_i", 6, 5f)).Air("embers").Name("herd", 0f, "He has never lost one. He is not going to start."),
                };
                case "roll": return new[]
                {
                    C(3.0f, L("roll0_b", 0, -3, 0, 3), Run("roll0", 11, 0, -4, 0, 4).Frames(4.4f, 0.15f)).Air("dust").Hit(2.4f, 1.6f),
                    C(3.0f, L("roll1_b", -6, -3, 6, 3), Run("roll1", 10, -11, -6, 11, 6).Frames(3.4f, 0.1f)).Air("motes"),
                    C(3.0f, L("rollf_b", -3, 0, 3, 0), Run("rollf_m", 6, -6, 0, 6, 0).Frames(6f, 0f, true), Run("rollf", 3, -12, 0, 12, 0).Frames(5f, 0f, true)).Air("motes"),
                    C(4.2f, L("roll2_b", 4, 0, -4, 0), Run("roll2", 6, 9, 0, -9, 0).Frames(6f, 0f, true)).Air("motes").Name("roll", 0f, "It has the sun, and it is not giving it back."),
                };
                case "bower": return new[]
                {
                    C(3.0f, Run("bower0", 4, -12, 0, 12, 0).Frames(8f, 1.6f)).Air("haze").Hit(1.7f, 1.4f),
                    C(3.0f, L("bower1_b", 0, -3, 0, 3), Run("bower1", 12, 0, -6, 0, 6).Frames(6.8f, 0f, true)).Air("haze"),
                    C(3.0f, L("bowerf_b", 3, 0, -3, 0), Run("bowerf_m", 8, 6, 0, -6, 0).Frames(4.5f, 0f, true), Run("bowerf", 3, 12, 0, -12, 0).Frames(5f, 0f, true)).Air("offing"),
                    C(4.2f, L("bower2_b", 0, 4, 0, -3), Run("bower2", 8, 0, 9, 0, -7).Frames(4.5f, 0f, true)).Air("haze").Name("bower", 0f, "The heaviest thing aboard, and it is awake."),
                };
                case "bull": return new[]
                {
                    C(3.0f, L("bull0_b", 0, 4, 0, -2), Run("bull0", 6, 0, 8, 0, -4).Frames(3f, 0.6f)).Air("steam"),
                    C(3.0f, L("bull1_b", -4, -4, 4, 3), Run("bull1", 7, -9, -8, 9, 6).Frames(6f, 0.35f).Then("bull1_i", 6, 6f)).Air("steam").Hit(1.4f, 1.4f),
                    C(3.0f, L("bullf_b", -3, 0, 3, 0), Run("bullf_m", 6, -6, 0, 6, 0).Frames(6f, 0f, true), Run("bullf", 3, -12, 0, 12, 0).Frames(5f, 0f, true)).Air("embers"),
                    C(4.2f, L("bull2_b", 4, 0, -4, 0), Run("bull2", 3, 9, 0, -9, 0).Frames(14f, 0.03f).Then("bull2_i", 6, 7f)).Air("embers").Name("bull", 0f, "A priest's guilt, with a fire lit in it."),
                };
                case "king": return new[]
                {
                    C(3.0f, L("king0_b", 8, 0, -8, 0), Run("king0", 6, 14, 0, -14, 0).Frames(8.57f, 0f, true)).Air("dust"),
                    C(3.0f, L("king1_b", 0, -1, 0, 1), Run("king1", 6, 0, -2, 0, 2).Frames(6f, 1.1f)).Air("dust"),
                    C(3.0f, L("kingf_b", 3, 0, -3, 0), Fire("kingf_l", 3, 0, -3, 0), L("kingf_m", 6, 0, -6, 0), Run("kingf", 3, 12, 0, -12, 0).Frames(5f, 0f, true)).Air("dust"),
                    C(4.2f, L("king2_b", 0, -5, 0, 4), Run("king2", 6, 0, -9, 0, 7).Frames(3f, 0f, true)).Air("embers").Name("king", 0f, "Awake these four hundred years, and in no mood."),
                };
            }
            return null;
        }

        /// <summary>One of the seven, with the music it comes in to; its own fight follows it. Whoever asked opens the screen again.</summary>
        public static IEnumerator Fight(string who)
        {
            Music.Stop();
            yield return Cinema.Show(who, () => Music.Play("in_" + who, false, true));
            Music.Play("boss_" + who, true, true);
        }
    }
}
