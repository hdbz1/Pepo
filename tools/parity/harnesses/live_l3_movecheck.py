"""Server checks of a player's own moves (`handlePlayerPositionChange`): moves through thin blocks are teleported back,
honest moves are not. Each case sends position packets from a bot and compares where the server has the player after.
Same machinery and DSL as live_misc (`tools/parity/live_lib.py`)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import live_lib as L  # noqa: E402

NAME = "live_l3_movecheck"
AREA = "player move checks: moved wrongly (live, bot)"

RULES = dict(difficulty="peaceful", time=6000, keep_inventory=True, respawn_radius=0)


def _lanes(S, cases, gamemode="survival"):
    """One bot per case in its own lane, starting at z=0.5 on a stone floor. `build(x)` places the blocks at z=2;
    `path` is the positions (dx, dy, dz, on_ground) sent from the start, one per tick."""
    S.rules(**RULES)
    S.extent = (-40, -40, 40, 40)
    S.fill(-30, -1, -8, 30, -1, 20, "stone")
    for i, (name, build, path) in enumerate(cases):
        x = -24 + 6 * i
        build(x)
        bot = S.bot(name, x + 0.5, 0, 0.5, yaw=0, gamemode=gamemode)
        for t, (dx, dy, dz, ground) in enumerate(path):
            def step(T, bot=bot, x=x, dx=dx, dy=dy, dz=dz, ground=ground):
                X, Y, Z = S.abs(x + 0.5 + dx, dy, 0.5 + dz)
                T.bot(bot).move(x=X, y=Y, z=Z, on_ground=ground)
            S.at(20 + 2 * t, step)
        S.record(bot, "Pos", mode="final")


def _wall(S, block, height=2):
    def build(x):
        S.fill(x - 1, 0, 2, x + 1, height - 1, 2, block)
    return build


def moves_through_blocks(S):
    """One packet from in front of a thin block to behind it."""
    through = [(0.0, 0.0, 3.0, True)]
    _lanes(S, [
        ("Mp", _wall(S, "glass_pane[east=true,west=true]"), through),
        ("Mf", _wall(S, "oak_fence[east=true,west=true]", 1), through),
        ("Ms", _wall(S, "stone"), through),
        ("Md", _wall(S, "iron_bars[east=true,west=true]"), through),
    ])


def honest_moves(S):
    """Moves a normal client makes: onto a slab, up stairs, jumping onto a block, off an edge, into a cobweb."""
    def slab(x):
        S.fill(x, 0, 2, x, 0, 4, "stone_slab")

    def stairs(x):
        S.fill(x, 0, 2, x, 0, 2, "oak_stairs[facing=south]")

    def block(x):
        S.fill(x, 0, 2, x, 0, 4, "stone")

    def web(x):
        S.fill(x, 0, 2, x, 1, 2, "cobweb")

    _lanes(S, [
        ("Hs", slab, [(0.0, 0.0, 0.9, True), (0.0, 0.5, 1.4, True), (0.0, 0.5, 2.0, True)]),
        ("Ht", stairs, [(0.0, 0.0, 0.9, True), (0.0, 0.5, 1.3, True), (0.0, 1.0, 1.8, True)]),
        ("Hj", block, [(0.0, 0.0, 0.7, True), (0.0, 0.75, 1.0, False), (0.0, 1.17, 1.4, False), (0.0, 1.0, 1.9, True)]),
        ("Hw", web, [(0.0, 0.0, 1.0, True), (0.0, 0.0, 1.6, True), (0.0, 0.0, 1.65, True)]),
        ("Ho", lambda x: None, [(0.0, 0.42, 0.3, False), (0.0, 0.75, 0.9, False), (0.0, 0.0, 2.1, True)]),
    ])


def awkward_blocks(S):
    """Blocks whose shape is partial, depends on the player or changes how it moves."""
    def fill(state, y=0, y2=None, z2=4):
        return lambda x: S.fill(x, y, 2, x, y if y2 is None else y2, z2, state)

    def door(x):
        S.fill(x, 0, 2, x, 0, 2, "oak_door[half=lower,open=true,facing=south]")
        S.fill(x, 1, 2, x, 1, 2, "oak_door[half=upper,open=true,facing=south]")

    def ladder(x):
        S.fill(x, 0, 2, x, 3, 2, "stone")
        S.fill(x, 0, 1, x, 3, 1, "ladder[facing=north]")

    walk = [(0.0, 0.0, 1.0, True), (0.0, 0.0, 1.8, True), (0.0, 0.0, 2.6, True)]

    def up(h):
        return [(0.0, 0.0, 0.9, True), (0.0, h, 1.4, True), (0.0, h, 2.2, True)]

    _lanes(S, [
        ("Bk", fill("scaffolding[distance=0,bottom=false]", 0, 1, 2), walk),
        ("Bp", fill("powder_snow", 0, 1, 2), [(0.0, 0.0, 1.0, True), (0.0, 0.0, 1.6, True), (0.0, -0.05, 1.7, False)]),
        ("Bd", door, walk),
        ("Bl", ladder, [(0.0, 0.0, 0.95, True), (0.0, 0.15, 0.95, False), (0.0, 0.3, 0.95, False), (0.0, 0.45, 0.95, False)]),
        ("Bs", fill("soul_sand"), up(0.875)),
        ("Bc", fill("white_carpet"), up(0.0625)),
        ("Bn", fill("snow[layers=4]"), up(0.375)),
        ("Bb", fill("red_bed[facing=south,part=foot]", z2=2), up(0.5625)),
        ("Bw", fill("water", z2=3), [(0.0, 0.0, 1.0, True), (0.0, 0.0, 1.8, False), (0.0, 0.1, 2.2, False)]),
        ("Bh", fill("honey_block", z2=3), up(0.9375)),
    ])


def creative_moves_through_blocks(S):
    """Creative mode is not held to the check."""
    _lanes(S, [("Cp", _wall(S, "glass_pane[east=true,west=true]"), [(0.0, 0.0, 3.0, True)])], gamemode="creative")


SCENARIOS = [
    ("mvc01_through_blocks", moves_through_blocks, 60),
    ("mvc02_honest_moves", honest_moves, 60),
    ("mvc03_creative", creative_moves_through_blocks, 40),
    ("mvc04_awkward_blocks", awkward_blocks, 60),
]


def run(lab, fresh=False, show=8):
    return L.run_corpus(lab, sys.modules[__name__], fresh, show)
