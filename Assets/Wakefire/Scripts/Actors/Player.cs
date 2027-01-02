// Azar. Tight 8-way movement with 4-way facing, a three-hit khopesh combo with a buffered
// next swing, a dodge roll with invulnerable frames, nodding off into the dream and back,
// whatever is on the item button (the Wakefire to begin with), and the action button: it talks
// to, opens, reads or looks at whatever is in front of him, and with nothing there it raises the
// Bronze Mirror Shield for as long as it is held.
using System;
using UnityEngine;

namespace Wakefire
{
    public partial class Player : MonoBehaviour
    {
        public static Player I;
        public enum State { Free, Attack, Roll, Nod, Use, Hurt, Dead, Talk, Cutscene, ItemGet, Guard, Throw, Stone, Rail, Held }
        /// <summary>What the action button would do this moment.</summary>
        public enum Act { None, Talk, Open, Read, Look, Guard, Take, Lower, Climb, Turn }
        public Act Action { get; private set; }
        public bool Guarding => state == State.Guard;
        /// <summary>How fast he went on his last step, and which way, as he went it (his own step over his own frame: a door,
        /// a ladder, waking at the anchor or being put out of a wall is not a step).</summary>
        public Vector2 Moved { get; private set; }
        /// <summary>Stone, for as long as the Wakefire takes to burn it off him.</summary>
        public bool Stoned => state == State.Stone;
        float stoneLeft, stoneShown;

        /// <summary>He met a Medusa's eyes. True if it took (not if he is already stone, down, or being told a story).</summary>
        public bool Petrify(float seconds)
        {
            if (state == State.Stone || state == State.Dead || state == State.Cutscene || state == State.Talk || state == State.ItemGet || state == State.Roll) return false;
            if (health.invulnerable > 0) return false;
            state = State.Stone;
            stateClock = 0;
            stoneLeft = seconds;
            vel = Vector2.zero; knock = Vector2.zero;
            anim.fps = 0;                                   // exactly as he stood
            Sfx.Play("piece_down", 0.8f, 0.06f);
            PixelView.I.Shake(1, 0.2f);
            return true;
        }

        void Unstone()
        {
            for (int i = 0; i < 12; i++)
                Fx.Spawn(pos + new Vector2(UnityEngine.Random.Range(-0.3f, 0.3f), UnityEngine.Random.Range(0.3f, 1.3f)), UnityEngine.Random.insideUnitCircle * 2.4f, 0.5f,
                    UnityEngine.Random.Range(2f, 5f), UnityEngine.Random.Range(0.3f, 0.6f), new Color(0.70f, 0.72f, 0.78f), new Color(0.30f, 0.32f, 0.38f), 16f, 1);
            Sfx.Play("pot_break", 0.5f, 0.1f);
            health.invulnerable = Mathf.Max(health.invulnerable, 0.5f);
            ToFree();
        }

        public State state = State.Free;
        public Vector2 pos;
        public Facing facing = Facing.Down;
        public SpriteAnim anim;
        public Health health;
        public float speed = 5.4f;
        public Vector2 half = new Vector2(0.32f, 0.16f);
        public int coins, keys;
        public bool hasShield;
        /// <summary>The khopesh and the Wakefire are found, not given: until then there is no blade to swing and no light to carry.</summary>
        public bool hasSword = true, hasLantern = true;
        public LightBlob lantern;
        Dangle swing;                   // the light, on its handle
        Cape cloak;
        /// <summary>While something else is moving him (a doorway between two rooms): the way and the pace.</summary>
        public Vector2 march;
        LightBlob mirror;               // the Wakefire's light thrown forward off the raised shield
        SpriteRenderer glare;           // and the bright edge of the mirror itself, on whichever side it faces
        static Sprite[] glareFrames;

        /// <summary>The mirror's edge catching the light: a thin bright arc, drawn opening to the left
        /// (it is turned to face the way he does).</summary>
        static Sprite[] GlareFrames()
        {
            if (glareFrames != null) return glareFrames;
            glareFrames = new Sprite[2];
            for (int k = 0; k < 2; k++)
            {
                var t = new Texture2D(8, 17) { filterMode = FilterMode.Point };
                var clear = new Color(0, 0, 0, 0);
                for (int y = 0; y < 17; y++) for (int x = 0; x < 8; x++) t.SetPixel(x, y, clear);
                for (int i = -30; i <= 30; i++)
                {
                    float a = i / 30f * 0.95f;
                    int x = Mathf.RoundToInt(-3f + Mathf.Cos(a) * 9.4f), y = 8 + Mathf.RoundToInt(Mathf.Sin(a) * 9.4f);
                    if (x < 0 || x >= 8 || y < 0 || y >= 17) continue;
                    bool hot = Mathf.Abs(i - (k == 0 ? -8 : 10)) < 7;
                    t.SetPixel(x, y, hot ? new Color(1f, 0.97f, 0.80f) : new Color(0.96f, 0.74f, 0.32f));
                    if (x > 0 && t.GetPixel(x - 1, y).a == 0) t.SetPixel(x - 1, y, new Color(0.42f, 0.24f, 0.10f));
                }
                t.Apply();
                glareFrames[k] = Sprite.Create(t, new Rect(0, 0, 8, 17), new Vector2(0.5f, 0.5f), 16f);
            }
            return glareFrames;
        }

        int combo;
        bool queued;
        float stateClock, rollCd, idleClock, hurtFlash, skidClock;
        static readonly int WalkId = Shader.PropertyToID("_WF_Walk");
        Vector2 vel, knock, rollDir, lastVel, tread;
        const float RollTime = 0.42f;
        SpriteRenderer shadow;
        public event Action<Prop> Interacted;
        public event Action Fell;
        public void Notify(Prop p) => Interacted?.Invoke(p);

        public static Player Spawn(Vector2 at)
        {
            var go = new GameObject("Azar");
            var p = go.AddComponent<Player>();
            I = p;
            p.pos = at;
            var body = new GameObject("Sprite");
            body.transform.SetParent(go.transform, false);
            var sr = body.AddComponent<SpriteRenderer>();
            sr.sharedMaterial = new Material(Map.SpriteMat);
            sr.sharedMaterial.SetFloat("_DreamKeep", 0.8f);      // the dream changes around him, not him
            p.anim = body.AddComponent<SpriteAnim>();
            p.anim.sr = sr;
            p.anim.sheet = SpriteSheet.Load("azar");
            p.anim.Play("idle", Facing.Down, true);
            p.anim.FrameChanged += p.OnFrame;
            p.health = go.AddComponent<Health>();
            p.health.max = 6;
            p.health.hp = 6;
            p.shadow = MakeShadow(go.transform);
            p.lantern = LightBlob.Create(go.transform, at, 3.6f, new Color(1f, 0.78f, 0.42f), 0.6f, true);
            p.lantern.height = 0.7f;
            Dream.I.ForcedWake += p.OnForcedWake;
            p.Place();
            return p;
        }

        static SpriteRenderer MakeShadow(Transform parent)
        {
            var t = new Texture2D(12, 5) { filterMode = FilterMode.Point };
            for (int y = 0; y < 5; y++)
                for (int x = 0; x < 12; x++)
                {
                    float dx = (x + 0.5f - 6) / 6f, dy = (y + 0.5f - 2.5f) / 2.5f;
                    bool inside = dx * dx + dy * dy <= 1f;
                    t.SetPixel(x, y, inside && ((x + y) % 2 == 0 || dx * dx + dy * dy < 0.4f) ? new Color(0.05f, 0.06f, 0.12f, 1) : Color.clear);
                }
            t.Apply();
            var go = new GameObject("Shadow");
            go.transform.SetParent(parent, false);
            var sr = go.AddComponent<SpriteRenderer>();
            sr.sprite = Sprite.Create(t, new Rect(0, 0, 12, 5), new Vector2(0.5f, 0.5f), 16f);
            sr.sharedMaterial = Map.SpriteMat;
            return sr;
        }

        public Vector2 Dir => facing == Facing.Down ? Vector2.down : facing == Facing.Up ? Vector2.up : facing == Facing.Left ? Vector2.left : Vector2.right;

        static Facing FacingOf(Vector2 v, Facing current)
        {
            if (v.sqrMagnitude < 0.01f) return current;
            bool horiz = Mathf.Abs(v.x) > Mathf.Abs(v.y) + 0.05f;
            bool vert = Mathf.Abs(v.y) > Mathf.Abs(v.x) + 0.05f;
            // on diagonals keep the current facing if it's one of the two
            if (!horiz && !vert)
            {
                if ((current == Facing.Left && v.x < 0) || (current == Facing.Right && v.x > 0) ||
                    (current == Facing.Up && v.y > 0) || (current == Facing.Down && v.y < 0)) return current;
                horiz = true;
            }
            if (horiz) return v.x < 0 ? Facing.Left : Facing.Right;
            return v.y < 0 ? Facing.Down : Facing.Up;
        }

        void Update()
        {
            if (Game.Paused) return;
            float dt = Time.deltaTime;
            stateClock += dt;
            rollCd -= dt;
            if (rooted > 0) rooted -= dt;
            if (flare > 0) flare -= dt;
            var input = Controls.MoveVector;

            switch (state)
            {
                case State.Free:
                    FreeUpdate(input, dt);
                    break;
                case State.Rail:
                    RailUpdate(input, dt);
                    break;
                case State.Attack:
                    vel = Vector2.Lerp(vel, Vector2.zero, dt * 14f);
                    if (Controls.Down(Controls.Attack)) queued = true;
                    if (input.sqrMagnitude > 0.2f && anim.Frame <= 1) facing = FacingOf(input, facing);
                    if (anim.Done)
                    {
                        if (queued && combo < 3) StartAttack();
                        else { combo = 0; ToFree(); }
                    }
                    else if (Controls.Down(Controls.Roll) && anim.Frame >= 3 && rollCd <= 0) StartRoll(input);
                    break;
                case State.Roll:
                {
                    // thrown forward hard, carried over the shoulder, slowing as he comes back to his feet
                    float k = Mathf.Clamp01(stateClock / RollTime);
                    vel = rollDir * Mathf.Lerp(10.4f, 3.4f, k);
                    if (stateClock > 0.08f && stateClock < 0.36f) health.invulnerable = Mathf.Max(health.invulnerable, 0.05f);
                    if (anim.Frame % 3 == 0) Fx.Dust(pos, 1);
                    if (anim.Done) { rollCd = 0.12f; ToFree(); }
                    break;
                }
                case State.Nod:
                case State.Use:
                    vel = Vector2.zero;
                    if (striking ? stateClock > 0.95f : anim.Done) { striking = false; ToFree(); }
                    break;
                case State.Stone:
                    // nothing to do but wait for the flame to burn it off; struggling helps, a little
                    vel = Vector2.zero;
                    stoneLeft -= dt;
                    if (Controls.Down(Controls.Attack) || Controls.Down(Controls.Interact) || Controls.Down(Controls.Roll) || Controls.Down(Controls.Item)) stoneLeft -= 0.14f;
                    if (stoneLeft <= 0) Unstone();
                    break;
                case State.Hurt:
                    vel = knock;
                    knock = Vector2.Lerp(knock, Vector2.zero, dt * 10f);
                    if (stateClock > 0.3f) ToFree();
                    break;
                case State.Guard:
                    // shield up: he keeps facing the way he was, gives ground slowly, and can cut or roll out of it
                    Action = Act.Guard;
                    // (his own steps and the blow he takes, kept apart: added up in one they piled up with every picture drawn, and a blow on the shield
                    //  that is meant to push him half a tile back pushed him three)
                    tread = Vector2.MoveTowards(tread, input * speed * 0.36f, 60f * dt);
                    vel = tread + knock;
                    knock = Vector2.Lerp(knock, Vector2.zero, dt * 9f);         // (after the step, not before it: before it he gave less ground the slower the machine was)
                    if (anim.anim == "block" && anim.Done) anim.Play("guard", facing, true);
                    if (hasSword && Controls.Down(Controls.Attack)) { combo = 0; StartAttack(); }
                    else if (Controls.Down(Controls.Roll) && rollCd <= 0) StartRoll(input);
                    else if (!Controls.Held(Controls.Interact) && stateClock > 0.14f) ToFree();
                    break;
                case State.Throw:
                    vel = Vector2.Lerp(vel, Vector2.zero, dt * 14f);
                    if (anim.Done) ToFree();
                    break;
                case State.Held:
                    HeldUpdate(dt);
                    break;
                case State.Cutscene:
                    vel = march;
                    break;
                case State.Talk:
                case State.ItemGet:
                case State.Dead:
                    vel = Vector2.zero;
                    break;
            }

            var before = pos;
            if ((state == State.Free || state == State.Guard) && (Solids.Blocks(new Rect(pos - half, half * 2), pos, this) || Solids.InEdge(new Rect(pos - half, half * 2), pos))) Unstick();
            if (rooted > 0 && state != State.Hurt && state != State.Cutscene) vel = Vector2.zero;       // something has his shadow
            // (a Holdfast on his ankle: each one takes its share of his stride)
            int hooks = state == State.Hurt || state == State.Cutscene ? 0 : Holdfast.On(this);
            var stepFrom = pos;                 // (after any shove out of a wall he came to inside: that is not a step of his)
            // (a thumb is never dead straight: near enough to a doorway is good enough. Not while he has his weight on something)
            float round = state == State.Cutscene && march.sqrMagnitude > 0.01f ? 0.62f : state == State.Free && !Leant ? 0.42f : 0f;
            if (Passing != null) pos += march * dt;                   // (he is being taken through a doorway: the wall it is in is not in his way)
            else pos = Solids.Move(pos, vel * (hooks > 0 ? Holdfast.Drag(hooks) : 1f) * dt, half, this, round);
            if (Passing == null && Map.Current && (state == State.Free || state == State.Roll || state == State.Attack || state == State.Guard || state == State.Hurt)) pos = Map.Current.Keep(pos);
            if (state == State.Hurt && Passing == null && Game.Leaves(stepFrom, pos)) { pos = stepFrom; knock = Vector2.zero; }
            Moved = dt > 0.0001f ? (pos - stepFrom) / dt : Vector2.zero;
            if (Passing == null) CheckGround();
            if (anim.model)
            {
                var m = anim.model;
                m.ownVelocity = true;
                m.velocity = dt > 0.0001f ? (pos - before) / dt : Vector2.zero;
                if (m.props.TryGetValue("shield", out var mirror) && mirror.gameObject.activeSelf != hasShield) mirror.gameObject.SetActive(hasShield);
                bool put = HandsFull && climb.weight > 0.25f;          // (both hands on a ladder: the blade is through his belt, and the light hangs from it)
                if (m.props.TryGetValue("blade", out var blade) && blade.gameObject.activeSelf != (hasSword && !put)) blade.gameObject.SetActive(hasSword && !put);
                if (m.props.TryGetValue("belted", out var sheathed) && sheathed.gameObject.activeSelf != (hasSword && put)) sheathed.gameObject.SetActive(hasSword && put);
                if (m.props.TryGetValue("lantern", out var lamp))
                {
                    if (lamp.gameObject.activeSelf != hasLantern) lamp.gameObject.SetActive(hasLantern);
                    if (!swing) swing = lamp.GetComponent<Dangle>();
                    if (swing) swing.belt = put;
                }
                if (!cloak) cloak = m.anchor.GetComponentInChildren<Cape>(true);
                if (cloak) cloak.tuck = put;
                if (lantern && lantern.gameObject.activeSelf != hasLantern) lantern.gameObject.SetActive(hasLantern);
                // the body points where it's going, not just four ways, and tips into its own acceleration
                if (state == State.Free && vel.sqrMagnitude > 0.5f) m.Aim(vel);
                else if (state == State.Roll) m.Aim(rollDir);
                var push = state == State.Free && dt > 0.0001f ? Vector2.ClampMagnitude((vel - lastVel) / dt * 0.17f, 10f) : Vector2.zero;
                m.lean = Vector2.Lerp(m.lean, push, 1f - Mathf.Exp(-12f * dt));
            }
            lastVel = vel;
            // the camera looks a little ahead of where he's heading
            var view = PixelView.I;
            if (view && view.target == transform)
                view.lookAhead = Vector2.Lerp(view.lookAhead, state == State.Free || state == State.Roll ? vel * 0.14f : Vector2.zero, 1f - Mathf.Exp(-2.5f * dt));
            anim.Tick(dt);
            Place();
            Shader.SetGlobalVector(WalkId, new Vector4(pos.x, pos.y, Passing == null && state != State.Dead ? 1f : 0f, 0f));       // (the grass gives way to him)
            Pass();

            Patience(dt);
            if (anim.model) anim.model.frozen = state == State.Stone || Patient;
            float stoneWant = state == State.Stone || Patient ? 1f : 0f;
            if (stoneShown != stoneWant) { stoneShown = Mathf.MoveTowards(stoneShown, stoneWant, dt * 7f); anim.sr.sharedMaterial.SetFloat("_Stone", stoneShown); }
            if (hurtFlash > 0)
            {
                hurtFlash -= dt;
                anim.sr.enabled = hurtFlash <= 0 || ((int)(hurtFlash * 20) % 2 == 0);
            }
            else anim.sr.enabled = true;
            if (hidden) anim.sr.enabled = false;
        }

        void FreeUpdate(Vector2 input, float dt)
        {
            bool moving = input.sqrMagnitude > 0.01f;
            if (!moving) { ledgeClock = 0; pushClock = 0; }
            // weight: a short run-up, a short slide to a stop, a skid when he doubles back
            var want = input * speed;
            var was = vel;
            float grip = !moving ? 44f : Vector2.Dot(vel, want) < 0 ? 78f : 54f;
            vel = Vector2.MoveTowards(vel, want, grip * dt);
            skidClock -= dt;
            if (moving && was.sqrMagnitude > 14f && Vector2.Dot(was.normalized, input.normalized) < -0.5f && skidClock <= 0)
            {
                Fx.Dust(pos, 3);
                skidClock = 0.3f;
            }
            if (moving)
            {
                facing = FacingOf(input, facing);
                var block = PropInFront(0.45f, p => p.Kind == "block" && Stone.Of(p) && !Stone.Of(p).Seated);
                bool leaning = block != null && Vector2.Dot(input.normalized, Dir) > 0.8f && Solids.Overlaps(new Rect(pos - half + Dir * 0.12f, half * 2), pos, this);
                var stone = leaning ? Stone.Of(block) : null;
                // (it is on its way in front of him, and a step ahead: he is still behind it)
                if (!leaning && pushed && pushed.Moving && !pushed.Glides && Leant && Vector2.Dot(input.normalized, Dir) > 0.8f && Vector2.Dot(pushed.prop.basePos - pos, Dir) > 0) { stone = pushed; leaning = true; }
                if (leaning)
                {
                    if (stone != pushed || !Leant) { pushed = stone; pushClock = 0; }
                    pushedAt = Time.time;
                    vel = want;
                    pushClock += dt;
                    anim.Play("push", facing);
                    anim.SetFacing(facing);
                    stone.Lean(Dir);
                    if (pushClock > 0.20f && !stone.Moving) stone.Shove(Dir);        // (once it is going it goes on for as long as he leans)
                    return;
                }
                // the foot of a stair or a ladder, or the head of one: he is on it
                if (TakeRail(input)) return;
                // the edge of a raised floor, or the lip of a hole that has a floor under it: lean on it, and over he goes
                if (Lean(input, dt)) return;
                pushClock = 0;
                anim.Play("run", facing);
                anim.SetFacing(facing);
                idleClock = 0;
                if (anim.Frame == 2 || anim.Frame == 6) { if (stepPuff) { Fx.Dust(pos, 1); Sfx.Play(StepSound(anim.Frame == 2 ? 0 : 1), 0.32f, 0.08f); stepPuff = false; } }
                else stepPuff = true;
            }
            else if (vel.sqrMagnitude > 1.2f && anim.anim == "run")
            {
                idleClock = 0;                    // still carrying speed: the last strides shorten
            }
            else
            {
                idleClock += dt;
                if (anim.anim == "yawn" || anim.anim == "idle_nod")
                {
                    if (anim.Done) anim.Play("idle", facing, true);
                }
                else
                {
                    anim.Play("idle", facing);
                    if (idleClock > 7f && facing == Facing.Down) { anim.Play(UnityEngine.Random.value < 0.6f ? "idle_nod" : "yawn", facing, true); idleClock = 0; }
                }
            }
            if (hasSword && Controls.Down(Controls.Attack)) { combo = 0; StartAttack(); return; }
            if (Controls.Down(Controls.Roll) && rollCd <= 0) { StartRoll(input); return; }
            if (Controls.Down(Controls.Nod)) { if (hasLantern) StartNod(); else DareNot(); return; }
            if (Controls.Down(Controls.Item)) { UseItem(input); return; }
            Action = WhatNow();
            if (Controls.Down(Controls.Interact) && !TryInteract() && hasShield) StartGuard();
        }

        /// <summary>The item button: whatever was chosen on the item page.</summary>
        void UseItem(Vector2 held)
        {
            var it = Items.Current;
            if (it == null) return;
            switch (it.id)
            {
                case "wheel":
                    // it is out already: he holds up his hand, and it comes
                    if (Thrown.Out("wheel") > 0) { if (!Thrown.CallHome()) Sfx.Play("deny", 0.5f); break; }
                    // the way the stick is held, corners and all; or the way he is facing
                    throwDir = Thrown.Aim(held, Dir);
                    if (held.magnitude >= 0.35f) Face(Mathf.Abs(throwDir.x) > Mathf.Abs(throwDir.y) + 0.01f ? (throwDir.x < 0 ? Facing.Left : Facing.Right) : (throwDir.y < 0 ? Facing.Down : Facing.Up));
                    StartThrow("wheel");
                    break;
                case "fork": StartFork(); break;
                case "horn": if (Story.I && !Story.I.Running) Story.Run(Story.I.BlowHorn()); break;
                case "pocket": if (Pocket.Reach(this)) StartPocket(); break;
                case "anchor": Anchor.Use(this); break;
                default: StartUse(); break;
            }
        }

        /// <summary>Before the Wakefire: he will not close his eyes. Everyone who has is still asleep.</summary>
        void DareNot()
        {
            if (Story.I && !Story.I.Running && Story.Bump("dare_not") % 4 == 0)
                Story.Run(Story.Narrate("You don't dare close your eyes.^Everyone in Ashkel who has, tonight, is still asleep."));
            else Sfx.Play("deny", 0.5f);
        }

        /// <summary>He strikes the fork and holds it up, facing out of the picture, while it says what it has to say.</summary>
        void StartFork()
        {
            state = State.Use;
            stateClock = 0;
            striking = true;
            vel = Vector2.zero;
            Face(Facing.Down);
            anim.Play("itemget", Facing.Down, true);
            Fork.Strike(this);
        }
        bool striking;

        string throwing;
        Vector2 throwDir;
        /// <summary>For tests: the next throw goes this way (as if the stick were held there).</summary>
        public void ThrowWheel(Vector2 dir)
        {
            if (Thrown.Out("wheel") > 0 || state != State.Free) return;
            throwDir = Thrown.Aim(dir, Dir);
            StartThrow("wheel");
        }
        void StartThrow(string what)
        {
            throwing = what;
            state = State.Throw;
            stateClock = 0;
            anim.Play("throw", facing, true);
            Sfx.Play(what == "anchor" ? "anchor_cast" : "wheel_throw", 0.8f, 0.04f);
        }

        public void StartGuard()
        {
            state = State.Guard;
            stateClock = 0;
            vel = tread = knock = Vector2.zero;          // (what is left of the last blow does not shove him the next time he puts it up)
            anim.Play("guard", facing, true);
            Sfx.Play("shield_up", 0.6f, 0.03f);
            Fx.Sparks(pos + Dir * 0.55f + new Vector2(0, 0.75f), new Color(1f, 0.92f, 0.62f), 3);
        }

        public static bool Acts(Prop p) => HouseDoor(p) || HandGong(p) || p.Kind == "latch" || p.Kind == "sign" || p.Kind == "well" || p.Kind == "gate" || p.Kind == "npc" || p.Kind == "pot" || p.Kind == "roots" ||
                                    p.Kind == "chest" || p.Kind == "bigchest" || p.Kind == "lockdoor" || p.Kind == "bigdoor" || p.Kind == "look" || p.Kind == "stairs" ||
                                    p.Kind == "dreamlock" || p.Kind == "plankgap" || p.Kind == "bluelamp" || p.Kind == "standard" || p.Kind == "scale" || p.Kind == "crack" ||
                                    (p.Kind == "dreamthing" && Pocket.There(p)) || p.Kind == "rksocket" || p.Kind == "rkwall" || p.Kind == "windkey" || p.Kind == "crank" || (p.Kind == "block" && Stone.Of(p) && Stone.Of(p).Mirror != 0);

        /// <summary>A house door standing shut (the map gives it something to say for itself), and a gong that is rung by hand.</summary>
        public static bool HouseDoor(Prop p) => p.Kind == "bars" && p.data.who != null && p.data.who.StartsWith("door|");
        public static bool HandGong(Prop p) => p.Kind == "gong" && p.data.who == "hand";

        Act WhatNow()
        {
            var n = NpcInFront();
            if (n != null && n.talk != null) return n.key ? Act.Turn : n.statue ? Act.Look : Act.Talk;
            if (Answerer() != null) return Act.Talk;
            var pr = ActProp();
            if (pr != null && pr.Kind == "dreamthing") return Act.Take;
            if (pr != null && pr.Kind == "standard" && !Story.Has(pr.data.id)) return Act.Lower;
            if (pr != null && (pr.Kind == "block" || pr.Kind == "windkey" || pr.Kind == "crank")) return Act.Turn;
            if (pr != null)
                return pr.Kind == "chest" || pr.Kind == "bigchest" || pr.Kind == "lockdoor" || pr.Kind == "bigdoor" || pr.Kind == "gate" || pr.Kind == "latch" ? Act.Open
                     : pr.Kind == "sign" ? Act.Read : pr.Kind == "npc" ? Act.Talk : Act.Look;
            if (RailNear(out _, out _)) return Act.Climb;
            return hasShield ? Act.Guard : Act.None;
        }

        /// <summary>What the action button would act on. Something of the dream that can be taken comes before
        /// anything that can only be looked at: the fire in a bowl, before the bowl.</summary>
        Prop ActProp() => PropInFront(0.6f, p => p.Kind == "dreamthing" && Pocket.There(p)) ?? PropInFront(0.6f, Acts);

        bool stepPuff;
        float pushClock;
        Stone pushed;
        float pushedAt = -9f;
        /// <summary>He has his shoulder to a stone (or had it there a moment ago).</summary>
        bool Leant => pushed && Time.time - pushedAt < 0.3f && state == State.Free;
        /// <summary>...and it is going (or was, a moment ago), and it has a button to go to. Leaning on one that will not go is only standing
        /// there; and a bin that was only in the way of a stair has done all it is for as soon as he is on the stair.</summary>
        public bool Pushing => Leant && (pushed.Moving || Time.time - pushed.Stopped < 0.3f) && pushed.Wanted();
        public Vector2 lastSafe;

        /// <summary>Is this a place that is only ground in one of the two worlds (water, a drop, the bed of the sea)?</summary>
        public static bool OverPit(Vector2 at)
        {
            var feet = new Rect(at - new Vector2(0.12f, 0.06f), new Vector2(0.24f, 0.12f));
            foreach (var s in Solids.All) if (s.pit && s.enabled && s.r.Overlaps(feet)) return true;
            return false;
        }

        /// <summary>Standing over water or a drop when the dream gives out means going in.</summary>
        void CheckGround()
        {
            if (state == State.Dead || state == State.Cutscene || Aloft) return;
            var feet = new Rect(pos - new Vector2(0.12f, 0.06f), new Vector2(0.24f, 0.12f));
            bool overPit = false, falling = false;
            bool dream = Dream.I && Dream.I.IsDreamAt(pos);
            foreach (var s in Solids.All)
            {
                if (!s.pit || !s.enabled || !s.r.Overlaps(feet)) continue;
                overPit = true;
                if (s.layer == WorldLayer.Both || (s.layer == WorldLayer.Waking) != dream) falling = true;
            }
            if (!overPit && state == State.Free) lastSafe = pos;
            if (falling) StartCoroutine(Fall());
        }

        System.Collections.IEnumerator Fall()
        {
            // (a hole with a floor under it is not a fall: he comes down on whatever is below)
            var hole = HoleAt(pos);
            if (hole != null) { yield return Plunge(hole, pos); yield break; }
            state = State.Cutscene;
            vel = Vector2.zero;
            Sfx.Play("fall");
            var t0 = anim.sr.transform.localScale;
            for (float t = 0; t < 0.45f; t += Time.deltaTime)
            {
                float k = 1 - t / 0.45f;
                anim.sr.transform.localScale = new Vector3(k, k, 1);
                anim.sr.transform.Rotate(0, 0, 600 * Time.deltaTime);
                yield return null;
            }
            anim.sr.transform.localScale = t0;
            anim.sr.transform.localRotation = Quaternion.identity;
            Fx.Spawn(pos, Vector2.zero, 0, 0, 0.01f, Color.clear, Color.clear);
            pos = lastSafe;
            Place();
            Fell?.Invoke();
            health.hp = Mathf.Max(0, health.hp - 1);
            hurtFlash = 1f;
            health.invulnerable = 1f;
            state = health.Dead ? State.Dead : State.Free;
            if (health.Dead) anim.Play("death", Facing.Down, true);
            else anim.Play("idle", facing, true);
        }

        /// <summary>With the mirror shield raised, fire coming at its face goes back where it came from.</summary>
        public bool TryReflect(Vector2 incomingDir)
        {
            if (!hasShield || state != State.Guard) return false;
            if (Vector2.Dot(-incomingDir.normalized, Dir) < 0.45f) return false;
            anim.Play("block", facing, true);
            knock = incomingDir.normalized * 2.2f;
            Sfx.Play("reflect");
            Fx.Sparks(pos + Dir * 0.5f + new Vector2(0, 0.6f), new Color(1f, 0.9f, 0.6f), 8);
            return true;
        }

        /// <summary>A blow that lands on the raised shield: anything with an edge or a claw, from in front.
        /// What comes down with the weight of a bull or a mace does not stop for a shield.</summary>
        bool Blocks(HitInfo h)
        {
            if (state != State.Guard || !hasShield) return false;
            if (h.kind == HitKind.Crush) return false;
            var from = (Vector2)h.from - pos;
            return from.sqrMagnitude > 0.0001f && Vector2.Dot(from.normalized, Dir) > 0.3f;
        }

        void ToFree()
        {
            state = State.Free;
            stateClock = 0;
            anim.Play(Controls.MoveVector.sqrMagnitude > 0.01f ? "run" : "idle", facing, true);
        }

        void StartAttack()
        {
            combo++;
            queued = false;
            state = State.Attack;
            stateClock = 0;
            var input = Controls.MoveVector;
            facing = FacingOf(input, facing);
            vel = Dir * (combo == 3 ? 3.2f : 2.0f);
            anim.Play("attack" + combo, facing, true);
            Sfx.Play("swing" + combo);
        }

        void StartRoll(Vector2 input)
        {
            if (rooted > 0) { Sfx.Play("deny", 0.4f); return; }
            rollDir = input.sqrMagnitude > 0.04f ? input.normalized : Dir;      // any of the ways the stick points, not just four
            facing = FacingOf(rollDir, facing);
            state = State.Roll;
            stateClock = 0;
            anim.Play("roll", facing, true);
            Fx.Dust(pos, 4);
            Sfx.Play("roll");
        }

        /// <summary>He has come to inside something: a wall the dream did not have, bars that dropped where
        /// he stood. He is beside it instead, on the nearest ground that will take him.</summary>
        void Unstick()
        {
            // the nearest clear ground there is a way to: out of what he is in, and through nothing else (he used to be put down
            // wherever the nearest clear spot was, and that could be on the far side of the wall, with no way back)
            Solids.On(new Rect(pos - half, half * 2), pos, inside, this);
            var room = Rooms.I ? Rooms.I.current : null;
            for (int pass = 0; pass < 2; pass++)
                for (float r = 0.1f; r < 5f; r += 0.1f)
                    for (int k = 0; k < 16; k++)
                    {
                        float a = k / 16f * Mathf.PI * 2f;
                        var q = pos + new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * r;
                        if (Solids.Overlaps(new Rect(q - half, half * 2), q, this)) continue;
                        if (pass == 0 && (!Solids.Clear(pos, q, half, inside, this) || (room != null && room.rect.Contains(pos) && !room.rect.Contains(q)))) continue;
                        if (pass == 1 && Vector2.Distance(q, pos) > 0.5f && !Solids.Overlaps(new Rect(lastSafe - half, half * 2), lastSafe, this)) q = lastSafe;       // (or back where he last stood)
                        pos = q;
                        vel = Vector2.zero;
                        Fx.Dust(pos, 3);
                        return;
                    }
        }
        static readonly System.Collections.Generic.List<Solid> inside = new System.Collections.Generic.List<Solid>();

        /// <summary>For test runs: nod off (or wake) as if the button were pressed.</summary>
        public void NodOff() { if (state == State.Free) StartNod(); }

        /// <summary>The meter ran dry: Azar's eyes snap open wherever he is.</summary>
        void OnForcedWake()
        {
            if (!Dream.I.Dreaming || state == State.Nod || state == State.Dead || state == State.Cutscene) return;
            state = State.Nod;
            stateClock = 0;
            vel = Vector2.zero;
            anim.Play("wake", facing == Facing.Up ? Facing.Down : facing, true);
            Sfx.Play("wake_forced");
        }

        void StartNod()
        {
            var d = Dream.I;
            if (!d.Dreaming && (d.Locked || d.Drowsiness < 0.15f)) { Sfx.Play("deny"); return; }
            state = State.Nod;
            stateClock = 0;
            anim.Play(d.Dreaming ? "wake" : "nod", facing == Facing.Up ? Facing.Down : facing, true);
        }

        /// <summary>He reaches into Nod's Pocket and holds out what is in it.</summary>
        void StartPocket()
        {
            StartUse();
            pocketing = true;
        }
        bool pocketing;

        /// <summary>What is in front of him, for anything that is used on it.</summary>
        public Prop InFront(float reach, Func<Prop, bool> filter) => PropInFront(reach, filter);

        void StartUse()
        {
            state = State.Use;
            pocketing = false;
            striking = false;
            anchorHand = 0;
            stateClock = 0;
            anim.Play("use", facing, true);
        }

        /// <summary>The overhead chop that ends the combo: how many frames it runs (as a model), and the frame it lands on.</summary>
        public const int ChopFrames = 9, ChopHit = 4;

        void OnFrame(string a, int f)
        {
            if (a.StartsWith("attack") && f == (a == "attack3" ? (anim.model ? ChopHit : 3) : 2)) Strike(a == "attack3");
            if (a == "nod" && f == 2) { Dream.I.Flip(pos, true); Sfx.Play("dream_in"); }
            // (with the Sleeper's Anchor down he wakes where it lies: he is there before his eyes are open)
            if (a == "wake" && f == 1) { if (!Anchor.Recall(this)) { Dream.I.Flip(pos, false); Sfx.Play("dream_out"); } }
            if (a == "use" && f == 1) { if (anchorHand != 0) Anchor.Hand(this, anchorHand == 2); else if (pocketing) Pocket.Apply(this); else UseLantern(); }
            if (a == "throw" && f == ThrowFrame)
            {
                if (throwing == "anchor") Anchor.Fly(this, anchorOn, anchorAt);
                else Thrown.Launch(throwing, this, throwDir.sqrMagnitude > 0.01f ? throwDir : Dir);
            }
        }

        /// <summary>How many frames the throw runs, and the one on which the wheel leaves his hand.</summary>
        public const int ThrowFrames = 8, ThrowFrame = 3;

        Prop PropInFront(float reach, Func<Prop, bool> filter)
        {
            var map = Map.Current;
            if (!map) return null;
            var p = pos + Dir * reach + new Vector2(0, 0.1f);
            var r = new Rect(p - new Vector2(0.55f, 0.55f), new Vector2(1.1f, 1.1f));
            Prop best = null;
            float bd = 99;
            foreach (var pr in map.props)
            {
                if (!pr || !filter(pr)) continue;
                if (pr.data.layer != 0 && Dream.I && (Dream.I.IsDreamAt(pr.basePos) != (pr.data.layer == 2))) continue;
                if (!pr.Bounds.Overlaps(r)) continue;
                float d = Vector2.Distance(pr.basePos, p);
                if (d < bd) { bd = d; best = pr; }
            }
            return best;
        }

        void Strike(bool heavy)
        {
            var center = pos + Dir * 0.85f + new Vector2(0, 0.35f);
            var r = new Rect(center - new Vector2(0.8f, 0.7f), new Vector2(1.6f, 1.4f));
            bool hitAny = false;
            var map = Map.Current;
            if (map)
            {
                // a doorway somebody walled up: a cut rings on it, and the blow with his whole weight behind it brings it down
                Prop wall = null;
                foreach (var pr in map.props) if (pr && pr.Kind == "crack" && pr.Bounds.Overlaps(r)) { wall = pr; break; }
                // a gong that stands where a hand can reach it answers to a blade as well
                foreach (var pr in map.props) if (pr && HandGong(pr) && pr.Bounds.Overlaps(r)) { Interacted?.Invoke(pr); hitAny = true; break; }
                if (wall) { if (heavy) { Secrets.Break(wall); hitAny = true; } else Secrets.Ring(wall); }
                for (int i = map.props.Count - 1; i >= 0; i--)
                {
                    var pr = map.props[i];
                    if (!pr || (pr.Kind != "bush" && pr.Kind != "pot" && pr.Kind != "roots" && pr.Kind != "rope")) continue;
                    if (!pr.Bounds.Overlaps(r)) continue;
                    map.props.RemoveAt(i);
                    if (pr.Kind == "rope") Rigging.Cut(pr);
                    else if (pr.Kind == "pot") { pr.Shatter(); Sfx.Play("pot_break"); Pickup.Chance(pr.basePos, 0.5f, 0.15f); }
                    else if (pr.Kind == "roots") { pr.Cut(); Sfx.Play("cut", 1f, 0.02f); Sfx.Play("pot_break", 0.35f, 0.05f); PixelView.I.Shake(1, 0.14f); }
                    else { pr.Cut(); Sfx.Play("cut"); Pickup.Chance(pr.basePos, 0.18f, 0.08f); }
                    hitAny = true;
                }
            }
            foreach (var h in FindObjectsByType<MonoBehaviour>(FindObjectsSortMode.None))
            {
                if (h is IHittable hit && h is Component c && c.gameObject != gameObject)
                {
                    Vector2 hp = c.transform.position;
                    bool inReach = h is IHitBox hb ? hb.HitBox.Overlaps(r) : (r.Contains(hp) || r.Contains(hp + new Vector2(0, 0.4f)));
                    if (inReach)
                    {
                        if (hit.Hit(new HitInfo { damage = heavy ? 2 : 1, from = pos, knockback = heavy ? 7f : 4f, kind = heavy ? HitKind.Heavy : HitKind.Slash, source = gameObject }))
                            hitAny = true;
                    }
                }
            }
            if (hitAny)
            {
                HitStop.Do(heavy ? 0.09f : 0.05f);
                PixelView.I.Shake(heavy ? 2 : 1, 0.12f);
            }
            if (heavy) PixelView.I.Shake(1, 0.1f);
        }

        void UseLantern()
        {
            flare = 0.55f;
            var b = PropInFront(0.7f, p => p.Kind == "brazier" && !p.lit);
            // (under open sky, in the rain, a bowl will not take)
            if (b != null && Story.I && Story.I.RainOnBowl(b)) return;
            if (b != null && b.Ignite())
            {
                Sfx.Play("ignite");
                Fx.Embers(b.basePos + new Vector2(0, 1f), 10);
                Interacted?.Invoke(b);
            }
            else if (Story.I && !Story.I.Running && Story.I.Stoke(this)) { }          // (a cold grate, or a cold boiler)
            else
            {
                Sfx.Play("lantern");
                // the cold lamps of the dead will not take it
                var cold = PropInFront(0.7f, p => p.Kind == "bluelamp" && !p.lit);
                if (cold != null && Story.I && !Story.I.Running && Story.Bump("wakefire_cold") % 3 == 0)
                    Story.Run(Story.Narrate("The Wakefire leans away from the cold lamp.^It is not being rude. It was simply never taught to burn blue."));
            }
        }

        /// <summary>Sandals on grass, sand, planks, stone, and the Tock's riveted plate; in the dream, over water, on moonlight.</summary>
        string StepSound(int i)
        {
            var m = Map.Current;
            char c = m ? m.Surface(pos) : 'c';
            if (c == 'a') c = Dream.I && Dream.I.IsDreamAt(pos) ? 'm' : 'c';
            // in the rain the street is a puddle; in the cold it is snow underfoot
            if (c != 'm' && c != 'w' && Sky.ColdAt(pos)) return "step_snow" + i;
            if (c != 'm' && c != 'w' && Sky.WetAt(pos)) return "step_wet" + i;
            return c switch { 'g' => "step_grass" + i, 's' => "step_sand" + i, 'w' => "step_wood" + i, 'm' => "step_moon" + i, 'i' => "step_iron" + i, _ => "step" + i };
        }

        /// <summary>The action button with something in front of him. False when there was nothing to act on.</summary>
        bool TryInteract()
        {
            var n = NpcInFront();
            if (n != null && n.talk != null)
            {
                // on the first night there is no dream to meet anyone in: a sleeper is just a sleeper
                bool sleeper = Story.FirstNight && n.layer == WorldLayer.Waking && !Story.Beast(n.id) && !n.id.StartsWith("vell_") && !n.id.StartsWith("tock_") && !n.id.StartsWith("rook_");
                Story.Run(sleeper ? Story.I.FirstNightTalk(n) : n.talk(), n);
                return true;
            }
            var who = Answerer();
            if (who != null) { Story.Run(who.Answer()); return true; }
            var pr = ActProp();
            if (pr != null) { Interacted?.Invoke(pr); return true; }
            // at the foot of a stair or a ladder, or back at the head of one: he takes it
            if (RailNear(out var mk, out bool foot)) { StartRail(mk, foot); return true; }
            return false;
        }

        /// <summary>Something in front of him that is not one of the townsfolk and can be spoken to all the same.</summary>
        IAnswers Answerer()
        {
            if (TownClock.I && TownClock.I.Answers(this)) return TownClock.I;          // (a clock that wants to be told the hour)
            foreach (var e in Enemy.All)
                if (e && e is IAnswers a && a.Answers(this)) return a;
            return null;
        }

        Npc NpcInFront()
        {
            var at = pos + Dir * 0.8f + new Vector2(0, 0.25f);
            Npc best = null;
            float bd = 1.05f;
            foreach (var n in Npc.All)
            {
                if (!n || !n.Present || n.talk == null) continue;
                var c = n.pos + new Vector2(0, 0.35f);
                var d = at - c;
                if (n.anim.anim == "lie") { c = n.pos + new Vector2(0.1f, 0.4f); d = at - c; d.x *= 0.4f; }
                float dist = d.magnitude;
                if (dist < bd) { bd = dist; best = n; }
            }
            return best;
        }

        public void Hurt(HitInfo h)
        {
            if (health.invulnerable <= 0 && Blocks(h))
            {
                // it stops on the bronze
                health.invulnerable = 0.3f;
                knock = (pos - (Vector2)h.from).normalized * Mathf.Min(4.5f, h.knockback * 0.6f);
                anim.Play("block", facing, true);
                Sfx.Play("shield_block", 0.9f, 0.05f);
                Fx.Sparks(pos + Dir * 0.5f + new Vector2(0, 0.6f), new Color(1f, 0.86f, 0.55f), 7);
                PixelView.I.Shake(1, 0.1f);
                HitStop.Do(0.04f);
                if (h.source && h.source.GetComponent<Enemy>() is Enemy foe)
                {
                    foe.Blocked(this);
                    if (Story.Has("item_sprung")) { foe.Sprung(this); Sfx.Play("tock_spring", 0.8f, 0.05f); }
                }
                return;
            }
            if (!health.Take(h)) return;
            knock = ((pos - (Vector2)h.from).normalized + Vector2.zero) * h.knockback;
            state = State.Hurt;
            stateClock = 0;
            hurtFlash = 1.0f;
            health.invulnerable = 1.0f;
            anim.Play("hurt", facing, true);
            PixelView.I.Shake(2, 0.15f);
            HitStop.Do(0.06f);
            Sfx.Play("hurt");
            if (health.Dead) { state = State.Dead; anim.Play("death", Facing.Down, true); }
        }

        void Place()
        {
            transform.position = new Vector3(pos.x, pos.y, 0);
            // (on a ladder, or a stair along a wall, he is out in front of the wall: as near to us as the foot of it is)
            float near = RailNear0;
            anim.sr.sortingOrder = Map.Order(near) + (rail != null ? 2 : 0);
            shadow.sortingOrder = Map.Order(near) - 1;
            shadow.transform.localPosition = new Vector3(0, 0.02f + RailUnder, 0);
            Vector2 lo = facing == Facing.Left ? new Vector2(-0.35f, 0.5f) : facing == Facing.Right ? new Vector2(0.35f, 0.5f) : new Vector2(0.45f, 0.55f);
            // the Bronze Mirror up: it catches the Wakefire and throws it ahead of him, so there is no
            // doubting which way is covered
            if (state == State.Guard || (mirror && mirror.intensity > 0.01f))
            {
                if (!mirror) { mirror = LightBlob.Create(transform, pos, 3.0f, new Color(1f, 0.86f, 0.52f), 0f, false); mirror.height = 0.7f; }
                mirror.transform.position = (Vector3)(pos + Dir * 1.15f + new Vector2(0, 0.55f));
                mirror.intensity = Mathf.MoveTowards(mirror.intensity, state == State.Guard ? 0.85f : 0f, Time.deltaTime * 5f);
            }
            if (state == State.Guard)
            {
                if (!glare)
                {
                    var go = new GameObject("Glare");
                    go.transform.SetParent(transform, false);
                    glare = go.AddComponent<SpriteRenderer>();
                    glare.sharedMaterial = Map.SpriteMat;
                }
                glare.enabled = true;
                glare.sprite = GlareFrames()[((int)(Time.time * 7f)) % 2];
                // in front of him, wherever that is on the screen: beside him, low before him, or showing past his helmet
                var off = facing == Facing.Right ? new Vector2(0.66f, 0.66f) : facing == Facing.Left ? new Vector2(-0.66f, 0.66f)
                        : facing == Facing.Up ? new Vector2(0, 1.74f) : new Vector2(0, 0.34f);
                glare.transform.position = (Vector3)(pos + off);
                glare.transform.rotation = Quaternion.Euler(0, 0, facing == Facing.Right ? 0 : facing == Facing.Up ? 90 : facing == Facing.Left ? 180 : 270);
                glare.sortingOrder = Map.Order(pos.y) + (facing == Facing.Up ? -1 : 1);
            }
            else if (glare && glare.enabled) glare.enabled = false;
            if (lantern && !hidden) { lantern.radius = Mathf.MoveTowards(lantern.radius, flare > 0 ? 5.0f : 3.6f, Time.deltaTime * 9f); lantern.intensity = Mathf.MoveTowards(lantern.intensity, flare > 0 ? 1.0f : 0.6f, Time.deltaTime * 3f); }
            if (lantern && anim.model) anim.model.ownLight = lantern;
            if (lantern && anim.model && anim.model.props.TryGetValue("lantern", out var carried))
                lantern.transform.position = (Vector3)(pos + anim.model.Offset(carried.TransformPoint(0, -0.19f * anim.model.def.scale, 0)));
            else if (lantern) lantern.transform.position = (Vector3)(pos + lo);
        }

        public void SetState(State s, string animName = null)
        {
            if (s != State.Rail) rail = null;
            state = s;
            stateClock = 0;
            if (animName != null) anim.Play(animName, facing, true);
        }

        public void Face(Facing f)
        {
            facing = f;
            anim.SetFacing(f);
        }
    }
}
