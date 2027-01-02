// The people of the houses, the streets and the ships who used to go about in somebody else's looks: the merchant who was the priest again, the prisoner who was
// the fisherman, eight children in one helmet. Each of them is somebody, by what they say; here each of them looks it. Three things to a person, as for everybody:
// his clothes (Folk), how he is made and stands and what he has in his hands (Way), and his face (Art/pixel/faces.py).
using System.Collections.Generic;
using UnityEngine;

namespace Wakefire
{
    public static partial class Cast
    {
        /// <summary>Who in the story is whom in the list: by his name there, and the looks he was given before he had his own.</summary>
        static readonly Dictionary<string, string> Own = new Dictionary<string, string>
        {
            { "watch_a:sleeper_b", "kuri" }, { "watch_b:sleeper_a", "hadad" }, { "watch_c:sleeper_c", "bunk" }, { "prisoner:fisher", "prisoner" },
            { "ilubani:priest", "ilubani" }, { "servant:potter", "footman" }, { "wife:oracle", "belit" }, { "child_a:captain_child", "son" }, { "child_b:captain_child", "daughter" },
            { "master:priest", "schoolmaster" }, { "boy_a:captain_child", "boy_a" }, { "boy_b:captain_child", "boy_b" }, { "boy_c:captain_child", "boy_c" }, { "lampseller:potter", "lampseller" },
            { "merchant:sleeper_a", "figman" }, { "walker:sleeper_c", "ilta" }, { "hesha:baker", "baker" }, { "urbau:sleeper_a", "urbau" }, { "granny:baker", "granny" }, { "flourboy:captain_child", "flourboy" },
            { "alewife:baker", "alewife" }, { "drinker_a:sleeper_a", "drinker_a" }, { "drinker_b:oracle", "drinker_b" }, { "roof_drinker:sleeper_c", "roof_drinker" }, { "potboy:captain_child", "potboy" },
            { "sister_a:baker", "sister_a" }, { "sister_b:oracle", "sister_b" }, { "clerk:sleeper_b", "clerk" }, { "taxman:sleeper_b", "taxman" }, { "client:sleeper_c", "client" },
            { "oldfisher:fisher", "oldfisher" }, { "lover:sleeper_c", "lover" }, { "pr_lookout:shipboy", "pr_lookout" },
        };
        /// <summary>The looks of one of the story's people: his own if he has some.</summary>
        public static string LooksOf(string id, string sheet) =>
            id != null && Own.TryGetValue((id.EndsWith("_self") ? id.Substring(0, id.Length - 5) : id) + ":" + sheet, out var who) ? who : sheet;

        static Color C(float r, float g, float b) => new Color(r, g, b);

        /// <summary>The children among them are made at a child's size.</summary>
        public static readonly HashSet<string> Small = new HashSet<string> { "son", "daughter", "boy_a", "boy_b", "boy_c", "flourboy", "potboy", "pr_lookout" };
        public static readonly string[] Neighbours =
        {
            "kuri", "hadad", "bunk", "prisoner", "ilubani", "footman", "belit", "schoolmaster", "lampseller", "figman", "ilta", "urbau", "granny", "alewife", "drinker_a", "drinker_b", "roof_drinker",
            "sister_a", "sister_b", "clerk", "taxman", "client", "oldfisher", "lover", "son", "daughter", "boy_a", "boy_b", "boy_c", "flourboy", "potboy", "pr_lookout",
        };

        static void Meet()
        {
            void Add(string who, Folk f, Way w) { People[who] = f; Ways[who] = w; }
            // ---- the day watch: the captain's red, and what each of them has made of it
            Add("kuri", new Folk { skin = Warm, hair = C(0.30f, 0.18f, 0.10f), tunic = new Color(0.86f, 0.22f, 0.18f), fold = new Color(0.65f, 0.17f, 0.14f), beard = true, beardColour = C(0.30f, 0.18f, 0.10f), sash = new Color(0.96f, 0.78f, 0.28f), hem = -0.1f, sleeves = false, top = "feather", hat = new Color(0.86f, 0.22f, 0.18f) }, new Way { tall = 0.95f, wide = 1.40f, belly = 0.40f, back = 3f, nose = 0.032f, stand = "scratch" });
            Add("hadad", new Folk { skin = Tan, hair = C(0.12f, 0.09f, 0.08f), tunic = new Color(0.86f, 0.22f, 0.18f), fold = new Color(0.65f, 0.17f, 0.14f), top = "topknot", hat = new Color(0.96f, 0.78f, 0.28f), sash = C(0.93f, 0.72f, 0.26f), hem = -0.1f, sleeves = false }, new Way { tall = 1.06f, wide = 1.06f, back = 6f, nose = 0.030f, stand = "back" });
            Add("bunk", new Folk { skin = Deep, hair = C(0.10f, 0.07f, 0.06f), tunic = new Color(0.93f, 0.86f, 0.68f), fold = new Color(0.71f, 0.65f, 0.52f), top = "bighair", hem = -0.2f, sleeves = false }, new Way { wide = 1.08f, nose = 0.032f, stand = "hips" });
            Add("prisoner", new Folk { skin = Warm, hair = C(0.44f, 0.36f, 0.28f), tunic = new Color(0.60f, 0.56f, 0.48f), fold = new Color(0.46f, 0.43f, 0.36f), top = "bighair", beard = true, longBeard = true, beardColour = C(0.50f, 0.42f, 0.33f), longHair = true, hem = 0.0f, sleeves = false }, new Way { tall = 0.90f, wide = 0.76f, hunch = 10f, nose = 0.034f, stand = "present", thing = "spoon" });
            // ---- Ilu-Bani's house
            Add("ilubani", new Folk { skin = Warm, hair = C(0.24f, 0.15f, 0.10f), tunic = new Color(0.18f, 0.62f, 0.62f), fold = new Color(0.14f, 0.47f, 0.47f), top = "turban", hat = new Color(0.18f, 0.62f, 0.62f), beard = true, longBeard = true, beardColour = C(0.24f, 0.15f, 0.10f), sash = new Color(0.96f, 0.78f, 0.28f), gold = true, hem = 0.95f }, new Way { tall = 0.98f, wide = 1.42f, belly = 0.50f, back = 6f, nose = 0.036f, stand = "present", thing = "purse" });
            Add("footman", new Folk { skin = Deep, hair = C(0.10f, 0.08f, 0.08f), tunic = new Color(0.93f, 0.86f, 0.68f), fold = new Color(0.71f, 0.65f, 0.52f), sash = new Color(0.96f, 0.78f, 0.28f), hem = 0.1f, top = "fez", hat = new Color(0.18f, 0.62f, 0.62f) }, new Way { tall = 1.05f, wide = 0.82f, back = 5f, nose = 0.028f, stand = "tray", thing = "tray" });
            Add("belit", new Folk { skin = Tan, hair = C(0.14f, 0.08f, 0.08f), tunic = new Color(0.93f, 0.46f, 0.52f), fold = new Color(0.71f, 0.35f, 0.40f), top = "veil", longHair = true, sash = C(0.93f, 0.72f, 0.26f), gold = true, hem = 0.96f, hat = new Color(0.93f, 0.46f, 0.52f) }, new Way { tall = 1.02f, wide = 0.96f, back = 4f, stand = "hip", nose = 0.020f });
            // ---- the tablet house
            Add("schoolmaster", new Folk { skin = Warm, hair = C(0.40f, 0.38f, 0.40f), tunic = new Color(0.30f, 0.32f, 0.44f), fold = new Color(0.23f, 0.24f, 0.33f), top = "fez", beard = true, beardColour = C(0.42f, 0.40f, 0.42f), sash = new Color(0.86f, 0.22f, 0.18f), hem = 0.92f, hat = new Color(0.17f, 0.15f, 0.19f) }, new Way { tall = 1.08f, wide = 0.84f, nose = 0.036f, stand = "present", thing = "stick" });
            Add("boy_a", new Folk { skin = Tan, hair = C(0.16f, 0.10f, 0.07f), tunic = new Color(0.36f, 0.70f, 0.34f), fold = new Color(0.27f, 0.53f, 0.26f), top = "bighair", hem = -0.4f, sleeves = false }, new Way { head = 0.92f, wide = 0.90f, hunch = 6f, stand = "fold" });
            Add("boy_b", new Folk { skin = Deep, hair = C(0.09f, 0.06f, 0.06f), tunic = new Color(0.96f, 0.78f, 0.28f), fold = new Color(0.73f, 0.59f, 0.21f), hem = -0.4f, top = "topknot", hat = new Color(0.86f, 0.22f, 0.18f) }, new Way { head = 0.92f, wide = 1.24f, belly = 0.20f, stand = "scratch" });
            Add("boy_c", new Folk { skin = Warm, hair = C(0.72f, 0.36f, 0.16f), tunic = new Color(0.42f, 0.64f, 0.96f), fold = new Color(0.32f, 0.49f, 0.73f), top = "curls", hem = -0.4f, sleeves = false }, new Way { head = 0.92f, wide = 0.84f, stand = "back" });
            // ---- the market, and the houses round it
            Add("lampseller", new Folk { skin = Tan, hair = C(0.50f, 0.46f, 0.42f), tunic = new Color(0.90f, 0.66f, 0.26f), fold = new Color(0.68f, 0.50f, 0.20f), top = "fez", hat = new Color(0.96f, 0.58f, 0.22f), beard = true, beardColour = C(0.54f, 0.50f, 0.46f), apron = true, hem = 0.6f, sash = new Color(0.86f, 0.22f, 0.18f) }, new Way { tall = 0.94f, wide = 0.96f, hunch = 9f, nose = 0.036f, stand = "present", thing = "oillamp" });
            Add("figman", new Folk { skin = Tan, hair = C(0.12f, 0.09f, 0.08f), tunic = new Color(0.58f, 0.36f, 0.84f), fold = new Color(0.44f, 0.27f, 0.64f), top = "kerchief", hat = new Color(0.96f, 0.78f, 0.28f), apron = true, hem = 0.3f }, new Way { tall = 0.96f, wide = 1.28f, belly = 0.30f, back = 3f, nose = 0.034f, stand = "present", thing = "fig" });
            Add("ilta", new Folk { skin = Warm, hair = C(0.74f, 0.73f, 0.76f), tunic = new Color(0.26f, 0.26f, 0.42f), fold = new Color(0.20f, 0.20f, 0.32f), top = "veil", hat = new Color(0.17f, 0.23f, 0.52f), longHair = true, sash = C(0.60f, 0.60f, 0.66f), hem = 0.96f }, new Way { tall = 1.00f, wide = 0.86f, stand = "fold" });
            Add("urbau", new Folk { skin = Warm, hair = C(0.26f, 0.17f, 0.11f), tunic = new Color(0.93f, 0.86f, 0.68f), fold = new Color(0.71f, 0.65f, 0.52f), top = "bald", apron = true, hem = 0.3f }, new Way { tall = 1.05f, wide = 0.80f, hunch = 5f, nose = 0.032f, stand = "present", thing = "coin" });
            Add("granny", new Folk { skin = Warm, hair = C(0.93f, 0.93f, 0.95f), tunic = new Color(0.93f, 0.46f, 0.52f), fold = new Color(0.71f, 0.35f, 0.40f), top = "hood", hat = new Color(0.66f, 0.86f, 0.74f), longHair = true, hem = 0.95f }, new Way { tall = 0.80f, wide = 1.10f, hunch = 13f, nose = 0.032f, stand = "staff", thing = "cane" });
            Add("flourboy", new Folk { skin = C(0.90f, 0.84f, 0.78f), hair = C(0.93f, 0.92f, 0.90f), tunic = C(0.93f, 0.91f, 0.87f), fold = C(0.80f, 0.78f, 0.74f), top = "bighair", apron = true, hem = -0.3f, shoe = C(0.80f, 0.77f, 0.72f) }, new Way { head = 0.92f, wide = 0.94f, stand = "fold" });
            // ---- the Seven Jars, and the potter's
            Add("alewife", new Folk { skin = Tan, hair = C(0.22f, 0.13f, 0.09f), tunic = new Color(0.86f, 0.22f, 0.18f), fold = new Color(0.65f, 0.17f, 0.14f), top = "braids", hat = C(0.90f, 0.86f, 0.74f), apron = true, longHair = true, hem = 0.75f }, new Way { tall = 0.98f, wide = 1.50f, belly = 0.20f, stand = "jughip", thing = "jug" });
            Add("drinker_a", new Folk { skin = Warm, hair = C(0.36f, 0.24f, 0.14f), tunic = new Color(0.76f, 0.64f, 0.96f), fold = new Color(0.58f, 0.49f, 0.73f), top = "bald", beard = true, beardColour = C(0.40f, 0.27f, 0.16f), hem = 0.0f }, new Way { tall = 0.96f, wide = 1.30f, belly = 0.55f, back = 8f, nose = 0.040f, stand = "hold", thing = "jug" });
            Add("drinker_b", new Folk { skin = Tan, hair = C(0.16f, 0.10f, 0.08f), tunic = new Color(0.18f, 0.62f, 0.62f), fold = new Color(0.14f, 0.47f, 0.47f), top = "wreath", hat = new Color(0.36f, 0.70f, 0.34f), longHair = true, hem = 0.85f }, new Way { wide = 1.02f, back = 3f, nose = 0.026f, stand = "present", thing = "cup" });
            Add("roof_drinker", new Folk { skin = Deep, hair = C(0.60f, 0.58f, 0.58f), tunic = new Color(0.96f, 0.58f, 0.22f), fold = new Color(0.73f, 0.44f, 0.17f), beard = true, beardColour = C(0.66f, 0.64f, 0.64f), hem = 0.1f, sleeves = false, top = "strawhat", hat = new Color(0.80f, 0.66f, 0.34f) }, new Way { tall = 1.05f, wide = 0.88f, back = 7f, nose = 0.032f, stand = "present", thing = "cup" });
            Add("potboy", new Folk { skin = Tan, hair = C(0.50f, 0.28f, 0.14f), tunic = new Color(0.96f, 0.58f, 0.22f), fold = new Color(0.73f, 0.44f, 0.17f), top = "kerchief", hat = new Color(0.42f, 0.64f, 0.96f), apron = true, hem = -0.3f }, new Way { head = 0.92f, wide = 0.88f, stand = "present", thing = "handle" });
            // ---- the weavers, who do not speak
            Add("sister_a", new Folk { skin = Warm, hair = C(0.62f, 0.60f, 0.62f), tunic = new Color(0.86f, 0.22f, 0.18f), fold = new Color(0.65f, 0.17f, 0.14f), top = "hood", hat = new Color(0.86f, 0.22f, 0.18f), longHair = true, hem = 0.92f }, new Way { tall = 1.05f, wide = 0.84f, back = 3f, nose = 0.034f, stand = "fold" });
            Add("sister_b", new Folk { skin = Warm, hair = C(0.40f, 0.26f, 0.18f), tunic = new Color(0.24f, 0.40f, 0.82f), fold = new Color(0.18f, 0.30f, 0.62f), top = "hood", hat = new Color(0.24f, 0.40f, 0.82f), longHair = true, hem = 0.92f }, new Way { tall = 0.92f, wide = 1.20f, back = 3f, nose = 0.030f, stand = "fold" });
            // ---- the tax office, and the oracle's
            Add("clerk", new Folk { skin = Warm, hair = C(0.20f, 0.14f, 0.10f), tunic = new Color(0.93f, 0.86f, 0.68f), fold = new Color(0.71f, 0.65f, 0.52f), sash = C(0.24f, 0.30f, 0.46f), hem = 0.75f }, new Way { tall = 0.97f, wide = 0.78f, hunch = 12f, nose = 0.030f, stand = "write", thing = "tablet" });
            Add("taxman", new Folk { skin = Tan, hair = C(0.14f, 0.11f, 0.11f), tunic = new Color(0.17f, 0.15f, 0.19f), fold = new Color(0.13f, 0.11f, 0.14f), top = "tallcap", hat = new Color(0.17f, 0.15f, 0.19f), beard = true, beardColour = C(0.14f, 0.11f, 0.11f), sash = C(0.93f, 0.72f, 0.26f), gold = true, hem = 0.9f }, new Way { tall = 1.02f, wide = 1.12f, belly = 0.30f, back = 5f, nose = 0.038f, stand = "write", thing = "tablet" });
            Add("client", new Folk { skin = Tan, hair = C(0.24f, 0.15f, 0.10f), tunic = new Color(0.66f, 0.86f, 0.74f), fold = new Color(0.50f, 0.65f, 0.56f), top = "curls", hem = 0.2f }, new Way { tall = 0.95f, wide = 0.92f, hunch = 9f, nose = 0.028f, stand = "belly" });
            // ---- by the water, and under a window
            Add("oldfisher", new Folk { skin = Deep, hair = C(0.90f, 0.89f, 0.91f), tunic = new Color(0.42f, 0.50f, 0.62f), fold = new Color(0.32f, 0.38f, 0.47f), top = "strawhat", hat = new Color(0.80f, 0.66f, 0.34f), beard = true, longBeard = true, beardColour = C(0.92f, 0.91f, 0.93f), hem = 0.1f, sleeves = false }, new Way { tall = 0.92f, wide = 0.86f, hunch = 14f, nose = 0.036f, stand = "staff", thing = "cane" });
            Add("lover", new Folk { skin = Deep, hair = C(0.10f, 0.06f, 0.05f), tunic = new Color(0.97f, 0.64f, 0.72f), fold = new Color(0.74f, 0.49f, 0.55f), top = "feather", sash = new Color(0.96f, 0.78f, 0.28f), hem = 0.1f, hat = new Color(0.93f, 0.46f, 0.52f) }, new Way { tall = 1.05f, wide = 0.86f, nose = 0.024f, stand = "hold", thing = "lyre" });
            // ---- a merchant's son and his sister, and the boy who was the lookout
            Add("son", new Folk { skin = Warm, hair = C(0.24f, 0.15f, 0.10f), tunic = new Color(0.18f, 0.62f, 0.62f), fold = new Color(0.14f, 0.47f, 0.47f), sash = C(0.93f, 0.72f, 0.26f), hem = -0.3f }, new Way { head = 0.92f, wide = 1.10f, back = 5f, stand = "present", thing = "toysword" });
            Add("daughter", new Folk { skin = Tan, hair = C(0.14f, 0.08f, 0.08f), tunic = new Color(0.96f, 0.78f, 0.28f), fold = new Color(0.73f, 0.59f, 0.21f), top = "buns", hat = C(0.78f, 0.26f, 0.40f), longHair = true, hem = 0.5f }, new Way { head = 0.92f, wide = 0.88f, stand = "write", thing = "tablet" });
            Add("pr_lookout", new Folk { skin = Tan, hair = C(0.80f, 0.60f, 0.28f), tunic = new Color(0.96f, 0.94f, 0.88f), fold = new Color(0.73f, 0.71f, 0.67f), top = "bighair", hat = C(0.24f, 0.34f, 0.60f), hem = -0.4f, sleeves = false }, new Way { head = 0.92f, wide = 0.86f, stand = "scratch" });
        }
    }
}
