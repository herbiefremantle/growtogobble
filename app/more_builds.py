"""The other five Build It guides in the same size-aware format: pea netting frame, broad bean string support, bottle cloches,
cold frame and water butt. Plus the simple diagrams drawn from the size numbers (no picture credits, always to size).
"""
import math

from .sized_builds import DIY, GARDEN, between, finish, item, mm, money, near, step
from . import raised_bed


def _cost_text(materials):
    total = round(sum(raised_bed._cost(m) for m in materials), 2)
    return "about " + money(total) if total else "free"


# ---------------------------------------------------------------------------------------------------------------------
# Diagrams: plain flat drawings, seen from above
# ---------------------------------------------------------------------------------------------------------------------
def _svg(inner, label):
    return (f'<svg class="plan" viewBox="0 0 400 220" role="img" aria-label="{label}" fill="none" stroke="currentColor" '
            f'stroke-width="2" font-size="14" font-family="inherit">{inner}</svg>')


def _text(x, y, words, anchor="middle"):
    return f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{anchor}" fill="currentColor" stroke="none">{words}</text>'


def plan_row(length, positions, label):
    """A straight row with a dot at each cane, and how far each is from the left end."""
    x = lambda v: 30 + 340 * v / length
    out = f'<path d="M30 110H370" stroke-dasharray="6 6"/>'
    for i, p in enumerate(positions):
        out += f'<circle cx="{x(p):.0f}" cy="110" r="7" fill="currentColor"/>'
        out += _text(x(p), 90 if i % 2 == 0 else 142, f"{p / 10:g}cm")
    out += '<path d="M30 180H370M30 172V188M370 172V188"/>' + _text(200, 205, f"{mm(length)} row")
    return _svg(out, label)


def plan_box(length, width, along, across, label, note="", pairs_only=False):
    """A rectangle seen from above with a dot at each cane position."""
    scale = min(300 / length, 130 / width)
    w, h = length * scale, width * scale
    left, top = 200 - w / 2, 95 - h / 2
    out = f'<rect x="{left:.0f}" y="{top:.0f}" width="{w:.0f}" height="{h:.0f}" stroke-dasharray="6 6"/>'
    for p in along:
        for q in (across if not pairs_only else (0, width)):
            if pairs_only or p in (along[0], along[-1]) or q in (across[0], across[-1]):
                out += f'<circle cx="{left + p * scale:.0f}" cy="{top + q * scale:.0f}" r="7" fill="currentColor"/>'
    out += _text(200, top + h + 30, f"{mm(length)} long")
    out += _text(left - 10, 100, mm(width), "end")
    if note:
        out += _text(200, 210, note)
    return _svg(out, label)


def cover_chart():
    rows = (("Fleece", "keeps frost off", "1 6"), ("Insect mesh", "keeps insects out", "4 4"), ("Netting", "keeps birds out", "14 4"))
    out = ""
    for i, (name, job, dash) in enumerate(rows):
        y = 20 + i * 68
        out += f'<rect x="20" y="{y}" width="90" height="50"/>'
        out += "".join(f'<path d="M20 {y + k}H110" stroke-dasharray="{dash}"/>' for k in (12, 25, 38))
        out += _text(130, y + 22, name, "start") + _text(130, y + 42, job, "start")
    return _svg(out, "Fleece keeps frost off, insect mesh keeps insects out, netting keeps birds out")


# ---------------------------------------------------------------------------------------------------------------------
# Pea netting frame
# ---------------------------------------------------------------------------------------------------------------------
DEFAULT_PEA = {"length": 3000, "height": 1500}
CANE_IN = 300


def pea_frame(params=None):
    p = params or {}
    L = int(between(p.get("length"), 1000, 5000, 3000, 500))
    H = int(near(p.get("height"), (1200, 1500), 1500))  # how tall the netting stands
    cane = H + CANE_IN
    uprights = math.ceil(L / 1000) + 1
    gap = L / (uprights - 1)
    positions = [round(i * gap) for i in range(uprights)]
    top_canes = math.ceil(L / (cane - 200))
    canes = uprights + top_canes
    cane_buy = cane
    ties = uprights * 3 + 6
    materials = [
        item(f"Bamboo canes, {mm(cane_buy)}", canes, "pack of 10", math.ceil(canes / 10), 6.0, f"bamboo canes {mm(cane_buy)}", GARDEN,
             note=f"{uprights} upright, {top_canes} along the top"),
        item(f"Pea and bean netting, {mm(max(2000, H))} wide", 1, f"at least {mm(L)} long", 1, 5.0, "pea and bean netting", GARDEN),
        item("Garden twine", 1, "ball of twine", 1, 3.0, "garden twine", GARDEN, note="or cable ties"),
        item("Pea seeds or young plants", 1, "packet", 1, 2.5, "pea seeds", GARDEN, optional=True),
    ]
    tools = [{"name": "A tape measure", "why": "to space the canes"}, {"name": "Scissors", "why": "to cut the twine and netting"},
             {"name": "Sticky tape", "why": "to mark how deep each cane goes"}, {"name": "A pair of gloves", "why": "cane ends can be sharp"}]
    pos = ", ".join(f"{x / 10:g}cm" for x in positions)
    steps = [
        step("Choose the spot", ["Pick a sunny spot with soil that does not stay puddled.",
                                 f"You need a straight strip {mm(L)} long, with 50cm clear on both sides.",
                                 "Run the row north to south if you can, so both sides get sun."],
             "Peas need sun and you need room to reach both sides to pick.", "You have a clear sunny strip with room on both sides.",
             "[AI] A clear sunny strip of weeded soil in a garden, nothing built."),
        step("Mark where the canes go", ["Stretch a length of twine along the middle of the strip and peg down each end.",
                                         f"Measure from one end and push a small stick in at {pos}.",
                                         f"That is {uprights} marks, {mm(round(gap))} apart."],
             "Evenly spaced canes keep the net straight and stop it sagging.", f"There are {uprights} marks in a straight line.",
             "[DIAGRAM] Plan of the row."),
        step("Push in the upright canes", [f"Put a band of tape {mm(CANE_IN)} from the thick end of each cane.",
                                           "Push one cane in at each mark, straight down, as far as the tape.",
                                           "If the soil is hard, water it first."],
             "Deep canes stay upright when the peas are heavy and the wind blows.", f"Each cane stands firm with {mm(H)} showing.",
             "[AI] A gloved hand pushing an upright cane into soil beside a twine line, tape band visible, two canes already upright."),
        step("Tie canes along the top", ["Lay a cane along the tops of the uprights.",
                                         "Where it crosses an upright, wrap twine round both canes 3 times each way, then knot it.",
                                         f"Use {top_canes} {'cane' if top_canes == 1 else 'canes'}, overlapping by 20cm where they meet."],
             "The top bar holds the net up and locks the uprights together.", "The top bar is level and does not slide.",
             "[AI] Close-up of gloved hands tying a horizontal cane to the top of an upright cane with green twine."),
        step("Hang the netting", ["Unroll the netting along one side of the canes.",
                                  "Tie its top edge to the top bar every 30cm.",
                                  "Pull it tight along the row, then tie it to each upright in the middle and near the soil.",
                                  "Cut off any spare."],
             "A tight net is easy to climb, and birds do not get tangled in it.", "The net is flat and tight with no loose folds.",
             "[AI] A gloved hand tying green pea netting to an upright cane, the net tight across several canes."),
        step("Sow or plant the peas", ["Sow seeds 5cm deep and 5cm apart, in a line each side of the net, about 10cm from it.",
                                       "Planting young plants instead? Put one every 10cm.",
                                       "Water along both rows.",
                                       "Cover with netting or twigs if pigeons visit."],
             "A line on each side gives twice the peas from the same frame.", "Both sides are sown or planted and watered.",
             "[AI] A gloved hand setting a small pea plant into soil at the foot of a netted cane frame."),
        step("Help them climb", ["When the peas have curly tendrils, lean each plant gently on to the net.",
                                 "After that they climb on their own.",
                                 "Pick the pods often, from the bottom up."],
             "Peas that find the net early stay off the wet ground. Picking often makes more pods.", "Every plant is holding the net.",
             "[TEXT] Words only."),
    ]
    steps[1]["svg"] = plan_row(L, positions, f"Canes every {mm(round(gap))} along a {mm(L)} row")
    joints = [{"name": "Crossed canes", "text": "Wrap the twine 3 times one way and 3 times the other, then knot.", "label": "wrap both ways", "img": None}]
    safety = ["Canes can poke eyes. Put a cane topper or an old bottle cork on each one.", "Keep the netting tight so wildlife does not get caught."]
    facts = [["Size when finished", f"{mm(L)} long x {mm(H)} tall", ""], ["How hard", "Easy. No experience needed", ""], ["Time", "30 to 45 minutes", ""],
             ["Cost", _cost_text(materials), "canes, net and twine"], ["Canes", f"{canes} canes", f"{uprights} upright"], ["Spacing", mm(round(gap)), "between uprights"]]
    fields = [{"key": "length", "label": "Row length", "type": "number", "unit": "mm", "min": 1000, "max": 5000, "step": 500, "value": L},
              {"key": "height", "label": "Net height", "type": "select", "value": H,
               "options": [{"v": 1200, "label": "1.2m - short peas"}, {"v": 1500, "label": "1.5m - tall peas"}]}]
    return finish({}, steps, tools, joints, safety, facts, materials, {"length": L, "height": H}, fields, name="Pea netting frame")


# ---------------------------------------------------------------------------------------------------------------------
# Broad bean string support
# ---------------------------------------------------------------------------------------------------------------------
DEFAULT_BROAD = {"length": 1500, "width": 600}
BROAD_IN = 250


def broad_bean_string(params=None):
    p = params or {}
    L = int(between(p.get("length"), 600, 3000, 1500, 100))
    W = int(between(p.get("width"), 300, 900, 600, 100))
    bays = math.ceil(L / 1000)
    canes = (bays + 1) * 2
    along = [round(i * L / bays) for i in range(bays + 1)]
    around = 2 * (L + W)
    heights = (300, 600, 900)
    string_m = math.ceil(3 * (around + canes * 150) / 1000) + 2
    materials = [
        item("Bamboo canes, 1.2m", canes, "pack of 10", math.ceil(canes / 10), 5.0, "bamboo canes 1.2m", GARDEN),
        item("Garden twine", string_m, "100m ball", 1, 3.0, "garden twine", GARDEN, note=f"about {string_m}m"),
    ]
    tools = [{"name": "A tape measure", "why": "to mark the corners and string heights"}, {"name": "Scissors", "why": "to cut the twine"},
             {"name": "Sticky tape", "why": "to mark how deep each cane goes"}]
    steps = [
        step("Check your block of beans", [f"Your beans should be in a block about {mm(L)} long and {mm(W)} wide.",
                                           "Put the canes in when the plants are about 20cm tall."],
             "It is much easier to put string round small plants than to lift fallen ones.", "The beans are still standing up.",
             "[AI] A small block of young broad bean plants about 20cm tall in neat double rows."),
        step("Push in the canes", [f"Put a band of tape {mm(BROAD_IN)} from the end of each cane.",
                                   "Push a cane in at each corner of the block, just outside the plants.",
                                   *([f"Add a pair of canes every {mm(round(L / bays))} along the long sides."] if bays > 1 else []),
                                   f"Use {canes} canes. Push each in as far as the tape."],
             "Canes outside the block miss the roots.", f"{canes} canes stand firm, with {mm(1200 - BROAD_IN)} showing.",
             "[DIAGRAM] Plan of the block."),
        step("Tie the first string", [f"Measure {mm(heights[0])} up one corner cane.",
                                      "Tie the twine there with a double knot.",
                                      "Go round the outside, wrapping once round every cane at the same height.",
                                      "Pull it tight and tie it off where you began."],
             "A full wrap on each cane stops the whole string sliding down.", "The string is level and tight all the way round.",
             "[AI] A gloved hand wrapping twine once round a corner cane beside young broad bean plants, string level to the next cane."),
        step("Tie across the middle", ["Where two canes face each other across the block, tie a string from one to the other.",
                                       "Do this at the same height as the string round the outside."],
             "Cross strings stop the plants in the middle falling into each other.", "Each facing pair of canes is joined.",
             "[AI] Top-angled view of canes round a bean block with strings round the outside and across the middle."),
        step("Add strings as they grow", [f"When the plants pass the first string, tie another at {mm(heights[1])}.",
                                          f"For tall beans, add a third at {mm(heights[2])}."],
             "Beans heavy with pods need holding higher up.", "No plant is leaning further than the string.",
             "[AI] Tall broad bean plants with pods held upright inside a box of canes with three levels of string."),
        step("Pinch off the tops", ["When the first small pods show, nip the top 8cm off each plant with your fingers."],
             "Blackfly love the soft tips. Removing them keeps them away and helps the pods swell.", "Every plant has had its tip pinched off.",
             "[AI] Close-up of fingers pinching off the top tip of a broad bean plant with small pods below."),
    ]
    steps[1]["svg"] = plan_box(L, W, along, [0, W], f"Canes round a {mm(L)} by {mm(W)} block", note=f"{canes} canes", pairs_only=True)
    joints = [{"name": "One full wrap", "text": "Take the string right round each cane once, so it grips.", "label": "wrap, then carry on", "img": None}]
    safety = ["Cane ends can poke eyes. Put a topper or cork on each one."]
    facts = [["Size when finished", f"{mm(L)} x {mm(W)} x {mm(1200 - BROAD_IN)}", "long x wide x tall"], ["How hard", "Very easy", ""],
             ["Time", "15 minutes", ""], ["Cost", _cost_text(materials), "canes and twine"], ["Canes", f"{canes} canes", "1.2m long"],
             ["Strings", "3 heights", "30, 60 and 90cm"]]
    fields = [{"key": "length", "label": "Block length", "type": "number", "unit": "mm", "min": 600, "max": 3000, "step": 100, "value": L},
              {"key": "width", "label": "Block width", "type": "number", "unit": "mm", "min": 300, "max": 900, "step": 100, "value": W}]
    return finish({}, steps, tools, joints, safety, facts, materials, {"length": L, "width": W}, fields, name="Broad bean string support")


# ---------------------------------------------------------------------------------------------------------------------
# Bottle cloches
# ---------------------------------------------------------------------------------------------------------------------
DEFAULT_CLOCHE = {"plants": 4, "bottle": 2}


def bottle_cloche(params=None):
    p = params or {}
    n = int(between(p.get("plants"), 1, 20, 4))
    litres = int(near(p.get("bottle"), (2, 5), 2))
    name = f"{litres} litre bottle" if n == 1 else f"{litres} litre bottles"
    materials = [
        item(f"Clear plastic {name}", n, "one per plant", 0, 0, free=True),
        item("Short canes or sticks", n, "pack of 10", math.ceil(n / 10), 3.0, "bamboo canes 60cm", GARDEN, note="to stop them blowing away", optional=True),
    ]
    tools = [{"name": "Scissors", "why": "to cut the bottle"}, {"name": "A craft knife", "why": "to start the cut. Grown-ups only"}]
    s = "" if n == 1 else "s"
    steps = [
        step("Wash the bottle", [f"Get {n} clear {name}.", "Rinse out and peel off the labels."],
             "Clear, clean plastic lets the most light in.", "You can see clearly through each bottle.",
             "[AI] Hands peeling the label off a clear plastic bottle at an outdoor tap."),
        step("Cut off the bottom", ["Lay the bottle on its side on a flat surface.",
                                    "A grown-up makes a slit with the knife about 3cm up from the bottom.",
                                    "Put scissors in the slit and cut all the way round.",
                                    "Trim any jagged bits."],
             "A smooth edge will not cut your fingers or the plant.", "The bottom is off and the edge is smooth.",
             "[AI] Scissors cutting round the base of a clear plastic bottle, held by a gloved hand."),
        step("Put it over the seedling", ["Water the seedling first.", "Lower the bottle over it without touching the leaves.",
                                          "Twist it about 2cm down into the soil."],
             "Pushing the edge in stops slugs sliding underneath.", "The bottle stands on its own with no gap at the bottom.",
             "[AI] Gloved hands twisting a clear bottle cloche into soil over a small seedling."),
        step("Stop it blowing away", ["Unscrew the lid.", "Push a short cane down through the neck into the soil beside the plant."],
             "An empty bottle is light and the wind will take it.", "The bottle does not lift when you tug it.",
             "[AI] A clear bottle cloche in soil with a thin cane through its open neck, seedling visible inside."),
        step("Air it and take it off", ["Lid on for cold nights, lid off on sunny days.",
                                        "Lift it off when the leaves touch the sides.",
                                        "Wash it and keep it for next year."],
             "A closed bottle in sunshine gets hot enough to cook a seedling.", "You know when to open it and when to lift it off.",
             f"[AI] A row of clear bottle cloche{s} over seedlings in a sunny bed, lids off."),
    ]
    joints = []
    safety = ["A grown-up does the knife cut.", "Cut plastic can be sharp. Trim it smooth."]
    facts = [["Size when finished", f"{n} cloche{s}", f"{litres} litre"], ["How hard", "Very easy", "a good one for children to help with"],
             ["Time", "5 to 15 minutes", ""], ["Cost", _cost_text(materials), "from your recycling"], ["Bottles", f"{n}", "one per plant"],
             ["Lasts", "1 to 2 seasons", ""]]
    fields = [{"key": "plants", "label": "How many plants", "type": "number", "unit": "", "min": 1, "max": 20, "step": 1, "value": n},
              {"key": "bottle", "label": "Bottle size", "type": "select", "value": litres,
               "options": [{"v": 2, "label": "2 litre - small seedlings"}, {"v": 5, "label": "5 litre - courgettes and squash"}]}]
    return finish({}, steps, tools, joints, safety, facts, materials, {"plants": n, "bottle": litres}, fields, name="Bottle cloches")


# ---------------------------------------------------------------------------------------------------------------------
# Cold frame: boards fit between four corner posts; back two boards high, front one, sides one board plus one sloped piece
# ---------------------------------------------------------------------------------------------------------------------
DEFAULT_FRAME = {"length": 1200, "depth": 600}
POST, BOARD_H = 38, 150


def cold_frame(params=None):
    p = params or {}
    L = int(near(p.get("length"), (900, 1000, 1200), 1200))
    D = int(near(p.get("depth"), (500, 600), 600))
    long, side = L - 2 * POST, D - 2 * POST
    lid_d = min(610, int(round(math.hypot(D, BOARD_H) / 5) * 5))
    end = lid_d - 2 * POST
    boards = 3  # one long and one short piece come out of each 1.8m board
    materials = [
        item("Treated fence boards, 1.8m x 150 x 22mm", boards, "each", boards, 4.5, "treated fence board 1.8m 150mm"),
        item("Treated timber batten, 38 x 38mm x 1.8m", 3, "each", 3, 4.5, "treated timber batten 38 x 38mm", note="for the posts and the lid"),
        item("Twinwall polycarbonate sheet, 1220 x 610 x 4mm", 1, "sheet", 1, 20.0, "twinwall polycarbonate sheet 4mm", note="or use an old window - free"),
        item("Exterior wood screws, 5 x 70mm", 30, "box of 50", 1, 5.0, "exterior wood screws 5 x 70mm"),
        item("Screws with washers, 4 x 25mm", 16, "box of 100", 1, 4.0, "exterior screws with washers 25mm", note="for the clear sheet"),
        item("Flat joining plates, about 100mm, with screws", 2, "pack of 4", 1, 3.0, "flat repair plate 100mm"),
        item("Butt hinges, 75mm, with screws", 2, "pair", 1, 4.0, "butt hinges 75mm"),
    ]
    tools = [{"name": "A hand saw", "why": "to cut the wood"}, {"name": "A drill", "why": "to make starter holes and drive screws"},
             {"name": "A 3mm drill bit", "why": "makes a small starter hole so the wood does not split"},
             {"name": "A tape measure and pencil", "why": "to measure and mark"}, {"name": "A sharp knife", "why": "to cut the clear sheet"},
             {"name": "Gloves and safety glasses", "why": "for splinters and sawdust"}]
    steps = [
        step("Cut the boards", [f"Cut 3 boards {mm(long)} long. Two are for the back, one for the front.",
                                f"Cut 3 boards {mm(side)} long for the sides. Keep two as they are.",
                                "On the third, draw a line from one corner to the opposite corner.",
                                "Saw along the line. You now have two matching sloped pieces."],
             "The sloped pieces tip the lid towards the sun and let rain run off.", "You have 3 long boards, 2 short boards and 2 sloped pieces.",
             "[MADE] Boards and sloped pieces laid out with a saw.", img="step1"),
        step("Cut the corner posts", ["Cut 2 posts 300mm long from the batten. These go at the back.",
                                      "Cut 2 posts 150mm long. These go at the front."],
             "The posts set the height at each corner.", "You have 2 tall posts and 2 short posts.",
             "[MADE] Two long and two short posts with a saw.", img="step2"),
        step("Build the box", ["Each board fits between two posts, with its outer face level with the outside of the posts.",
                               "Drill two 3mm starter holes through the post, into the end of the board.",
                               "Drive a 70mm screw into each hole.",
                               "Fix 2 boards at the back and 1 at the front.",
                               "Join the sides: a short board at the bottom and a sloped piece on top, tall end at the back.",
                               "Screw a flat plate inside each side to hold the two side pieces together."],
             "Starter holes stop the board ends splitting.", "The box stands flat and both corner-to-corner measurements match.",
             "[MADE] The finished box with a drill at one corner.", img="step3"),
        step("Make the lid", [f"Cut 2 battens {mm(L)} long and 2 battens {mm(end)} long.",
                              "Lay them in a rectangle with the short ones between the long ones.",
                              "Drill a starter hole and drive one 70mm screw through each corner.",
                              f"Score the clear sheet with the knife and snap it to {mm(L)} x {mm(lid_d)}.",
                              "Drill holes in the sheet first, then screw it on every 30cm. Stop when the washer just touches."],
             "Screwing too tight cracks the sheet.", "The lid is square and the sheet is flat with no cracks.",
             "[MADE] The clear sheet being screwed to the lid frame.", img="step4"),
        step("Hinge the lid and place it", ["Put the lid on the box.", "Screw the 2 hinges to the back of the lid and the back board, 15cm in from each end.",
                                            "Stand the frame somewhere sunny and out of the wind, low side facing south.",
                                            "Keep a stick handy to prop the lid open."],
             "Facing the low side south catches the most sun.", "The lid opens and closes smoothly and sits flat.",
             "[MADE] The finished cold frame with its lid open and seedlings inside.", img="step5"),
    ]
    joints = [{"name": "Board into post", "text": "Screw through the post into the end of the board, two screws.", "label": "starter holes first", "img": None}]
    safety = ["Wear gloves and safety glasses when sawing and drilling.", "Cut the clear sheet with the knife moving away from your hand.",
              "Prop the lid open on sunny days, or the plants will overheat."]
    facts = [["Size when finished", f"{mm(L)} x {mm(D)}", "300mm back, 150mm front"], ["How hard", "Medium. Sawing and drilling", ""],
             ["Time", "2 to 3 hours", ""], ["Cost", _cost_text(materials), "less with an old window"], ["Boards", f"{boards} fence boards", "1.8m long"],
             ["Lid", f"{mm(L)} x {mm(lid_d)}", "clear sheet on battens"]]
    fields = [{"key": "length", "label": "Length", "type": "select", "value": L, "options": [{"v": v, "label": mm(v)} for v in (900, 1000, 1200)]},
              {"key": "depth", "label": "Front to back", "type": "select", "value": D, "options": [{"v": v, "label": mm(v)} for v in (500, 600)]}]
    cuts = [{"id": "A", "name": "Long board", "what": "150 x 22mm fence board", "qty": 3, "size_text": mm(long), "note": "2 back, 1 front"},
            {"id": "B", "name": "Side board", "what": "150 x 22mm fence board", "qty": 2, "size_text": mm(side), "note": "bottom of each side"},
            {"id": "C", "name": "Sloped pieces", "what": "150 x 22mm fence board", "qty": 1, "size_text": mm(side), "note": "cut corner to corner to make 2"},
            {"id": "D", "name": "Back post", "what": "38 x 38mm batten", "qty": 2, "size_text": "300mm", "note": ""},
            {"id": "E", "name": "Front post", "what": "38 x 38mm batten", "qty": 2, "size_text": "150mm", "note": ""},
            {"id": "F", "name": "Lid, long side", "what": "38 x 38mm batten", "qty": 2, "size_text": mm(L), "note": ""},
            {"id": "G", "name": "Lid, short side", "what": "38 x 38mm batten", "qty": 2, "size_text": mm(end), "note": ""}]
    return finish({}, steps, tools, joints, safety, facts, materials, {"length": L, "depth": D}, fields, cuts=cuts, name="Cold frame")


# ---------------------------------------------------------------------------------------------------------------------
# Water butt
# ---------------------------------------------------------------------------------------------------------------------
DEFAULT_BUTT = {"litres": 200, "stand": "blocks"}


def water_butt(params=None):
    p = params or {}
    litres = int(near(p.get("litres"), (100, 200, 250), 200))
    stand = p.get("stand") if p.get("stand") in ("blocks", "bought") else "blocks"
    price = {100: 30.0, 200: 40.0, 250: 50.0}[litres]
    materials = [
        item(f"Water butt, {litres} litres, with tap and lid", 1, "each", 1, price, f"water butt {litres} litre", GARDEN),
        item("Downpipe diverter kit", 1, "kit", 1, 12.0, "water butt downpipe diverter kit", GARDEN, note="check it fits your pipe, round or square"),
        (item("Concrete blocks", 4, "each", 4, 2.5, "concrete block", DIY) if stand == "blocks"
         else item("Water butt stand", 1, "each", 1, 20.0, "water butt stand", GARDEN)),
    ]
    tools = [{"name": "A hacksaw", "why": "to cut the downpipe"}, {"name": "A drill with a hole saw", "why": "a round cutter. The kit says which size"},
             {"name": "A tape measure and pencil", "why": "to measure and mark"},
             {"name": "A spirit level", "why": "the bubble in the middle means flat"}, {"name": "A friend to help", "why": "to hold the butt while you mark"}]
    steps = [
        step("Choose the downpipe", ["Pick a downpipe near your beds.", "Check you have room for the butt right beside it.",
                                     "The ground should be firm: paving is best."],
             f"A full butt weighs over {litres}kg, so it must stand on something solid.", "There is firm, clear ground beside the pipe.",
             "[AI] A downpipe on a brick wall with a clear paved space beside it."),
        step("Build the stand", [("Lay 2 concrete blocks side by side, then 2 more on top, turned the other way." if stand == "blocks"
                                  else "Put the stand on the paving, following its instructions."),
                                 "Lay the spirit level on top, both ways.",
                                 "Slip a thin piece of slate or tile under a low corner until the bubble is in the middle."],
             "A stand lifts the tap so a watering can fits under it. A tilted butt can topple.", "The stand is level and does not rock.",
             "[AI] Four concrete blocks stacked as a stand beside a downpipe with a spirit level on top."),
        step("Mark the downpipe", ["Stand the empty butt on the stand.", "Read the kit to see where the diverter sits, usually just below the top of the butt.",
                                   "Mark that height on the pipe with a pencil."],
             "The diverter stops filling when the water reaches its height, so the butt never overflows.", "There is a clear mark on the pipe.",
             "[AI] A gloved hand marking a downpipe with a pencil level with the top of an empty water butt on blocks."),
        step("Cut the downpipe", ["Move the butt out of the way.", "Measure the gap the kit needs and mark it on the pipe.",
                                  "Hold the pipe and saw straight through at both marks.", "Lift out the short piece."],
             "A straight cut lets the diverter seal without leaking.", "The gap matches the size in the kit's instructions.",
             "[AI] Close-up of gloved hands cutting a plastic downpipe with a hacksaw."),
        step("Fit the diverter", ["Slide the diverter onto the top pipe, then into the bottom pipe.", "Check it sits upright and the hose outlet faces the butt."],
             "The diverter sends rain into the butt until it is full, then back down the pipe.", "The diverter is firm and the pipe is joined up again.",
             "[AI] A diverter fitted into the gap in a downpipe, hose outlet facing sideways."),
        step("Connect the butt", ["Put the butt back on the stand.", "Mark the butt level with the diverter outlet.",
                                  "Drill the hole with the hole saw.", "Push in the connector from the kit and fit the hose between butt and diverter.",
                                  "Screw the tap in tight, then put the lid on."],
             "The hose needs to be level or sloping down into the butt.", "The hose is pushed fully on at both ends and the lid is on.",
             "[AI] A water butt on blocks joined by a short hose to a diverter on the downpipe, lid on, tap at the bottom."),
        step("Test it", ["Pour a bucket of water into the gutter, or wait for rain.", "Look for drips at the hose, tap and pipe joints.",
                         "Fill a watering can from the tap."],
             "A small leak now can empty the whole butt.", "No drips, and water comes from the tap.",
             "[AI] A watering can filling from a water butt tap, butt on blocks beside a house wall."),
    ]
    joints = []
    safety = ["Keep the lid on. It is safer for children and keeps mosquitoes out.", "A full butt is very heavy. Never move it with water in.",
              "Do not drink the water."]
    facts = [["Size when finished", f"{litres} litres", "on a stand"], ["How hard", "Medium. One cut and one drilled hole", ""], ["Time", "1 hour", ""],
             ["Cost", _cost_text(materials), "butt, kit and stand"], ["Holds", f"about {litres // 9} watering cans", "9 litres each"],
             ["Weight full", f"over {litres}kg", "needs firm ground"]]
    fields = [{"key": "litres", "label": "Butt size", "type": "select", "value": litres, "options": [{"v": v, "label": f"{v} litres"} for v in (100, 200, 250)]},
              {"key": "stand", "label": "Stand", "type": "select", "value": stand,
               "options": [{"v": "blocks", "label": "Concrete blocks - cheapest"}, {"v": "bought", "label": "Ready-made stand"}]}]
    return finish({}, steps, tools, joints, safety, facts, materials, {"litres": litres, "stand": stand}, fields, name="Water butt")


GUIDES = {
    "pea_frame": (pea_frame, DEFAULT_PEA),
    "broad_bean_string": (broad_bean_string, DEFAULT_BROAD),
    "bottle_cloche": (bottle_cloche, DEFAULT_CLOCHE),
    "cold_frame": (cold_frame, DEFAULT_FRAME),
    "water_butt": (water_butt, DEFAULT_BUTT),
}


# ---------------------------------------------------------------------------------------------------------------------
# Raised bed: flat drawings for the steps where the shape and the measurements matter
# ---------------------------------------------------------------------------------------------------------------------
def _box(x, y, w, h, fill=False):
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}"' + (' fill="currentColor"' if fill else "") + "/>"


def _post(x, y, w, h):
    """A post, shaded so it stands out from the boards."""
    return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="currentColor" fill-opacity="0.45"/>'


def bed_plans(length, width, height, mid):
    """{step number: drawing} for a bed of this size. Posts always sit INSIDE the boards, level with the top."""
    L, W, H, short = length, width, height, width - 76
    layers = H // 150
    posts = 4 + 2 * mid
    out = {}

    rows = ""
    cut = (("A", 2 * layers, L, "long boards"), ("B", 2 * layers, short, "short boards"), ("C", posts, H + 100, "posts"))
    for i, (letter, n, size, what) in enumerate(cut):
        y = 20 + i * 68
        rows += _box(20, y, 360 * size / L, 22 if letter != "C" else 14) + _text(20, y + 46, f"{letter}: {n} {what}, {mm(size)} each", "start")
    out[4] = _svg(rows, "The pieces to cut")

    # one short end lying flat: two posts upright on the page, boards across them
    bw = 300
    board = min(46, 130 / layers)
    top, sunk = 30, 100 / 150 * board
    end = "".join(_post(x, top, 26, board * layers + sunk) for x in (50, 50 + bw - 26))
    end += "".join(_box(50, top + k * board, bw, board) for k in range(layers))
    end += "".join(f'<circle cx="{x}" cy="{top + k * board + f * board:.0f}" r="3" fill="currentColor"/>'
                   for x in (63, 50 + bw - 13) for k in range(layers) for f in (0.27, 0.73))
    foot = top + board * layers + sunk
    end += _text(200, foot + 20, "posts stick out 100mm at the bottom only") + _text(200, foot + 40, f"board: {mm(short)}") + _text(200, 18, "tops level")
    out[6] = _svg(end, "One short end: two posts flush with the top and sticking out below the boards")

    def top_view(middle=(), diagonals=False, note=""):
        w, h = 320, max(70, min(130, 320 * W / L))
        x, y = 40, 30
        v = _box(x, y, w, h) + _box(x + 7, y + 7, w - 14, h - 14)
        spots = [x + 7, x + w - 25] + [x + w * m / L - 9 for m in middle]
        v += "".join(_post(px, py, 18, 18) for px in spots for py in (y + 7, y + h - 25))
        if diagonals:
            v += f'<path d="M{x} {y}L{x + w} {y + h}M{x + w} {y}L{x} {y + h}" stroke-dasharray="6 5"/>'
        v += _text(200, y + h + 26, f"{mm(L)} long, {mm(W)} wide") + _text(200, 205, note)
        return _svg(v, "The bed seen from above, with the posts inside the corners")

    out[7] = top_view(note="seen from above: posts inside")
    spots = [round(L * k / (mid + 1) / 10) * 10 for k in range(1, mid + 1)]
    out[8] = (top_view(spots, note="middle posts inside, " + ", ".join(mm(s) for s in spots) + " from the left") if mid
              else top_view(diagonals=True, note=f"both diagonals {round(math.hypot(L, W))}mm"))

    ground = 40 + 90
    level = '<path d="M20 130H380"/>' + _box(70, 130 - 90, 260, 90) + "".join(_post(x, 40, 16, 120) for x in (76, 308))
    level += "".join(f'<path d="M70 {ground - 90 * k / layers:.0f}H330"/>' for k in range(1, layers))
    level += _box(130, 24, 140, 16) + f'<circle cx="200" cy="32" r="5" fill="currentColor"/>'
    level += _text(200, 16, "bubble in the middle") + _text(200, 185, "posts below the ground") + _text(24, 122, "ground", "start")
    out[10] = _svg(level, "The bed from the side: posts in the ground and a spirit level on top")

    fill = '<path d="M20 170H380"/>' + _box(80, 50, 14, 120) + _box(306, 50, 14, 120)
    fill += '<path d="M94 166H306M94 166V140M306 166V140" stroke-width="5"/>'
    fill += "".join(f'<path d="M94 {y}H306" stroke-dasharray="3 7"/>' for y in (142, 118, 94, 70))
    fill += _text(200, 40, "3cm gap at the top") + _text(200, 110, "compost, 10cm at a time") + _text(200, 195, "cardboard on the grass, up the sides")
    out[12] = _svg(fill, "A slice through the bed: cardboard at the bottom, compost in layers, a small gap at the top")
    return out
