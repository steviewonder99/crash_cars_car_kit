# Crash Cars car tool: a panel for Blender that turns a car model into the files a Crash Cars car needs.
# Install: Edit > Preferences > Add-ons > the small arrow in the corner > Install from Disk, and pick this file.
# Then press N in the 3D view and open the "Crash Cars" tab. The guide is in docs/2-blender-tool.md.
#
# Nothing here needs the internet or an AI. It only writes files into the project folder that is picked in the panel.

bl_info = {
    "name": "Crash Cars car tool",
    "author": "Crash Cars",
    "version": (1, 1, 0),
    "blender": (3, 6, 0),
    "location": "3D View > Sidebar (N) > Crash Cars",
    "description": "Splits a car into parts and writes the models, materials and prefab for a Crash Cars car in s&box",
    "category": "Import-Export",
}

import json
import math
import os
import re
import shutil
import uuid

import bpy
from mathutils import Matrix, Vector

INCH = 39.3701  # inches in a metre: s&box works in inches
KIT = "crash_cars_kit"  # the kit's templates, beside the project's Assets folder and not in it: what is in Assets gets published

# ---------------------------------------------------------------------------------------------------------------------
# What a car is made of
# ---------------------------------------------------------------------------------------------------------------------

PARTS = [
    ("NONE", "Not a part", "Left out of the car"),
    ("body", "Body", "Everything that stays on the car: shell, floor, interior, dashboard"),
    ("wheel_fl", "Wheel front left", "Tire, rim and brake disc of the front left wheel"),
    ("wheel_fr", "Wheel front right", "Tire, rim and brake disc of the front right wheel"),
    ("wheel_rl", "Wheel rear left", "Tire, rim and brake disc of the rear left wheel"),
    ("wheel_rr", "Wheel rear right", "Tire, rim and brake disc of the rear right wheel"),
    ("hood", "Hood", "Opens at the windshield, unless you pick something else under How they open"),
    ("trunk", "Trunk or tailgate", "Opens at the top, or at the bottom with Tailgate ticked"),
    ("door_l", "Door left (front)", "Opens at its front edge, unless you pick something else under How they open"),
    ("door_r", "Door right (front)", "Opens at its front edge, unless you pick something else under How they open"),
    ("door_rl", "Door rear left", "Opens at its front edge, unless you pick something else under How they open"),
    ("door_rr", "Door rear right", "Opens at its front edge, unless you pick something else under How they open"),
    ("mirror_l", "Mirror left", "Goes with the left door"),
    ("mirror_r", "Mirror right", "Goes with the right door"),
    ("bumper_f", "Bumper front", ""),
    ("bumper_r", "Bumper rear", ""),
    ("fender_fl", "Fender front left", ""),
    ("fender_fr", "Fender front right", ""),
    ("fender_rl", "Fender rear left", ""),
    ("fender_rr", "Fender rear right", ""),
    ("spoiler", "Spoiler", "Goes with the trunk"),
    ("barn_l", "Cargo door left", "Back door of a van, hinged at the side"),
    ("barn_r", "Cargo door right", "Back door of a van, hinged at the side"),
    ("extra_1", "Extra 1", "Any other bit that can break off, like a side skirt. Or one more door or hatch, if you pick a way to open it"),
    ("extra_2", "Extra 2", "Any other bit that can break off"),
    ("extra_3", "Extra 3", "Any other bit that can break off"),
    ("glass", "Windows (own model)", "The windshield, rear window and other glass that is not on a door or the trunk"),
    ("headlights", "Headlights (own model)", "Headlights that are not on a bumper or fender"),
    ("taillights", "Tail lights (own model)", "Tail lights that are not on a bumper or the trunk"),
    # New ones always at the end: a .blend keeps the place in this list, not the name
    ("extra_4", "Extra 4", "Any other bit that can break off"),
    ("extra_5", "Extra 5", "Any other bit that can break off"),
    ("extra_6", "Extra 6", "Any other bit that can break off"),
]
PART_NAMES = {p[0]: p[1] for p in PARTS}
WHEELS = ("wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr")
PIECES = ("glass", "headlights", "taillights")
PANELS = [p[0] for p in PARTS if p[0] not in ("NONE", "body") + WHEELS + PIECES]

# How a part can open: the names in Crash Cars (Opens on its Car Hinge), and the edge the hinge is on
OPENS = [
    ("FrontEdge", "Front edge", "Hinged at the edge nearest the front of the car"),
    ("RearEdge", "Rear edge", "Hinged at the edge nearest the back of the car: rear-hinged doors, the usual for a hood"),
    ("LeftEdge", "Left edge", "Hinged at the car's left side"),
    ("RightEdge", "Right edge", "Hinged at the car's right side"),
    ("TopEdge", "Top edge", "Hinged at the top: gullwing doors"),
    ("BottomEdge", "Bottom edge", "Hinged at the bottom: a tailgate"),
    ("Scissor", "Scissor", "A door that swings up around its front corner"),
    ("Slide", "Slides back", "A door that slides towards the back of the car, like on a van"),
    ("RedArrow", "Around its marker", "Turns around the arrow of its hinge marker. Add the marker, then move and turn it"),
]
USUAL = [("Usual", "The usual way", "Doors at their front edge, the hood at the windshield, the trunk at the top, cargo doors at their outer edge")]
BREAKS = [("None", "Doesn't open", "It only breaks off")]
EDGES = {"FrontEdge": (1, 0, 0), "RearEdge": (-1, 0, 0), "LeftEdge": (0, 1, 0), "RightEdge": (0, -1, 0), "TopEdge": (0, 0, 1), "BottomEdge": (0, 0, -1)}
CAN_OPEN = ["hood", "trunk", "door_l", "door_r", "door_rl", "door_rr", "barn_l", "barn_r"] + [p for p in PANELS if p.startswith("extra_")]
HINGE = "hinge_"  # an empty called hinge_door_l is where the left door's hinge is

LOOKS = [
    ("PAINT", "Paint", "The body colour. The Painter and the Colour tool work on it, and it scratches"),
    ("GLASS", "Window", "Glass that cracks and breaks"),
    ("TRIM", "Its own pictures", "Keeps the pictures the material has: interior, underside, plastic, engine"),
    ("CUTOUT", "Its own pictures, see-through", "The same, with holes where the picture is see-through: badges, grilles"),
    ("WHEEL", "Wheel", "Rims and tires. The Painter can paint the rims"),
    ("CHROME", "Chrome", "Polished metal"),
    ("MIRROR", "Mirror", "Mirror glass"),
    ("RUBBER", "Black rubber", "Seals, wipers, matte black plastic"),
    ("HEADLAMP", "Headlight that lights up", "The bulb or reflector inside a headlight, not the glass over it"),
    ("TAILLAMP", "Tail light that lights up", "Glows with the headlights and gets bright when braking"),
    ("BRAKELAMP", "Brake light only", "Only lights up when braking, like a third brake light"),
    ("REVERSELAMP", "Reverse light that lights up", "Lights up in reverse"),
    ("LENS", "Clear lamp glass", "The clear cover over a lamp"),
    ("LENS_RED", "Red lamp glass", "A red see-through cover over a lamp"),
    ("LENS_AMBER", "Amber lamp glass", "An amber see-through cover over a lamp"),
]
LOOK_FILE = {
    "PAINT": "paint", "GLASS": "car_glass", "TRIM": "trim", "CUTOUT": "cutout", "WHEEL": "wheel", "CHROME": "chrome", "MIRROR": "mirror",
    "RUBBER": "rubber", "HEADLAMP": "headlamp", "TAILLAMP": "taillamp", "BRAKELAMP": "brakelamp", "REVERSELAMP": "reverselamp",
    "LENS": "lamp_lens", "LENS_RED": "lamp_lens_red", "LENS_AMBER": "lamp_lens_amber",
}
WITH_PICTURES = {"TRIM", "CUTOUT", "WHEEL", "HEADLAMP", "TAILLAMP", "BRAKELAMP", "REVERSELAMP"}
LAMP_LOOKS = {"HEADLAMP": "Headlight", "TAILLAMP": "Brakelight", "REVERSELAMP": "Reverselight", "BRAKELAMP": "HighBrakelight"}

# Crash Cars tells glass from lamps by these words, anywhere in a material's path. So the car's id can't hold them.
WINDOW_WORDS = ("glass", "window")
LAMP_WORDS = ("light", "lamp")

DRIVES = [
    ("FrontEngineRWD", "Front engine, rear drive", ""),
    ("FrontEngineFWD", "Front engine, front drive", ""),
    ("FrontEngineAWD", "Front engine, all-wheel drive", ""),
    ("MidEngineRWD", "Mid engine, rear drive", ""),
    ("MidEngineAWD", "Mid engine, all-wheel drive", ""),
    ("RearEngineRWD", "Rear engine, rear drive", ""),
    ("RearEngineAWD", "Rear engine, all-wheel drive", ""),
]
ENGINES = [
    ("Inline4", "4 cylinders", ""), ("Inline4HighRev", "4 cylinders, high revving", ""), ("Inline4Hot", "4 cylinders, hot hatch", ""),
    ("Inline4Rally", "4 cylinders, rally", ""), ("Inline6Sport", "Straight six", ""), ("Inline6Turbo", "Straight six, turbo", ""),
    ("Inline6TwinTurbo", "Straight six, twin turbo", ""), ("Flat6", "Flat six", ""), ("Flat6Turbo", "Flat six, turbo", ""), ("V6", "V6", ""),
    ("V8Muscle", "V8, muscle car", ""), ("V8Classic", "V8, classic", ""), ("V8Supercharged", "V8, supercharged", ""), ("V8Super", "V8, supercar", ""),
    ("V8GrandTourer", "V8, grand tourer", ""), ("V12", "V12", ""), ("Electric", "Electric", ""),
]
LAMPS = [("Bulb", "Bulb (warm, older cars)", ""), ("Hid", "Xenon (bluish)", ""), ("Led", "LED (cool white)", "")]
FRONTS = [
    ("-Y", "-Y", "Seen from the front with numpad 1. The usual way round in Blender"),
    ("+Y", "+Y", "Seen from the front with ctrl numpad 1"),
    ("+X", "+X", "Seen from the front with numpad 3"),
    ("-X", "-X", "Seen from the front with ctrl numpad 3"),
]
TURN = {"+Y": 0.0, "-Y": math.pi, "+X": math.pi / 2, "-X": -math.pi / 2}

# Empties the tool reads: name, what it is, s&box point kind (None = a seat)
MARKERS = {
    "engine": "Engine", "hood_cam": "HoodCamera", "exhaust_l": "Exhaust", "exhaust_r": "Exhaust",
    "headlight_l": "Headlight", "headlight_r": "Headlight", "brakelight_l": "Brakelight", "brakelight_r": "Brakelight",
    "reverselight_l": "Reverselight", "reverselight_r": "Reverselight", "brakelight_high": "HighBrakelight",
    "eyes_driver": None, "eyes_passenger": None, "eyes_rear_left": None, "eyes_rear_right": None, "steering_wheel": None,
}
SEATS = {"eyes_driver": "driver_seat", "eyes_passenger": "passenger_front", "eyes_rear_left": "passenger_rear_left", "eyes_rear_right": "passenger_rear_right"}
# From a seat's own spot, in inches: the driver's shoulders, and the wrists of hands on a steering wheel from the middle of that wheel
SHOULDERS, WRISTS = Vector((-4.15, 13.6, 30.7)), Vector((-2.45, 6.1, 1.45))
BACKWARDS = ("Exhaust", "Brakelight", "Reverselight", "HighBrakelight")


# ---------------------------------------------------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------------------------------------------------

def slug(text):
    return re.sub(r"_+", "_", re.sub(r"[^a-z0-9]+", "_", text.lower())).strip("_") or "x"


def without(text, words):
    for w in words:
        text = text.replace(w, "")
    return re.sub(r"_+", "_", text).strip("_")


def look_name(mat):
    """The look picked in the panel, or a guess from the material's name while nothing is picked."""
    if mat.crash_look != "AUTO":
        return mat.crash_look
    n = mat.name.lower()
    has = lambda *w: any(x in n for x in w)
    lamp = has("light", "lamp", "lens", "indicator")
    if lamp and has("glass", "lens", "cover"):
        return "LENS_RED" if has("red", "tail", "brake") else "LENS_AMBER" if has("amber", "orange", "indicator") else "LENS"
    if has("headl", "head_l"):
        return "HEADLAMP"
    if has("taill", "tail_l", "rearl", "brakel", "brake_l"):
        return "TAILLAMP"
    if has("reverse"):
        return "REVERSELAMP"
    if has("glass", "window", "windshield", "windscreen") and not lamp:
        return "GLASS"
    if has("chrome"):
        return "CHROME"
    if has("mirror") and not has("body", "paint"):
        return "MIRROR"
    if has("tire", "tyre", "rim", "wheel") and not has("trim", "steering"):
        return "WHEEL"
    if has("rubber", "seal", "wiper"):
        return "RUBBER"
    if has("paint", "carbody", "car_body", "bodywork"):
        return "PAINT"
    return "TRIM"


def part_by_name(name):
    """The part an object's name stands for, or None. Knows this kit's names and the usual others: door_fl_mirror, Bumper_Front, WheelsStock_RR, bonnet."""
    n = slug(re.sub(r"\.\d+$", "", re.sub(r"([a-z])([A-Z])", r"\1_\2", name)))
    hit = next((p for p in sorted(PART_NAMES, key=len, reverse=True) if p != "NONE" and (n == p or n.endswith("_" + p) or n.startswith(p + "_"))), None)
    words = n.split("_")
    has = lambda *w: any(x in words or x + "s" in words for x in w)
    lamp = has("light", "headlight", "taillight", "brakelight", "lamp", "headlamp", "taillamp")
    if hit and hit != "body" and not (hit == "glass" and lamp):  # headlight_glass goes with the headlights
        return hit
    left = has("l", "left", "fl", "rl", "lf", "lr", "bl")
    right = has("r", "right", "fr", "rr", "rf", "br")
    rear = has("rear", "back", "rl", "rr", "lr", "br", "bl")
    front = has("front", "fl", "fr", "lf", "rf")
    side = "l" if left and not right else "r" if right and not left else ""
    if has("mirror") and side:
        return "mirror_" + side
    if has("glass", "window", "windshield", "windscreen") and not lamp:
        return "glass" if not has("door") else "door_" + ("r" if rear else "") + side if side else None
    if has("door") and side:
        return "door_" + ("r" if rear else "") + side
    if has("wheel", "tire", "tyre", "rim") and not has("steering", "well", "arch") and side and front != rear:
        return "wheel_" + ("f" if front else "r") + side
    if has("fender", "wing", "quarter") and side and front != rear:
        return "fender_" + ("f" if front else "r") + side
    if has("bumper") and (front or rear or right):
        return "bumper_" + ("f" if front else "r")
    if has("hood", "bonnet"):
        return "hood"
    if has("trunk", "boot", "tailgate", "decklid"):
        return "trunk"
    if has("spoiler"):
        return "spoiler"
    if has("headlight", "headlamp"):
        return "headlights"
    if has("taillight", "taillamp", "brakelight"):
        return "taillights"
    return hit if hit != "glass" else None


def car_objects(scene):
    return [o for o in scene.objects if o.type == "MESH" and o.crash_part != "NONE"]


def parts_of(scene):
    found = {}
    for o in car_objects(scene):
        found.setdefault(o.crash_part, []).append(o)
    return found


def materials_of(scene):
    mats = {}
    for o in car_objects(scene):
        for s in o.material_slots:
            if s.material:
                mats[s.material.name] = s.material
    return [mats[k] for k in sorted(mats, key=str.lower)]


def project_folder(s):
    """The s&box project's folder, from whatever folder in it was picked. '' when it isn't one with the kit in it."""
    path = os.path.normpath(bpy.path.abspath(s.project)) if s.project else ""
    if os.path.isfile(path):
        path = os.path.dirname(path)
    while path and path != ".":
        if os.path.isdir(os.path.join(path, KIT, "materials")) and os.path.isdir(os.path.join(path, "Assets")):
            return path
        up = os.path.dirname(path)
        path = up if up != path else ""
    return ""


def strangers(s):
    """Files in Assets that are not in a car's own folder. Everybody's addons share one set of folders in the game, so these can replace a file of
    Crash Cars or of somebody else."""
    assets, found = os.path.join(project_folder(s), "Assets"), []
    for folder, _, files in os.walk(assets):
        rel = os.path.relpath(folder, assets).replace("\\", "/")
        for f in files:
            own = rel.startswith("cars/") or (rel == "scenes" and not f.startswith("testing_scene"))
            if not own or f.endswith((".shader", ".shader_c", ".hlsl", ".csx")):
                found.append(f if rel == "." else f"{rel}/{f}")
    return found


def world_corners(objects):
    deps = bpy.context.evaluated_depsgraph_get()
    for o in objects:
        ev = o.evaluated_get(deps)
        me = ev.to_mesh()
        mw = o.matrix_world
        for v in me.vertices:
            yield mw @ v.co
        ev.to_mesh_clear()


def box(points):
    lo, hi = Vector((1e9, 1e9, 1e9)), Vector((-1e9, -1e9, -1e9))
    for p in points:
        for i in range(3):
            lo[i] = min(lo[i], p[i])
            hi[i] = max(hi[i], p[i])
    return lo, hi


def middle(b):
    return (b[0] + b[1]) * 0.5


def to_car(scene):
    """The matrix that puts the car where the game wants it: metres, front to +Y, midway between the axles, wheels on the ground."""
    s = scene.crash_cars
    m = Matrix.Rotation(TURN[s.front], 4, "Z") @ Matrix.Scale(s.size, 4)
    wheels = {w: box(m @ p for p in world_corners(o)) for w, o in parts_of(scene).items() if w in WHEELS}
    if not wheels:
        return m
    front = [middle(b) for w, b in wheels.items() if w[6] == "f"]
    rear = [middle(b) for w, b in wheels.items() if w[6] == "r"]
    every = [middle(b) for b in wheels.values()]
    axle = lambda l: sum(p.y for p in l) / len(l)
    y = (axle(front) + axle(rear)) * 0.5 if front and rear else axle(every)
    lefts, rights = [p.x for p in every if p.x < 0], [p.x for p in every if p.x >= 0]
    if len(every) == 4:
        x = sum(p.x for p in every) / 4
    else:
        x = 0.0
    z = min(b[0].z for b in wheels.values())
    return Matrix.Translation((-x, -y, -z)) @ m


def inches(p):
    """Blender metres (front +Y) to s&box inches (front +X, left +Y)."""
    return Vector((p.y * INCH, -p.x * INCH, p.z * INCH))


def inch_box(b):
    lo, hi = inches(b[0]), inches(b[1])
    return Vector((lo.x, hi.y, lo.z)), Vector((hi.x, lo.y, hi.z))


def opens_of(s, part):
    return getattr(s, "opens_" + part)


def hinge_marker(part):
    return next((o for o in bpy.context.scene.objects if o.type == "EMPTY" and o.name.split(".")[0] == HINGE + part), None)


def facing(part, b, tailgate):
    """The way a part faces, in inches. The side away from its hinge goes that way. The same rules as in Crash Cars."""
    size, mid = b[1] - b[0], middle(b)
    if part.startswith("door_"):
        return Vector((0, -1 if part in ("door_r", "door_rr") else 1, 0))
    if part == "hood":
        return Vector((0, 0, 1))
    if part.startswith("barn_") or (part == "trunk" and tailgate):
        return Vector((-1, 0, 0))
    if size.z <= size.x and size.z <= size.y:
        return Vector((0, 0, 1))
    if size.x <= size.y:
        return Vector((1 if mid.x > 0 and part != "trunk" else -1, 0, 0))
    return Vector((0, 1 if mid.y > 0 else -1, 0))


def fits(part, opens, b, tailgate):
    """A part has no hinge edge on the side it faces: a hood that lies flat has no top edge."""
    return opens not in EDGES or abs(Vector(EDGES[opens]).dot(facing(part, b, tailgate))) < 0.5


def hinge_spot(part, opens, points, b, tailgate):
    """Where the game would put this hinge by itself, near enough to start moving it from there."""
    face, mid = facing(part, b, tailgate), middle(b)
    if opens == "Usual":
        opens = {"hood": "RearEdge", "trunk": "BottomEdge" if tailgate else "FrontEdge", "barn_l": "LeftEdge", "barn_r": "RightEdge"}.get(part, "FrontEdge")
    if opens in ("Scissor", "Slide"):
        opens = "FrontEdge"
    if opens not in EDGES or not fits(part, opens, b, tailgate):
        return mid
    edge = Vector(EDGES[opens])
    side = edge.x != 0 and face.y != 0
    height = b[1].z - b[0].z
    low, high = (b[0].z + height * 0.15, b[0].z + height * 0.5) if side else (-1e9, 1e9)  # below the window, where a door's hinges are
    near = [p for p in points if low <= p.z <= high] or points
    far = max(p.dot(edge) for p in near)
    inner = -1 if edge.z > 0 and face.y != 0 else 1  # a gullwing door reaches onto the roof and is hinged there
    outer = max(p.dot(face) * inner for p in near if p.dot(edge) >= far - 3)
    spot = mid.copy()
    if side:
        spot.z = (low + high) / 2
    spot += edge * (far - 1 - spot.dot(edge))
    return spot + face * ((outer - 1.5) * inner - spot.dot(face))


# ---------------------------------------------------------------------------------------------------------------------
# The check
# ---------------------------------------------------------------------------------------------------------------------

def check(scene):
    """Everything that is wrong (ERROR: can't export) or looks wrong (WARNING), in plain words."""
    s, out = scene.crash_cars, []
    err = lambda t: out.append(("ERROR", t))
    warn = lambda t: out.append(("WARNING", t))
    if not project_folder(s):
        err(f"Project: pick the folder of your copy of the starter project. It has to hold the folders Assets and {KIT}")
    else:
        odd = strangers(s)
        if odd:
            warn(f"Publishing: {len(odd)} file(s) in Assets are not in a car's own folder, like {odd[0]}. They can replace files of Crash Cars or other addons for everybody who has yours. Take them out, or move them into cars/{s.car_id}")
    if not s.car_name.strip():
        err("Name: give the car a name")
    if not re.fullmatch(r"[a-z][a-z0-9_]{2,40}", s.car_id):
        err("Id: small letters, numbers and _ only, starting with a letter, at least 3 of them (for example bobs_roadster)")
    for w in WINDOW_WORDS + LAMP_WORDS + ("paint2",):
        if w in s.car_id:
            err(f"Id: it can't have '{w}' in it, the game would take the car's materials for something else")
    parts = parts_of(scene)
    if "body" not in parts:
        err("Parts: nothing is the Body yet")
    lost = [w for w in WHEELS if w not in parts]
    if lost:
        err("Parts: missing " + ", ".join(PART_NAMES[w] for w in lost) + ". The four wheels have to be separate")
    if out and any(k == "ERROR" and t.startswith("Parts") for k, t in out):
        return out

    m = to_car(scene)
    boxes = {p: inch_box(box(m @ c for c in world_corners(o))) for p, o in parts.items()}
    empty = [PART_NAMES[p] for p, b in boxes.items() if b[0].x > b[1].x]
    if empty:
        err("Parts: no faces in " + ", ".join(empty))
        return out
    mid = {p: middle(b) for p, b in boxes.items()}
    ahead = min(mid["wheel_fl"].x - mid["wheel_rl"].x, mid["wheel_fr"].x - mid["wheel_rr"].x)
    apart = min(mid["wheel_fl"].y - mid["wheel_fr"].y, mid["wheel_rl"].y - mid["wheel_rr"].y)
    base = (boxes["wheel_fl"][1] - boxes["wheel_fl"][0]).z  # a wheel's height: whatever the size is, axles are further apart than that
    if abs(ahead) < base:
        err("Direction: the car is sideways. Pick another 'Front of the car'")
    elif ahead < 0:
        err("Direction: the front wheels are behind the rear wheels. Pick another 'Front of the car', or the wheels are swapped")
    elif apart < 0:
        err("Direction: the left wheels are on the right (left is the car's own left, as if you sit in it)")
    else:
        for p in boxes:
            if p in WHEELS or p == "body":
                continue
            left = p.endswith(("_l", "_fl", "_rl"))
            right = p.endswith(("_r", "_fr", "_rr")) and p != "bumper_r"
            if (left and mid[p].y < -2) or (right and mid[p].y > 2):
                warn(f"{PART_NAMES[p]}: it is on the other side of the car")
        if "bumper_f" in mid and mid["bumper_f"].x < 0 or "bumper_r" in mid and mid["bumper_r"].x > 0:
            warn("Bumpers: front and rear look swapped")
    lo = Vector([min(b[0][i] for b in boxes.values()) for i in range(3)])
    hi = Vector([max(b[1][i] for b in boxes.values()) for i in range(3)])
    length = (hi.x - lo.x) / INCH
    if length < 2.2 or length > 14:
        err(f"Size: the car is {length:.2f} m long. Change 'Size' until that is right (most cars are 4 to 5 m)")
    elif length < 3 or length > 6.5:
        warn(f"Size: the car is {length:.2f} m long. Fine for something tiny or a truck or bus")
    low = [b[0].z for p, b in boxes.items() if p in WHEELS]
    if max(low) - min(low) > 2:
        warn("Wheels: they don't stand on the same height")
    for p, b in boxes.items():
        if p not in WHEELS and b[0].z < -1:
            warn(f"{PART_NAMES[p]}: it goes {-b[0].z:.1f} inches into the ground")

    for p in CAN_OPEN:
        mark = hinge_marker(p)
        if p not in parts:
            if mark:
                warn(f"{mark.name}: there is no {PART_NAMES[p]}, so this hinge does nothing")
            continue
        how = opens_of(s, p)
        if how == "RedArrow" and not mark:
            warn(f"{PART_NAMES[p]}: it opens around its marker, but it has none. Press the button beside it under How they open")
        elif how == "None" and mark:
            warn(f"{mark.name}: {PART_NAMES[p]} doesn't open. Pick a way under How they open")
        elif not fits(p, how, boxes[p], s.tailgate):
            warn(f"{PART_NAMES[p]}: it has no {dict((o[0], o[1]) for o in OPENS)[how].lower()} to hinge at, so it opens the usual way")
    for o in scene.objects:
        name = o.name.split(".")[0]
        if o.type == "EMPTY" and name.startswith(HINGE) and name[len(HINGE):] not in CAN_OPEN:
            warn(f"{o.name}: only doors, the hood, the trunk and extras can have a hinge")

    looks, bare, no_uv, tris = {}, [], [], 0
    for p, objects in parts.items():
        for o in objects:
            tris += sum(max(len(f.vertices) - 2, 0) for f in o.data.polygons)
            if not o.material_slots or any(sl.material is None for sl in o.material_slots):
                bare.append(o.name)
            if not o.data.uv_layers and any(sl.material and look_name(sl.material) in WITH_PICTURES for sl in o.material_slots):
                no_uv.append(o.name)
            for sl in o.material_slots:
                if sl.material:
                    looks.setdefault(look_name(sl.material), set()).add(p)
    if bare:
        warn("Materials: none on (part of) " + ", ".join(bare[:4]) + ("..." if len(bare) > 4 else "") + ". Those faces turn into black rubber")
    if no_uv:
        warn("Pictures: no UV map on " + ", ".join(no_uv[:4]) + ("..." if len(no_uv) > 4 else "") + ", so its pictures won't sit right")
    if "GLASS" not in looks:
        warn("Windows: no material is set to Window, so nothing can break")
    if "PAINT" not in looks:
        warn("Paint: no material is set to Paint, so the Painter can't colour this car")
    if "HEADLAMP" not in looks:
        warn("Headlights: no material is set to 'Headlight that lights up'. The beams still work, the lamps themselves stay dark")
    if tris > 150000:
        warn(f"Detail: {tris:,} triangles is a lot. The cars in Crash Cars are far lighter, and several of these at once will be slow")
    forgotten = [o.name for o in scene.objects if o.type == "MESH" and o.crash_part == "NONE" and o.visible_get()]
    if forgotten:
        warn(f"Left out: {len(forgotten)} object(s) without a part, like " + ", ".join(forgotten[:4]))
    return out


# ---------------------------------------------------------------------------------------------------------------------
# Pictures and materials
# ---------------------------------------------------------------------------------------------------------------------

def shader_node(mat):
    if not mat.use_nodes or not mat.node_tree:
        return None
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def picture_behind(socket):
    """The picture that feeds a socket, and which channel of it ('' = the whole picture)."""
    if socket is None or not socket.is_linked:
        return None, ""
    todo, seen = [(socket.links[0], "")], set()
    while todo:
        link, channel = todo.pop(0)
        node = link.from_node
        if node.name in seen:
            continue
        seen.add(node.name)
        if node.type == "TEX_IMAGE" and node.image:
            return node.image, ("A" if link.from_socket.name == "Alpha" else channel)
        if node.type in ("SEPARATE_COLOR", "SEPRGB"):
            channel = {"Red": "R", "Green": "G", "Blue": "B", "R": "R", "G": "G", "B": "B"}.get(link.from_socket.name, "")
        for i in node.inputs:
            if i.is_linked:
                todo.append((i.links[0], channel))
    return None, ""


def save_pixels(path, width, height, pixels):
    img = bpy.data.images.new("crash_cars_temp", width, height, alpha=False)
    try:
        img.colorspace_settings.name = "Non-Color"  # the numbers go into the file as they are
        img.pixels.foreach_set(pixels)
        img.file_format = "PNG"
        img.filepath_raw = path
        img.save()
    finally:
        bpy.data.images.remove(img)


def save_colour(path, rgb):
    save_pixels(path, 4, 4, [c for _ in range(16) for c in (rgb[0], rgb[1], rgb[2], 1.0)])


def save_picture(img, channel, path_without_end, log):
    """Copies a picture into the car's folder and gives back its file name, or None."""
    src = bpy.path.abspath(img.filepath, library=img.library) if img.filepath else ""
    end = os.path.splitext(src)[1].lower()
    if not channel and not img.packed_file and os.path.isfile(src) and end in (".png", ".jpg", ".jpeg", ".tga"):
        path = path_without_end + (".jpg" if end == ".jpeg" else end)
        if os.path.abspath(src) != os.path.abspath(path):
            shutil.copyfile(src, path)
        return path
    path = path_without_end + ".png"
    if not img.has_data and not img.packed_file:
        try:
            img.reload()
        except RuntimeError:
            pass
    w, h = img.size
    if not w or not h:
        log.append(f"The picture {img.name} can't be found, the material gets a plain colour. File > External Data > Find Missing Files helps")
        return None
    import numpy
    data = numpy.empty(w * h * 4, dtype=numpy.float32)
    img.pixels.foreach_get(data)
    if channel:
        one = data.reshape(-1, 4)[:, "RGBA".index(channel)]
        data = numpy.column_stack([one, one, one, numpy.ones_like(one)]).astype(numpy.float32).ravel()
        save_pixels(path, w, h, data)
        return path
    copy = img.copy()
    try:
        copy.file_format = "PNG"
        copy.filepath_raw = path
        copy.save()
    finally:
        bpy.data.images.remove(copy)
    return path


def height_to_normal(img, path):
    """Many car packs have a height picture (grey) where a normal map (blue) belongs. Makes a normal map of one, or gives back False if it isn't grey."""
    import numpy
    w, h = img.size
    if not w or not h:
        return False
    data = numpy.empty(w * h * 4, dtype=numpy.float32)
    img.pixels.foreach_get(data)
    data = data.reshape(h, w, 4)
    if max(numpy.abs(data[..., 0] - data[..., 1]).max(), numpy.abs(data[..., 0] - data[..., 2]).max()) > 0.1:
        return False
    high = data[..., 0]
    x = (numpy.roll(high, 1, 1) - numpy.roll(high, -1, 1)) * 2.0
    y = (numpy.roll(high, 1, 0) - numpy.roll(high, -1, 0)) * 2.0
    long = numpy.sqrt(x * x + y * y + 1.0)
    data[..., 0], data[..., 1], data[..., 2], data[..., 3] = x / long * 0.5 + 0.5, y / long * 0.5 + 0.5, 0.5 / long + 0.5, 1.0
    save_pixels(path, w, h, data.ravel())
    return True


def keep_picture(img, channel, folder, log, normal=False):
    """Puts a picture into the car's folder under its own name, once, however many materials use it. Gives back the file, or None."""
    key = (img.name, channel, normal)
    saved = folder["saved"]
    if key not in saved:
        stem = slug(re.sub(r"\.(png|jpe?g|tga|tiff?|bmp|dds|webp|exr|psd)(?=\.|$)", "", img.name, flags=re.I)) + ("_" + channel.lower() if channel else "")
        taken = {os.path.splitext(p)[0] for p in saved.values() if p}
        base, i = os.path.join(folder["materials"], stem), 2
        while base in taken:
            base, i = os.path.join(folder["materials"], f"{stem}_{i}"), i + 1
        path = None
        if normal:
            save = re.sub(r"_(height|bump|normal)(?=_|$)", "", base) + "_normal"
            if height_to_normal(img, save + ".png"):
                path = save + ".png"
                log.append(f"{img.name} is a height picture, so {os.path.basename(path)} was made of it")
        saved[key] = path or save_picture(img, channel, base, log)
    return saved[key]


def srgb(v):
    v = min(max(v, 0.0), 1.0)
    return v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055


def set_line(text, key, value):
    line = f'\t{key} "{value}"'
    new, n = re.subn(rf'^\t{key} "[^"]*"', lambda _: line, text, count=1, flags=re.M)
    return new if n else text.rstrip().rstrip("}").rstrip() + "\n" + line + "\n}\n"


def material_file(mat, look, used):
    """The name of a material's file. Windows have 'glass' in it and never 'light' or 'lamp', lamps the other way round."""
    if mat is None:
        base = "bare"
    else:
        base = without(slug(mat.name), WINDOW_WORDS + LAMP_WORDS + ("paint2",))
    name = LOOK_FILE[look]
    base = "_".join(w for w in base.split("_") if w not in name.split("_"))  # a wheel material called Wheel is wheel, not wheel_wheel
    name += "_" + base if base else ""
    n, i = name, 2
    while n in used:
        n, i = f"{name}_{i}", i + 1
    used.add(n)
    return n


def write_material(mat, look, name, folder, rel, log):
    """Writes one .vmat from the kit's template of its look, with the material's own pictures where the look has them."""
    with open(os.path.join(folder["kit"], "materials", LOOK_FILE[look] + ".vmat"), encoding="utf-8") as f:
        text = f.read()
    # The kit's pictures and shaders go into the car's own folder: at one shared place, everybody's cars would replace each other's
    text = text.replace("cars/CARID/", rel)
    for pic in re.findall(re.escape(rel) + r"materials/kit/([\w.]+)", text):
        os.makedirs(os.path.join(folder["materials"], "kit"), exist_ok=True)
        shutil.copyfile(os.path.join(folder["kit"], "shaders" if pic.endswith(".shader") else "textures", pic), os.path.join(folder["materials"], "kit", pic))
    text = f"// {mat.name if mat else 'faces without a material'}: made by the Crash Cars Blender tool. Yours to change, it is not overwritten\n" + re.sub(r"\A(//.*\n)+", "", text)
    node = shader_node(mat) if mat else None
    keep = look in WITH_PICTURES or (look == "PAINT" and mat is not None and mat.crash_keep_picture)
    if keep and mat is not None:
        if look != "PAINT":
            text = set_line(text, "g_vColorTint", "[1 1 1 0]")
        base = os.path.join(folder["materials"], name)
        at = lambda path: rel + "materials/" + os.path.basename(path)
        colour = node.inputs.get("Base Color") if node else None
        img, channel = picture_behind(colour)
        path = keep_picture(img, "", folder, log) if img else None
        if path is None:
            c = colour.default_value if colour else mat.diffuse_color
            path = base + "_color.png"
            save_colour(path, [srgb(c[i]) for i in range(3)])
        text = set_line(text, "TextureColor", at(path))
        img, _ = picture_behind(node.inputs.get("Normal")) if node else (None, "")
        path = keep_picture(img, "", folder, log, normal=True) if img else None
        if path:
            text = set_line(text, "TextureNormal", at(path))
        if look != "PAINT":
            rough = node.inputs.get("Roughness") if node else None
            img, channel = picture_behind(rough)
            path = keep_picture(img, channel, folder, log) if img else None
            if path is None:
                r = rough.default_value if rough else 0.5
                path = base + "_rough.png"
                save_colour(path, [r, r, r])
            text = set_line(text, "TextureRoughness", at(path))
            text = set_line(text, "g_flRoughnessScaleFactor", "1")
            metal = node.inputs.get("Metallic") if node else None
            img, channel = picture_behind(metal)
            path = keep_picture(img, channel, folder, log) if img and look != "WHEEL" else None
            if path:
                text = set_line(text, "TextureMetalness", at(path))
                text = set_line(text, "g_flMetalness", "1")
            elif metal and not img:
                text = set_line(text, "g_flMetalness", f"{metal.default_value:.3f}")
    with open(os.path.join(folder["materials"], name + ".vmat"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


# ---------------------------------------------------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------------------------------------------------

MODEL = """<!-- kv3 encoding:text:version{e21c7f3c-8a33-41c5-9977-a76d3a32aa0d} format:modeldoc30:version{8c2d7a91-9c42-4bf0-883a-5a3b1762d4f1} -->
{
	rootNode =
	{
		_class = "RootNode"
		children =
		[
			{
				_class = "MaterialGroupList"
				children =
				[
					{
						_class = "DefaultMaterialGroup"
						remaps =
						[
%REMAPS%						]
						use_global_default = false
						global_default_material = "materials/default.vmat"
					},
				]
			},
			{
				_class = "RenderMeshList"
				children =
				[
					{
						_class = "RenderMeshFile"
						filename = "%FBX%"
						import_translation = [ 0.0, 0.0, 0.0 ]
						import_rotation = [ 0.0, 180.0, 0.0 ]
						import_scale = 0.393701
						align_origin_x_type = "None"
						align_origin_y_type = "None"
						align_origin_z_type = "None"
						parent_bone = ""
						import_filter =
						{
							exclude_by_default = false
							exception_list = [  ]
						}
					},
				]
			},
		]
		model_archetype = ""
		primary_associated_entity = ""
		anim_graph_name = ""
		base_model_name = ""
	}
}
"""


def write_model(path, fbx, remaps):
    e = "\t" * 7
    lines = "".join(f'{e}{{\n{e}\tfrom = "{a}.vmat"\n{e}\tto = "{b}"\n{e}}},\n' for a, b in sorted(remaps.items()))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(MODEL.replace("%REMAPS%", lines).replace("%FBX%", fbx))


def build_part(objects, m, stand_ins, bare):
    """One new object with everything of a part joined, in the game's place. The originals stay as they are."""
    deps = bpy.context.evaluated_depsgraph_get()
    made = []
    for o in objects:
        ev = o.evaluated_get(deps)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=deps)
        mats = [sl.material for sl in o.material_slots] or [None]
        full = m @ o.matrix_world
        me.transform(full)
        if full.determinant() < 0:
            me.flip_normals()
        # One UV map with one name, or joining makes a second one that some faces have and some don't. No vertex colours: the game keeps damage there
        layer = next((u for u in me.uv_layers if u.active_render), None)
        for u in [u.name for u in me.uv_layers if layer is None or u.name != layer.name]:
            me.uv_layers.remove(me.uv_layers[u])
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")
        me.uv_layers[0].name = "UVMap"
        for a in [a.name for a in getattr(me, "color_attributes", [])]:
            me.color_attributes.remove(me.color_attributes[a])
        # Only the materials that faces use, once each. materials.clear() puts every face on the first one, so the faces are noted down before
        wanted, order = [], []
        for f in me.polygons:
            mat = mats[min(f.material_index, len(mats) - 1)]
            mat = stand_ins[mat.name] if mat else bare
            if mat not in order:
                order.append(mat)
            wanted.append(order.index(mat))
        me.materials.clear()
        for mat in order:
            me.materials.append(mat)
        me.polygons.foreach_set("material_index", wanted)
        new = bpy.data.objects.new("crash_cars_temp", me)
        bpy.context.scene.collection.objects.link(new)
        made.append(new)
    if len(made) > 1:
        rest = [o.data for o in made[1:]]
        with bpy.context.temp_override(active_object=made[0], object=made[0], selected_objects=made, selected_editable_objects=made):
            bpy.ops.object.join()
        for me in rest:
            bpy.data.meshes.remove(me)
    return made[0]


def lamp_spots(objects, m, looks):
    """Where the lit lamp faces of a part are: look -> list of (area, middle) in inches."""
    spots = {}
    for o in objects:
        full = m @ o.matrix_world
        for f in o.data.polygons:
            if f.material_index >= len(o.material_slots):
                continue
            mat = o.material_slots[f.material_index].material
            look = looks.get(mat.name) if mat else None
            if look in LAMP_LOOKS:
                spots.setdefault(look, []).append((f.area, inches(full @ f.center)))
    return spots


# ---------------------------------------------------------------------------------------------------------------------
# The prefab
# ---------------------------------------------------------------------------------------------------------------------

def numbers(v):
    return ",".join(f"{round(x, 3):g}" for x in v)


def fresh_ids(text):
    """New ids for everything in the template, or two cars would share them."""
    ids = {}
    for old in re.findall(r'"__guid": "([0-9a-f-]{36})"', text):
        ids.setdefault(old, str(uuid.uuid4()))
    return re.sub(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", lambda x: ids.get(x.group(0), x.group(0)), text)


def child(node, name):
    return next((c for c in node["Children"] if c["Name"] == name), None)


def component(node, kind):
    return next((c for c in node["Components"] if c["__type"] == kind), None)


def guesses(low, high):
    """The same guesses Crash Cars makes for a car without points."""
    half, cy = (high.y - low.y) / 2, (high.y + low.y) / 2
    z = lambda share: low.z + (high.z - low.z) * share
    x = lambda share: low.x + (high.x - low.x) * share
    return {
        "engine": Vector((x(0.82), cy, z(0.6))), "hood_cam": Vector((x(0.65), cy, z(0.78))),
        "exhaust_l": Vector((low.x + 2, cy + half * 0.5, z(0.12))), "exhaust_r": Vector((low.x + 2, cy - half * 0.5, z(0.12))),
        "headlight_l": Vector((high.x - 8, cy + half * 0.65, z(0.4))), "headlight_r": Vector((high.x - 8, cy - half * 0.65, z(0.4))),
        "brakelight_l": Vector((low.x + 4, cy + half * 0.7, z(0.52))), "brakelight_r": Vector((low.x + 4, cy - half * 0.7, z(0.52))),
        "reverselight_l": Vector((low.x + 4, cy + half * 0.65 - 2, z(0.5))), "reverselight_r": Vector((low.x + 4, cy - half * 0.65 + 2, z(0.5))),
        "eyes_driver": Vector((-3, half * 0.38, high.z - 8)), "eyes_passenger": Vector((-3, -half * 0.38, high.z - 8)),
        "steering_wheel": Vector((15, half * 0.38, high.z - 23)),
        "eyes_rear_left": Vector((-37, half * 0.38, high.z - 9)), "eyes_rear_right": Vector((-37, -half * 0.38, high.z - 9)),
    }


def lamp_points(spots):
    """Lamp points from the faces that light up: left and right middle, and the part most of it is on."""
    points = {}
    for look, stem in (("HEADLAMP", "headlight"), ("TAILLAMP", "brakelight"), ("REVERSELAMP", "reverselight")):
        for side, sign in (("l", 1), ("r", -1)):
            total, at, on = 0.0, Vector(), {}
            for part, found in spots.items():
                for area, p in found.get(look, []):
                    if p.y * sign > 1:
                        total += area
                        at += p * area
                        on[part] = on.get(part, 0) + area
            if total > 0:
                points[f"{stem}_{side}"] = (at / total, max(on, key=on.get))
    total, at, on = 0.0, Vector(), {}
    for part, found in spots.items():
        for area, p in found.get("BRAKELAMP", []):
            total += area
            at += p * area
            on[part] = on.get(part, 0) + area
    if total > 0:
        points["brakelight_high"] = (at / total, max(on, key=on.get))
    return points


def write_prefab(scene, path, rel, boxes, spots, parts, m):
    s = scene.crash_cars
    with open(os.path.join(project_folder(s), KIT, "starter.prefab"), encoding="utf-8") as f:
        data = json.loads(fresh_ids(f.read()))
    root = data["RootObject"]
    root["Name"] = s.car_id
    car, custom = component(root, "CrashCarBurnoutCar"), component(root, "CrashCarCustomCar")
    car["Car"] = s.car_name.strip()
    car["Weight"] = s.weight
    car["TopSpeedMph"] = s.top_speed
    car["RandomPaint"] = any(look_name(x) == "PAINT" for x in materials_of(scene))
    front = {"FWD": 100, "RWD": 0, "AWD": -1}[s.drive[-3:]]
    car["FrontDrivePercent"] = front
    component(root, "Sandbox.Rigidbody")["MassOverride"] = s.weight
    panels = [p for p in PANELS if p in parts]
    custom.update({
        "Folder": rel + "models/", "Prefix": s.car_id + "_", "Panels": ", ".join(panels), "Pieces": ", ".join(p for p in PIECES if p in parts),
        "OnBody": ", ".join(p for p, host in (("mirror_l", "door_l"), ("mirror_r", "door_r"), ("spoiler", "trunk")) if p in parts and host not in parts),
        "Tailgate": s.tailgate, "Drive": s.drive, "Engine": s.engine, "Headlamps": s.headlamps, "Taillamps": s.taillamps,
    })

    # Where the points go: an empty in Blender wins, then the lamp faces, then a guess from the car's size
    low = Vector([min(b[0][i] for b in boxes.values()) for i in range(3)])
    high = Vector([max(b[1][i] for b in boxes.values()) for i in range(3)])
    places = {k: (v, "") for k, v in guesses(low, high).items()}
    lit = lamp_points(spots)
    places.update(lit)
    marked = {o.name.split(".")[0]: inches(m @ o.matrix_world.translation) for o in scene.objects if o.type == "EMPTY" and o.name.split(".")[0] in MARKERS}
    for k, p in marked.items():
        places[k] = (p, places[k][1] if k in lit else "")
    any_exhaust = [k for k in marked if k.startswith("exhaust")]

    old = {c["Name"]: c for c in root["Children"]}
    template = old["engine"]
    seats, points = [], []
    wanted = {"1": 1, "2": 2, "4": 4}[s.seats]
    for i, (eyes, name) in enumerate(SEATS.items()):
        if i >= wanted or name not in old:
            continue
        seat = old[name]
        eye = child(seat, "eye")
        base = Vector([float(x) for x in seat["Position"].split(",")])
        eye_at = Vector([float(x) for x in eye["Position"].split(",")])
        seat["Position"] = numbers(places[eyes][0] - eye_at)
        # The spots to get out at stay where they are beside the car
        shift = (places[eyes][0] - eye_at) - base
        for spot in ("left", "right", "back"):
            ex = child(child(seat, "exit"), spot) if child(seat, "exit") else child(seat, spot)
            if ex:
                ex["Position"] = numbers(Vector([float(x) for x in ex["Position"].split(",")]) - shift)
        if i == 0 and "steering_wheel" in marked:  # the driver's hands go on it, and the arms stretch as far as that takes
            at = marked["steering_wheel"] - places[eyes][0] + eye_at
            for hand, side in (("hand_l", 1), ("hand_r", -1)):
                child(seat, hand)["Position"] = numbers(at + Vector((WRISTS.x, WRISTS.y * side, WRISTS.z)))
            far = (at + Vector((WRISTS.x, 0, WRISTS.z)) - Vector((SHOULDERS.x, at.y, SHOULDERS.z))).length
            component(root, "CrashCarBurnoutSeat")["ArmReach"] = round(min(max(far - 18, 0), 7), 1)
        seats.append(seat)
    for name, kind in MARKERS.items():
        if kind is None or name not in places:
            continue
        if name.startswith("exhaust") and (s.engine == "Electric" and not any_exhaust or any_exhaust and name not in any_exhaust):
            continue
        p = json.loads(json.dumps(template))
        p["__guid"] = str(uuid.uuid4())
        p["Name"] = name
        p["Position"] = numbers(places[name][0])
        p["Rotation"] = "0,0,1,0" if kind in BACKWARDS else "0,0,0,1"
        c = component(p, "CrashCarPoint")
        c["__guid"] = str(uuid.uuid4())
        c["Kind"] = kind
        c["AttachedTo"] = places[name][1] if places[name][1] in panels else ""
        points.append(p)
    for part in CAN_OPEN:
        how, mark = opens_of(s, part), hinge_marker(part)
        if part not in parts or how == "None" or (how == "Usual" and not mark):
            continue
        p = json.loads(json.dumps(template))
        p["__guid"] = str(uuid.uuid4())
        p["Name"] = HINGE + part
        p["Position"], p["Rotation"] = "0,0,0", "0,0,0,1"  # at the car's middle: the game finds the spot
        if mark:
            at = m @ mark.matrix_world
            p["Position"] = numbers(inches(at.translation))
            turn = Vector((1, 0, 0)).rotation_difference(inches(at.to_3x3() @ Vector((0, 0, 1))).normalized())
            p["Rotation"] = ",".join(f"{round(x, 6):g}" for x in (turn.x, turn.y, turn.z, turn.w))
        p["Components"] = [{"__type": "CrashCarHinge", "__guid": str(uuid.uuid4()), "__enabled": True, "Flags": 0, "Part": part, "Opens": how, "Furthest": 0}]
        points.append(p)
    root["Children"] = seats[:1] + points + seats[1:]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2)


def write_entity(s, path, rel):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({
            "Prefab": f"{rel}{s.car_id}.prefab", "Title": s.car_name.strip(), "Description": s.about.strip(), "Category": "Crash Cars",
            "IncludeCode": True, "Developer": False, "__references": [], "__version": 0,
        }, f, indent=2)


# ---------------------------------------------------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------------------------------------------------

def export(scene, only_models=False):
    """Writes the car. Returns a list of notes."""
    s, log = scene.crash_cars, []
    rel = f"cars/{s.car_id}/"
    assets = os.path.join(project_folder(s), "Assets")
    root = os.path.join(assets, "cars", s.car_id)
    folder = {"kit": os.path.join(project_folder(s), KIT), "models": os.path.join(root, "models"), "materials": os.path.join(root, "materials"), "saved": {}}
    os.makedirs(folder["models"], exist_ok=True)
    os.makedirs(folder["materials"], exist_ok=True)
    parts, m = parts_of(scene), to_car(scene)

    used, stand_ins, files, looks = set(), {}, {}, {}
    temp = []
    unit = scene.unit_settings.scale_length
    selected, active = list(bpy.context.selected_objects), bpy.context.view_layer.objects.active
    try:
        for mat in materials_of(scene):
            look = looks[mat.name] = look_name(mat)
            name = material_file(mat, look, used)
            new = bpy.data.materials.new("cck_" + name)
            temp.append(new)
            stand_ins[mat.name], files[new.name] = new, name
            vmat = os.path.join(folder["materials"], name + ".vmat")
            if not os.path.exists(vmat) or (s.redo_materials and not only_models):
                write_material(mat, look, name, folder, rel, log)
        bare = bpy.data.materials.new("cck_bare")
        temp.append(bare)
        files[bare.name] = "rubber_bare"

        scene.unit_settings.scale_length = 1.0
        boxes, spots = {}, {}
        for part, objects in parts.items():
            new = build_part(objects, m, stand_ins, bare)
            try:
                boxes[part] = inch_box(box(v.co for v in new.data.vertices))
                spots[part] = lamp_spots(objects, m, looks)
                in_use = {f.material_index for f in new.data.polygons}
                names = [sl.material.name for i, sl in enumerate(new.material_slots) if i in in_use and sl.material]
                if bare.name in names and not os.path.exists(os.path.join(folder["materials"], "rubber_bare.vmat")):
                    write_material(None, "RUBBER", "rubber_bare", folder, rel, log)
                bpy.ops.object.select_all(action="DESELECT")
                new.select_set(True)
                bpy.context.view_layer.objects.active = new
                stem = f"{s.car_id}_{part}"
                new.name = stem
                bpy.ops.export_scene.fbx(filepath=os.path.join(folder["models"], stem + ".fbx"), use_selection=True, object_types={"MESH"},
                                         mesh_smooth_type="OFF", bake_anim=False, add_leaf_bones=False)
                write_model(os.path.join(folder["models"], stem + ".vmdl"), f"{rel}models/{stem}.fbx", {n: f"{rel}materials/{files[n]}.vmat" for n in names})
            finally:
                me = new.data
                bpy.data.objects.remove(new)
                bpy.data.meshes.remove(me)
        # Models of parts the car no longer has would still be published
        for f in os.listdir(folder["models"]):
            stem = f.split(".")[0]
            if stem.startswith(s.car_id + "_") and stem[len(s.car_id) + 1:] in PART_NAMES and stem[len(s.car_id) + 1:] not in parts:
                log.append(f"{f} is from a part the car no longer has. Delete it if you don't need it")
        prefab = os.path.join(root, s.car_id + ".prefab")
        if only_models and os.path.exists(prefab):
            pass
        elif os.path.exists(prefab) and not s.redo_prefab:
            log.append("The prefab was already there and stayed as it is. Tick 'Write the prefab again' if the parts or hinges changed, or change them on the prefab: Panels on its Custom Car, and the objects with a Car Hinge")
        else:
            write_prefab(scene, prefab, rel, boxes, spots, parts, m)
            write_entity(s, os.path.join(root, s.car_id + ".sent"), rel)
    finally:
        scene.unit_settings.scale_length = unit
        for x in temp:
            bpy.data.materials.remove(x)
        bpy.ops.object.select_all(action="DESELECT")
        for o in selected:
            o.select_set(True)
        bpy.context.view_layer.objects.active = active
    log.insert(0, f"Done: {len(parts)} models and {len(files) - (0 if 'rubber_bare.vmat' in os.listdir(folder['materials']) else 1)} materials in {root}")
    return log


# ---------------------------------------------------------------------------------------------------------------------
# Buttons
# ---------------------------------------------------------------------------------------------------------------------

def show(scene, lines):
    s = scene.crash_cars
    s.report.clear()
    for kind, text in lines:
        r = s.report.add()
        r.kind, r.text = kind, text


class CRASHCARS_OT_set_part(bpy.types.Operator):
    """Make the selected objects this part of the car"""
    bl_idname = "crash_cars.set_part"
    bl_label = "Set part"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return any(o.type == "MESH" for o in context.selected_objects)

    def execute(self, context):
        part = context.scene.crash_cars.part
        n = 0
        for o in context.selected_objects:
            if o.type == "MESH":
                o.crash_part = part
                n += 1
        self.report({"INFO"}, f"{n} object(s): {PART_NAMES[part]}")
        return {"FINISHED"}


class CRASHCARS_OT_from_names(bpy.types.Operator):
    """Give objects their part by name: an object called door_l or door_l.001 becomes the left door. Objects that already have a part keep it"""
    bl_idname = "crash_cars.from_names"
    bl_label = "Find parts by name"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        n = 0
        for o in context.scene.objects:
            if o.type != "MESH" or o.crash_part != "NONE":
                continue
            hit = part_by_name(o.name)
            if hit:
                o.crash_part = hit
                n += 1
        self.report({"INFO"}, f"{n} object(s) got a part")
        return {"FINISHED"}


class CRASHCARS_OT_select_part(bpy.types.Operator):
    """Select everything of this part"""
    bl_idname = "crash_cars.select_part"
    bl_label = "Select"
    bl_options = {"REGISTER", "UNDO"}
    part: bpy.props.StringProperty()

    def execute(self, context):
        for o in context.view_layer.objects:
            o.select_set(o.type == "MESH" and (o.crash_part == self.part) and o.visible_get())
        return {"FINISHED"}


class CRASHCARS_OT_markers(bpy.types.Operator):
    """Add empties for the lamps, the engine, the exhausts, the steering wheel and everyone's eyes, at a first guess. Move them where they belong. Ones that are there stay"""
    bl_idname = "crash_cars.markers"
    bl_label = "Add markers"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        scene = context.scene
        parts = parts_of(scene)
        if "body" not in parts or not all(w in parts for w in WHEELS):
            self.report({"ERROR"}, "Set the body and the four wheels first")
            return {"CANCELLED"}
        m = to_car(scene)
        boxes = [inch_box(box(m @ c for c in world_corners(o))) for o in parts.values()]
        low = Vector([min(b[0][i] for b in boxes) for i in range(3)])
        high = Vector([max(b[1][i] for b in boxes) for i in range(3)])
        looks = {x.name: look_name(x) for x in materials_of(scene)}
        places = guesses(low, high)
        places.update({k: v[0] for k, v in lamp_points({p: lamp_spots(o, m, looks) for p, o in parts.items()}).items()})
        seats = list(SEATS)[:int(scene.crash_cars.seats)]
        back, n = m.inverted(), 0
        size = 0.06 / max(scene.crash_cars.size, 1e-6)
        for name, p in places.items():
            if name in bpy.data.objects or (name in SEATS and name not in seats):
                continue
            e = bpy.data.objects.new(name, None)
            e.empty_display_type = "SPHERE"
            e.empty_display_size = size
            e.show_name = True
            e.show_in_front = True
            e.location = back @ Vector((-p.y / INCH, p.x / INCH, p.z / INCH))
            scene.collection.objects.link(e)
            n += 1
        self.report({"INFO"}, f"{n} marker(s) added")
        return {"FINISHED"}


class CRASHCARS_OT_hinge(bpy.types.Operator):
    """Add an empty where this part's hinge is, or select the one that is there. Move it and the hinge moves along. It only has to be right if you want the hinge somewhere else"""
    bl_idname = "crash_cars.hinge"
    bl_label = "Hinge marker"
    bl_options = {"REGISTER", "UNDO"}
    part: bpy.props.StringProperty()

    def execute(self, context):
        scene, s = context.scene, context.scene.crash_cars
        e = hinge_marker(self.part)
        if not e:
            parts = parts_of(scene)
            if self.part not in parts or not all(w in parts for w in WHEELS):
                self.report({"ERROR"}, "Set this part and the four wheels first")
                return {"CANCELLED"}
            m = to_car(scene)
            points = [inches(m @ c) for c in world_corners(parts[self.part])]
            p = hinge_spot(self.part, opens_of(s, self.part), points, box(points), s.tailgate)
            e = bpy.data.objects.new(HINGE + self.part, None)
            e.empty_display_type = "SINGLE_ARROW"
            e.empty_display_size = 0.3 / max(s.size, 1e-6)
            e.show_name = True
            e.show_in_front = True
            e.location = m.inverted() @ Vector((-p.y / INCH, p.x / INCH, p.z / INCH))
            scene.collection.objects.link(e)
        if context.mode == "OBJECT":
            bpy.ops.object.select_all(action="DESELECT")
            e.select_set(True)
            context.view_layer.objects.active = e
        return {"FINISHED"}


class CRASHCARS_OT_check(bpy.types.Operator):
    """Look for mistakes without writing anything"""
    bl_idname = "crash_cars.check"
    bl_label = "Check the car"

    def execute(self, context):
        found = check(context.scene)
        if not found:
            found = [("INFO", "Nothing wrong found")]
        show(context.scene, found)
        errors = sum(k == "ERROR" for k, _ in found)
        self.report({"WARNING" if errors else "INFO"}, f"{errors} to fix, {sum(k == 'WARNING' for k, _ in found)} to look at")
        return {"FINISHED"}


class CRASHCARS_OT_export(bpy.types.Operator):
    """Write the car into the s&box project"""
    bl_idname = "crash_cars.export"
    bl_label = "Export the car"
    only_models: bpy.props.BoolProperty(default=False, options={"HIDDEN"})

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT"

    def execute(self, context):
        found = check(context.scene)
        if any(k == "ERROR" for k, _ in found):
            show(context.scene, found)
            self.report({"ERROR"}, "Not exported, see the list in the panel")
            return {"CANCELLED"}
        log = export(context.scene, self.only_models)
        show(context.scene, [("INFO", t) for t in log] + found)
        self.report({"INFO"}, log[0])
        return {"FINISHED"}


# ---------------------------------------------------------------------------------------------------------------------
# Settings and the panel
# ---------------------------------------------------------------------------------------------------------------------

class CrashCarsLine(bpy.types.PropertyGroup):
    kind: bpy.props.StringProperty()
    text: bpy.props.StringProperty()


class CrashCarsSettings(bpy.types.PropertyGroup):
    project: bpy.props.StringProperty(name="Project", subtype="DIR_PATH", description="Your s&box project's folder, a copy of the kit's starter folder")
    car_name: bpy.props.StringProperty(name="Name", description="What players see in the spawn menu", default="My Car")
    car_id: bpy.props.StringProperty(name="Id", description="Folder and file name. Put your own name in it, two cars with the same id get in each other's way", default="yourname_my_car")
    about: bpy.props.StringProperty(name="About", description="A line of text for the spawn menu", default="")
    front: bpy.props.EnumProperty(name="Front of the car", items=FRONTS, description="The direction in Blender that the front of the car points to")
    size: bpy.props.FloatProperty(name="Size", default=1.0, min=0.0001, max=1000.0, precision=4, description="The model is made this many times bigger. 0.01 for a model in centimetres, 0.0254 for inches")
    seats: bpy.props.EnumProperty(name="Seats", items=[("1", "1", ""), ("2", "2", ""), ("4", "4", "")], default="2")
    tailgate: bpy.props.BoolProperty(name="Trunk is a tailgate", description="It hinges at the bottom, like on a pickup")
    drive: bpy.props.EnumProperty(name="Drive", items=DRIVES)
    engine: bpy.props.EnumProperty(name="Engine sound", items=ENGINES, default="Inline6Sport")
    weight: bpy.props.FloatProperty(name="Weight (kg)", default=1400.0, min=200.0, max=20000.0, precision=0)
    top_speed: bpy.props.FloatProperty(name="Top speed (mph)", default=130.0, min=20.0, max=300.0, precision=0)
    headlamps: bpy.props.EnumProperty(name="Headlights", items=LAMPS)
    taillamps: bpy.props.EnumProperty(name="Tail lights", items=LAMPS)
    part: bpy.props.EnumProperty(name="Part", items=PARTS, default="body")
    __annotations__.update({"opens_" + p: bpy.props.EnumProperty(name=PART_NAMES[p], items=(BREAKS if p.startswith("extra_") else USUAL) + OPENS,
                                                                description="How it opens when its latch breaks") for p in CAN_OPEN})
    redo_materials: bpy.props.BoolProperty(name="Write the materials again", description="Throws away changes made to them in s&box")
    redo_prefab: bpy.props.BoolProperty(name="Write the prefab again", description="Throws away changes made to it in s&box: seats, lamps, handling")
    report: bpy.props.CollectionProperty(type=CrashCarsLine)


def wrapped(layout, text, icon, width):
    col = layout.column(align=True)
    col.scale_y = 0.8
    line, first = "", True
    for word in text.split(" ") + [None]:
        if word is None or len(line) + len(word) + 1 > width:
            col.label(text=line, icon=icon if first else "BLANK1")
            line, first = word or "", False
        else:
            line = f"{line} {word}" if line else word
    if line:
        col.label(text=line, icon="BLANK1")


class CrashCarsPanel:
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Crash Cars"


class CRASHCARS_PT_car(CrashCarsPanel, bpy.types.Panel):
    bl_label = "1. The car"
    bl_idname = "CRASHCARS_PT_car"

    def draw(self, context):
        s, l = context.scene.crash_cars, self.layout
        col = l.column()
        for p in ("project", "car_name", "car_id", "about", "front", "size"):
            col.prop(s, p)


class CRASHCARS_PT_parts(CrashCarsPanel, bpy.types.Panel):
    bl_label = "2. Parts"
    bl_idname = "CRASHCARS_PT_parts"

    def draw(self, context):
        s, l = context.scene.crash_cars, self.layout
        l.label(text="Select objects, pick a part, press Set part")
        l.prop(s, "part", text="")
        row = l.row(align=True)
        row.operator("crash_cars.set_part", icon="CHECKMARK")
        row.operator("crash_cars.from_names", icon="VIEWZOOM")
        parts = parts_of(context.scene)
        col = l.column(align=True)
        for p, title, _ in PARTS[1:]:
            need = p == "body" or p in WHEELS
            if p in parts or need:
                row = col.row(align=True)
                row.label(text=title, icon="CHECKMARK" if p in parts else "ERROR")
                if p in parts:
                    row.operator("crash_cars.select_part", text=f"{len(parts[p])} object(s)", emboss=False).part = p
                else:
                    row.label(text="needed")
        can = [p for p in CAN_OPEN if p in parts]
        if can:
            l.label(text="How they open")
            col = l.column(align=True)
            for p in can:
                row = col.row(align=True)
                row.label(text=PART_NAMES[p])
                row.prop(s, "opens_" + p, text="")
                row.operator("crash_cars.hinge", text="", icon="EMPTY_SINGLE_ARROW" if hinge_marker(p) else "ADD").part = p


class CRASHCARS_PT_materials(CrashCarsPanel, bpy.types.Panel):
    bl_label = "3. Materials"
    bl_idname = "CRASHCARS_PT_materials"

    def draw(self, context):
        l = self.layout
        mats = materials_of(context.scene)
        if not mats:
            l.label(text="Set some parts first")
        for mat in mats:
            row = l.row(align=True)
            row.label(text=mat.name, icon="MATERIAL")
            row.prop(mat, "crash_look", text="")
            look = look_name(mat)
            if mat.crash_look == "AUTO":
                l.label(text="Guess: " + next(x[1] for x in LOOKS if x[0] == look), icon="BLANK1")
            if look == "PAINT":
                l.prop(mat, "crash_keep_picture")


class CRASHCARS_PT_driving(CrashCarsPanel, bpy.types.Panel):
    bl_label = "4. Seats, lamps and driving"
    bl_idname = "CRASHCARS_PT_driving"

    def draw(self, context):
        s, l = context.scene.crash_cars, self.layout
        col = l.column()
        for p in ("seats", "drive", "engine", "weight", "top_speed", "headlamps", "taillamps", "tailgate"):
            col.prop(s, p)
        l.operator("crash_cars.markers", icon="EMPTY_AXIS")


class CRASHCARS_PT_export(CrashCarsPanel, bpy.types.Panel):
    bl_label = "5. Export"
    bl_idname = "CRASHCARS_PT_export"

    def draw(self, context):
        s, l = context.scene.crash_cars, self.layout
        l.operator("crash_cars.check", icon="VIEWZOOM")
        l.prop(s, "redo_materials")
        l.prop(s, "redo_prefab")
        row = l.row()
        row.scale_y = 1.5
        row.operator("crash_cars.export", icon="EXPORT")
        width = max(24, int(getattr(context.region, "width", 300) / 7.5)) if context.region else 40
        for r in s.report:
            wrapped(l, r.text, {"ERROR": "CANCEL", "WARNING": "ERROR"}.get(r.kind, "INFO"), width)


CLASSES = (
    CrashCarsLine, CrashCarsSettings, CRASHCARS_OT_set_part, CRASHCARS_OT_from_names, CRASHCARS_OT_select_part, CRASHCARS_OT_markers, CRASHCARS_OT_hinge, CRASHCARS_OT_check,
    CRASHCARS_OT_export, CRASHCARS_PT_car, CRASHCARS_PT_parts, CRASHCARS_PT_materials, CRASHCARS_PT_driving, CRASHCARS_PT_export,
)


def register():
    for c in CLASSES:
        bpy.utils.register_class(c)
    bpy.types.Scene.crash_cars = bpy.props.PointerProperty(type=CrashCarsSettings)
    bpy.types.Object.crash_part = bpy.props.EnumProperty(name="Part of the car", items=PARTS, default="NONE")
    bpy.types.Material.crash_look = bpy.props.EnumProperty(name="Look", items=[("AUTO", "Guess by name", "The tool goes by the material's name")] + LOOKS, default="AUTO")
    bpy.types.Material.crash_keep_picture = bpy.props.BoolProperty(name="Keep its picture under the paint", description="For a body picture that is white or light grey with details on it. A coloured one makes every paint look dirty")


def unregister():
    del bpy.types.Material.crash_keep_picture
    del bpy.types.Material.crash_look
    del bpy.types.Object.crash_part
    del bpy.types.Scene.crash_cars
    for c in reversed(CLASSES):
        bpy.utils.unregister_class(c)


if __name__ == "__main__":
    register()
