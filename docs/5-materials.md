# 5. Materials

Use the materials in `crash_cars_kit/materials` and not the standard s&box ones. In the game, Crash Cars swaps them for its own, and those dent, scratch, get dirty and wet. A car with a normal material still drives, but that part won't bend.

In the material editor they look plain, that's normal. The little `carkit_` shaders behind them only hold your textures and numbers. To see the real thing, look at the car's prefab or spawn it. Don't swap them for the shaders of Crash Cars itself: s&box can't find those from your project, and a copy of them would go up with your car and break everybody else's.

The Blender add-on puts everything you need in your car's folder. By hand, copy the materials there, and the files from `crash_cars_kit/shaders` and `crash_cars_kit/textures` into `materials/kit`.

| File | For |
| --- | --- |
| `paint` | The body colour |
| `car_glass` | Windows |
| `wheel` | Rims and tires |
| `trim` | Everything with its own pictures: interior, underside, plastic, engine |
| `cutout` | The same with see-through holes, for badges and grilles |
| `chrome`, `mirror`, `rubber` | What they say |
| `headlamp`, `taillamp`, `brakelamp`, `reverselamp` | The parts of a lamp that light up |
| `lamp_lens`, `lamp_lens_red`, `lamp_lens_amber` | The see-through cover over a lamp |

## Paint

The paint has to be white, the game lays the colour over it. If your car came with a red body texture, leave the texture out. A texture with panel lines or shadows on white or light grey is fine, that goes in Color (in the Blender add-on: tick **Keep its picture under the paint**).

Badges, stripes and plates in the body texture get painted over along with everything else, so give those their own `trim` or `cutout` material.

The Colour tool and the Painter then work by themselves. For a car with a livery that shouldn't change, turn off Takes Paint on the Custom Car component, and put the livery in Color.

`g_flTakesFinish` at 1 lets the Painter do metallic, matte and the others. The creases that show up in dents come from Crash Cars. They are laid over the shape of the car and not along the UVs, so there is no UV scale to get right. `g_flDamageBoxSize` is how many inches one copy of them covers, if you want them bigger or smaller.

## Wheels

One material for rim and tire works if they share a texture. The Painter would paint both though, so `g_vRimAreaA` says where the rim is on the texture: left, top, right, bottom, each from 0 to 1. All zeros means the whole texture. The example's `wheel.vmat` has one filled in. If the rim and tire have separate materials it's easier: use `wheel` for the rim and `trim` for the tire.

## Glass

Windows need `glass` or `window` in the file's name, and never `light` or `lamp`. Lamp covers are the other way round: they need `lamp` in it, or they crack like a windshield. The kit's names are right already, so just keep the start of them.

Each window should be a single layer of faces. If the model has an inside and an outside one, delete the inside one.

## Lamps that light up

This is the part to do yourself for each car, since no two have the same lamps.

The easy way is to give the bulb or reflector faces their own material, `headlamp` for example. The whole material lights up, and in a headlight the picture of the reflector shows through. How bright is set by four numbers, from 0 to about 30:

- `g_flGlowRun`: the engine is on
- `g_flGlowHead`: the headlights are on
- `g_flGlowBrake`: braking
- `g_flGlowReverse`: in reverse

`g_vGlowColor` is the colour of it (on `headlamp` it's `g_vGlowHeadColor`). So a tail light has a bit of Run, more Head and a lot of Brake.

The example does it like this: the headlight bulbs, tail lights, reverse lights and third brake light each have their own material, with a clear or red cover over them where the real car has one.

If your lamps are all on one texture and can't be split up, a glow mask does the same. Give one `headlamp` material `g_flGlowMasked` 1 and a second picture in `TextureGlowMask`, as big as the first. Red in it glows as a tail light, green as a headlight and blue as a reverse light, and the brighter, the stronger. `g_vGlowHeadColor` and `g_vGlowReverseColor` are the colours of the last two.

Don't forget the points in the prefab, those make the beams, see [In the s&box editor](4-in-the-editor.md).
