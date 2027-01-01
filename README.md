# Crash Cars car kit

Everything needed to put your own car into s&box Sandbox with [Crash Cars](https://steamcommunity.com/sharedfiles/filedetails/?id=3857552182) doing the hard part. You bring the model, Crash Cars brings the driving, the damage, breaking glass, tires, engine sounds, seats, lights that switch on and off, and the Painter.

Your car is its own addon on the Workshop, with your name on it. You need to be subscribed to Crash Cars to make one, and players need it to drive one.

## What's in here

`starter` is an empty s&box project. Copy it, that copy becomes your addon. Its `crash_cars_kit` folder has the starter prefab, the paint, glass, wheel and lamp materials, and the pictures they use. That folder is only there to copy from and doesn't get published.

`example` is a finished car, the Exterminator, with all of its models, textures and materials. Look in here whenever something is unclear. `example/blender/example_exterminator.blend` is the same car set up in Blender, ready to export. It was made with this kit, start to finish.

`blender` has a small Blender add-on that does the boring work: it cuts nothing up for you, but it puts every part in the right place, writes the model and material files and fills in the prefab. It's a panel with buttons.

`docs` is the guide.

Your model doesn't need to have every part. Two doors, four doors, no trunk, gullwings, it all works, and a car that is only a body and four wheels does too.

No AI is needed for any of it, and no coding either. If you'd rather not use the Blender add-on, everything it does can be done by hand too, see [By hand](docs/3-by-hand.md).

## The short version

1. [Set up](docs/1-set-up.md): subscribe to Crash Cars, copy `starter`, open it in s&box
2. Get the car out of Blender, [with the add-on](docs/2-blender-tool.md) or [by hand](docs/3-by-hand.md)
3. [Finish it in the s&box editor](docs/4-in-the-editor.md): seats, lamps, how it drives
4. [Materials](docs/5-materials.md): paint that works with the Painter, glass that breaks, lamps that light up
5. [Publish it](docs/6-publish.md)

Stuck? [When something is wrong](docs/7-problems.md) has the usual suspects.

## What you can use

The kit is under the [MIT license](LICENSE): the guide, the Blender add-on, the starter project, and the materials, textures and shaders in it. Use them in your cars, change them, publish them. If you pass the kit itself on, keep the license file with it.

Two things are not part of that. Crash Cars itself isn't, so please don't reupload the addon or pieces of it. And the example car has its own license:

The example car is [Exterminator '00 - Low poly model](https://sketchfab.com/3d-models/exterminator-00-low-poly-model-857f048c4bbb40b4be4fb0b765a52116) by [Daniel Zhabotinsky](https://sketchfab.com/DanielZhabotinsky), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). You can use it and change it too, as long as you credit Daniel. [Credits](CREDITS.md) has the full story, and there are a lot more good low poly cars on that page if you need one to start with.

For your own car, only publish models you made yourself or are allowed to use. That part is on you.
