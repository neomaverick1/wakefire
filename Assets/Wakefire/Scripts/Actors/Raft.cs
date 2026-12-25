// The hatch board. When the Prompt struck the mole, forty nights ago, one of her hatch boards
// went clean over it, with the mate's sea chest lashed on top (it was on deck to be carried
// ashore). It has been going up and down the inside of the mole ever since, with whatever the
// harbour does instead of a tide.
//
// It passes within reach of a man on the mole. It does not stop for him: a chest that is going
// by cannot be opened. It stops for the Sleeper's Anchor, thrown on to it as it passes, and for
// nothing else.
using System.Collections;
using UnityEngine;

namespace Wakefire
{
    public class Raft : Enemy, IAnswers
    {
        Vector2 a, b;
        int dir = 1;
        float v;

        public static Raft Spawn(Vector2 at)
        {
            SpriteAnim.Timing["raft:idle"] = (1.6f, true);
            SpriteAnim.Timing["raft:open"] = (1.6f, true);
            return Make<Raft>("raft", "idle", at, WorldLayer.Waking, 99);
        }

        protected override void Init()
        {
            speed = 0.9f; half = new Vector2(1.0f, 0.4f); touchDamage = 0; roams = false; flying = true;        // (it goes where the water takes it)
            a = pos + new Vector2(-6f, 0); b = pos + new Vector2(6f, 0);
            if (shadow) shadow.enabled = false;
        }

        /// <summary>"beat:x0,x1": how far west and east it drifts, in the map's own pixels.</summary>
        public void SetBeat(string text)
        {
            if (string.IsNullOrEmpty(text)) return;
            int i = text.IndexOf("beat:");
            if (i < 0) return;
            var xs = text.Substring(i + 5).Split(' ')[0].Split(',');
            var inv = System.Globalization.CultureInfo.InvariantCulture;
            if (xs.Length == 2 && float.TryParse(xs[0], System.Globalization.NumberStyles.Float, inv, out float x0) &&
                float.TryParse(xs[1], System.Globalization.NumberStyles.Float, inv, out float x1))
            {
                a = new Vector2(x0 / 16f, pos.y);
                b = new Vector2(x1 / 16f, pos.y);
            }
        }

        public override bool Sleeps => false;
        public override bool Holdable => true;
        protected override float KnockScale => 0f;
        protected override bool Untouchable(HitInfo h) => true;         // (a blade does not reach it, and would do nothing to it)
        protected override int OrderBias => -6;
        bool Opened => Story.Has("chest_" + (markerId ?? "hb_raft"));

        protected override void Think(float dt, Player p)
        {
            hover = 0;
            anim.Play(Opened ? "open" : "idle", Facing.Down);
            if (Pinned) { v = 0; return; }
            var end = dir > 0 ? b : a;
            float left = Vector2.Distance(pos, end);
            v = Mathf.MoveTowards(v, left < 1.2f ? 0.25f : speed, 0.5f * dt);
            pos = Vector2.MoveTowards(pos, end, v * dt);
            if (left < 0.05f) dir = -dir;
        }

        public bool Answers(Player p) =>
            Present && !Dream.I.IsDreamAt(p.pos) && Mathf.Abs(p.pos.x - pos.x) < 1.2f && Mathf.Abs(p.pos.y - pos.y) < 1.7f &&
            Vector2.Dot(p.Dir, (pos + new Vector2(0, 0.3f) - p.pos).normalized) > 0.4f;

        public IEnumerator Answer()
        {
            var p = Player.I;
            if (Opened)
            {
                yield return Story.Narrate("The mate's sea chest, on a hatch board, open and empty.^It goes on round the harbour. Nobody has told it that it has been delivered.");
                yield break;
            }
            if (!Pinned)
            {
                yield return Story.Narrate("A hatch board, afloat, with a sea chest lashed on top of it.^It went over the mole the night the Prompt struck, and it has been going round the inside of the harbour ever since.| "
                    + "It comes within reach, and it goes on by. A chest will not be opened by a man it is leaving.");
                yield break;
            }
            // held alongside: he opens it from the kerb of the mole
            if (p.anim.model) { p.SetState(Player.State.ItemGet, "open"); yield return Story.Wait(0.55f); }
            Sfx.Play("chest_open");
            Story.Set("chest_" + (markerId ?? "hb_raft"));
            anim.Play("open", Facing.Down, true);
            yield return Story.Wait(0.5f);
            p.coins += 150;
            yield return Story.ItemGet("gold_bar", "150 shekels!^The mate's own savings, thirty years of them, on their way ashore.| He will want a receipt. He is asleep. You will have to owe him one.");
        }
    }
}
