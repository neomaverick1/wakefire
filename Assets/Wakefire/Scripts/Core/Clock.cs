// The clock on the wall, for what goes on while the game stands still: a fade, a line of talk, a note in the corner.
// In a test that runs on a clock of its own (-wfFast) it is that one.
using UnityEngine;

namespace Wakefire
{
    public static class Clock
    {
        public static bool Own;
        public static float Real => Own ? Time.captureDeltaTime : Time.unscaledDeltaTime;
        public static float Now => Own ? Time.frameCount / 30f : Time.unscaledTime;
    }
}
