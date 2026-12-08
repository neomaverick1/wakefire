// What a place leaves behind when it is put away is not given back by itself. Everybody who is built for a place
// (the people of the city and the things that walk it are models, made in code: meshes and materials of their own)
// goes when the place goes, but what they were made of stays in memory until the engine is asked to let go of what
// nothing uses any more. Nobody was asking: every doorway cost some twenty megabytes for good, and a long evening of
// doorways is more than a phone has. So it is asked: whenever he goes somewhere else, and inside one place whenever
// enough of its people have been put away (a dungeon builds its rooms' keepers as he comes to them).
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public static class Tidy
    {
        /// <summary>How many of the place's people may be put away inside one place before it is worth asking.</summary>
        const int Enough = 16;
        static int discarded;
        static bool sweeping;
        /// <summary>How many times the engine has been asked (test runs).</summary>
        public static int Sweeps { get; private set; }

        /// <summary>One of the place's people has been put away.</summary>
        public static void Discarded() => discarded++;

        /// <summary>Let go of what nothing uses any more: now if he has gone somewhere else, otherwise only if enough has piled up.</summary>
        public static void Sweep(bool gone = false)
        {
            if (sweeping || !Game.I || (!gone && discarded < Enough)) return;
            sweeping = true;
            Game.I.StartCoroutine(Run());
        }

        static IEnumerator Run()
        {
            // (what was put away this frame is not gone until the frame is over)
            yield return null;
            discarded = 0;
            yield return Resources.UnloadUnusedAssets();
            Sweeps++;
            sweeping = false;
        }
    }
}
