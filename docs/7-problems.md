# 7. When something is wrong

**There's no Custom Car component.** Crash Cars isn't loaded, or it's an old version. Check that you're subscribed and that it's switched on, then restart s&box so Steam can update it.

**The prefab is empty.** Folder and Prefix on Custom Car have to match the files exactly. Folder starts at `cars/`, not at `Assets/`, and Prefix ends with `_`.

**There's no Car Hinge component, or the doors ignore it.** That one is newer than the rest of Crash Cars. Restart s&box so Steam can update it.

**One part is missing.** Its name isn't in Panels (or Pieces), it's spelled differently from the file, or it's not one of the names the game knows. The console tells you which one when you press play.

**A door opens the wrong way or goes through the body.** Give it a [Car Hinge](4-in-the-editor.md#hinges) and turn on Show Open to see what it does.

**A mirror swings with the door, but it sits on the fender.** Put its name in On Body on Custom Car. The same goes for a spoiler on the roof.

**The car is tiny, huge, on its side or backwards.** With the add-on: check Size and Front of the car, then export again. By hand: `import_scale` and `import_rotation` in the .vmdl files, see [By hand](3-by-hand.md).

**A part sits in the wrong place.** Its transforms weren't applied, or it was moved to the middle before the export.

**Pink and black checkers, or ERROR.** The material wasn't found. The names in `from` in the .vmdl have to be the material names in Blender, and the `to` files have to exist. If every material does it, Crash Cars isn't loaded.

**The whole car looks flat and never dents or gets dirty.** Crash Cars didn't swap the materials. Either it isn't loaded, or the `carkit_` shaders in `materials/kit` were renamed or edited. Copy them fresh from `crash_cars_kit/shaders`.

**A part doesn't dent.** It has a normal s&box material. Use one from the kit.

**The windows don't break, or the headlights shatter like a window.** It's the name of the material file, see Glass in [Materials](5-materials.md).

**The paint looks muddy or the wrong colour.** There's a coloured picture under it. Paint wants white.

**It falls through the floor or jumps around.** The wheels have to be separate parts, each around its own axle, with the ground at height 0.

**It looks black or has dark patches.** Usually faces that point inwards. In Blender, turn on Face Orientation in the overlays: everything you can see from outside should be blue. Select the red ones and flip them.

**It's slow.** Look at the triangle count. Cars from films or renders can have a million, and 20,000 to 60,000 is plenty here. Blender's Decimate modifier helps, and the add-on exports with modifiers applied.
