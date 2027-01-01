# 3. By hand

This is what the Blender add-on does, without it. It also works for other 3D programs, as long as you end up with the same thing. Skip this page if you used the add-on.

## Models

Every part is its own model file. Set the car up in Blender like this:

- 1 unit is 1 metre, the wheels stand on the ground at height 0
- the nose points to +Y, so the car's left side is at -X
- the point midway between the front and rear axle is at 0, 0, 0
- all parts have their transforms applied (Ctrl A > All Transforms), and one UV map with the same name everywhere

Don't move the parts to the middle one by one. Each stays where it sits on the car, that's how the game knows where it goes. The wheels too.

Join what belongs to a part into one object, select it, and use File > Export > FBX with **Selected Objects** on, only **Mesh** picked, and **Bake Animation** off. The rest stays on default.

Save them as `Assets/cars/<id>/models/<id>_<part>.fbx`. These are the names Crash Cars knows:

| Part | Name |
| --- | --- |
| Needed | `body`, `wheel_fl`, `wheel_fr`, `wheel_rl`, `wheel_rr` |
| Front and back | `hood`, `trunk`, `bumper_f`, `bumper_r`, `spoiler` |
| Doors | `door_l`, `door_r`, `door_rl`, `door_rr`, van doors `barn_l`, `barn_r` |
| Sides | `mirror_l`, `mirror_r`, `fender_fl`, `fender_fr`, `fender_rl`, `fender_rr` |
| Anything else that comes off | `extra_1` to `extra_6` |
| Stay on, but separate models | `glass`, `headlights`, `taillights` |

Only the ones behind Needed have to be there. Leave out what your car doesn't have, or what you'd rather keep in the body. Other names don't work, the game skips them. Need a third pair of doors? Use extras and give them a hinge, see [Hinges](4-in-the-editor.md#hinges).

Is there only one wheel model? Save it as `wheel_fl` and put the distance to the rear axle in **Rear Axle X** on Custom Car later, in inches from the car's middle, as a minus number. The game then uses that wheel four times.

Now each FBX needs a `.vmdl` with the same name next to it. Copy `crash_cars_kit/part_template.vmdl.txt`, rename it to `<id>_<part>.vmdl` and open it in a text editor. Replace `CARID` and `PART`, and fill in the materials: `from` is the material's name in Blender with `.vmat` behind it, `to` is the material file in your project. Copy or remove those blocks until there's one for each material on the part.

The template already has the right turn and scale in it (`import_rotation` 0, 180, 0 and `import_scale` 0.393701). If you make the models in ModelDoc instead, set those two there.

## Materials

Copy the ones you need from `crash_cars_kit/materials` to `Assets/cars/<id>/materials`, and everything from `crash_cars_kit/textures` and `crash_cars_kit/shaders` to `Assets/cars/<id>/materials/kit`. Open each material in a text editor and replace `CARID` with your id. Then put your own textures in, there or in the material editor. [Materials](5-materials.md) says what each is for. Keep `car_glass` and `lamp_lens` in the names of those.

## Prefab and spawn menu

Copy `crash_cars_kit/starter.prefab` to `Assets/cars/<id>/<id>.prefab`. Open it in s&box and set these on the top object:

- **Burnout Car**: Car is the name of your car
- **Custom Car**: Folder is `cars/<id>/models/`, Prefix is `<id>_`
- **Custom Car**: Panels is the list of parts that can come off, with commas, like `hood, trunk, door_l, door_r`
- **Custom Car**: Pieces is the separate models that stay on, like `glass, headlights, taillights`. If one belongs to a panel, say so: `taillights on trunk`
- **Custom Car**: On Body is for a mirror that sits on the fender instead of the door, or a spoiler on the roof instead of the trunk. Put their names in it, like `mirror_l, mirror_r`, or they swing along with the door
- **Custom Car**: Fixed Panels are parts from Panels that should never come off by themselves. Usually empty

The car shows up in the prefab as soon as the names are right.

For the spawn menu, copy `example/Assets/cars/example_exterminator/example_exterminator.sent` into your car's folder, rename it to `<id>.sent` and change the prefab, title and description in it.

Next: [In the s&box editor](4-in-the-editor.md).
