// Both at once. Since the crabs and the jackals came back to stand beside what had taken their places, a man can
// be held by one thing and bitten by another: -wfScene both lets a net on the beach take him and the crab that
// sits beside it bite him, then lets an arm in the crypt take his ankle and a jackal land on him. Each time the
// thing that holds him has to let go, and he has to be his own man again: free, in sight, his legs answering.
using System.Collections;
using System.Linq;
using UnityEngine;

namespace Wakefire
{
    public static class BothTest
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Register() => AutoTest.Scenes["both"] = Run;

        static int bad;
        static AutoTest T;
        static void Check(string what, bool ok) { T.Note((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }

        static IEnumerator Quiet(float atLeast = 0.2f, float atMost = 40f)
        {
            float w = 0;
            while ((w < atLeast || (Story.I && Story.I.Running) || Game.Busy || Rooms.Sliding) && w < atMost) { w += Time.deltaTime; yield return null; }
        }

        static IEnumerator Stand(Vector2 at, Facing f, float seconds, System.Func<bool> until = null)
        {
            var p = Player.I;
            for (float w = 0; w < seconds; )
            {
                if (until != null && until()) yield break;
                if (p.state == Player.State.Free && !Game.Busy) { p.pos = at; p.Face(f); }
                if (!(Story.I && Story.I.Running)) w += Time.deltaTime;
                yield return null;
            }
        }

        /// <summary>His legs: the stick held one way for 0.6 s, and how far that took him.</summary>
        static IEnumerator Walk(Vector2 dir, System.Action<float> got)
        {
            var p = Player.I;
            Vector2 was = p.pos;
            Controls.Fake = dir;
            for (float u = 0; u < 0.6f; u += Time.deltaTime) yield return null;
            Controls.Fake = null;
            got(Vector2.Distance(was, p.pos));
        }

        static IEnumerator Run(AutoTest t)
        {
            T = t; bad = 0;
            DialogueBox.AutoAdvance = 0.1f;
            Save.ClearAll(); Save.Use(0);
            Game.I.Begin(false);
            Story.Abort();
            Story.GiveKit();
            Story.DreamsQuiet = true;
            yield return NetAndCrab(t);
            yield return ArmAndJackal(t);
            t.Note(bad == 0 ? "both: all ok" : $"BOTH FAILED: {bad}");
        }

        // ------------------------------------------------------------------ a net has him, and a crab bites
        static IEnumerator NetAndCrab(AutoTest t)
        {
            Game.I.EnterMap("cliffs", "west");
            Story.Abort();
            Fade.Set(0);
            var p = Player.I;
            p.SetState(Player.State.Free, "idle");
            p.health.hp = p.health.max;
            yield return new WaitForSeconds(0.6f);
            // the net and the crab whose spots are nearest each other
            Dragnet net = null; Crab crab = null; float apart = 99f;
            foreach (var n in Enemy.All.OfType<Dragnet>())
                foreach (var c in Enemy.All.OfType<Crab>())
                    if (n && c && Vector2.Distance(n.home, c.home) < apart) { apart = Vector2.Distance(n.home, c.home); net = n; crab = c; }
            Check($"on the beach by night a crab sits beside a net that is not a net ({apart:0.00} tiles between their spots; day: {Sky.Day})", net && crab && apart < 1f && !Sky.Day);
            if (!net || !crab) yield break;
            foreach (var x in Enemy.All.ToArray()) if (x && x != net && x != crab) Object.Destroy(x.gameObject);
            crab.enabled = false;                                   // (held back until the net has him)
            Vector2 by = net.pos + new Vector2(-2.3f, 0.2f);        // (where the dreams scene stands him for a net)
            p.health.hp = p.health.max; p.health.invulnerable = 0;
            yield return Stand(by, Facing.Right, 10f, () => p.HeldBy(net));
            Check($"the net takes him ({p.state}; the net: {net.s})", p.HeldBy(net));
            if (!p.HeldBy(net)) yield break;

            // (the net does not wait: it has him in the water in a couple of seconds. The crab is let go a step and a half
            // off him, on the sand between him and its own spot, and does the rest itself)
            int hp0 = p.health.hp; p.health.invulnerable = 0;
            crab.pos = p.pos + new Vector2(1.5f, 0f);
            crab.enabled = true;
            bool bit = false; float took = 0, near = 99f;
            for (; took < 5.5f && !bit && p.HeldBy(net); took += Time.deltaTime)
            {
                yield return null;
                bit = p.health.hp < hp0;
                if (crab) near = Vector2.Distance(crab.pos, p.pos);
            }
            Check($"held in it, the crab beside it comes and bites him ({hp0} -> {p.health.hp} after {took:0.0} s, the crab {near:0.0} tiles from him)", bit && near < 2f);
            yield return null; yield return null;                   // (the net's next look at him)
            Check($"the bite knocks him out of the net's hold and the net lets go (he: {p.state}; held: {p.HeldBy(net)}; the net: {(net ? net.s.ToString() : "gone")})",
                  bit && !p.HeldBy(net) && p.state != Player.State.Held && net && net.s != Dragnet.S.Wrap);
            yield return T.Shot("x1-bitten-out-of-the-net", 0.1f);
            foreach (var x in Enemy.All.ToArray()) if (x) Object.Destroy(x.gameObject);      // (so that nothing takes him again while his legs are tried)
            for (float u = 0; u < 3f && p.state != Player.State.Free; u += Time.deltaTime) yield return null;
            // (whichever way is open from where the bite left him: the beach has its rocks and its drying racks)
            float went = 0; string way = "";
            foreach (var (dir, name) in new[] { (Vector2.left, "west"), (Vector2.up, "north"), (Vector2.right, "east"), (Vector2.down, "south") })
            {
                if (went > 0.5f) break;
                yield return Walk(dir, d => went = d);
                way = name;
            }
            Check($"and he is his own man again: free ({p.state}), in sight ({!p.Hidden}), and his legs answer ({went:0.0} tiles {way} in 0.6 s)", p.state == Player.State.Free && !p.Hidden && went > 0.5f);
        }

        // ------------------------------------------------------------------ an arm has him, and a jackal bites
        static IEnumerator ArmAndJackal(AutoTest t)
        {
            Game.I.EnterMap("crypt", "south");
            Story.Abort();
            Fade.Set(0);
            yield return new WaitForSeconds(0.5f);
            var p = Player.I;
            var beds = Rooms.I ? Rooms.I.Find("beds") : null;
            Check("the crypt has its long sleep", beds != null);
            if (beds == null) yield break;
            System.Func<float, float, Vector2> at = (x, y) => new Vector2(beds.rect.xMin + x / 16f, beds.rect.yMax - y / 16f);
            // (put in the room as the under scene puts him, and the room allowed to notice)
            p.SetState(Player.State.Free, "idle");
            p.pos = at(40, 160); p.Face(Facing.Right);
            yield return null; yield return null;
            yield return Quiet(0.5f);
            p.pos = at(40, 160); p.Face(Facing.Right);
            var arms = Enemy.All.OfType<Reach>().Where(a => a).ToArray();
            var jackals = Enemy.All.Where(e => e && e.GetType() == typeof(Jackal)).ToArray();
            Check($"the long sleep ({(Rooms.I.current != null ? Rooms.I.current.id : "(none)")}): {arms.Length} arms under the beds and {jackals.Length} jackals among them",
                  Rooms.I.current != null && Rooms.I.current.id == "beds" && arms.Length == 7 && jackals.Length == 5);
            if (arms.Length == 0 || jackals.Length == 0) yield break;
            var r = arms.OrderBy(a => Vector2.Distance(a.pos, at(300, 87))).First();      // (the under scene's arm: the second bed, nowhere near a torch)
            var j = jackals.OrderBy(x => Vector2.Distance(x.pos, r.pos)).First();
            foreach (var x in Enemy.All.ToArray()) if (x && !(x is Reach) && x != j) Object.Destroy(x.gameObject);
            j.enabled = false;                                      // (held back until the arm has him)
            Vector2 here = r.pos + new Vector2(0.4f, -2.6f);        // (in the dark, two tiles from the foot of the bed)
            p.health.hp = p.health.max; p.health.invulnerable = 0;
            yield return Stand(here, Facing.Up, 6f, () => r.Out);
            yield return Stand(here, Facing.Up, 10f, () => r.Has);
            Check($"an arm has him by the ankle ({p.state}; the arm: {r.s})", r.Has && p.HeldBy(r));
            if (!p.HeldBy(r)) yield break;

            // (its lunge is not waited for: the jackal is put down where a lunge ends, on him, and kept there until its
            // touch has told; the arm does not wait either, and a man it has taken under is another matter)
            int hp0 = p.health.hp; p.health.invulnerable = 0;
            bool bit = false;
            for (float w = 0; w < 2f && !bit && p.HeldBy(r); w += Time.deltaTime)
            {
                j.pos = p.pos + new Vector2(0.2f, 0f); j.enabled = true;
                yield return null;
                bit = p.health.hp < hp0;
            }
            Check($"held by it, a jackal lands on him and bites ({hp0} -> {p.health.hp})", bit);
            yield return null; yield return null;                   // (the arm's next look at him)
            Check($"the bite knocks him out of the arm's hold and the arm lets go (he: {p.state}; held: {p.HeldBy(r)}; the arm: {r.s})",
                  bit && !p.HeldBy(r) && p.state != Player.State.Held && r.s != Reach.S.Drag);
            yield return T.Shot("x2-bitten-out-of-its-hand", 0.1f);
            foreach (var x in Enemy.All.ToArray()) if (x) Object.Destroy(x.gameObject);      // (so that nothing takes him again while his legs are tried)
            for (float u = 0; u < 3f && (p.state != Player.State.Free || (Story.I && Story.I.Running)); u += Time.deltaTime) yield return null;
            float went = 0; string way = "";
            foreach (var (dir, name) in new[] { (Vector2.down, "south"), (Vector2.left, "west"), (Vector2.right, "east"), (Vector2.up, "north") })
            {
                if (went > 0.5f) break;
                yield return Walk(dir, d => went = d);
                way = name;
            }
            string room = Rooms.I.current != null ? Rooms.I.current.id : "(none)";
            Check($"and he is his own man again: free ({p.state}), in sight ({!p.Hidden}), still in the long sleep ({room}), and his legs answer ({went:0.0} tiles {way} in 0.6 s)",
                  p.state == Player.State.Free && !p.Hidden && room == "beds" && went > 0.5f);
        }
    }
}
