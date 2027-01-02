// The score: every place has a waking track and a dream track written to the same bar lines,
// played together in lockstep. Nodding off crossfades from one to the other mid-phrase, so the
// music changes worlds with Azar instead of starting over.
using UnityEngine;

namespace Wakefire
{
    public class Music : MonoBehaviour
    {
        static Music I;
        AudioSource wake, dream, oldWake, oldDream, amb, oldAmb;
        string ambName;
        float ambIn = 1, ambOut;
        public static float AmbVolume = 0.5f;
        string current;
        float fadeIn = 1, fadeOut;
        public static float Volume = 0.65f;
        static float duckTo = 1f, duckUntil, duckNow = 1f;

        /// <summary>Pull the music down under a fanfare for a few seconds; it comes back by itself.</summary>
        public static void Duck(float level, float seconds) { duckTo = level; duckUntil = Time.unscaledTime + seconds; }

        // loudness trims (dB) measured from the rendered tracks, so every place sits at the same level,
        // waking and dream versions match for the crossfade, and the boss hits a little harder
        static readonly System.Collections.Generic.Dictionary<string, float> TrimDb = new System.Collections.Generic.Dictionary<string, float>
        {
            // the seven fights, and the way in to each: every one of them was brought to the same loudness when it was made
            { "boss_bed", +2.2f }, { "in_bed", +1.9f },
            { "boss_piece", +2.2f }, { "in_piece", +1.9f },
            { "boss_herd", +2.2f }, { "in_herd", +1.9f },
            { "boss_roll", +2.2f }, { "in_roll", +1.9f },
            { "boss_bower", +2.2f }, { "in_bower", +1.9f },
            { "boss_bull", +2.2f }, { "in_bull", +1.9f },
            { "boss_king", +2.2f }, { "in_king", +1.9f },
            { "dungeon", +0.0f },
            { "crypt", -0.6f },
            { "crypt_dream", -0.1f },
            { "barrow", -0.6f },
            { "barrow_dream", +0.7f },
            { "dungeon_dream", -2.1f },
            { "ending", -0.5f },
            { "hills", -2.3f },
            { "hill", -2.7f },
            { "hill_dream", -2.1f },
            { "tomb", +1.3f },
            { "tomb_dream", -1.8f },
            { "dawn", +0.4f },
            { "hills_dream", -1.7f },
            { "sea", -3.3f },
            { "sea_dream", -0.9f },
            { "summit", +0.2f },
            { "temple", +1.6f },
            { "temple_dream", -0.7f },
            { "title", +1.5f },
            { "town", +0.4f },
            // the three homes, and the three of them at once (Art/audio/homes.py brings each to its own loudness)
            { "vell", +2.1f }, { "vell_dream", +2.9f }, { "tock", +1.6f }, { "tock_dream", +2.4f }, { "rook", +2.6f }, { "rook_dream", +2.4f }, { "clock", +1.8f },
            { "town_dream", -1.5f },
        };

        static float Trim(AudioSource s) => s.clip && TrimDb.TryGetValue(s.clip.name, out var db) ? Mathf.Pow(10f, db / 20f) : 1f;

        static void Ensure()
        {
            if (I) return;
            var go = new GameObject("Music");
            DontDestroyOnLoad(go);
            I = go.AddComponent<Music>();
            AudioSource Src() { var s = go.AddComponent<AudioSource>(); s.loop = true; s.playOnAwake = false; s.volume = 0; return s; }
            I.wake = Src(); I.dream = Src(); I.oldWake = Src(); I.oldDream = Src(); I.amb = Src(); I.oldAmb = Src();
        }

        /// <summary>The bed of night sounds under the music: crickets, the sea, wind, dripping water.</summary>
        public static void Ambience(string name)
        {
            Ensure();
            if (name == I.ambName) return;
            I.ambName = name;
            (I.oldAmb, I.amb) = (I.amb, I.oldAmb);
            I.ambOut = 1; I.ambIn = 0;
            var c = string.IsNullOrEmpty(name) ? null : Resources.Load<AudioClip>("Audio/amb_" + name);
            I.amb.clip = c;
            if (c) I.amb.Play(); else I.amb.Stop();
        }

        public static string AmbienceFor(string music) => music switch
        {
            "town" => "night", "title" => "night", "sea" => "sea", "hills" => "hills", "temple" => "temple",
            "dungeon" => "dungeon", "summit" => "dungeon", "hill" => "wind", "tomb" => "dungeon", "crypt" => "dungeon", "barrow" => "temple", "vell" => "dungeon", "tock" => "dungeon", "rook" => "wind", _ => null,
        };

        /// <summary>What is playing (the tests ask).</summary>
        public static string Now => I ? I.current : null;

        /// <summary>now: at full strength from its first note, and not brought up out of what was there before.</summary>
        /// <summary>then: what comes after a tune that is played once.</summary>
        public static void Play(string name, bool loop = true, bool now = false, string then = null)
        {
            if (string.IsNullOrEmpty(name)) return;
            Ensure();
            if (name == I.current) return;
            var w = Resources.Load<AudioClip>("Music/" + name);
            if (!w) return;
            var d = Resources.Load<AudioClip>("Music/" + name + "_dream");
            I.current = name; I.then = then; I.began = Time.unscaledTime; Heard.Add(name);
            var a = AmbienceFor(name);
            if (a != null || name.StartsWith("boss_") || name.StartsWith("in_") || name == "ending" || name == "dawn") Ambience(a);
            // the old pair fades out while the new one comes in
            (I.oldWake, I.wake) = (I.wake, I.oldWake);
            (I.oldDream, I.dream) = (I.dream, I.oldDream);
            I.fadeOut = 1;
            I.fadeIn = now ? 1 : 0;
            I.wake.clip = w; I.wake.loop = loop; I.wake.Play();
            I.dream.clip = d; I.dream.loop = loop;
            if (d) I.dream.Play(); else I.dream.Stop();
        }

        public static void Stop() { if (I) { I.current = null; I.then = null; (I.oldWake, I.wake) = (I.wake, I.oldWake); (I.oldDream, I.dream) = (I.dream, I.oldDream); I.fadeOut = 1; I.wake.Stop(); I.dream.Stop(); } }

        string then;
        float began;
        /// <summary>Every tune that has been played (for tests).</summary>
        public static readonly System.Collections.Generic.HashSet<string> Heard = new System.Collections.Generic.HashSet<string>();
        /// <summary>How far into it, in seconds: what goes in step with a tune asks this.</summary>
        public static float At => I && I.wake.clip ? I.wake.timeSamples / (float)I.wake.clip.frequency : 0f;
        /// <summary>Further on by so much (for tests).</summary>
        public static void Ahead(float s) { if (I && I.wake.clip) { I.wake.time = Mathf.Clamp(I.wake.time + s, 0, I.wake.clip.length - 0.1f); I.began -= s; } }

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            if (then != null && wake.clip && Time.unscaledTime - began > wake.clip.length) Play(then);
            fadeIn = Mathf.MoveTowards(fadeIn, 1, dt / 0.9f);
            fadeOut = Mathf.MoveTowards(fadeOut, 0, dt / 0.7f);
            float amt = Dream.I ? Dream.I.Amount : 0;
            bool hasDream = dream.clip && dream.isPlaying;
            duckNow = Mathf.MoveTowards(duckNow, Time.unscaledTime < duckUntil ? duckTo : 1f, dt / 0.35f);
            float duck = (DialogueBox.I && DialogueBox.I.Busy ? 0.8f : 1f) * duckNow;
            // equal-power crossfade between the worlds, so there's no dip halfway through nodding off
            float wg = Mathf.Cos(amt * Mathf.PI * 0.5f), dg = Mathf.Sin(amt * Mathf.PI * 0.5f);
            wake.volume = Volume * Trim(wake) * fadeIn * duck * (hasDream ? wg : 1);
            dream.volume = Volume * Trim(dream) * fadeIn * duck * dg;
            if (hasDream && wake.isPlaying && Mathf.Abs(dream.timeSamples - wake.timeSamples) > 2048 && dream.clip.samples == wake.clip.samples)
                dream.timeSamples = wake.timeSamples;
            oldWake.volume = Volume * Trim(oldWake) * fadeOut * (oldDream.clip ? wg : 1);
            oldDream.volume = Volume * Trim(oldDream) * fadeOut * dg;
            if (fadeOut <= 0) { if (oldWake.isPlaying) oldWake.Stop(); if (oldDream.isPlaying) oldDream.Stop(); }
            ambIn = Mathf.MoveTowards(ambIn, 1, dt / 1.5f);
            ambOut = Mathf.MoveTowards(ambOut, 0, dt / 1.2f);
            amb.volume = AmbVolume * ambIn * (1 - 0.65f * amt);
            oldAmb.volume = AmbVolume * ambOut * (1 - 0.65f * amt);
            if (ambOut <= 0 && oldAmb.isPlaying) oldAmb.Stop();
        }
    }
}
