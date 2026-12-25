"""The Prompt of Dilmun: the sounds of the Sleeper's Anchor (stone and bronze going down on a deck, its line running),
of the Holdfasts (stone, olive wood, a fathom of old rope), of a great jar adrift in a hold, and of her best bower
anchor and the cable it walks about on.

  python3 prompt.py     (writes sfx_<name>.wav into the game's Resources/Audio)"""
import sys
import numpy as np

sys.path.insert(0, '/srv/Wakefire/Art/audio')
import sfx as S
from harbour import thump, twang, creak

SR = S.SR


def knock(f, d=0.35, amp=1.0, hollow=0.0):
    """Stone, or fired clay, on wood: a short low note, the click of the meeting, and (hollow) the air inside it answering."""
    t = S.t_(d)
    body = np.sin(2 * np.pi * (f * (1 + 0.5 * np.exp(-t * 60))) * t) * np.exp(-t * 16)
    click = S.bp(S.noise(d), 1400, 5200) * S.env(d, 0.0008, 0.012) * 0.8
    wood = S.bp(S.noise(d), 180, 700) * S.env(d, 0.002, 0.06) * 0.7
    air = np.sin(2 * np.pi * f * 1.9 * t) * np.exp(-t * 7) * hollow
    return (body + click + wood + air) * amp


def scrape(d=0.3, f=900):
    """Stone dragged on planks: grit, in fits."""
    t = S.t_(d)
    fits = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 23 * t + 3 * np.sin(2 * np.pi * 3.1 * t)))
    return (S.bp(S.noise(d), f * 0.5, f * 3.2) * 0.8 + S.lp(S.noise(d), 260) * 0.7) * fits * S.env(d, 0.02, d * 0.6)


def whoosh(d=0.3, f0=500, f1=1800):
    """Something heavy going through the air on the end of a line."""
    t = S.t_(d)
    shape = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    return S.bp(S.noise(d), f0, f1 * 2.4) * shape * (0.8 + 0.2 * np.sin(2 * np.pi * 19 * t))


def build_sfx():
    s = S.save
    # ---- the Sleeper's Anchor
    # set down: stone on a deck, the bronze of its shoe, the rope paying out after it
    s('anchor_down', S.room(S.mix(knock(120, 0.3, 1.0), S.at(S.bronze(940, 0.35) * 0.22, 0.004), S.at(scrape(0.22, 1400) * 0.25, 0.08)), 0.15, 0.5), 0.8)
    # taken up: the scrape of it coming off the planks, and the coil going home
    s('anchor_up', S.mix(scrape(0.2, 1100) * 0.7, S.at(knock(170, 0.18, 0.5), 0.12), S.at(S.bp(S.noise(0.16), 900, 4000) * S.env(0.16, 0.02, 0.07) * 0.4, 0.16)), 0.7)
    # thrown: a grunt of air, and the line running out through his hand
    s('anchor_cast', S.mix(whoosh(0.26, 380, 1500) * 0.9, S.at(S.bp(S.sweep(900, 2600, 0.2, 'saw'), 800, 5000) * S.env(0.2, 0.01, 0.08) * 0.18, 0.04)), 0.7)
    # it lands the way a decision lands
    s('anchor_land', S.room(S.mix(thump(64, 0.55, 1.3, 0.7), knock(150, 0.3, 0.9), S.at(S.bronze(820, 0.6) * 0.35, 0.003), S.at(S.bp(S.noise(0.3), 300, 1600) * S.env(0.3, 0.004, 0.1) * 0.5, 0.01)), 0.2, 0.8), 0.95)
    # the line has him: every fathom of it comes taut at once, and he goes along it
    t = S.t_(0.5)
    zing = S.bp(S.sweep(220, 2400, 0.5, 'saw'), 300, 6000) * (t / 0.5) ** 1.6 * (0.7 + 0.3 * np.sin(2 * np.pi * 47 * t))
    s('anchor_haul', S.room(S.mix(zing * 0.5, whoosh(0.5, 400, 2600) * 0.9, S.at(S.bronze(1240, 0.9) * 0.3, 0.46), S.at(thump(80, 0.3, 0.6, 0.4), 0.47)), 0.25, 1.0), 0.85)
    # a pull on it, asleep: one note, a long way off
    s('anchor_tug', S.room(S.mix(twang(420, 300, 0.45, 0.8), S.at(S.bronze(1560, 0.7) * 0.12, 0.05)), 0.35, 1.2), 0.55)

    # ---- a Holdfast
    # it gets up on its two teeth: olive wood on a deck, twice
    s('holdfast_wake', S.mix(knock(420, 0.1, 0.7), S.at(knock(520, 0.1, 0.9), 0.11), S.at(scrape(0.1, 1600) * 0.3, 0.02)), 0.6)
    s('holdfast_fly', S.mix(whoosh(0.3, 700, 2600) * 0.7, S.bp(S.noise(0.3), 2000, 7000) * S.env(0.3, 0.05, 0.12) * 0.15), 0.55)
    s('holdfast_land', S.mix(knock(210, 0.2, 1.0), S.at(knock(330, 0.12, 0.5), 0.07)), 0.65)
    # it has hold: two teeth going into wood (or a greave), and its rope coming taut
    s('holdfast_bite', S.mix(S.bp(S.noise(0.09), 700, 3800) * S.env(0.09, 0.001, 0.03) * 1.2, knock(260, 0.2, 0.8), S.at(twang(360, 210, 0.3, 0.7), 0.04)), 0.8)
    s('holdfast_drag', scrape(0.2, 1250), 0.45)

    # ---- a great jar adrift
    t = S.t_(0.42)
    roll = S.lp(S.noise(0.42), 170) * (0.7 + 0.3 * np.sin(2 * np.pi * 7.5 * t)) * S.env(0.42, 0.08, 0.3) * 1.6 + S.bp(S.noise(0.42), 300, 900) * S.env(0.42, 0.08, 0.25) * 0.25
    s('jar_roll', roll, 0.5)
    # her frames: fired clay as thick as a wrist, hollow, with a hundredweight of barley in it
    s('jar_knock', S.room(S.mix(knock(92, 0.6, 1.3, hollow=0.55), thump(58, 0.5, 0.9, 0.5), S.at(S.lp(S.noise(0.3), 500) * S.env(0.3, 0.01, 0.12) * 0.5, 0.02)), 0.3, 1.1), 0.95)
    s('jar_stop', S.room(S.mix(knock(110, 0.4, 1.0, hollow=0.4), S.at(creak(0.5, 150, 13) * 0.6, 0.05)), 0.2, 0.7), 0.8)

    # ---- the Best Bower
    # a stone as tall as a man, walked on two stakes: the stake, the deck under it
    s('bower_step', S.room(S.mix(thump(48, 0.5, 1.3, 0.6), knock(130, 0.28, 0.8), S.at(creak(0.3, 120, 11) * 0.35, 0.06)), 0.22, 0.9), 0.85)
    # up on its cable
    s('bower_rise', S.room(S.mix(creak(0.75, 110, 12) * 0.9, S.sweep(70, 150, 0.75) * S.env(0.75, 0.2, 0.4) * 0.5, S.at(whoosh(0.4, 250, 900) * 0.5, 0.35)), 0.25, 1.0), 0.8)
    # down, flukes first, through an inch of cedar
    rng = np.random.default_rng(5)
    d = 1.1
    crack = np.zeros(int(d * SR))
    for k in range(12):
        at_ = float(rng.uniform(0.0, 0.35)); n = int(0.02 * SR); i = int(at_ * SR)
        crack[i:i + n] += S.hp(S.noise(0.02), 1800)[:n] * np.linspace(1, 0, n) * float(rng.uniform(0.4, 1.0))
    s('bower_slam', S.room(S.mix(thump(40, 0.9, 1.6, 0.8), knock(90, 0.5, 1.2), crack * 0.7, S.at(S.lp(S.noise(0.6), 220) * S.env(0.6, 0.01, 0.3) * 1.0, 0.01), S.at(S.bronze(520, 0.8) * 0.2, 0.005)), 0.3, 1.5), 0.98)
    # leaning on its cable: hemp as thick as a wrist, complaining
    s('bower_creak', S.room(S.mix(creak(0.6, 95, 9) * 1.0, S.at(creak(0.35, 140, 16) * 0.4, 0.2)), 0.25, 0.9), 0.7)
    # a turn round a bitt: the cable bites into the oak, and the oak says so
    s('bower_turn', S.room(S.mix(creak(0.5, 130, 20) * 0.9, S.at(knock(100, 0.4, 1.1), 0.3), S.at(thump(55, 0.5, 0.9, 0.5), 0.31), S.at(twang(180, 90, 0.6, 0.8), 0.32)), 0.25, 1.1), 0.9)
    # ...and a turn coming off again
    t = S.t_(0.4)
    s('bower_slip', S.mix(S.bp(S.sweep(1400, 320, 0.4, 'saw'), 250, 4000) * np.exp(-t * 5) * (0.6 + 0.4 * np.sin(2 * np.pi * 33 * t)) * 0.7, S.at(knock(140, 0.2, 0.5), 0.3)), 0.6)
    # the whole stone, through the air, on the end of what cable it has left
    s('bower_swing', S.room(S.mix(whoosh(0.8, 160, 900) * 1.2, S.sweep(60, 110, 0.8) * np.sin(np.pi * S.t_(0.8) / 0.8) * 0.5, S.at(creak(0.5, 100, 10) * 0.4, 0.1)), 0.2, 0.9), 0.85)


if __name__ == '__main__':
    build_sfx()
    print('prompt: sounds written')
