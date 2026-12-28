"""Build It guides that follow your size, like the raised bed: the pallet compost bin, the bean wigwam, tomato canes and the hoop tunnel.

Each function takes a dict of choices (from the page or the API) and returns the whole guide: the choices (cleaned up), the
fields for the "Make it your size" box, the facts, the shopping list, tools, steps, joints and safety notes. Every number in
the words is worked out from the choices.

Steps are written for a grown-up who has never built anything: short bullets, plain words, every tool explained.
Each step has a `spec`: a one-line brief for its picture (what must be shown, what must not), tagged [AI], [DIAGRAM],
[REUSE] or [MADE]. They are for whoever makes the pictures, and are not shown in the app.
"""
import math
from pathlib import Path

from . import raised_bed

STATIC = Path(__file__).resolve().parent.parent / "static" / "builds"

DIY = ["bq", "wickes", "amazon"]
GARDEN = ["thompson_morgan", "suttons", "bq", "wickes", "amazon"]


def mm(n):
    return f"{n / 1000:g}m" if n >= 1000 and n % 100 == 0 else f"{round(n)}mm"


def cm(n):
    return f"{n / 10:g}cm"


def near(value, allowed, default):
    """The allowed value closest to what was asked for."""
    try:
        v = float(value)
    except (TypeError, ValueError):
        return default
    return min(allowed, key=lambda a: abs(a - v))


def between(value, lo, hi, default, step=1):
    try:
        v = float(value)
    except (TypeError, ValueError):
        return default
    return int(max(lo, min(hi, round(v / step) * step)))


def step(title, bullets, why, check, spec="", img=None):
    return {"title": title, "img": img, "bullets": bullets, "text": " ".join(bullets), "why": why, "check": check, "spec": spec}


def item(name, qty, pack, packs, price, search=None, shops=None, note=None, free=False, optional=False):
    m = {"name": name, "qty": qty, "pack": pack, "packs": packs, "price": price}
    if free:
        m.update(free=True, packs=0, price=0.0)
    if search:
        m.update(search=search, shops=shops or DIY)
    if note:
        m["note"] = note
    if optional:
        m["optional"] = True
    return m


def plural(n, one, many=None):
    return one if n == 1 else (many or one + "s")


def finish(g, steps, tools, joints, safety, facts_list, materials, size, fields, notes=None, cuts=None, name=""):
    for i, st in enumerate(steps, 1):
        st["pic"] = i
    total = round(sum(raised_bed._cost(m) for m in materials), 2)
    return {"name": name, "size": size, "fields": fields, "facts_list": facts_list, "materials": materials, "tools": tools, "steps": steps,
            "joints": joints, "safety": safety, "cuts": cuts or [], "plan": None, "total": total, "notes": notes or [], **g}


def money(n):
    return f"£{n:g}"


# ---------------------------------------------------------------------------------------------------------------------
# Pallet compost bin
# ---------------------------------------------------------------------------------------------------------------------
PALLET_L, PALLET_T = 1200, 140  # a pallet stood on edge: 1.2m long and about 14cm thick
DEFAULT_BIN = {"pallet": 1000, "bays": 1}


def compost_bin(params=None):
    p = params or {}
    short = int(near(p.get("pallet"), (1000, 800), 1000))  # the short side: how tall the bin is
    b = int(between(p.get("bays"), 1, 3, 1))
    size = {"pallet": short, "bays": b}
    pallets = 3 * b + 1
    wide = b * PALLET_L + (b + 1) * PALLET_T
    deep = PALLET_L
    diag = round(math.hypot(wide, deep))
    stakes = b + 3
    ties = 9 * b + 9
    ties_buy = math.ceil(ties * 1.2)
    rope_m = 3 * b
    litres = round(PALLET_L * (PALLET_L - PALLET_T) * short / 1e6) * b
    s = "s" if b > 1 else ""
    gates = f"{b} front pallet{s}"
    materials = [
        item(f"Wooden pallets, {PALLET_L} x {short}mm", pallets, "each", pallets, 0, free=True,
             note="usually free from garden centres, builders' merchants and shops. Look for the HT stamp"),
        item("Wooden stakes, 50 x 50mm x 1.5m", stakes, "each", stakes, 3.5, "wooden fence stake 50 x 50mm 1.5m", note="to hold the walls up"),
        item("Heavy-duty cable ties, 300 x 4.8mm", ties_buy, "pack of 100", 1, 4.0, "heavy duty cable ties 300mm", note=f"{ties} needed, plus spares"),
        item("Garden rope or strong string", rope_m, "10m", math.ceil(rope_m / 10), 3.0, "garden rope 6mm", note="for the front gates"),
        item("Old carpet or cardboard", 1, f"a piece about {mm(wide)} x {mm(deep)}", 0, 0, free=True, note="to cover the top. Wool or plain carpet, with no plastic backing"),
    ]
    tools = [
        {"name": "Work gloves", "why": "pallet wood gives nasty splinters"},
        {"name": "A hammer or mallet", "why": "to knock the stakes into the ground"},
        {"name": "A tape measure", "why": "to mark out the spot and check corners"},
        {"name": "A spirit level", "why": "tells you if something is flat. The bubble in the middle means flat"},
        {"name": "Scissors or snips", "why": "to trim the ends off the cable ties"},
        {"name": "A garden fork", "why": "to turn the compost once a month"},
        {"name": "A friend to help", "why": "pallets are heavy and awkward to hold up"},
    ]
    steps = [
        step("Choose the spot", [
            "Pick level ground. Bare soil is best, so worms can get in from underneath. Don't use paving.",
            "Choose a spot in part shade. Full sun dries the heap out.",
            "It should be close to your beds, with a path wide enough for a wheelbarrow.",
            "Keep it away from your back door. A compost heap can smell a little.",
            f"You need a space about {mm(wide)} wide and {mm(deep)} deep, plus 1m clear in front so you can open the gates.",
        ], "A heap in the right spot works faster and is easier to use.", "The spot is level, bare soil, part shade, with a clear path to your beds.",
            "[AI] A garden corner in part shade: bare soil patch beside a path, a few beds in the distance, a clear area in front. Must NOT show any pallets."),
        step("Find your pallets", [
            f"You need {pallets} pallets, all the same size ({mm(PALLET_L)} x {mm(short)}).",
            "Ask at garden centres, builders' merchants and shops. Many will give them away free.",
            "Look for a stamp on the side. HT means heat-treated, which is safe to use.",
            "Don't use any pallet stamped MB. It was treated with a harsh chemical.",
            "Choose solid pallets with no broken slats, no oily stains and no chemical smell.",
            "Wear gloves. Check for nails sticking out and hammer them flat.",
        ], "Treated or damaged pallets can put chemicals or splinters where you don't want them.", f"You have {pallets} solid pallets, all stamped HT, and all the same size.",
            "[MADE] Close-up of a wooden pallet with a clear 'HT' stamp and a gloved hand pointing at it. Made and checked.", img="s02"),
        step("Mark out the bin", [
            "Hammer a peg (or a stick) into the ground at each corner of the bin.",
            f"The bin is about {mm(wide)} wide and {mm(deep)} deep, measured on the outside.",
            "Tie string round all four pegs and pull it tight.",
            "Measure from one corner to the corner opposite it, then the other two.",
            f"Both measurements should be {diag}mm.",
            "If they are different, move a peg a little and measure again.",
        ], "When both measurements match, the corners are perfect right angles, like the corner of a book.", f"The string makes a neat rectangle and both corner-to-corner measurements are {diag}mm.",
            "[REUSE] raised_bed/s02: pegs and string marking a rectangle on a lawn.", img="../raised_bed/s02"),
        step("Level the ground", [
            "Pull up long grass and weeds, or cut them very short.",
            "Pick up stones and sticks.",
            "Put a long straight plank on the ground. Put the spirit level on top of it.",
            "If the bubble is in the middle, the ground is flat.",
            "If one side is higher, use a spade to move soil from the high side to the low side.",
        ], "A level base keeps the pallets standing straight.", "The area is clear of stones and the spirit level bubble is in the middle both ways.",
            "[REUSE] raised_bed/s03: spirit level on a plank on short lawn with pegs and string.", img="../raised_bed/s03"),
        step("Stand the back pallets", [
            f"Stand {b} {plural(b, 'pallet')} on edge along the back of the bin, with the long edge on the ground.",
            "The slats should face outwards, so air can get through.",
            "Push the pallets tight against each other.",
        ] + ([f"Tie neighbouring pallets together with 3 cable ties each: one near the top, one in the middle, one near the bottom.",
              "To use a cable tie: thread the thin end through the head, pull it tight, then snip off the end."] if b > 1 else [
              "To use a cable tie later: thread the thin end through the head, pull it tight, then snip off the end."]),
            "Pallets standing in a row make the back wall of the bin.", "The back wall stands straight and the pallets are tight together.",
            "[AI] One or two pallets stood on edge in a row on bare soil, slats facing out, with a gloved hand pushing the end one straight. Must NOT show side walls yet."),
        step("Add the side walls", [
            "Stand a pallet on edge at each end of the back row, at a right angle to it. These are the side walls.",
            "Check the corners look square, like the corner of a book.",
            "Tie each side wall to the back pallet with 3 cable ties: near the top, in the middle and near the bottom.",
        ] + ([f"Stand a divider pallet at right angles to the back, at each join between the bays ({b - 1} in all).",
              "Tie each divider to the back pallets with 3 cable ties, the same way."] if b > 1 else []),
            "The side walls hold the back wall up, so the bin stands by itself.", "The walls make neat right-angle corners, and nothing wobbles when you push it.",
            "[MADE] Close-up of the corner where a side pallet meets the back pallet, three cable ties through both pallets (top, middle, bottom), gloved hand pulling the middle one tight. Made and checked.", img="s06"),
        step("Hammer in the stakes", [
            f"You need {stakes} stakes.",
            "Hammer one stake in at the front end of each wall. For a divider, put it on its right-hand side.",
            "Hammer one more stake in outside each back corner.",
            "Knock each stake in about 50cm. Wear gloves and take your time.",
            "Tie each stake to the wall with 3 cable ties: near the top, in the middle and near the bottom.",
            "Push on the walls. If anything moves, add another tie.",
        ], "Stakes stop the walls leaning outwards when the bin is full of heavy compost.", "Every stake is firm, tied on at 3 places, and the walls don't move when you push them.",
            "[AI] A gloved hand with a mallet hammering a wooden stake into the ground beside the end of a standing pallet; stake height roughly equal to the pallet. A cable tie on the pallet. Nothing else."),
        step("Fit the front gates", [
            f"Stand {gates} across the front of the bin.",
            "This is the gate. It opens so you can get a fork in.",
            "On the left side, tie the gate to the stake with 2 loops of rope: one near the top, one near the bottom. Keep them loose so the gate swings open like a door.",
            "On the right side, tie the gate shut. Wrap the rope round the stake and the gate several times, and finish with a knot you can undo easily.",
            "Try it. Open the gate, then close and tie it again.",
        ], "A gate means you can turn the heap and take compost out without lifting anything.", "The gate swings open easily and ties shut firmly.",
            "[MADE] The front pallet gate swung half open, rope loops on the left stake, rope hanging from the right stake, empty bin. Made and checked.", img="s08"),
        step("Start the heap", [
            "Lay sticks or twigs about 15cm deep on the bottom. They let air in from underneath.",
            "Add kitchen scraps (peelings, tea bags, coffee grounds) and grass clippings. These are called greens.",
            "Add cardboard, scrunched-up paper, dry leaves or straw. These are called browns.",
            "Aim for about half greens and half browns.",
            "Add one layer of greens, then one of browns, and keep going.",
            "Never add meat, fish, dairy, cooked food or pet mess. They smell and attract rats.",
            "If the heap looks dry, water it.",
        ], "Greens rot fast. Browns keep the heap full of air. You need both.", "There's a layer of sticks on the bottom, with greens and browns going on in layers.",
            "[AI] Inside an open pallet bin, layers visible through the open gate: twigs at the bottom, then a green layer (grass clippings, peelings) and a brown layer (cardboard, leaves). No people."),
        step("Cover it and look after it", [
            "Cover the top with old carpet or a sheet of cardboard. It keeps the heap warm and stops it getting soggy.",
            "Once a month, open the gate and turn the heap with a fork: move the outside to the middle.",
        ] + ([f"When one bay is full, start filling the next bay."] if b > 1 else []) + [
            "It will be ready in 6 to 12 months. It should be dark and crumbly, and smell fresh and earthy.",
            "Use it to fill beds or spread round your plants.",
        ], "Warmth and air make the compost quicker. Turning mixes in oxygen.", "The heap is covered, you've turned it once, and the older compost looks dark and crumbly.",
            "[AI] The finished bin with the front gate open, a gloved hand holding a garden fork turning dark compost, carpet piece lying folded to one side."),
    ]
    joints = [
        {"name": "Pallet to pallet", "text": "Cable ties at the top, middle and bottom of every join. Pull each one tight and snip off the end.", "label": "3 ties per join", "img": None},
        {"name": "Wall to stake", "text": "The stake goes in about 50cm. Tie the wall to it at the top, middle and bottom.", "label": "3 ties per stake", "img": None},
        {"name": "The gate", "text": "Loose rope loops on the left, so it swings. A knot you can undo on the right.", "label": "swing and tie", "img": None},
    ]
    safety = [
        "Wear gloves, so you don't get splinters. Check each pallet for nails.",
        "Only use pallets stamped HT. Never use pallets stamped MB.",
        "Pallets are heavy. Lift with a friend, and lift with your knees, not your back.",
        "Wash your hands after touching compost.",
        "Don't put meat, fish, dairy or cooked food in. They attract rats.",
    ]
    facts_list = [["Size when finished", f"{mm(wide)} x {mm(deep)} x {mm(short)}", "wide x deep x tall, outside"], ["How hard", "Easy. No experience needed", "one or two people"],
                  ["Time", "1 to 2 hours", "plus finding pallets"], ["Cost", "about " + money(sum(raised_bed._cost(m) for m in materials)), "stakes, ties and rope"],
                  ["Pallets", f"{pallets}", "usually free"], ["Compost it holds", f"about {litres} litres", f"{b} {plural(b, 'bay')}"]]
    fields = [
        {"key": "pallet", "label": "Pallet size", "type": "select", "value": short,
         "options": [{"v": 1000, "label": "Standard UK pallet, 1200 x 1000mm"}, {"v": 800, "label": "Euro pallet, 1200 x 800mm"}]},
        {"key": "bays", "label": "How many bays", "type": "select", "value": b,
         "options": [{"v": 1, "label": "1 bay"}, {"v": 2, "label": "2 bays (one to fill, one to rot)"}, {"v": 3, "label": "3 bays"}],
         "help": "Two bays means one fills up while the other one rots down."},
    ]
    return finish({"diag": diag}, steps, tools, joints, safety, facts_list, materials, size, fields, name="Pallet compost bin")


# ---------------------------------------------------------------------------------------------------------------------
# Bean wigwam
# ---------------------------------------------------------------------------------------------------------------------
DEFAULT_WIGWAM = {"canes": 8, "length": 2400, "circle": 1000}
IN_GROUND = 250


def bean_wigwam(params=None):
    p = params or {}
    n = int(near(p.get("canes"), (6, 8, 10), 8))
    Lc = int(near(p.get("length"), (1800, 2100, 2400), 2400))
    D = int(near(p.get("circle"), (800, 1000, 1200), 1000))
    size = {"canes": n, "length": Lc, "circle": D}
    r = D // 2
    gap = round(math.pi * D / n)
    slant = Lc - IN_GROUND
    height = int(math.sqrt(slant ** 2 - r ** 2) // 10 * 10)
    rings = []
    h = 300
    while h <= height - 300:
        rings.append(h)
        h += 400
    ring_m = sum(math.pi * D * (1 - rh / height) * 1.2 for rh in rings) / 1000
    twine_m = math.ceil(ring_m + 3)
    cane_price = {1800: 4.5, 2100: 6.0, 2400: 7.5}[Lc]
    materials = [
        item(f"Bamboo canes, {Lc / 1000:g}m", n, "pack of 10", math.ceil(n / 10), cane_price, f"bamboo canes {Lc / 1000:g}m", GARDEN),
        item("Garden twine", twine_m, "ball of twine", 1, 2.5, "garden twine", GARDEN, note=f"about {twine_m}m needed"),
        item("Climbing bean seeds or young plants", n, "a packet of seeds, or one plant per cane", 1, 2.5, "climbing french bean seeds", GARDEN,
             note="choose climbing or runner beans. Dwarf beans don't need a wigwam"),
        item("Peat-free compost, 50 litres", 1, "bag", 1, 5.5, "peat free compost 50 litre", GARDEN, note="to dig into the soil"),
    ]
    tools = [
        {"name": "A spade", "why": "to dig the compost into the soil"},
        {"name": "A rake", "why": "to level the soil"},
        {"name": "A tape measure", "why": "to measure the circle and space out the canes"},
        {"name": "Two sticks or canes and a piece of string", "why": "to draw the circle on the soil"},
        {"name": "Scissors", "why": "to cut the twine"},
        {"name": "Sticky tape", "why": "to mark how deep each cane goes"},
        {"name": "A step stool", "why": "to reach the tops of the canes. A sturdy chair is fine too"},
    ]
    marks = ", ".join(f"{x / 10:g}cm" for x in rings)
    steps = [
        step("Choose the spot", [
            "Pick a spot that gets sun for most of the day.",
            "Beans like shelter from strong wind. Put it near a fence or hedge if you can.",
            "Put it on the north side of your bed. Then it won't shade your other plants.",
            f"You need a patch about {mm(D + 300)} across.",
        ], "Beans grow tall. In the wrong place, they shade everything else or get blown over.", "The spot is sunny, sheltered, and won't shade other plants.",
            "[AI] A sunny garden bed with a clear round patch of bare soil at the north end, a fence behind and other plants in front. Must NOT show canes."),
        step("Feed the soil", [
            "Beans are hungry plants.",
            f"Dig over a patch about {mm(D + 300)} across.",
            "Spread the compost on top, then dig it in with the spade.",
            "Rake the soil level and smooth.",
        ], "Rich soil gives you far more beans.", "The patch is dug over, with compost mixed in, and raked smooth.",
            "[AI] Gloved hands with a spade digging compost into a round patch of bare garden soil, a bag of compost beside it. Nothing else."),
        step("Mark the circle", [
            "Push one cane into the exact middle of the patch.",
            f"Tie a piece of string to it. Make the string {mm(r)} long, measured from the cane to the other end.",
            "Tie the other end to a second stick.",
            "Pull the string tight and walk all the way round, scratching a circle in the soil with the stick.",
            f"The circle should be {mm(D)} across.",
            "Pull out the middle cane.",
        ], "A neat circle means the canes are spaced evenly, so the wigwam stands straight.", f"There's a clear circle in the soil, {mm(D)} across.",
            "[AI] A gloved hand holding a stick on a taut string tied to a cane in the middle, scratching a circle in bare soil. Must show the cane, the string and the scratched circle."),
        step("Mark where the canes go", [
            f"You will use {n} canes.",
            f"Lay a tape measure along the circle in the soil. It will bend.",
            f"Make a mark every {mm(gap)} all the way round. That gives you {n} marks.",
            "Check the last gap is about the same as the others. If it isn't, move the marks a little.",
        ], "Even gaps mean even support for every bean plant.", f"There are {n} marks, about {mm(gap)} apart.",
            "[AI] A flexible tape measure laid round a scratched circle on bare soil with small stones marking equal spots. Must NOT show canes."),
        step("Push in the canes", [
            f"Put a strip of tape round each cane {mm(IN_GROUND)} from the thick end. It shows you when it's deep enough.",
            "If the soil is dry or hard, water it first.",
            f"Push each cane straight down at a mark, up to the tape. Twist it as you push.",
            "If a cane hits a stone, pull it out and try 2cm to one side.",
            "Lean the tops towards the middle until they all meet.",
            "Don't tie them yet.",
        ], "Canes pushed in deep stay put in the wind.", f"Every cane is in up to the tape, and the tops meet above the middle of the circle.",
            "[AI] A ring of bamboo canes pushed into a soil circle, tops leaning together at the top of the picture, with a tape mark visible low on one cane. A hand pushing one down. Tops not yet tied."),
        step("Tie the tops", [
            "Ask a friend to hold the tops together, or stand on a step stool.",
            "Wrap garden twine round all the canes, about 15cm below the tops. Go round at least 5 times.",
            "Tie a tight knot, then tie another knot on top of it. Pull hard.",
            "Push the wigwam. It shouldn't wobble or slip.",
            "Check the gaps at the bottom are still even.",
        ], "A tight tie at the top is what holds the whole wigwam together.", "The tops are tied tight, and the wigwam doesn't move when you push it.",
            "[MADE] Sample picture: gloved hand wrapping green twine round the tops of the canes. Please confirm this one is right.", img="s06"),
        step("Add the string rings", [
            f"Tie string round the canes at these heights from the ground: {marks}.",
            "Tie the twine to one cane. Take it round the outside of the next cane, and the next, all the way round.",
            "Pull it firm as you go, then tie it off where you started.",
            "Keep each ring level. Use your eye or the tape.",
        ], "The rings give the bean stems something to grip, so they don't slide down.", f"There are {len(rings)} level rings, and every cane has a turn of string on every ring.",
            "[AI] A completed bamboo wigwam on soil with three level green string rings tied round the canes at different heights. Hand tying the lowest ring. No plants."),
        step("Plant the beans", [
            "Wait until all frost is gone. In most of the UK, that's late May.",
            "At the foot of each cane, push in 2 bean seeds, 5cm deep and 5cm from the cane.",
            "Or plant one young plant at the foot of each cane.",
            "Water well.",
            "When seedlings are 10cm tall, pull out the weaker one at each cane.",
        ], "Planting too early means frost kills the beans.", f"There's a bean seedling at the foot of each of the {n} canes.",
            "[AI] Close-up of a bean seedling at the foot of a bamboo cane in soil, a gloved hand pushing a second seed in beside it. Wigwam canes behind. No faces."),
        step("Look after your beans", [
            "Help the first shoots find the cane. Loop them loosely round it. Beans twist anticlockwise when you look from above.",
            "Water well in dry weather, especially when flowers appear.",
            "Pick beans often, every 2 or 3 days. The more you pick, the more you get.",
            "When a plant reaches the top, pinch off the tip.",
            "At the end of the season, cut the plants off at the soil and leave the roots in the ground. They feed the soil.",
        ], "Regular picking makes the plant keep flowering.", "The beans are climbing, and you're picking them every few days.",
            "[AI] A full leafy bean wigwam in summer with red flowers and green bean pods hanging, a gloved hand picking a pod. Sunny garden."),
    ]
    joints = [
        {"name": "Canes in the ground", "text": f"Push each cane {mm(IN_GROUND)} deep, straight down, and lean the tops to the middle.", "label": f"{mm(IN_GROUND)} deep", "img": None},
        {"name": "The tie at the top", "text": "Wrap the twine round at least 5 times, then tie a knot and another knot on top.", "label": "5 turns, double knot", "img": None},
        {"name": "String rings", "text": "Take the twine round the outside of every cane. Pull it firm and tie it off.", "label": f"{len(rings)} rings", "img": None},
    ]
    safety = [
        "Canes have sharp ends. Put a cane top (or an old bottle top) on any that stick out at eye level.",
        "Never lean over a cane, or walk towards one while looking up.",
        "Runner beans and French beans: cook them before eating. Never eat them raw.",
        "Wash your hands after handling soil and compost.",
    ]
    facts_list = [["Size when finished", f"{mm(D)} across, {mm(height)} tall", "at the base, and to the top tie"], ["How hard", "Easy. No experience needed", "one pair of hands, one helper for the top"],
                  ["Time", "30 to 45 minutes", "plus planting"], ["Cost", "about " + money(sum(raised_bed._cost(m) for m in materials)), "canes, twine, compost, seeds"],
                  ["Canes", f"{n} canes", f"{Lc / 1000:g}m long"], ["Bean plants", f"{n} plants", "one at the foot of each cane"]]
    fields = [
        {"key": "canes", "label": "Number of canes", "type": "select", "value": n, "options": [{"v": 6, "label": "6 canes (small)"}, {"v": 8, "label": "8 canes"}, {"v": 10, "label": "10 canes (big)"}]},
        {"key": "length", "label": "Cane length", "type": "select", "value": Lc, "options": [{"v": 1800, "label": "1.8m"}, {"v": 2100, "label": "2.1m"}, {"v": 2400, "label": "2.4m"}]},
        {"key": "circle", "label": "Width of the circle", "type": "select", "value": D, "options": [{"v": 800, "label": "80cm"}, {"v": 1000, "label": "1m"}, {"v": 1200, "label": "1.2m"}]},
    ]
    notes = ["Beans don't like wet feet. If your soil is heavy clay, dig in a bit more compost."]
    return finish({}, steps, tools, joints, safety, facts_list, materials, size, fields, notes, name="Bean wigwam")


# ---------------------------------------------------------------------------------------------------------------------
# Tomato canes and strings
# ---------------------------------------------------------------------------------------------------------------------
DEFAULT_TOMATO = {"plants": 4, "length": 1800, "gap": 500}
TOMATO_DEPTH = 300


def tomato_stakes(params=None):
    p = params or {}
    n = int(between(p.get("plants"), 1, 12, 4))
    Lc = int(near(p.get("length"), (1500, 1800, 2100), 1800))
    gap = int(near(p.get("gap"), (450, 500, 600), 500))
    size = {"plants": n, "length": Lc, "gap": gap}
    row = (n - 1) * gap
    height = Lc - TOMATO_DEPTH
    top_line_m = math.ceil((row + 1000) / 1000)
    tie_m = math.ceil(n * 2)
    cane_price = {1500: 3.5, 1800: 4.5, 2100: 6.0}[Lc]
    materials = [
        item(f"Bamboo canes, {Lc / 1000:g}m", n, "pack of 10", math.ceil(n / 10), cane_price, f"bamboo canes {Lc / 1000:g}m", GARDEN),
        item("Soft plant ties", tie_m, "roll of 10m", math.ceil(tie_m / 10), 3.0, "soft garden plant tie roll", GARDEN, note="a plant needs about 2m over the summer"),
        item("Garden twine", 1, "ball of twine", 1, 2.5, "garden twine", GARDEN),
        item("Tomato plants", n, "each", n, 2.5, "tomato plants cordon", GARDEN, optional=True, note="or grow your own from seed"),
        item("Tomato feed", 1, "bottle", 1, 4.5, "tomato feed", GARDEN, optional=True, note="to feed them once the flowers open"),
    ]
    tools = [
        {"name": "A tape measure", "why": "to space the plants evenly"},
        {"name": "Two pegs or sticks and string", "why": "to mark a straight row"},
        {"name": "Sticky tape", "why": "to mark how deep each cane goes"},
        {"name": "A trowel", "why": "to dig the planting holes"},
        {"name": "Scissors", "why": "to cut the ties and twine"},
    ]
    steps = [
        step("Choose the spot", [
            "Tomatoes need as much sun as you can give them. Aim for 6 to 8 hours a day.",
            "Choose a spot sheltered from strong wind.",
            "If you can, run the row from north to south. Then every plant gets sun.",
            f"You need a strip about {mm(row + 600)} long for your {n} {plural(n, 'plant')}.",
        ], "Tomatoes grown in shade give few fruit that don't ripen.", "The spot is sunny and sheltered, with room for the row.",
            "[AI] A sunny bed against a south-facing fence with an empty strip of bare soil ready for a row of plants, sunshine and long shadows. No canes, no plants."),
        step("Mark the row", [
            f"Knock a peg in at each end of the row, {mm(row)} apart.",
            "Pull a piece of string tight between the pegs.",
            f"Mark a spot along the string every {mm(gap)}. That gives you {n} {plural(n, 'spot')}.",
            "Use a stick or a small stone to mark each spot.",
        ], "Even spacing gives every plant the same light and air.", f"A straight string line, with {n} marked spots {mm(gap)} apart.",
            "[AI] A taut string between two pegs on bare soil with small stones marking equal spots along it, tape measure alongside. No canes yet."),
        step("Push in the canes", [
            "Do this BEFORE planting, so you don't stab the roots later.",
            f"Put a strip of tape round each cane {mm(TOMATO_DEPTH)} from the thick end.",
            "Push a cane in about 5cm to one side of each marked spot. Push it in up to the tape.",
            f"Each cane should stand {mm(height)} above the ground, straight up.",
            "If a cane hits a stone, pull it out and try 2cm to one side.",
            "Give each cane a push to check it's firm.",
        ], "Deep canes won't fall over when the plants are heavy with fruit.", f"{n} firm, upright canes, each {mm(height)} above the ground.",
            "[AI] A row of straight bamboo canes pushed into bare soil at equal spacing beside a string line, one with a tape mark low down. A gloved hand pushing the nearest one."),
        step("Strengthen the row" if n >= 4 else "Check the canes", (
            [f"Cut a length of twine about {top_line_m}m long.",
             "Tie one end to the top of the first cane. Tie it with a double knot.",
             "Pull it tight along the tops of all the canes. Tie it to each cane with a wrap round and a knot.",
             "Tie it off on the last cane.",
             "Push the row: it should hardly move."] if n >= 4 else
            ["Push each cane. If it wobbles, push it in deeper.",
             "If your canes are close together, tie them together at the top with twine.",
             "The canes should not lean."]),
            "A line along the tops stops the row blowing over in a strong wind.", "The canes are firm and don't wobble in the wind." if n < 4 else "The line is tight, tied to every cane, and the row doesn't wobble.",
            "[AI] The top end of a row of canes with a taut twine line tied to each cane top, close-up of a hand tying a knot. No plants."),
        step("Plant the tomatoes", [
            "Wait until all frost is gone. In most of the UK, that's mid-May to early June.",
            "Dig a hole at each marked spot, as deep as the pot plus a bit more.",
            "Take the plant out of its pot. Pull off the lowest leaves.",
            "Plant it deep: bury the stem up to the first leaves. Roots will grow from the buried stem.",
            "Make sure each plant is about 5cm from its cane.",
            "Water each one well.",
        ], "Roots grow from the buried stem, which gives a stronger plant.", f"{n} {plural(n, 'plant')} in the ground, each about 5cm from its cane and watered.",
            "[AI] A gloved hand planting a tomato seedling deep in a hole in soil beside a cane, lower stem buried up to the first leaves. No faces."),
        step("Tie each plant to its cane", [
            "Use a piece of soft tie about 30cm long.",
            "Make the first tie just under the first flower cluster.",
            "Take the tie round the cane. Cross it over, in a figure of eight.",
            "Take it round the stem and tie a loose knot. Leave room for the stem to get thicker.",
            "A tie that is too tight will cut into the stem.",
        ], "The figure of eight holds the stem away from the cane, so it can't rub.", "Each plant is tied loosely, with a figure of eight, and the knot is not tight.",
            "[MADE] Sample picture: hand making a loose figure-of-eight tie between a cane and a tomato stem. Please confirm this one is right.", img="s06"),
        step("Pinch out the side shoots", [
            "Tall (cordon) tomatoes need this. Bush and trailing tomatoes don't.",
            "Look for small shoots growing in the angle between the main stem and a leaf branch. They are called side shoots.",
            "Pinch each one off with your finger and thumb, while it is small (under 5cm).",
            "Leave the flower clusters alone.",
            "Do it once a week.",
        ], "Side shoots take energy from the fruit. Removing them gives bigger, earlier tomatoes.", "No side shoots bigger than 5cm are left on the main stem.",
            "[AI] Close-up of a gloved thumb and finger pinching a small side shoot out between the main stem and a leaf branch of a tomato plant, a cane behind. No faces."),
        step("Keep them going", [
            "Every 2 weeks, add a new tie about 25cm higher up as the plant grows.",
            "Water every day or two. Water the soil, not the leaves.",
            "When the flowers open, feed once a week with tomato feed.",
            "In early August, or when a plant has 4 or 5 flower clusters, pinch off the top of the main stem. The fruit will ripen faster.",
            "Pick tomatoes when they are fully red.",
        ], "Regular water stops the fruit splitting. Feed gives more tomatoes.", "The plants are tied every 2 weeks, watered, and fed weekly.",
            "[AI] A tomato cordon in summer tied up a tall cane with red and green tomatoes on trusses, a gloved hand holding a watering can spout to the base. Sunny."),
    ]
    joints = [
        {"name": "Figure-of-eight tie", "text": "Round the cane, cross over, round the stem. Tie loosely. The stem will get thicker.", "label": "loose, not tight", "img": None},
        {"name": "Cane in the ground", "text": f"Push each cane {mm(TOMATO_DEPTH)} deep, 5cm from the plant.", "label": f"{mm(TOMATO_DEPTH)} deep", "img": None},
        {"name": "The line on top", "text": "A line of twine along the tops, tied to every cane, keeps the row steady.", "label": "tied to each cane", "img": None},
    ]
    safety = [
        "Canes have sharp ends. Put a cane top (or an old bottle top) on any that stick out at eye level.",
        "Tomato leaves can irritate bare skin. Wear gloves if you have sensitive skin.",
        "Wash your hands after handling plants and feed.",
        "Keep tomato feed away from children and pets.",
    ]
    facts_list = [["Size when finished", f"{mm(row + 600)} long, {mm(height)} tall", "a row of canes"], ["How hard", "Easy. No experience needed", "you can do it on your own"],
                  ["Time", "30 to 45 minutes", "plus planting"], ["Cost", "about " + money(sum(raised_bed._cost(m) for m in materials)), "canes, ties and twine"],
                  ["Canes", f"{n} {plural(n, 'cane')}", f"{Lc / 1000:g}m long"], ["Tomato plants", f"{n} {plural(n, 'plant')}", f"{mm(gap)} apart"]]
    fields = [
        {"key": "plants", "label": "How many plants", "type": "number", "unit": "", "min": 1, "max": 12, "step": 1, "value": n},
        {"key": "length", "label": "Cane length", "type": "select", "value": Lc, "options": [{"v": 1500, "label": "1.5m"}, {"v": 1800, "label": "1.8m"}, {"v": 2100, "label": "2.1m"}]},
        {"key": "gap", "label": "Space between plants", "type": "select", "value": gap, "options": [{"v": 450, "label": "45cm (close)"}, {"v": 500, "label": "50cm"}, {"v": 600, "label": "60cm (roomy)"}]},
    ]
    notes = ["Only tall (cordon) tomatoes need canes. Bush and trailing types don't."]
    return finish({}, steps, tools, joints, safety, facts_list, materials, size, fields, notes, name="Tomato canes and strings")


# ---------------------------------------------------------------------------------------------------------------------
# Hoop tunnel
# ---------------------------------------------------------------------------------------------------------------------
DEFAULT_TUNNEL = {"length": 2400, "width": 1200, "shape": "std", "cover": "fleece"}
SHAPES = {"low": 0.4, "std": 0.5, "tall": 0.65}
COVERS = {
    "fleece": ("Fleece", 0.7, "horticultural fleece", "keeps the frost off and speeds up growth"),
    "mesh": ("Insect mesh", 1.4, "insect mesh garden", "keeps out carrot fly, flea beetle and butterflies"),
    "netting": ("Bird netting", 1.0, "bird netting garden", "keeps out pigeons and other birds"),
}
CANE_ABOVE, CANE_BELOW = 300, 600


def arc(width, height):
    """Length of a curved hoop that spans `width` and rises `height` (mm)."""
    R = (width ** 2 / 4 + height ** 2) / (2 * height)
    a = math.asin(min(1.0, width / (2 * R)))
    theta = 2 * a if height <= R else 2 * math.pi - 2 * a
    return R * theta


def hoop_tunnel(params=None):
    p = params or {}
    L = int(between(p.get("length"), 1200, 3600, 2400, 100))
    W = int(between(p.get("width"), 600, 1200, 1200, 50))
    shape = p.get("shape") if p.get("shape") in SHAPES else "std"
    cover = p.get("cover") if p.get("cover") in COVERS else "fleece"
    size = {"length": L, "width": W, "shape": shape, "cover": cover}
    height = int(round(W * SHAPES[shape] / 10) * 10)
    hoops = math.ceil((L - 300) / 1000) + 1
    spacing = round((L - 300) / (hoops - 1))
    pipe = int(math.ceil(arc(W, height) / 10) * 10)
    cover_w, cover_l = pipe + 600, L + 600
    area = cover_w * cover_l / 1e6
    cname, cprice, csearch, cwhat = COVERS[cover]
    pegs = math.ceil(cover_l / 500) * 2 + 4
    clips = hoops * 2
    positions = [150 + i * spacing for i in range(hoops)]
    pos_text = ", ".join(f"{x / 10:g}cm" for x in positions)
    pipe_m = math.ceil(hoops * pipe / 1000)
    materials = [
        item("Blue 20mm water pipe", pipe_m, "per metre", pipe_m, 1.2, "20mm mdpe water pipe per metre", DIY, note=f"cut into {hoops} hoops of {mm(pipe)}"),
        item("Bamboo canes, 90cm", hoops * 2, "pack of 10", math.ceil(hoops * 2 / 10), 4.0, "bamboo canes 90cm", GARDEN, note="2 for each hoop"),
        item(f"{cname}, about {cover_w / 1000:.1f}m x {cover_l / 1000:.1f}m", 1, f"{area:.1f} square metres", 1, round(area * cprice, 2), csearch, GARDEN, note="buy a roll or piece at least this big"),
        item("Cover clips or clothes pegs", clips, "pack of 10", math.ceil(clips / 10), 4.0, "garden hoop clips 20mm", GARDEN),
        item("Soil pegs", pegs, "pack of 10", math.ceil(pegs / 10), 3.5, "garden ground pegs", GARDEN, note="or use bricks or stones"),
        item("Garden twine", 1, "ball of twine", 1, 2.5, "garden twine", GARDEN),
    ]
    tools = [
        {"name": "A hacksaw", "why": "to cut the pipe. A fine-toothed one is best"},
        {"name": "Sandpaper", "why": "to smooth the cut ends, so they don't tear the cover"},
        {"name": "A tape measure and pencil", "why": "to measure and mark"},
        {"name": "A mallet or hammer", "why": "to push in canes in hard ground"},
        {"name": "Sticky tape", "why": "to mark how deep each cane goes"},
        {"name": "Scissors", "why": "to cut the twine and the cover"},
        {"name": "A friend to help", "why": "putting the cover on is much easier with two"},
    ]
    steps = [
        step("Choose your cover", [
            f"You chose {cname.lower()}. It {cwhat}.",
            "Fleece keeps frost off and speeds up growth.",
            "Insect mesh keeps out carrot fly, flea beetle and butterflies. Rain still gets through.",
            "Bird netting keeps out pigeons.",
            "You can change your choice in 'Make it your size'. The shopping list changes with it.",
        ], "Each cover does a different job. The right one stops the problem you've actually got.", f"You know what the {cname.lower()} is for.",
            "[DIAGRAM] Three simple labelled swatches: fleece, mesh, netting, each with a one-line job. Drawn by us, no AI."),
        step("Cut the pipe", [
            f"You need {hoops} hoops, each {mm(pipe)} long.",
            "Mark each cut with a pencil. Wrap tape round the pipe at the mark, so the saw doesn't slip.",
            "Saw straight through the pipe with the hacksaw.",
            "Rub the cut ends with sandpaper until they are smooth. A sharp end will rip the cover.",
            f"Cut all {hoops}. Lay them side by side to check they are the same length.",
        ], "Matching hoops make a tunnel with an even shape, so the cover sits flat.", f"{hoops} pieces of pipe, each {mm(pipe)}, with smooth ends.",
            "[AI] Close-up of a gloved hand sawing blue plastic pipe on a workbench with a hacksaw, tape marked round the cut and pencil mark. Several cut pipes lying beside it."),
        step("Mark where the hoops go", [
            f"Stand at one end of your bed. Your bed is {mm(L)} long and {mm(W)} wide.",
            f"Along the left edge, mark spots at {pos_text} from the end.",
            "Mark the same spots along the right edge, exactly opposite.",
            f"Check with the tape: each pair of spots should be {mm(W)} apart.",
            f"You will have {hoops * 2} marks.",
        ], "Opposite spots make hoops stand straight, not leaning.", f"{hoops * 2} marks in pairs, each pair {mm(W)} apart.",
            "[DIAGRAM] Top-down plan of the bed with the hoop positions marked, dimensioned from the chosen length and width. Drawn by us from the size numbers, no AI."),
        step("Push in the canes", [
            f"Put tape round each cane {mm(CANE_BELOW)} from one end.",
            f"Push a cane in at every mark, up to the tape. {mm(CANE_ABOVE)} will stick out.",
            "If the soil is hard, make a starter hole with a screwdriver, or water the soil first.",
            "Check each cane stands straight up.",
            "Check each pair is the same height.",
        ], "These canes hold the hoops. Deep canes stop the tunnel blowing away.", f"{hoops * 2} firm canes, each sticking out {mm(CANE_ABOVE)}.",
            "[AI] A row of canes pushed in either side of a timber raised bed or soil bed at equal spacing, tape mark visible on one cane, hand pushing one down. No hoops yet."),
        step("Fit the hoops", [
            "Slide one end of a pipe over a cane, down to the soil.",
            "Bend the pipe slowly into an arch.",
            "Slide the other end over the cane opposite.",
            "Bend it gently. Forcing the pipe makes it kink.",
            f"Check the top of the hoop is about {mm(height)} above the soil.",
            f"Do the same for all {hoops} hoops.",
        ], "A smooth arch gives a strong tunnel. Wind and rain slide off.", f"All {hoops} hoops stand upright and are the same height.",
            "[AI] A blue pipe hoop being bent over a bed and slid onto a cane on the far side, two or three hoops already in place, evenly spaced. Hands on the pipe."),
        step("Tie a string along the top", [
            "Cut a length of twine as long as the tunnel, plus 1m.",
            "Tie one end to the top of the first hoop with a double knot.",
            "Run the twine along the top of every hoop. Tie it to each hoop with a wrap round and a knot.",
            "Tie it off on the last hoop. Pull it tight.",
            "Stand at the end and look along the tunnel. Every hoop should line up behind the last.",
        ], "The string stops the hoops leaning and keeps them evenly spaced.", "The string is tight and tied to every hoop, and the hoops line up.",
            "[AI] The row of hoops seen from the end, twine along the tops tied to each hoop, a hand tying one. No cover."),
        step("Put the cover on", [
            "Choose a calm day. Wind lifts the cover.",
            "Ask a friend to help. Stand one at each side.",
            "Unroll the cover over the hoops.",
            "Leave about 30cm spare on each side and each end.",
            "Pull the cover gently until it is smooth. Don't pull it drum tight, or it may rip in the wind.",
        ], "A smooth cover sheds wind and rain.", f"The cover is over all the hoops, with about 30cm spare all round.",
            "[MADE] Sample picture: two hands pulling a fine white cover over the hoops of a hoop tunnel. Please confirm this one is right.", img="s07"),
        step("Fix the edges", [
            "Along each side, push a soil peg through the cover every 50cm. Or lay bricks or stones on the spare edge.",
            f"You need about {pegs} pegs.",
            "At each end, gather the cover together like a sweet wrapper.",
            "Twist it, then tie it with twine to a peg or a cane.",
            "Push the cover. It should not lift or flap.",
        ], "Fixing the edges stops wind getting underneath and lifting the whole cover.", "Every edge is pegged or weighed down, with no gaps and nothing flapping.",
            "[AI] The edge of a covered hoop tunnel with a gloved hand pushing a soil peg through the fine cover into soil, and a brick lying on the spare cover edge. Close-up."),
        step("Clip it to the hoops", [
            f"Clip the cover to each hoop with a clip or a clothes peg, one on each side, about halfway up. That's {clips} clips.",
            "Don't pinch too hard. You may tear the cover.",
            "Check the cover is not touching the plants. It is better if there's space.",
        ], "Clips keep the cover from sagging onto the plants and slipping off.", f"There are {clips} clips in place, and the cover doesn't sag.",
            "[AI] A clip pinching the cover to the pipe hoop, close-up, with the hoop curving up behind. Gloved hand."),
        step("Use your tunnel", [
            "Rain goes through fleece, mesh and netting, so the plants still get watered.",
            "On warm days, lift one side of the cover to let air in. A tunnel can get too hot.",
            "Open the sides when the plants are in flower, so bees can get in.",
            "Check inside every week for slugs and weeds.",
            "After winter, shake the cover clean and store it dry. It will last for years.",
        ], "Fresh air stops a tunnel overheating and lets bees in to pollinate the flowers.", "You know when to open and close the tunnel.",
            "[AI] The finished hoop tunnel over a vegetable bed with healthy plants visible through the cover, one side lifted to show them, in a sunny garden. No people."),
    ]
    joints = [
        {"name": "Hoop on a cane", "text": f"Slide the pipe over the cane down to the soil. {mm(CANE_ABOVE)} of cane sticks out.", "label": f"{mm(CANE_BELOW)} in the ground", "img": None},
        {"name": "String along the top", "text": "A wrap round each hoop and a knot, pulled tight, keeps them lined up.", "label": "tied to every hoop", "img": None},
        {"name": "Edges", "text": "A peg through the cover every 50cm, or a brick on the spare edge. Gather the ends like a sweet wrapper.", "label": "peg every 50cm", "img": None},
    ]
    safety = [
        "Sand the ends of the cut pipe so they are not sharp.",
        "Canes have sharp ends. Put a cane top (or an old bottle top) on any that stick out at eye level.",
        "Don't leave a closed tunnel in hot sun. It can cook the plants.",
        "Wear gloves when sawing and hammering.",
    ]
    facts_list = [["Size when finished", f"{mm(L)} x {mm(W)} x {mm(height)}", "long x wide x tall"], ["How hard", "Easy. No experience needed", "two people help with the cover"],
                  ["Time", "1 to 2 hours", "plus a calm day for the cover"], ["Cost", "about " + money(round(sum(raised_bed._cost(m) for m in materials), 2)), "pipe, canes and cover"],
                  ["Hoops", f"{hoops} hoops", f"{mm(pipe)} of pipe each"], ["Cover", f"{cover_w / 1000:.1f}m x {cover_l / 1000:.1f}m", cname.lower()]]
    fields = [
        {"key": "length", "label": "Bed length", "type": "number", "unit": "mm", "min": 1200, "max": 3600, "step": 100, "value": L},
        {"key": "width", "label": "Bed width", "type": "number", "unit": "mm", "min": 600, "max": 1200, "step": 50, "value": W},
        {"key": "shape", "label": "How tall", "type": "select", "value": shape,
         "options": [{"v": k, "label": f"{name} - {mm(round(W * f / 10) * 10)}"} for k, f, name in (("low", 0.4, "Low"), ("std", 0.5, "Medium"), ("tall", 0.65, "Tall"))]},
        {"key": "cover", "label": "Cover", "type": "select", "value": cover, "options": [{"v": k, "label": v[0]} for k, v in COVERS.items()]},
    ]
    cuts = [
        {"id": "A", "name": "Pipe hoop", "what": "20mm blue pipe", "qty": hoops, "size_text": mm(pipe), "note": "curved over the bed. Cut them all the same length"},
        {"id": "B", "name": "Cane", "what": "90cm bamboo cane", "qty": hoops * 2, "size_text": "90cm", "note": f"{mm(CANE_BELOW)} goes in the ground, {mm(CANE_ABOVE)} sticks out"},
        {"id": "C", "name": "Cover", "what": cname.lower(), "qty": 1, "size_text": f"{mm(cover_w)} x {mm(cover_l)}", "note": "30cm spare on each side and end"},
    ]
    return finish({}, steps, tools, joints, safety, facts_list, materials, size, fields, notes=[], cuts=cuts, name="Hoop tunnel")


GUIDES = {
    "raised_bed": (raised_bed.build, {"length": 2400, "width": 1200, "height": 300, "stock": 2400}),
    "compost_bin": (compost_bin, DEFAULT_BIN),
    "bean_wigwam": (bean_wigwam, DEFAULT_WIGWAM),
    "tomato_stakes": (tomato_stakes, DEFAULT_TOMATO),
    "hoop_tunnel": (hoop_tunnel, DEFAULT_TUNNEL),
}


def parse(gid, query):
    """The choices from a query string: numbers where the default is a number, text where it's text."""
    _, default = GUIDES[gid]
    out = {}
    for k, dv in default.items():
        v = query.get(k)
        if v is None:
            continue
        out[k] = v if isinstance(dv, str) else (int(v) if str(v).lstrip("-").isdigit() else dv)
    return out


# Steps that are clear in words alone: no picture is made for them (to keep the picture count, and the cost, down).
WORDS_ONLY = {
    "compost_bin": {1, 5, 7, 10},
    "bean_wigwam": {1, 2, 4, 9},
    "tomato_stakes": {1, 2, 8},
    "hoop_tunnel": {4, 6, 10},
}


from . import more_builds  # noqa: E402  (it uses the helpers above)

GUIDES.update(more_builds.GUIDES)


def make(gid, params=None):
    fn, _ = GUIDES[gid]
    g = fn(params or {})
    if gid == "raised_bed":  # exact drawings in place of pictures that showed the posts in the wrong place
        z = g["size"]
        for n, drawing in more_builds.bed_plans(z["length"], z["width"], z["height"], g["mid_posts"]).items():
            g["steps"][n - 1].update(img=None, svg=drawing)
    if gid == "hoop_tunnel":  # two flat drawings from the size numbers
        L, W = g["size"]["length"], g["size"]["width"]
        n = len(g["cuts"]) and g["cuts"][0]["qty"]
        along = [150 + round(i * (L - 300) / (n - 1)) for i in range(n)]
        g["steps"][0]["svg"] = more_builds.cover_chart()
        g["steps"][2]["svg"] = more_builds.plan_box(L, W, along, [0, W], "Where the hoops go, seen from above",
                                                    note="from one end: " + ", ".join(f"{x / 10:g}cm" for x in along), pairs_only=True)
    for i, st in enumerate(g["steps"], 1):  # a made picture named for its step number is picked up automatically
        if not st["img"] and not st.get("svg") and (STATIC / gid / f"s{i:02d}.jpg").exists():
            st["img"] = f"s{i:02d}"
            st["spec"] = "[MADE] " + st["spec"].split("] ", 1)[-1]
    for i in WORDS_ONLY.get(gid, ()):
        st = g["steps"][i - 1]
        if st["spec"].startswith("[AI]"):
            st["spec"] = "[TEXT] Words only, no picture. " + st["spec"][5:].strip()
    return g
