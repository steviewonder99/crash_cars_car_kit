# 1. Set up

You need s&box with the Sandbox game, a subscription to [Crash Cars](https://steamcommunity.com/sharedfiles/filedetails/?id=3857552182) on the Workshop, and Blender 3.6 or newer (it's free).

Copy the `starter` folder to wherever you keep your projects and give it a name. Rename `my_crash_car.sbproj` too, and open it in a text editor to change `Title` and `Ident`. The ident is small letters, numbers and `_` only.

Open the project in s&box. The editor loads the Workshop addons you're subscribed to along with it, so Crash Cars is already there. To check, make an empty object and look for **Custom Car** in Add Component. If it's missing, look at [When something is wrong](7-problems.md).

## Pick an id for the car

Every car has an id, like `bobs_roadster`. It's the name of its folder and the start of all its file names. Put your own name in it. Everybody's addons share one big folder in the game, so two cars called `roadster` would overwrite each other.

The id can't contain `light`, `lamp`, `glass` or `window`. Crash Cars looks at those words in file paths to tell what's a window and what's a lamp, so a car called `glasshouse` would shatter all over.

Everything of the car then lives in one folder:

```
Assets/cars/bobs_roadster/
    bobs_roadster.sent       the entry in the spawn menu
    bobs_roadster.prefab     the car
    models/                  bobs_roadster_body.vmdl, bobs_roadster_hood.vmdl ...
    materials/               its materials and textures
```

**Keep everything inside that folder.** In the game, the files of all addons end up on one big pile. If two addons have a file at the same place, one of them replaces the other, for everybody who has both. A stray `shaders` or `materials` folder in your addon could break Crash Cars or somebody else's car that way. In your own folder nothing can clash.

The `crash_cars_kit` folder sits next to `Assets` for the same reason. Leave it there, only what's in `Assets` gets published.

Next: [with the Blender add-on](2-blender-tool.md) or [by hand](3-by-hand.md).
