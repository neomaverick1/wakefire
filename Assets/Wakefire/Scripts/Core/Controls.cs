// Every way to play: keyboard, gamepad, and the on-screen controls (which drive a virtual
// gamepad), read through one set of actions. Buffered presses make combos and rolls feel tight.
using UnityEngine;
using UnityEngine.InputSystem;

namespace Wakefire
{
    public static class Controls
    {
        public static InputAction Move, Attack, Roll, Nod, Interact, Item, Pause, Confirm, Back, PageLeft, PageRight;
        static bool ready;
        public static bool Enabled = true;

        public static void Init()
        {
            if (ready) return;
            ready = true;
            Move = new InputAction("Move", InputActionType.Value);
            Move.AddCompositeBinding("2DVector").With("Up", "<Keyboard>/w").With("Down", "<Keyboard>/s").With("Left", "<Keyboard>/a").With("Right", "<Keyboard>/d");
            Move.AddCompositeBinding("2DVector").With("Up", "<Keyboard>/upArrow").With("Down", "<Keyboard>/downArrow").With("Left", "<Keyboard>/leftArrow").With("Right", "<Keyboard>/rightArrow");
            Move.AddBinding("<Gamepad>/leftStick");
            Move.AddBinding("<Gamepad>/dpad");

            Attack = Button("Attack", "<Keyboard>/j", "<Keyboard>/space", "<Mouse>/leftButton", "<Gamepad>/buttonWest");
            Roll = Button("Roll", "<Keyboard>/k", "<Keyboard>/leftShift", "<Gamepad>/buttonEast");
            Nod = Button("Nod", "<Keyboard>/l", "<Keyboard>/q", "<Gamepad>/buttonNorth");
            Interact = Button("Interact", "<Keyboard>/e", "<Keyboard>/u", "<Keyboard>/enter", "<Gamepad>/buttonSouth");
            Item = Button("Item", "<Keyboard>/i", "<Keyboard>/f", "<Mouse>/rightButton", "<Gamepad>/rightShoulder");
            Pause = Button("Pause", "<Keyboard>/escape", "<Keyboard>/p", "<Gamepad>/start");
            Confirm = Button("Confirm", "<Keyboard>/enter", "<Keyboard>/space", "<Keyboard>/e", "<Keyboard>/j", "<Gamepad>/buttonSouth", "<Gamepad>/buttonWest", "<Mouse>/leftButton");
            Back = Button("Back", "<Keyboard>/escape", "<Keyboard>/backspace", "<Gamepad>/buttonEast");
            // the pause screen's three pages (walking off the edge of a page with the stick turns it too)
            PageLeft = Button("PageLeft", "<Keyboard>/comma", "<Keyboard>/pageUp", "<Gamepad>/leftShoulder", "<Gamepad>/leftTrigger");
            PageRight = Button("PageRight", "<Keyboard>/period", "<Keyboard>/pageDown", "<Gamepad>/rightShoulder", "<Gamepad>/rightTrigger");
            foreach (var a in new[] { Move, Attack, Roll, Nod, Interact, Item, Pause, Confirm, Back, PageLeft, PageRight }) a.Enable();
        }

        static InputAction Button(string name, params string[] paths)
        {
            var a = new InputAction(name, InputActionType.Button);
            foreach (var p in paths) a.AddBinding(p);
            return a;
        }

        /// <summary>Test runs steer Azar through here instead of a stick.</summary>
        public static Vector2? Fake;

        public static Vector2 MoveVector
        {
            get
            {
                Vector2 v;
                if (Fake.HasValue) v = Fake.Value;
                else if (!Enabled) return Vector2.zero;
                else { v = Move.ReadValue<Vector2>(); if (v.sqrMagnitude > 1) v.Normalize(); }
                if (hushed == Vector2.zero) return v;
                // let go of, or turned: it counts again from here on
                if (v.sqrMagnitude < 0.04f || Vector2.Dot(v.normalized, hushed) < 0.6f) { hushed = Vector2.zero; return v; }
                return Vector2.zero;
            }
        }

        static Vector2 hushed;
        /// <summary>He has come out of a stair, a hatch or a hole with the stick still pushed the way he went in, and here that way
        /// leads straight back. The push that brought him counts for nothing until it is let go of, or turned: a thumb that
        /// stayed down used to walk him in and out of the same two rooms for as long as it was there.</summary>
        public static void Hush() { if (OldThumb) return; var v = MoveVector; hushed = v.sqrMagnitude > 0.04f ? v.normalized : Vector2.zero; }
        public static bool Hushed => hushed != Vector2.zero;
        /// <summary>Is any button that does something down this instant? (There are people who notice.)</summary>
        public static bool Any => FakePress != null || Held(Attack) || Held(Roll) || Held(Nod) || Held(Interact) || Held(Item);

        /// <summary>For the test that wants to see it as it was.</summary>
        public static bool OldThumb;

        /// <summary>Test runs press a button through here; it counts as pressed for one check.</summary>
        public static InputAction FakePress;

        public static bool Down(InputAction a)
        {
            if (FakePress != null && FakePress == a) { FakePress = null; return true; }
            return Enabled && a.WasPressedThisFrame();
        }
        /// <summary>Test runs hold a button down through here for as long as it stays set.</summary>
        public static InputAction FakeHold;

        public static bool Held(InputAction a) => (FakeHold != null && FakeHold == a) || (Enabled && a.IsPressed());

        // One step at a time through a menu: a push of the stick counts once, and again if it is held.
        static Vector2Int navWas;
        static float navClock;
        /// <summary>The direction the stick or the arrows stepped this frame (x: -1 left, 1 right; y: 1 up, -1 down), or zero.</summary>
        public static Vector2Int Step()
        {
            var v = MoveVector;
            var now = new Vector2Int(Mathf.Abs(v.x) > 0.55f ? (int)Mathf.Sign(v.x) : 0, Mathf.Abs(v.y) > 0.55f ? (int)Mathf.Sign(v.y) : 0);
            if (now.x != 0 && now.y != 0) { if (Mathf.Abs(v.x) > Mathf.Abs(v.y)) now.y = 0; else now.x = 0; }
            if (now == Vector2Int.zero) { navWas = now; navClock = 0; return now; }
            if (now != navWas) { navWas = now; navClock = 0.38f; return now; }
            navClock -= Time.unscaledDeltaTime;
            if (navClock <= 0) { navClock = 0.14f; return now; }
            return Vector2Int.zero;
        }

        /// <summary>A finger came down on the screen this frame, wherever it landed. Text boxes, title
        /// cards and menus turn on this, so nothing has to be drawn over them to press.</summary>
        public static bool Tapped
        {
            get { var ts = Touchscreen.current; return Enabled && ts != null && ts.primaryTouch.press.wasPressedThisFrame; }
        }
        public static bool FingerDown
        {
            get { var ts = Touchscreen.current; return Enabled && ts != null && ts.primaryTouch.press.isPressed; }
        }
        /// <summary>Where the finger is, in the game's own pixels from the top left.</summary>
        public static Vector2 FingerAt
        {
            get
            {
                var ts = Touchscreen.current;
                if (ts == null || !PixelView.I) return new Vector2(-1, -1);
                var pos = ts.primaryTouch.position.ReadValue();
                float k = PixelView.I.ScreenScale;
                return new Vector2(pos.x / k, PixelView.Height - pos.y / k);
            }
        }
        public static bool Up(InputAction a) => Enabled && a.WasReleasedThisFrame();
    }
}
