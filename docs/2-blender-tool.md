# 2. With the Blender add-on

In Blender go to Edit > Preferences > Add-ons, click the small arrow in the top right corner, choose Install from Disk and pick `blender/crash_cars_tool.py`. In the 3D view press N, there's a **Crash Cars** tab now.

If you want to see it with a finished car first, open `example/blender/example_exterminator.blend`. Everything is filled in there except Project. (That file needs Blender 5 or newer. The add-on itself also runs in older ones.)

## Getting the model ready

Open or import your car. The add-on can't cut a model apart, so what should come off or open has to be its own object. In Edit Mode, select the faces of the hood (L picks a connected piece) and press P > Selection. Same for the doors, trunk, bumpers and so on.

Only the body and the four wheels are a must. A car that is just those five will drive and dent, it just won't lose any parts.

A door is best kept whole: outside, inside panel and window all in one part. Then the window goes with the door. The windshield and rear window are their own part, called Windows. Headlights and tail lights can be on the bumper or fender they sit in (then they go when it goes) or be their own part.

A part can be many objects, they get joined on export. Your file stays as it is.

## 1. The car

**Project** is the folder of your copied starter project. **Id** is explained in [Set up](1-set-up.md). **Front of the car** is the direction in Blender the nose points to, and **Size** is for models that come in the wrong scale: the check tells you how long the car is in metres, change it until that's right.

## 2. Parts

Select objects, pick the part in the list, press **Set part**. The list below shows what the car has so far. Left and right are the car's own, as if you sit in it.

If your objects have sensible names, **Find parts by name** does it in one go. `door_l`, `Door_Front_Left`, `Bumper_Rear` and `bonnet` all work. Have a look at the list afterwards though.

## 3. Materials

Every material on the car gets a look. The add-on guesses from the name, so check the list. [Materials](5-materials.md) explains them all, but the main ones are Paint for the body colour, Window for glass that breaks, Wheel for rims and tires, and Its own pictures for everything else.

Pictures come from the material's Principled BSDF: whatever is plugged into Base Color, Normal, Roughness and Metallic gets copied along. A plain colour works too. Some models come with a height picture (grey) where a normal map (blue) should be, the add-on notices and makes a normal map out of it.

## 4. Seats, lamps and driving

Choose what fits. The numbers can all be changed later in s&box.

**Add markers** puts empties where the lamps, the engine, the exhausts and everybody's eyes are guessed to be. Move them to where they belong. It's optional, but placing the driver's eyes in Blender is a lot nicer than guessing in the editor. An `eyes` empty goes where the eyes are, not on the seat. Put `steering_wheel` right in the middle of the steering wheel and the driver's hands go on it. Delete an exhaust marker if the car only has one pipe.

## 5. Export

**Check the car** lists what's wrong, and also tells you if your project has files in it that could replace somebody else's. A cross has to be fixed, a warning triangle is only worth a look. **Export the car** then writes everything into the project, and s&box picks it up by itself.

You can export as often as you like. The models are always written again. Materials and the prefab are only written the first time, so what you change in s&box stays. If you do want fresh ones, tick **Write the materials again** or **Write the prefab again**, but that throws your changes in them away.

One catch: if you add a part later, like a spoiler, the old prefab doesn't know about it. Add its name to **Panels** on the Custom Car component yourself, or have the prefab written again.

Next: [In the s&box editor](4-in-the-editor.md).
