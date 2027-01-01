# 4. In the s&box editor

Double click your car's prefab. The car is drawn from its models, with coloured balls on the lamp and engine points and seats inside. If parts are missing, their names in Custom Car don't match the files.

**Crash Cars Editor Preview** on the top object has three switches: Show Car, See Through (handy for the engine and seats) and Show Points.

## Seats

`driver_seat` is where you drive from, the `passenger` ones are for everybody else. Move the whole seat object until the person sits right. The things inside it can be moved on their own:

- `hand_l`, `hand_r`: where the hands go. For the driver that's on the steering wheel
- `foot_l`, `foot_r`: the feet
- `eye`: the first person camera
- `exit`: the spots tried when getting out. They have to be outside the car, on the ground

Too many seats? Delete the object. Need another? Duplicate one, and move it.

The steering wheel is part of the body and doesn't turn. Poses take about a second to settle in the game, so don't judge the hands right after getting in.

## Points

Lamps, the engine, the exhausts and the hood camera are small objects with a **Car Point** component. Kind says what it is. The red arrow of the object is the way it faces: headlights and the hood camera forward, tail lights and exhausts backward.

**Attached To** is for lamps on a part that can come off. A headlight on the front bumper gets `bumper_f` there, and goes out when the bumper is gone. Empty means the body.

These points make the beams and the glow. The lamp's own surface lighting up is the material's job, see [Materials](5-materials.md). A car needs both to look right at night.

A police car needs Police ticked on Custom Car, and points of the kinds Police Red, Police Blue and Police White on its light bar.

## How it drives

**Burnout Car** has all the numbers: engine, gearing, suspension, handling, handbrake. 0 means Crash Cars decides, and for Front Drive Percent that's -1. Hover over a name to see what it does. The starter only has a top speed and weight filled in, which is a fine place to begin: how hard it pulls then goes by the engine you picked.

For more or less power change Acceleration: 300 is a family car, 500 a muscle car, 700 is a lot. If the car drives like a boat, start with Tire Grip (most of the cars in Crash Cars have 1.2, the stickiest 2) and Spring Stiffness (1.2 to 2.2). If a wheel disappears into the fender over bumps, lower Bump Travel.

**Custom Car** has what makes it this car: where the engine sits, the engine sound, what kind of lamps it has, whether the trunk is a tailgate, and a bed that people and props can ride in. Bed Low and Bed High are two opposite corners of that bed in inches.

## Trying it

Press play in the testing scene, open the spawn menu and look for Crash Cars in the entities. Drive it into something. Worth checking: every part comes off where it should, the windows break, the lamps work with L, reverse and brake, the Painter changes the colour, and getting out works on both sides.

If you change the prefab while playing, cars that are already spawned can break. Stop first.

Next: [Materials](5-materials.md).
