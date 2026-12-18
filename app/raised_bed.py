"""The raised bed guide, worked out for any size.

Give it the outside length, width and height (mm) and it returns everything the guide shows: the facts, the shopping
list, the tools, the cut list and a cutting plan, and the build steps with every measurement filled in.

How the bed goes together (so every number below agrees):
  * Boards are 150 x 38mm. The bed is 1, 2 or 3 boards high (150, 300 or 450mm).
  * Two long boards run the full length on each layer. Two short boards fit between them, so they are (width - 76) long.
  * A square corner post sits INSIDE each corner, behind the boards, and every board is screwed into it.
    Posts are 50 x 47mm and stand 100mm taller than the bed so they can be sunk into the ground.
  * Beds longer than 1.8m get a middle post on each long side (more for longer beds) so the boards cannot bow.
"""
import math

from . import shops

BOARD_W, BOARD_T = 150, 38  # board face height and thickness
POST_T = 50  # post thickness along the board
SUNK = 100  # how far the posts go into the ground
KERF = 3  # a saw cut takes about 3mm
PITCH = 1500  # the longest gap allowed between posts along a long side
FILL_GAP = 30  # leave compost this far below the top of the boards
LIMITS = {"length": (1200, 3600), "width": (600, 1200), "height": (150, 300, 450), "stock": (2400, 3000, 3600)}
DEFAULT = {"length": 2400, "width": 1200, "height": 300, "stock": 2400}
BOARD_PRICE_PER_M = 4.2  # treated 150 x 38
POST_PRICE_PER_M = 3.5  # treated 50 x 47
BOX_SCREWS, BOX_PRICE = 200, 8.0
BAG_LITRES, BAG_PRICE = 50, 5.5
BULK_M3, BULK_PRICE = 0.7, 90.0
DIY = ["bq", "wickes", "amazon"]
GARDEN = ["thompson_morgan", "suttons", "bq", "wickes", "amazon"]


def clean(length=None, width=None, height=None, stock=None):
    """Keep sizes sensible: inside the limits, height snapped to a whole number of boards, lengths to 10mm."""
    d = dict(DEFAULT)
    if length: d["length"] = int(max(LIMITS["length"][0], min(LIMITS["length"][1], round(length / 10) * 10)))
    if width: d["width"] = int(max(LIMITS["width"][0], min(LIMITS["width"][1], round(width / 10) * 10)))
    if height: d["height"] = min(LIMITS["height"], key=lambda h: abs(h - height))
    if stock: d["stock"] = min(LIMITS["stock"], key=lambda s: abs(s - stock))
    d["stock"] = max(d["stock"], min(x for x in LIMITS["stock"] if x >= d["length"]))  # a board has to be as long as the bed
    return d


def mm(n):
    """1,200mm reads better as 1.2m; 740 stays 740mm."""
    return f"{n / 1000:g}m" if n >= 1000 and n % 100 == 0 else f"{n}mm"


def pack(pieces, stock):
    """Fit the pieces onto boards of one stock length, longest first. Each cut takes a 3mm kerf. Returns the boards."""
    boards = []
    for part, length in sorted(pieces, key=lambda p: -p[1]):
        if length > stock:
            raise ValueError(f"{part} is {length}mm, longer than a {stock}mm board")
        for b in boards:
            if b["left"] >= length + KERF:
                b["cuts"].append((part, length)); b["left"] -= length + KERF; break
        else:
            boards.append({"cuts": [(part, length)], "left": stock - length - KERF})
    return [{"stock": stock, "cuts": b["cuts"], "offcut": b["left"] + KERF} for b in boards]


def guide(length=None, width=None, height=None, stock=None):
    s = clean(length, width, height, stock)
    L, W, H, STOCK = s["length"], s["width"], s["height"], s["stock"]
    layers = H // BOARD_W
    end_len = W - 2 * BOARD_T  # an end board fits between the two long boards
    post_len = H + SUNK
    mid = max(0, math.ceil(L / PITCH) - 1) if L > 1800 else 0  # middle posts on EACH long side (none up to 1.8m)
    posts = 4 + 2 * mid
    mid_at = [round(L * k / (mid + 1) / 10) * 10 for k in range(1, mid + 1)]  # distance from the left end
    diag = round(math.hypot(L, W))
    end_diag = round(math.hypot(end_len, H))

    # ---- cut list -----------------------------------------------------------------------------------------------
    cuts = [
        {"id": "A", "name": "Long board", "what": "150 x 38mm board", "qty": 2 * layers, "len": L, "w": BOARD_W, "t": BOARD_T,
         "note": "the two long sides"},
        {"id": "B", "name": "Short board", "what": "150 x 38mm board", "qty": 2 * layers, "len": end_len, "w": BOARD_W, "t": BOARD_T,
         "note": "the two short sides. They fit between the long boards"},
        {"id": "C", "name": "Post", "what": "50 x 47mm post", "qty": posts, "len": post_len, "w": POST_T, "t": 47,
         "note": f"the bed height ({mm(H)}) plus {SUNK}mm to go in the ground" + (f". 4 go in the corners and {2 * mid} along the sides" if mid else ". One goes in each corner")},
    ]
    board_plan = pack([("A", L)] * (2 * layers) + [("B", end_len)] * (2 * layers), STOCK)
    post_plan = pack([("C", post_len)] * posts, 2400)
    boards_n, posts_n = len(board_plan), len(post_plan)
    used = sum(l for b in board_plan for _, l in b["cuts"]) / (boards_n * STOCK)

    # ---- shopping list ------------------------------------------------------------------------------------------
    per_layer = 4 * (2 + mid) + 8  # two screws per board per post
    screws = per_layer * layers
    spare_screws = math.ceil(screws * 1.15)
    boxes = math.ceil(spare_screws / BOX_SCREWS)
    inner_l, inner_w = L - 2 * BOARD_T, W - 2 * BOARD_T
    litres = round(inner_l * inner_w * (H - FILL_GAP) / 1e6)
    bags = math.ceil(litres / BAG_LITRES)
    bulk = max(1, math.ceil(litres / 1000 / BULK_M3))
    board_cost = round(STOCK / 1000 * BOARD_PRICE_PER_M, 2)
    post_cost = round(2.4 * POST_PRICE_PER_M, 2)
    materials = [
        {"name": f"Treated timber boards, 150 x 38mm x {STOCK / 1000:g}m", "qty": boards_n, "pack": "each", "packs": boards_n, "price": board_cost,
         "search": f"treated timber board 150 x 38mm {STOCK / 1000:g}m", "shops": DIY,
         "note": f"{2 * layers} long boards ({mm(L)}) and {2 * layers} short boards ({mm(end_len)}). The Cut list tab shows which piece comes from which board"},
        {"name": "Treated timber post, 47 x 50mm x 2.4m", "qty": posts_n, "pack": "each", "packs": posts_n, "price": post_cost,
         "search": "treated timber post 47 x 50mm 2.4m", "shops": DIY, "note": f"cut into {posts} posts of {mm(post_len)}"},
        {"name": "Exterior wood screws, 5 x 70mm", "qty": spare_screws, "pack": f"box of {BOX_SCREWS}", "packs": boxes, "price": BOX_PRICE,
         "search": "exterior wood screws 5 x 70mm", "shops": DIY, "note": f"{screws} needed, plus a few spare"},
        {"name": "Plain brown cardboard", "qty": 1, "pack": f"enough to cover {L / 1000 * W / 1000:.1f} square metres, plus overlaps",
         "packs": 0, "price": 0.0, "free": True, "note": "plain brown boxes, with the tape and stickers taken off. Shops will often give you boxes for free"},
        {"name": "To fill it - pick one:", "choose": [
            {"name": f"Peat-free compost, {bags} bags of {BAG_LITRES} litres", "for": f"about {litres} litres, carried in by hand",
             "price": round(bags * BAG_PRICE, 2), "search": "peat free compost 50 litre"},
            {"name": f"Bulk bag{'s' if bulk > 1 else ''} of topsoil and compost mix" + (f" x {bulk}" if bulk > 1 else ""),
             "for": "delivered to your drive", "price": round(bulk * BULK_PRICE, 2), "search": "bulk bag topsoil compost mix"},
        ], "shops": GARDEN},
        {"name": "4 pegs (or sticks) and a ball of string", "qty": 1, "pack": "from an offcut or a bag of pegs", "packs": 0, "price": 0.0, "free": True,
         "note": "to mark out the bed. Bamboo canes work too"},
    ]

    tools = [
        {"name": "A saw", "why": "cuts the wood. A hand saw is fine, and a power saw is quicker"},
        {"name": "A drill", "why": "makes holes and screws the screws in. A cordless one is best"},
        {"name": "A thin drill bit (3mm)", "why": "makes small starter holes, so the wood doesn't crack"},
        {"name": "A countersink bit", "why": "makes the top of a hole wider, so the screw head sits down inside the wood"},
        {"name": "A tape measure and a pencil", "why": "to measure the wood and mark where to cut"},
        {"name": "A set square", "why": "helps you draw a straight line across the wood"},
        {"name": "A spirit level", "why": "tells you if something is flat. It has a bubble: bubble in the middle means flat"},
        {"name": "A spade", "why": "to dig holes"},
        {"name": "A hammer", "why": "to knock the pegs into the ground"},
        {"name": "Gloves and safety goggles", "why": "keep your hands and eyes safe"},
        {"name": "A friend to help", "why": "a couple of jobs need two pairs of hands"},
    ]

    # ---- the steps ----------------------------------------------------------------------------------------------
    hole_d = SUNK + 20
    spots = ", ".join(mm(x) for x in mid_at)
    n_pieces = 4 * layers + posts

    def step(title, img, bullets, why, check):
        return {"title": title, "img": img, "bullets": bullets, "text": " ".join(bullets), "why": why, "check": check}

    steps = [
        step("Choose the spot", "s01", [
            "Find a flat patch of garden.",
            "It needs sunshine for most of the day (at least 6 hours).",
            "Pick a spot near a tap, so watering is easy.",
            f"You need room for the bed: {mm(L)} long and {mm(W)} wide.",
            "Leave a path about 50cm wide all the way round. That's enough room for a wheelbarrow.",
        ], "Vegetables grow best in the sun. If the tap is close, you will water them more often.",
            "The spot is flat and sunny, near a tap, with space for the bed and a path."),
        step("Mark out the bed", "s02", [
            "Knock a peg (or a stick) into the ground at each corner.",
            "Tie string round all four pegs and pull it tight. The string shows where the bed will go.",
            f"The rectangle should be {mm(L)} long and {mm(W)} wide.",
            "Now check the corners. Measure from one corner to the corner opposite it.",
            "Then measure the other two corners.",
            f"Both measurements should be {diag}mm.",
            "If they are different, move a peg a little and measure again.",
        ], "If both measurements match, the corners are perfect right angles, like the corner of a book. Then your bed will be a neat rectangle, not a wonky one.",
            f"The string makes a rectangle {mm(L)} long and {mm(W)} wide, and both corner-to-corner measurements are {diag}mm."),
        step("Get the ground ready", "s03", [
            "Cut the grass as short as you can, inside the string.",
            "Pick up any stones and sticks.",
            "You do NOT need to dig up the grass.",
            "Put a long straight plank on the ground. Put the spirit level on top of it.",
            "If the bubble is in the middle, the ground is flat.",
            "Try it in two directions.",
            "If there are big bumps or dips, use a spade to move soil from the bumps into the dips.",
        ], "The grass will get covered up, so it will die. Flat ground means there are no gaps under the wood.",
            "The grass is short, there are no stones, and the ground is flat."),
        step("Cut the wood", "s04", [
            "Boards are the long, flat planks. Posts are the thick, square sticks.",
            f"Cut {2 * layers} long boards, each {mm(L)} long. Write A on them.",
            f"Cut {2 * layers} short boards, each {mm(end_len)} long. Write B on them.",
            f"Cut {posts} posts, each {mm(post_len)} long. Write C on them.",
            "Measure with the tape. Draw a straight line with the set square.",
            "Saw on the side of the line that you are throwing away.",
            "Hold the wood still with your foot or a clamp while you saw.",
        ], "Straight cuts make the pieces fit together neatly. The letters help you tell them apart.",
            f"You have {n_pieces} pieces, each with its letter, and they are the right lengths."),
        step("Make the starter holes", "s05", [
            "Screws can crack wood. A small hole made first stops this. It is called a starter hole.",
            "On each long board (A): make a pencil cross 63mm from each end.",
            "On each short board (B): make a pencil cross 25mm from each end.",
            "On every board, put the crosses 40mm down from the top edge and 40mm up from the bottom edge.",
            "That makes 4 crosses on each board.",
        ] + ([f"Each long board needs 2 more crosses at each middle post. The middle posts go {spots} from the left end."] if mid else []) + [
            "Drill a hole at every cross. Use the thin drill bit and go right through the board.",
            "Now use the countersink bit in each hole.",
            "It makes the top of the hole wider, so the screw head can sit down inside the wood.",
        ], "A starter hole stops the wood splitting. A wider top lets the screw head hide in the wood, so nobody scratches themselves on it.",
            "Every cross has a hole right through the board, with a wider top."),
        step("Make the two short ends", "s06", [
            "You will make two short ends, one for each end of the bed.",
            "Lay 2 posts flat on the floor.",
            f"Put them {mm(end_len)} apart. Measure from the outside of one post to the outside of the other.",
            f"Draw a line {SUNK}mm up from the bottom of each post. The part below the line will go into the ground.",
            f"Lay a short board (B) across both posts. Its bottom edge sits on the {SUNK}mm line.",
            "The ends of the board line up with the outsides of the posts.",
        ] + (["Lay the next short board on top, touching the first one."] if layers > 1 else []) + [
            "Hold the board tight against a post.",
            "Put the thin drill bit through each hole in the board and drill 30mm into the post. This is the starter hole in the post.",
            "Put a 5 x 70mm screw in each hole and screw it in.",
            "That's 2 screws for every board, in every post.",
            "Make the second end exactly the same.",
        ], "The small hole in the post stops it cracking. Two screws on each board stop it wobbling.",
            f"Each end is a neat rectangle (corner to corner is {end_diag}mm both ways). The posts line up with the ends of the boards, and the screw heads are level with the wood or just below it."),
        step("Join the ends with the long boards", "s07", [
            "Stand one short end up, with its posts facing inwards.",
            "Ask a friend to hold it. Or lean it against something heavy.",
            f"Stand the other short end up opposite. The outsides of the two ends should be {mm(L)} apart.",
            "Hold a long board (A) across the bottom of both ends. Its bottom edge lines up with the bottom of the short boards.",
            "The ends of the long board line up with the outsides of the short boards.",
            "Drill starter holes into the posts through the holes in the board. Then screw it in.",
        ] + (["Do the same with the other long boards, one on top of another."] if layers > 1 else []) + [
            "Now do the long boards on the other side.",
        ], "The long boards join the two ends together, so you get a strong box that doesn't wobble.",
            "Every board is screwed on, the corners are neat, and the frame stands up by itself."),
        step("Add the middle posts" if mid else "Check the corners", "s08" if mid else "s08-square", (
            [f"Your bed is {mm(L)} long. When it's full of soil, a long board can bend outwards.",
             f"So you need {mid} extra post{'s' if mid > 1 else ''} on each long side to hold it.",
             f"On each long side, find the spot{'s' if mid > 1 else ''}: {spots} from the left end.",
             f"Hold a post on the inside of the frame at each spot. It should stick out {SUNK}mm below the bottom of the boards.",
             "Drill starter holes into the post through the holes in the boards. Then screw it in.",
             "Now measure from corner to opposite corner, both ways.",
             f"Both should be {diag}mm."] if mid else
            ["Measure from one top corner to the opposite corner. Then measure the other two.", f"Both should be {diag}mm.",
             "If they are more than 5mm different, push the long sides along the ground until they match."]),
            ("A long board with nothing holding it will bend outwards. " if mid else "") + "If the corners are square, the bed has no gaps and sits flat.",
            f"Both corner-to-corner measurements are {diag}mm, within 5mm" + (f", and all {mid * 2} middle posts are screwed on." if mid else ".")),
        step("Dig the post holes", "s09", [
            "Lift the frame onto the spot you marked. Its outside edges should sit on the string.",
            f"Push the tip of the spade into the grass beside each post. There are {posts}. This marks where each post goes.",
            "Lift the frame away.",
            f"At each mark, dig a hole {hole_d}mm deep. Make it about 100mm wide.",
            "Put the frame back, so each post drops down into its hole.",
        ], "Posts in the ground stop the bed sliding about or tipping when it is full of heavy soil.",
            f"You dug {posts} holes, and the frame sits with every post in its hole."),
        step("Make it flat", "s10", [
            "Put the spirit level on the top of one side. Then do each of the other sides.",
            "If the bubble is not in the middle, that side is tilted.",
            "If a corner is too low, lift it up and put some soil in the bottom of its hole.",
            "If a corner is too high, lift it up and dig its hole a little deeper.",
            "When the bubble is in the middle on all four sides, push soil back in round the posts.",
            "Stamp on it to make it firm.",
        ], "A flat bed keeps the water spread out evenly, and it doesn't strain the screws.",
            "The bubble is in the middle on all four sides, the bottom boards touch the ground all the way round, and the posts feel firm."),
        step("Lay the cardboard", "s11", [
            "Pull off all tape, stickers and staples. Plastic must not go in the soil.",
            "Lay the cardboard on the grass inside the bed, in one layer.",
            "Let each piece overlap the next by about the length of your hand.",
            "Bend the cardboard up the inside of the boards, about 10cm, all the way round.",
            "Cover the posts too.",
            "Soak it with the hose until it is wet right through.",
        ], "Cardboard blocks the light, so the grass and weeds underneath can't grow. Worms love to eat it as it rots, and that makes the soil better.",
            "There are no gaps, no bare grass showing, the edges are folded up the boards, and the cardboard is soaking wet."),
        step("Fill it with compost", "s12", [
            f"You need about {litres} litres of compost.",
            f"That's {bags} bags of {BAG_LITRES} litres. Or you could have {bulk} big bag{'s' if bulk > 1 else ''} delivered.",
            "Pour it in about 10cm at a time.",
            "Pat each layer down gently with a rake.",
            f"Stop about {FILL_GAP // 10}cm below the top of the boards. Then the water doesn't spill out.",
        ], "Pouring it in layers stops big pockets of air.",
            f"The compost is flat and about {FILL_GAP // 10}cm below the top of the boards."),
        step("Water it and top it up", "s13", [
            "Water the bed well, so the compost settles down.",
            "Over the next few weeks it will sink by 3 to 5cm. That's normal.",
            "Add more compost to fill it back up.",
            "Now you are ready to plant!",
        ], "Compost sinks when it gets wet. Topping it up gives your plants enough soil.",
            f"The compost is damp all the way down, and about {FILL_GAP // 10}cm below the top of the boards."),
    ]
    for i, st in enumerate(steps, 1):
        st["pic"] = i

    joints = [
        {"name": "Boards to posts", "text": "Put 2 screws through each board into each post. Put them 40mm from the top and bottom edges of the board.", "label": "2 screws per board", "img": None},
        {"name": "Starter hole", "text": "Drill a small hole first, so the wood doesn't crack. Then make the top wider, so the screw head sits down inside the wood.", "label": "small hole, then wider top", "img": None},
        {"name": "Posts in the ground", "text": f"The posts stick out {SUNK}mm below the bottom of the bed. They go in holes in the ground, and you push the soil back round them.", "label": f"{SUNK}mm into the ground", "img": None},
    ]

    safety = [
        "Take your time with the saw and the drill. Keep your fingers away from the blade and the drill bit.",
        "Wear gloves, so you don't get splinters. Wash your hands when you finish, because the wood is treated with preservative.",
        "Wear safety goggles when you saw or drill.",
        "Saw outside, and wear a dust mask. Sawdust from this wood isn't good to breathe in.",
        "Don't use old railway sleepers (big old wooden beams) for a vegetable bed. Many have a nasty black oil in them called creosote.",
        f"A full bed is very heavy (about {round(litres * 0.7 / 10) * 10}kg). Put it in the right place before you fill it.",
        "This wood should last about 10 years.",
    ]

    total = round(sum(_cost(m) for m in materials), 2)
    work_hours = 2 + (1 if L > 2400 or layers > 1 else 0) + (1 if mid else 0)
    facts = {
        "size": f"{mm(L)} x {mm(W)} x {mm(H)}", "level": "Medium. No experience needed", "time": f"{work_hours} to {work_hours + 1} hours",
        "boards": f"{boards_n} board{'s' if boards_n > 1 else ''} + {posts_n} post length{'s' if posts_n > 1 else ''}",
        "soil": f"about {litres} litres", "area": f"{L / 1000 * W / 1000:.1f} square metres",
    }
    notes = []
    if H >= 450:
        notes.append("A deep bed needs a lot of compost. To save money, put logs, sticks and old leaves in the bottom first.")
    fields = [
        {"key": "length", "label": "Length", "type": "number", "unit": "mm", "min": LIMITS["length"][0], "max": LIMITS["length"][1], "step": 100, "value": L},
        {"key": "width", "label": "Width", "type": "number", "unit": "mm", "min": LIMITS["width"][0], "max": LIMITS["width"][1], "step": 50, "value": W,
         "help": "No wider than 1.2m, or you can't reach the middle."},
        {"key": "height", "label": "Height", "type": "select", "value": H, "options": [{"v": h, "label": f"{h}mm ({h // 150} board{'s' if h > 150 else ''})"} for h in LIMITS["height"]]},
        {"key": "stock", "label": "Board length", "type": "select", "value": STOCK, "options": [{"v": x, "label": f"{x / 1000:g}m"} for x in LIMITS["stock"] if x >= L]},
    ]
    facts_list = [["Size when finished", facts["size"], "long x wide x tall"], ["How hard", facts["level"], "some jobs need two people"],
                  ["Time", facts["time"], "not counting filling"], ["Cost", f"about £{total:g}", "wood, screws and compost"],
                  ["Wood", facts["boards"], "boards and posts"], ["Compost to fill it", facts["soil"], f"{facts['area']} of bed"]]
    for c in cuts:
        c["size_text"] = f"{c['len']} x {c['w']} x {c['t']}"
    return {
        "fields": fields, "facts_list": facts_list,
        "size": s, "name": "Raised bed", "facts": facts, "materials": materials, "tools": tools, "steps": steps, "joints": joints, "safety": safety,
        "cuts": cuts, "plan": {"boards": board_plan, "posts": post_plan, "stock": STOCK, "used": round(used * 100)},
        "total": total, "notes": notes, "diag": diag, "mid_posts": mid, "limits": LIMITS,
    }


def build(params=None):
    """The guide for a set of sizes given as a dict (from the page or the API)."""
    p = params or {}
    return guide(p.get("length"), p.get("width"), p.get("height"), p.get("stock"))


def _cost(m):
    if m.get("optional"):
        return 0.0
    if m.get("choose"):
        return m["choose"][0]["price"]
    return m["packs"] * m["price"]


def with_links(g):
    """Shop links on every item, and the cost of each - the shape the guide page expects."""
    mats = []
    for m in g["materials"]:
        m = dict(m)
        if m.get("choose"):
            m["choose"] = [dict(c, links=shops.build_links(c["search"], m["shops"])) for c in m["choose"]]
        elif m.get("search"):
            m["links"] = shops.build_links(m["search"], m["shops"])
        m["cost"] = _cost(m)
        m.pop("shops", None)
        mats.append(m)
    return dict(g, materials=mats)
