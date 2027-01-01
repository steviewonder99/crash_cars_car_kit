# 6. Publish it

Look through the Assets folder first. Everything in it gets published, so take out models you don't use, old tests and big source files. There should be nothing in it but `cars/<id>` and the test scene.

Don't put any files of Crash Cars itself in there, no shaders, scripts, prefabs, models or sounds, not even to have a look at them. Players would get your old copy instead of the current one, and that breaks every car they have. The publish window shows a list of the files that go up. It should be your car's folder, the test scene and maybe a few `materials/default/` pictures, s&box adds those by itself. If there's anything else in it, stop and take it out first.

Then publish from the project's menu in the s&box editor, like any other addon. Once it's on the Workshop, open its page on Steam and add [Crash Cars](https://steamcommunity.com/sharedfiles/filedetails/?id=3857552182) under **Required items**. Without it your car is an empty box, and Steam tells people that way.

If the model isn't your own, put the maker's name, a link and the license in the description. Most free models want exactly that and nothing else.

It's worth subscribing to your own addon and trying it in a normal game, with the project closed. That's the only way to see what others get.

Updating works the same way. Don't change the id or the prefab's place once the car is out, or saves and dupes with it in them lose the car.
