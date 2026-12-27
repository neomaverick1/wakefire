// Automated check run on a build machine: started with -wfShots <folder> [-wfScene name], it
// builds a test setup, plays a scripted sequence and saves screenshots. Does nothing otherwise.
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Wakefire
{
    public partial class Game
    {
        partial void OnBoot()
        {
            var dir = Boot.Arg("-wfShots");
            if (dir != null)
            {
                var t = gameObject.AddComponent<AutoTest>();
                t.dir = dir;
                t.scene = Boot.Arg("-wfScene") ?? "render";
                return;
            }
            StartGame();
        }

        partial void StartGame();
    }

    public class AutoTest : MonoBehaviour
    {
        public string dir, scene;
        readonly List<string> log = new List<string>();
        public static readonly Dictionary<string, Func<AutoTest, IEnumerator>> Scenes = new Dictionary<string, Func<AutoTest, IEnumerator>>();

        /// <summary>With -wfFilm the run is filmed: the game advances exactly a sixtieth of a second
        /// a frame however long the frame takes to draw, and every frame is saved.</summary>
        IEnumerator Film()
        {
            Time.captureFramerate = 60;
            string frames = Path.Combine(dir, "frames");
            Directory.CreateDirectory(frames);
            for (int i = 0; ; i++)
            {
                yield return new WaitForEndOfFrame();
                ScreenCapture.CaptureScreenshot(Path.Combine(frames, $"f{i:00000}.png"));
            }
        }

        // (For the log: how the frames ran. A scene runs in real time unless it is being filmed, so a machine that draws
        // slowly steps the game coarsely.)
        int frames, slowFrames;
        float clock, longest;
        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            frames++; clock += dt;
            if (dt > longest) longest = dt;
            if (dt > 0.1f) slowFrames++;
        }

        IEnumerator Start()
        {
            Directory.CreateDirectory(dir);
            Fallen.AutoPick = true;             // nobody here to choose where to wake
            if (Boot.Flag("-wfFilm")) StartCoroutine(Film());
            Application.logMessageReceived += (msg, trace, type) =>
            {
                if (type != LogType.Log) log.Add($"{type}: {msg}\n{trace}");
            };
            yield return null;
            Story.GiveKit();                    // the blade and the flame: only the first night is played without them
            Story.HallsQuiet = scene != "halls" && scene != "zoo" && scene != "secrets";      // (the staff of the high halls introduce themselves in their own test)
            Story.SkyQuiet = scene != "sky";    // (the weather has its own test: in the others the rain-dancer sleeps on)
            if (Scenes.TryGetValue(scene, out var run)) yield return StartCoroutine(Guarded(run(this)));
            else log.Add("unknown test scene " + scene);
            Note($"(frames: {frames} in {clock:0} s by the clock, {(clock > 0 ? frames / clock : 0):0} a second; {slowFrames} of them longer than a tenth of a second, the longest {longest:0.00} s)");
            File.WriteAllText(Path.Combine(dir, "log.txt"), string.Join("\n\n", log));
            yield return new WaitForSecondsRealtime(0.3f);
            Application.Quit();
        }

        /// <summary>A scene, with an eye on it: if the test itself falls over it says so and is over, instead of standing there until somebody
        /// comes and turns it off (2026-12-27: twenty five minutes of a check).</summary>
        IEnumerator Guarded(IEnumerator top)
        {
            var on = new Stack<IEnumerator>();
            on.Push(top);
            while (on.Count > 0)
            {
                object now = null;
                bool more;
                try { more = on.Peek().MoveNext(); if (more) now = on.Peek().Current; }
                catch (Exception e)
                {
                    string at = (e.StackTrace ?? "").Trim();
                    Note($"FAIL the test itself fell over: {e.GetType().Name}: {e.Message} ({at.Substring(0, Mathf.Min(160, at.Length))})");
                    yield break;
                }
                if (!more) { on.Pop(); continue; }
                if (now is IEnumerator inner) { on.Push(inner); continue; }
                yield return now;
            }
        }

        public IEnumerator Shot(string name, float wait = 0)
        {
            if (wait > 0) yield return new WaitForSecondsRealtime(wait);
            yield return new WaitForEndOfFrame();
            ScreenCapture.CaptureScreenshot(Path.Combine(dir, name + ".png"));
            yield return null;
            yield return null;
        }

        /// <summary>A line of the run's log. It is also written out at once, so a run that hangs still says how far it got.</summary>
        public void Note(string s)
        {
            log.Add(s);
            try { File.AppendAllText(Path.Combine(dir, "live.txt"), s + "\n"); } catch (Exception) { }
        }
    }
}
