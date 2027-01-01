# 2. With the Blender add-on

In Blender go to Edit > Preferences > Add-ons, click the small arrow in the top right corner, choose Install from Disk and pick `blender/crash_cars_tool.py`. In the 3D view press N, there's a **Crash Cars** tab now.

If you want to see it with a finished car first, open `example/blender/example_exterminator.blend`. Everything is filled in there except Project. (That file needs Blender 5 or newer. The add-on itself also runs in older ones.)

## Getting the model ready

Open or import your car. The add-on can't cut a model apart, so what should come off or open has to be its own object. In Edit Mode, select the faces of the hood (L picks a connected piece) and press P > Selection. Same for the doors, trunk, bumpers and so on.

A door is best kept whole: outside, inside panel and window all in one part. Then the window goes with the door. The windshield and rear window are their own part, called Windows. Headlights and tail lights can be on the bumper or fender they sit in (then they go when it goes) or be their own part.

A part can be many objects, they get joined on export. Your file stays as it is.

### Your car doesn't have all the parts?

That's fine, leave them out. Only the body and the four wheels are a must. A car that is just those five drives, dents and crashes like the rest, it just won't lose any parts. Whatever you don't cut out stays in the body. So if the bumpers are built into your model, they can stay built in.

A mirror goes with the front door on its side, and a spoiler goes with the trunk. If there is no such door or trunk, they sit on the body by themselves. For a mirror that sits on the fender, or a spoiler on the roof, put its name in **On Body** on Custom Car afterwards.

It does have to be four wheels. Double rear wheels can be one part, they're on the same axle anyway. The third axle of a truck has to stay in the body, and it won't roll.

The most a car can have is four side doors, two cargo doors at the back, a hood, a trunk, two bumpers, four fenders, two mirrors, a spoiler and six extras. Extras are for everything else that can break off: side skirts, roof racks, light bars. An extra can also be one more door or a hatch, see [How they open](#how-they-open).

## 1. The car

**Project** is the folder of your copied starter project. **Id** is explained in [Set up](1-set-up.md). **Front of the car** is the direction in Blender the nose points to, and **Size** is for models that come in the wrong scale: the check tells you how long the car is in metres, change it until that's right.

## 2. Parts

Select objects, pick the part in the list, press **Set part**. The list below shows what the car has so far. Left and right are the car's own, as if you sit in it.

If your objects have sensible names, **Find parts by name** does it in one go. `door_l`, `Door_Front_Left`, `Bumper_Rear` and `bonnet` all work. Have a look at the list afterwards though.

Parts stay where they are in Blender. If one sits wrong on the car, move it there and export again.

### How they open

Every door, the hood, the trunk and the extras have a line here. **The usual way** is a front-hinged door, a hood that opens at the windshield and a trunk that opens at the top. The game finds the hinge from the shape of the part, so for most cars there's nothing to do.

For anything else, pick it: Rear edge for rear-hinged doors, Top edge for gullwings, Scissor, Slides back for a van, Front edge for a hood that tips forward. An extra only breaks off until you give it a way to open, then it's a door like the others. That's how a limo gets its fifth and sixth door, or a roof its hatch.

If the hinge ends up in the wrong spot, press the button at the end of the line. That adds an empty like `hinge_door_l` where the hinge is now, and you can move it. With **Around its marker** the part turns around the arrow of that empty, so tilt it for doors that open up and out at the same time. If it opens the wrong way, turn the arrow around.

Doors don't open when somebody gets in. They swing when a crash breaks the latch, or when somebody pulls on them with the Rescue Jaws.

## 3. Materials

Every material on the car gets a look. The add-on guesses from the name, so check the list. [Materials](5-materials.md) explains them all, but the main ones are Paint for the body colour, Window for glass that breaks, Wheel for rims and tires, and Its own pictures for everything else.

Pictures come from the material's Principled BSDF: whatever is plugged into Base Color, Normal, Roughness and Metallic gets copied along. A plain colour works too. Some models come with a height picture (grey) where a normal map (blue) should be, the add-on notices and makes a normal map out of it.

## 4. Seats, lamps and driving

Choose what fits. The numbers can all be changed later in s&box.

**Add markers** puts empties where the lamps, the engine, the exhausts and everybody's eyes are guessed to be. Move them to where they belong. It's optional, but placing the driver's eyes in Blender is a lot nicer than guessing in the editor. An `eyes` empty goes where the eyes are, not on the seat. Put `steering_wheel` right in the middle of the steering wheel and the driver's hands go on it. Delete an exhaust marker if the car only has one pipe.

## 5. Export

**Check the car** lists what's wrong, and also tells you if your project has files in it that could replace somebody else's. A cross has to be fixed, a warning triangle is only worth a look. **Export the car** then writes everything into the project, and s&box picks it up by itself.

You can export as often as you like. The models are always written again. Materials and the prefab are only written the first time, so what you change in s&box stays. If you do want fresh ones, tick **Write the materials again** or **Write the prefab again**, but that throws your changes in them away.

One catch: if you add a part later, like a spoiler, the old prefab doesn't know about it. Add its name to **Panels** on the Custom Car component yourself, or have the prefab written again. Same for hinges: change them on the prefab ([here's how](4-in-the-editor.md#hinges)), or have it written again.

Next: [In the s&box editor](4-in-the-editor.md).
