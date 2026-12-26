# History

A short diary of the project, newest day on top. Per day: what was done, what was decided, and what's next.

<!--
Template: copy this to the top for a new day

## YYYY-MM-DD

**Done**
-

**Decided**
- Camper Crew is the action game to try first. The prototype uses three.js r128 like the other games, so it needs no build step for now.
-

**Next**
- Playtest Camper Crew on the phone: is it fun? Tune or cut before adding art.
-
-->

## 2026-12-26

**Done**
- **Wildpost is in 3D.** The flat map is now a board of toy tiles seen at a tilt, with woods, peaks, lakes, a hut with its light on and a lighthouse whose beam goes round. All 20 animals are figurines that stand next to you when you tap them, lead the way when you go, swim and forage. Weather shows on the map. Everything is built in Blender by script (`npm run wildpost:models`). The rules and routes are the same, so saved races go on. See [docs/WILDPOST.md](docs/WILDPOST.md#the-look).
- **Unscrew: a pit stop and a funfair**, the 30th and 31st 3D models, built like the airport and the harbour crane. In the pit stop the race car *Slechtvalk*, with a hamster for an engine, lies third behind a snail and a bath tub. The funfair is a kermis at dusk, with a Ferris wheel, a carousel whose organ an octopus plays, a ghost train and stalls, while the ghosts have their tea break underneath. See [docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-pit-stop).
- **Unscrew: a train station**, after the harbour crane and the airport, and the 32nd 3D model. The *IJsvogel* stands under a glass shed with a brass band in its silent coach, next to a goods train full of cheese. Around it are a hall with a restaurant and an attic, a clock tower where the stationmaster holds back the time, a bicycle garage, and the badgers under the track who are the reason nothing leaves. See [docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-station).
- Two new steps for Blender models, tried on the station: one removes faces nobody can see, the other draws the small things on a part in one go. The station has more parts than the airport and fewer meshes. The older models can get both later.
- **Unscrew: a standard for the models.** [docs/UNSCREW-MODEL-QUALITY.md](docs/UNSCREW-MODEL-QUALITY.md#the-standard) now says what a finished model has, measured on the five best ones, and the [catalogue](docs/UNSCREW-MODELS.md#at-a-glance) shows which categories are thin.
- **Unscrew: a living room, and a new bedroom**, both made to that standard. In the living room (the 33rd model) the pets throw a party while the family is away. The bedroom took the place of the old, empty one: the bed is a pirate ship, because the Sandman put Dad to sleep instead of the children. See [docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-bedroom).
- **Unscrew: a plan for twenty more models**, two for each of ten Claude sessions at the same time: [docs/UNSCREW-MODEL-ROUND.md](docs/UNSCREW-MODEL-ROUND.md). To make room, the build packs the models with gzip: the site went from 194 to 81 MB, and a model downloads about three times as fast.

**Decided**
- The camera is tilted 40 degrees. 55 was tried and hides too much.

**Next**
- Wildpost on a phone: does it run smoothly, does it get warm, and can you read every spot and tap the one you mean?
- Unscrew on a phone, 3D, free play: the pit stop and the funfair. They have the most triangles and separate meshes of all the models, so do they run smoothly?
- Unscrew on a phone, 3D, free play: the station. It's the biggest file so far (7.4 MB): does it load fast enough on mobile data and run smoothly, and are 261 screws on expert fun or too many?
- Unscrew on a phone, 3D, free play: the bedroom and the living room. Is the story clear at first sight, and can you reach the screws between the figures?

## 2026-12-25

**Done**
- **New: Wildpost** (working title, prototype), a deck-building race for 2 to 4, you against the computer. Couriers bring a letter to the lighthouse with a team of animals, over a route of 3 to 10 hex tiles that's new every time. The idea came from liking The Quest for El Dorado; the name, animals, map, numbers and look are its own, and so are trails, weather and the camp that moves on. See [docs/WILDPOST.md](docs/WILDPOST.md).
- **Unscrew: a lighthouse and a tortoise, and with them the old 3D view is gone.** They were the last two code-built models. The lighthouse has lost its light: the keeper catches fireflies, an anglerfish applies for the job, a ship full of bulbs has run aground, and in a cave at the back sits the mouse that pulled out the plug. The tortoise beats the hare again, and in its shell, which is a home, you find out how: the hare's alarm clock is on the table. Each has four colour schemes and its own backdrop, and no part loses its screws at any level. ([docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-lighthouse))
- **Unscrew has two views now, 2D and 3D.** What was called realism is the 3D view, with 28 models; the word realism is gone, and so are `games/unscrew/models/` and the old view's levels. Stars and runs earned in realism stay. What was earned in the old 3D view stays in the save but isn't shown any more. Coins are untouched.
- **Unscrew: an airport**, the harbour crane's sister, and the 29th 3D model. The airliner *Gierzwaluw* stands at gate 7, with passengers under its crown, bath ducks in its hold and engines under their cowls. Around it are a terminal where everything is delayed, a control tower, a baggage basement, and moles with ear defenders who run an airport of their own. See [docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-airport).
- **Unscrew: a burger and a Mars rover for realism mode**, in place of the 3D view's (picked by drawing lots). The burger is a double cheeseburger on a picnic rug that ants are robbing: a mine in one patty, a safe in the other, a banquet under the bun, a snail for a getaway car, and the nest with the plans under the lawn. The rover reports an empty planet, because the Martians hold a painted desert in front of its camera and wipe out its tracks: they live under the ground, where the drill has just come through a kitchen ceiling into the soup, and it has a hen and a hitchhiker on board. Each has four colour schemes and its own backdrop, and no part loses its screws at any level. ([docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-burger))
- **Unscrew: a robot and a giraffe for realism mode**, in place of the 3D view's (picked by drawing lots). The robot is a tin giant in its inventor's workshop that has fallen in love: butterflies in its belly, hearts in its eyes, a typewriter in its head for the letters, and flowers for a samovar on one wheel, with the earlier models in the cellar. The giraffe sees the vet, who stands on a very tall ladder: the X-ray shows a frog in its throat, a sheep is still knitting the scarf, and the other animals wait their turn. Under the coat are seven vertebrae, ribs and a stomach with a safari hat in it. Each has four colour schemes and its own backdrop, and no part loses its screws at any level. ([docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-robot))
- That left the 3D view 4 models, against 24 in realism.
- **Unscrew: a layer cake and a robot dog for realism mode**, in place of the 3D view's (picked by drawing lots). The cake is a wedding cake of four tiers that finger-sized bakers are still building, with a scaffold of breadsticks, a crane made of a candy cane, somebody waiting inside to jump out, a mouse in the chocolate and the night shift asleep in matchboxes in the drawers. The robot dog is a tin Trojan dog as high as a house, built by the cats of the street: a mouse in a wheel drives it, two cats play cards in its belly and the captain sits in a glass dome on its head, while the real dog of the garden falls in love and the postman puts his hands up. Each has four colour schemes and its own backdrop, and no part loses its screws at any level. ([docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-layer-cake))
- The old bedroom and arcade cabinet are gone from Unscrew's 3D view too. That left it 6 models, against 22 in realism.
- **Unscrew: a wind turbine and a pagoda for realism mode**, in place of the 3D view's. The wind turbine stands in the North Sea: three floors in the tower (one with a hammock), a gearbox and a generator in the nacelle, blades with their ribs inside, a crew boat, and on the sea bed a wreck, a treasure chest and a diver taking a picture of an octopus, while Don Quixote attacks from a rowing boat. The pagoda has five storeys in a temple garden, with a room on every floor (a great Buddha, a tea ceremony, a calligrapher, a monk who overslept, a bell), a pond with koi and a red bridge, raked gravel, a ninja on the third roof and a dragon asleep in a cave under the garden. Each has four colour schemes (the pagoda's are the four seasons) and its own backdrop, and no part loses its screws at any level. ([docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-wind-turbine))
- **Unscrew: a camper van and a kitchen for realism mode**, in place of the 3D view's. The camper is an old van with a pop-up roof on a campsite by a mountain lake: Granny playing draughts inside, a child with a torch in the bed under the roof, Dad at the campfire, a fox running off with the sausages, and a badger camping under the grass. The kitchen is built round a large cooking island with a marble top, a range with a pan in flames and a rack of copper pans; round it are the family, an open fridge, a dresser and a pantry, and in the cellar the mice have a cooking island of their own. Each has four colour schemes and its own backdrop, and no part loses its screws at any level. ([docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-camper-van))
- **Unscrew: a fire engine and a row of canal houses for realism mode**, in place of the 3D view's. The fire engine is a Dutch ladder truck that has come out for a cat in a tree: a crew and a Dalmatian in the cab, a locker full of gear behind every shutter, the diesel, tank and pump inside, and a crocodile in the sewer under the road. The canal houses are three old Amsterdam ones on moving day, with a piano hanging from the hoisting beam: a cheese shop with a painter above it, new neighbours among their boxes, somebody in the bath, a removal barge, and bicycles at the bottom of the canal. Each has four colour schemes and its own backdrop, and no part loses its screws at any level. ([docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-fire-engine))
- **Unscrew: a cottage and a villa for realism mode**, in place of the 3D view's. The cottage is Granny's house in the woods: Little Red Riding Hood is outside, the wolf is in the bed, Granny is in the wardrobe, and rabbits live under the vegetables. The villa stands above the sea, with a pool, a hot tub on the roof terrace, a red roadster in the garage and a yellow submarine in a cave under the living room. Each has four colour schemes and its own backdrop, and no part loses its screws at any level. ([docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-cottage))
- Realism models can have see-through glass now, so you can look into the villa before you take it apart.
- **Unscrew: a castle and a steam train for realism mode**, in place of the 3D view's. The castle, *Drakenstein*, stands on a crag in its moat, with a drawbridge, three towers, a keep and a great hall. Inside are the king and queen at table, a wizard, a prisoner, a ghost in the attic and a dragon asleep on its gold under the courtyard. The steam train, the *Edelweiss*, crosses a stone viaduct in the Alps with its tender and a first-class carriage: fire tubes in the boiler, a burning firebox, travellers, and a bear asleep under the line. Each has four colour schemes and its own backdrop, and no part loses its screws at any level. ([docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-castle))
- Realism models exported from now on are a little smaller: their baked shading is stored in 8 bits instead of 16.
- **Unscrew: a windmill and a water tower for realism mode**, in place of the 3D view's. The windmill *De Ekster* is a thatched Dutch corn mill in the polder: brick by brick, with tulips, a boat and a bicycle outside, and wheels, millstones, a miller and an owl inside. The water tower stands beside a desert railway, with somebody swimming in the tank, an engine in the pump house and dinosaur bones in the clay. Each has four colour schemes and its own backdrop, and no part loses its screws at any level. ([docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-windmill))
- **Lie Low got a town two and a half times as big**, after playing: the board game felt bigger. You now step from spot to spot along the streets, 156 of them with an address, and have 15 moves. The map zooms: near you on the run, the whole town with one button, or drag and pinch. New from the board game: false clues, which keep the officers off one spot for a night, and two break-ins in night 3, where they don't know which one you left last. One officer more per level, and the odds are back where they were: being sly wins 38% on Normal, running home 8%. ([docs/LIE-LOW.md](docs/LIE-LOW.md))

**Decided**
- When the last 3D model of Unscrew has moved to realism, the 3D view goes and realism is renamed "3D". That happened the same day ([docs/UNSCREW-MODELS.md](docs/UNSCREW-MODELS.md#where-the-3d-view-comes-from)). In the code and in saves the mode keeps the name `real`, so nobody loses the stars earned there. Behind the menu turns the owl, the smallest file but one.
- The old windmill and water tower left the 3D view at once, like the rocket and the harbour crane. The castle, the steam train, the cottage and the villa did the same later that day. The 16 others stay until they're made again.
- A false clue works as in the board game: no asking and no raiding on that spot. A witness who lies is an idea for later.
- Everybody knows where a false clue lies, and in night 3 which two break-ins there were; the officers still never cheat.

**Next**
- Play Wildpost on a phone: is Normal a fair fight, is 5 tiles the right length, and are the others' turns quick enough to watch?
- Unscrew on a phone, the new 3D view: does it start fast enough on mobile data (each model is 4 to 6.5 MB, and 3D is the view a new player gets), and does the lighthouse, now the heaviest, run smoothly?
- Unscrew on a phone, 3D, free play: do the windmill, the water tower, the castle, the steam train, the cottage and the villa run smoothly (the castle is the heaviest so far), and is there enough to unscrew on every side?
- Unscrew on a phone, 3D, free play: the airport. Does it run smoothly (it has the most separate meshes of all the models), and are its 255 screws on expert fun or too many?
- Play Lie Low on a phone again: does the town feel big enough, do you zoom, and do you use the false clues?

## 2026-12-24

**Done**
- **Unscrew: a space shuttle and a harbour crane for realism mode**, in place of the 3D view's rocket and harbour crane. The shuttle flies on its tank and boosters over the earth, with astronauts, a telescope, a robot arm and an engine room inside. The crane unloads a small ship; under its lids are winches, a captain, a full hold and rubber ducks. Both have screws all the way round and underneath: quay, water and sea bed come apart too. Every part keeps its screws at every level. New tool: `npm run unscrew:why`. ([docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-space-shuttle))
- **Unscrew: the bedroom and the arcade cabinet are made again for realism mode**, the first two of the 24 code-built 3D models. The bedroom has a quilted bed with a teddy bear, a computer with bunny ears, a cat in its basket and a wardrobe with clothes behind its doors; the arcade cabinet runs its own game, Nova Run, and has a picture tube, a circuit board and a box of coins inside, in a dim games hall. Each comes in four colour schemes. A realism model now loads when a level needs it instead of all at once. ([docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-bedroom))
- **Lie Low is another game now**, with the mechanic of the board game *Letters from Whitechapel*: four nights, four break-ins, one hideout. You slip from street to street, officers walk over the corners and ask whether you were there. An eye shows what they think, at any moment. The first officers played far too well (they won everything), and running straight home beat being clever; now being sly wins 42% on Normal and running home 11%, on 600 unseen towns. ([docs/LIE-LOW.md](docs/LIE-LOW.md))
- **Freightown is one game now: the demo's building is the real thing.** Free roads, levels, tunnels, stations, subway and metro in the road carry the money game: prices while you draw, land for sale, ground that decides where a farm or mine goes, plots that wait for people, towers that take their neighbours' place, builders, goals and saving. The grid version and `demo.html` are gone; the demo city stays in the menu as **The finished city**, where everything is free. What stands on the map is worth what you paid, so clearing and undo always give every dollar back. Along the way: avenues had turned black, two kinds of gridlock are gone, and all texts have a test. ([docs/FREIGHTOWN.md](docs/FREIGHTOWN.md))
- **New prototype: Lie Low** (working title), after the question whether a game like a TV manhunt could be fun. Eight days on the run over a map; the phone plays hunters who only know the traces you leave. Lay false trails, get off the train early, reach the boat, then watch the hunt back from their side. Three levels and a daily, no art yet. In the first version lying to the hunters made no difference in the simulator; now it's worth 6 to 9 points on unseen countries. Shelved the same day, see above. ([docs/LIE-LOW-MANHUNT.md](docs/LIE-LOW-MANHUNT.md))
- **Freightown's demo city goes under the ground.** Roads and rails go down to level −2, and a new tool, the subway, has −3 to −5 to itself. Arrows choose the level you look at and build on; your own level is solid, the ones above and below it are glass, so you see where a ramp can start. Way in: an open cutting and a tunnel mouth. The city got two subway lines with 15 stops, a street under the river and a freight line that dives under the motorway.
- **More control over what you draw**: length, slope and bend in numbers, a mark where a plan goes wrong, **Straight** for neat angles, and **Fine-tune** to move the ends, the middle and the levels before you build. This replaces the **Raised** button. ([docs/FREIGHTOWN.md](docs/FREIGHTOWN.md#levels))
- **Freightown's demo city: change what's there.** Tap a road, rail or metro and choose its level, kind and direction, for a piece, the whole road or anything between; slopes come by themselves, and what doesn't fit changes nothing and says where. New: one-way roads and rail, and metro in the road, sharing the lanes or on its own strip in the middle. The city shows both, and a pair of one-way streets. ([docs/FREIGHTOWN.md](docs/FREIGHTOWN.md#changing-whats-there))

**Decided**
- The rocket and the harbour crane left the 3D view at once, without waiting for approval on the phone, because their replacements were asked for that way. The bedroom and the arcade cabinet stay there until they're approved.
- Unscrew's 3D view goes in the end: its models move to realism one by one, and an old one is removed only after its new version is approved on the phone. New models are made for realism only. ([docs/UNSCREW-MODELS.md](docs/UNSCREW-MODELS.md#where-the-3d-view-comes-from))
- The first Lie Low is shelved, not thrown away: its design is in the docs and its code in git. Lie Low plays the fugitive first, as a burglar; no murders, and nothing of the board game but the mechanic.
- The officers hear at dawn that you got home, not when. The exact move gave your hideout away by night 3 whatever you did.
- Freightown has one version. The finished city and your own city share all rules for building; only money, land and people are extra in yours. Cities from the grid can't come along, and the menu says so.
- Lie Low is single player and offline: no live multiplayer, no GPS, as the mission asks. The hunters never cheat, and they're readable rather than perfect, or you can't fool them.
- Subways never cross, join or branch on one level; they pass a level deeper. So they run at full speed between stops, and no strange junctions can happen.
- You build on the level you look at: one control for both.
- A metro in the road goes first at junctions. Cars beside it drive on, and nobody enters its crossing without room to leave; else the avenue jams within minutes.
- On a one-way road the metro still runs both ways, so a line never needs a loop.

**Next**
- Unscrew on a phone, realism, free play: do the space shuttle and the harbour crane run smoothly, and is there enough to unscrew on every side?
- Unscrew on a phone, realism, free play: are the bedroom and the arcade cabinet good enough to drop the old ones, and does the bedroom run smoothly?
- Play Lie Low on a phone: is a detour fun, do you use the eye, is the officers' turn too slow?
- Play Freightown from empty land on a phone: are the prices clear while you draw, and the first goals (woodland beside a camp)?
- Play it on a phone: is it clear where a ramp can start, are the arrows in the right place for a thumb, is Fine-tune worth the extra step?
- Tap roads and change them on a phone: is the panel clear, and is metro in the lanes useful next to the strip in the middle?

## 2026-12-23

**Done**
- **Freightown: a demo city on free roads.** The first version felt childish and blocky; measured, a street took 81% of a tile and an avenue 96%, so they looked the same and dwarfed the houses. The demo (from Freightown's menu, `demo.html`) has roads that follow your finger, slopes and flyovers, a motorway with ramps, traffic lights, neighbourhoods with gardens, stations that trains drive through with the stored goods in the yard, farms with their own fields, and street lamps and headlights at night. It starts the same every time and never saves; the real game hasn't changed. ([docs/FREIGHTOWN.md](docs/FREIGHTOWN.md))
- **Nook & Cranny: from 6 to 21 puzzles, without new art.** Every place has three now, each with its own things to find, other people who miss something, and its own stars: hens and eggs all over the canal, a harbour crate that fell open in town, an anchor in the tulip field. Finishing one opens the next. New place: the windmill by night, with a fire and lamps. Stars from before stay. The hiding places come from the tool; tests check nine rounds of every puzzle, and that a place never repeats itself. Six more kinds of things to find: books, mugs, fish, carrots, watering cans and footballs.

**Decided**
- Freightown goes to free roads, trains that drive themselves, and a toy-like look with right proportions. Old cities may be lost when the real game moves over.
- More puzzles before more places: a puzzle is a picture plus a list, and only the picture is expensive. Really new places wait for the playtest.

**Next**
- Play the Freightown demo city on a phone: do drawing roads, raising them and growing a station feel right? Then the real game moves onto it.
- Playtest Nook & Cranny's 21 puzzles on a phone: is the third one in the same street still fun, or do you know the place by then?

## 2026-12-22

**Done**
- **Nook & Cranny, step two: "implement everything, go wild".** From one scene to six on a map: Canal corner, The harbour, Canal by night, The windmill, Harbour after dark, Canal in winter. The map is a pencil drawing that gets its colours as you find things. Barrels, cases, doors and shutters open; chests and front doors need a key; people have lost something and thank you when it's back; Nook the gnome and Cranny the mouse hide in every place. The picture lives (trees, boats, the mill, a lighthouse beam, snow, fireflies) and everything answers a tap, with sound. A finished place can be hidden again, endlessly, and there's a round of twelve every day. About 150 new objects; all the art is 2.5 MB. `npm run nook:hide` finds hiding places, and every round checks itself for fairness. An editor for the phone (`?editor`). See docs/HIDDEN-OBJECTS.md.
- **Freightown grows up: skyscrapers, a metro and four times the land**, asked for after the first version. Elevated track over the streets and tunnels under everything; lines get trains by themselves and people change where they cross. Everyone who takes the metro is a car less in the way of your trucks. Tower blocks and offices with a station nearby become skyscrapers, for concrete, steel and glass from the new stone and sand; cars are the third big product. Schools, clinics and offices, land for sale around the first map, 25 goals. All buildings are modelled again with bay windows, gables, round corners, roof gardens and glass that mirrors the sky: 84 models in 2.9 MB. Cities saved in the first version still load. See docs/FREIGHTOWN.md.
- **Nook & Cranny after its first playtest.** Animals, people and items are sculpted in one piece instead of stacked from balls and tubes; bushes have leaves, wood a grain, walls bricks. Zooming no longer jolts: it's drawn with WebGL now, moves with both fingers at once and gives way at its limits. And it's harder: 30 things instead of 23, in several colours and poses, hidden among lookalikes (a duck in yellow tulips, a grey cat on a slate roof). A new tool, `npm run nook:seek`, measures how well each is hidden. The tray fits narrow phones.
- **New prototype: Nook & Cranny** (working title), the hidden-object game from the ideas list, after a second screenshot of the genre. One scene to try: Canal corner, 23 things to find by dragging, pinching and tapping. The scene isn't one painting but 65 separate objects, rendered in Blender with ink lines and placed about 240 times; all its art is 720 KB. Tests check that every item can really be found. On the hub as New and Prototype, with `?dev`. See docs/HIDDEN-OBJECTS.md.
- **New prototype: Freightown** (working title), asked for as "SimCity / Pocket City with logistics and some factory building". Zone homes, shops, factories and raw materials; lay streets, avenues, rails and an airport. Ten goods in six recipes; every load is made, driven by a truck you can follow, worked, and used up for money. Traffic queues for real, trains and planes take over bulk. 15 goals, tools that open as the town grows, traffic / happiness / ground layers, day and night. 44 models from Blender. On the hub at the top as New and Prototype, with `?dev`. See docs/FREIGHTOWN.md.
- The smoke test can run one language (`--lang=nl`), so both can run next to each other.

**Decided**
- Nook & Cranny: no streaks, no coins, nothing to buy. Night and winter are another look of the same kit, not new art. What's locked never makes you wait: there are always as many keys as locks.
- Hidden-object scenes are built from a kit of objects in Blender, not generated as one picture: sharp up close, things can stand behind each other, and the next scene reuses the kit. An image generator stays an option for single objects.
- A game of its own rather than the next step of Idle Miner, so the city side can be tried right away.
- You build the network, trucks find their own way: no routes to draw. Whether that's enough grip is the first playtest question.
- Clearing gives all the money back, and the city stands still while the game is closed.
- Freightown's metro carries people, not cargo: it helps the factory side by emptying the roads. A skyscraper needs one in walking distance, so the skyline grows around your stations.

**Next**
- Playtest Nook & Cranny's six places on a phone: smooth, not too warm, not too long, is it clear what opens?
- Playtest Freightown on a phone: is the metro worth building, do you find out what a skyscraper needs, is the logistics fun, is it clear why something stands still, the pace, the frame rate.

## 2026-12-21

**Done**
- **New game: Goldseam**, asked for as a surprise. A pot fell and broke: put it back together shard by shard in 3D, and every crack fills with flowing gold. Quarter-turned shards, lost ones (a lump of gold fills the gap) and borrowed ones from another pot; 36 painted pots with a story each, then endless ones, a daily pot, and a shelf with everything you mended. The shapes, the cracks and the paintings are all made in code; the workshop, its light, the wheel, the cloth and the hub card are rendered in Blender, the card with the game's own pots. See docs/GOLDSEAM.md.

**Decided**
- A shard needs something to hold on to (the foot or another shard), so there is an order and every shard closes a crack.
- Quarter turns, not free rotation. No clock, no coins; hints and wrong tries only cost stars.
- On the hub as New, at the top.

**Next**
- Playtest Goldseam on a phone: dragging, how forgiving a drop is, the frame rate with many shards.

## 2026-12-18

**Done**
- **New prototype: Idle Miner** (working title), from the player's own concept with "Dig Deep" (YouTube Playables) and two mining-sim screenshots as references. A patch of earth: walk onto the ladder, dig by standing still, climb out and tip the ore into the bin. Hire miners who do the same, build a lift so they stay down, then excavators and dynamite; deeper layers are worth more but harder; buy the next plot (ground ×3, ×9, ×27), and every plot keeps working, also while the game is closed (up to 12 h). The miners, tools, ladder, lift, excavator, bin, dynamite, site office and scenery are built in Blender (`blender/idle-miner/models.py`) and animated in the game; the pit is built in code, coloured by the layers dug. On the hub as Prototype, with `?dev` for money, speed and time skips. See docs/IDLE-MINER.md.

**Decided**
- Depth on screen grows with the square root of the real depth and stops at 4.6 m: the pit stays readable and depth becomes a number, as the concept asked.
- The heap at the lift's foot has a limit, and deeper rock is harder: without them the autoplayer's pit ran away from the lift and income fell.
- An inclined lift on rails along the pit's north wall, not a vertical shaft (the walls slope).
- One currency and a shop for now; a second resource, managers and walk-on pads are on the list.

**Next**
- Playtest Idle Miner on a phone: the camera distance, the stick, the first hour's pace, whether the lift's bottleneck is clear.
- A second resource so spending is a choice (IDLE-IDEAS.md), and a name of our own.

## 2026-12-17

**Done**
- **Coin Dozer: more depth.** Feedback: the machine looked flat. A wider, lower camera (near coins bigger, the shelf runs away from you), a lamp over the shelf in place of the fill light (a pool of light that falls off toward the corners), a vignette, and a cabinet made in Blender: rounded edges, light baked in (darker where parts meet, lighter edges), and a back tower whose cheeks frame the neon panel in a recess. Themes still recolour it; if the model can't load, the old cabinet drawn in code stays. Built by `blender/coin-dozer/cabinet.py` from the game's own config; a test fails when the config changes and the model wasn't rebuilt. See docs/COIN-DOZER.md, "More depth".
- **New prototype: Gates** (working title), a sliding-block puzzle after a screenshot of the genre ("Color Block Jam" in the stores), with our own look: a wooden toy tray, glossy blocks with a square button on every cell. Drag blocks out through the gate of their colour; one-way blocks, iced blocks and stones on later levels. 200 levels and 60 daily boards, built backwards from an empty board (so each can be cleared) and made harder with a solver, made offline (`npm run gates:levels`); par from the solver, free undo and hints. The board's sprites and the hub card are rendered in Blender (`blender/gates/`). On the hub as Prototype. See docs/GATES.md.

**Decided**
- Only the still parts of the cabinet come from Blender; what moves, glows or changes per theme stays in code.
- Camera 22° down on the pin wall: lower looked deeper but squashed the pile.
- Gates is a game of its own rather than a mode of Block Party: Block Party places new blocks, here every block is on the board from the start and moves. Double Parked (BACKLOG #5) is the closer cousin and could become its second mode.
- No timer: par and stars, like Lasso. Undo is free but still counts the move.
- Blocks and gates are rendered grey in Blender and coloured in the game (hard-light), and any block shape is put together from quarter cells of two renders, so the art doesn't grow with colours or shapes.

**Next**
- Look on the phone: does it feel deeper, and is the frame rate still fine with the lamp?
- Playtest Gates on a phone: the drag, the size of cells on 7×9 boards, whether one-way arrows and ice read well.

## 2026-12-15

**Done**
- **TBD: scrap is a side branch.** Counted it: past the crash site there was about one scrap pile every 4 to 5 km, none in the vein ring, and none of it showed on the map, while solar panels, smelters, thermal taps, storage and later docks all cost scrap. Those now cost iron and copper; scrap pays for the hero's upgrades (battery module, hull plating, a new wide scanner, the missile rack, and the battery and weapon research). Scrap goes on the map when you pass or scan it. See docs/games/tbd/SCRAP.md.
- **New prototype: Lasso** (working title), a connect-the-dots game in the genre of Two Dots, with our own twist: a closed loop lassoes everything inside it, and fireflies wander in the gaps between the dots, so the only way to catch one is to loop round it. Levels with goals and a move limit, and a daily. On the hub as Prototype. See docs/LASSO.md.

**Decided**
- The factory never waits on scrap: only the crash-site start (the first dock, the drill) uses it. A test guards this.
- Lasso: fireflies fly into a square of one colour within two gaps of them, and stay there. Without that pull, catching the last firefly could take the autoplayer 200 moves.
- Lasso: each level's par and move limit come from the autoplayer, which plays it five times without peeking at the new dots. Levels whose runs differ too much are skipped.

**Next**
- Playtest on the phone: is there enough scrap for the upgrades, and do the new iron costs slow the first factory too much?
- Falling wreckage with a smoke trail, later found by a radar (SCRAP.md, "Next").
- Playtest Lasso on the phone: is the 7×7 board comfortable to draw on, are fireflies fun or fiddly, are the move limits from level 9 on too generous?

## 2026-12-13

**Done**
- **Tenfold: ways to earn sparks beside your run.** Levels (endless, proven winnable), Sprint, Past days, orders inside a run and three missions that count everywhere. Each kind of game has its own save slot, and "New run" asks first.
- **Tenfold: more to play with.** Hold, wild pieces, frozen stacks, a twist for the daily per weekday, and a Hint.
- **Tenfold: a picture card on the hub** (npm run tenfold:cover).

**Decided**
- In a run, help starts again at its first price at each new highest number.
- A run saved before this keeps its deals: it gets Hold and Orders, but no wild or frozen pieces.

**Next**
- Playtest on the phone: do levels, sprint and orders pay about right? Are the frozen stack and Tuesday's tight board fun?

## 2026-12-12

**Done**
- **New game: Patience Parlour** (BACKLOG #2), when asked for Solitaire with fun variants. Five games on one card table: Klondike (draw 1 or 3), FreeCell, Spider (1, 2 or 4 suits), Pyramid and TriPeaks, each with a daily deal. Tap a card to send it where it fits, or drag it; undo and hints are free; Finish when the rest can go up. One solver for all five picked every deal offline, so every deal can be won (the solver also gives the hints). No coins: wins, best times and the daily streak are kept. See docs/PATIENCE-PARLOUR.md.
- **New game: Block Party** (BACKLOG #3), after seeing a gem variant of the genre on a niece's phone. An 8×8 board, three pieces at a time, full rows and columns burst. Classic for a high score and Gems: levels where you collect rubies, sapphires, emeralds and topazes from the lines you clear, plus a daily gem board. Being stuck shows a card (help or End) instead of an ad. Every level is checked winnable by an autoplayer. See docs/BLOCK-PARTY.md.
- **TBD: one art style, and its darker variant.** Atlas, Pixel and Signal are gone. Next to Frost there is now **Dead**: Frost taken toward a truly dead world (ash, black glass, wind-scoured streaks, dust blowing past, deeper darkness), to compare.
- **TBD: the planet is laid out in rings**, with far more room between things: the crash site (only the pod, its skid mark and its wreckage), then only veins, then everything else; the Deep Dark moved out to 7000 wu. Every number is in `games/tbd/src/config.js`.
- **TBD: veins are seams**, long wandering lines of ore, found anywhere along them and drawn as lines on the map.
- **TBD: rocks are no longer in the way.** Scenery is decoration; only things with a meaning are solid. Building over scenery will clear it.
- **TBD: dev mode** (`?dev`, or tap the logo five times): scenarios for "after 20 minutes" and "after 1 hour", teleport, lights on, 5× speed, the rings on the map. Works on the phone.
- **Working from the road written down** in docs/CLOUD-WORKFLOW.md: cloud session → push → Azure preview or live site → test on the phone.

**Decided**
- TBD's art style is Frost (Dead is a variant of it, still being compared).
- Dev scenarios are code built from the seed, not recorded saves, so they survive changes to the save format and the world.

**Next**
- Drive around TBD on the phone in both styles: Frost or Dead? Is the room between things right?
- M1 for TBD: camps (dock, storage, fabricator) and gathering, and the scenarios grow with it.

## 2026-12-10

**Done**
- **Scrap Circuit is public**: no longer in `EXPERIMENTAL` in `scripts/build.mjs`, so it is in release builds (website and app) with its hub card, marked as a prototype. three.js r186 comes along with it (about 2 MB).
- **Scrap Circuit's card in the hub is a still from the game**: the pack racing along Rustyard with the guns going, and a car going up in a fireball behind them. Made with the real game by `npm run scrap:cover`, the same way as the other cards. See docs/SCRAP-CIRCUIT.md, "The hub's card".

**Decided**
- Scrap Circuit goes public as a prototype before the phone test of its controls. The three control schemes and the testing switches in its menu stay for now.

**Next**
- Drive Scrap Circuit with a thumb on a real phone and pick the default control scheme.

## 2026-12-05

**Done**
- **Jade Pavilion's card in the hub is a still from the game**, so the first four cards are all in the new look. A Dragon table seen low and from the side, a golden pair just lifting off the top of the stack, right of the card's title. Made with the real game by `npm run jade:cover`, the same way as the other cards. See docs/JADE-PAVILION.md, "The hub's card".
- **What makes idle games fun, written down** in docs/IDLE-IDEAS.md, after Skyloop: the game should keep unfolding, show a horizon, promote you by automating your old job, offer choices between resources, and have an active part that spends what idling earned. Expansion instead of prestige, and a list of idle-game dark patterns with honest alternatives. Two directions kept for later (a workshop in phases, a deeper Skyloop).
- **New: Driftlight** (working title), the first game built on those notes: an idle game about expansion in space. Part one is playable: Wren and its five worlds, seven buildings, eleven research, the scout with five upgrades, expeditions with six kinds of encounter, three systems to claim, a story that ends at the Rift. Prototype in release builds, with an "Idle" tag on its and Skyloop's hub cards. See docs/DRIFTLIGHT.md.
- **Unscrew's and Outbound's cards in the hub are stills from the games.** Unscrew shows the realism house, big on the right, as a roof strip lifts off its screws; Outbound shows a 3D arch with arrows sliding out of it. Made with the real games by `npm run unscrew:cover` and `npm run outbound:cover`, the same way as Ironwing's and Sortery's cards. See docs/UNSCREW-BLENDER.md and docs/OUTBOUND.md, "The hub's card".
- **Sortery's card in the hub is a still from Nuts & Bolts.** A staged board on the right of the card: pink just capped with sparks flying, an orange nut picked up, red and cyan already done. Made with the real game by `npm run sortery:cover`, the same way as Ironwing's card. See docs/SORTERY.md, "The hub's card".

## 2026-12-04

**Done**
- **Ironwing's card in the hub is a still from the game.** A zeppelin firing broadsides over Europe's army base, helicopters and jets, SAM missiles trailing smoke and the ship's swarm of missiles, staged with the real engine by `npm run ironwing:cover`. See docs/IRONWING.md, "The hub's card".
- **Ironwing: a zeppelin over Europe.** A rigid airship made in Blender (`blender/ironwing/zeppelin.py`) that drifts slowly down the screen, firing broadsides out of both flanks from four cannons a side and a machine gun from its nose. It has a long hit box (a capsule) and goes down in five explosions. It's in about half of Europe's generated levels, from Europe 2, and has a page in Intel. See docs/IRONWING.md, "The zeppelin".
- **Ironwing: the rear gun became a secondary weapon that fires ahead.** Wing guns, rockets and flak, each about half a front gun. Old saves keep their gun at the same level and worth.

**Decided**
- Little comes from behind, so a rear gun rarely had anything to shoot; more firepower ahead is worth more. Flak counts double in the ship's power, because a burst hits a group.

**Next**
- Playtest the three secondaries on the phone: is each worth its price, and does flak feel too strong?

## 2026-12-03

**Done**
- **Ironwing is public**: no longer in `EXPERIMENTAL` in `scripts/build.mjs`, so it is in release builds (website and app) with its hub card, marked as a prototype.

**Decided**
- Ironwing goes public before M3, as a prototype. Its level selector and Intel without rules stay for now.

**Next**
- Before a store release: check the real aircraft names and shapes, and the name "Ironwing" ([IRONWING.md](docs/IRONWING.md)).

## 2026-12-01

**Done**
- **Sortery**, a new game that groups the sorting puzzles as variants of one game, like Graphite's puzzle types. Its hub card replaces Nuts & Bolts' and opens the variant played last. A switch in each variant's lobby opens the other. See [docs/SORTERY.md](docs/SORTERY.md).
- **Nuts & Bolts** became Sortery's first variant (`games/sortery/nuts-and-bolts/`) without changing how it plays:
  - Its generator and solver moved to `games/sortery/core.js` with an unchanged body.
  - Fingerprints taken before the move prove every level and daily puzzle is the same.
  - Its board looks pixel-identical before and after.
  - Its saves (`nutsbolts:*`) are untouched.
- **Water**, the second variant (`games/sortery/water/`): pour coloured water between glass bottles until every colour has a bottle of its own.
  - Its own page, shell and 2D-canvas renderer, sharing nothing with Nuts & Bolts but the rules.
  - Five level types on four difficulties: Classic, Tall bottles, Flasks, Labelled, Murky. A daily puzzle.
  - Drops as currency, a vial as the spare, six backdrops and four glass styles in the shop.
  - Pouring tilts the bottle with the liquid staying level. Finished bottles get a cork.
- Tests: `tests/sortery/rules.test.mjs` (fingerprints, and every Water level solvable when the solver's moves are replayed) and `tests/sortery/e2e.mjs` (real taps in a phone browser). `tests/smoke.mjs` and `tests/economy.mjs` now also find variant folders, and `scripts/vendor-fonts.mjs` vendors fonts per variant (Water uses Fredoka).

**Decided**
- The working title *Decanter* (BACKLOG #1) became the Water variant of **Sortery**.
- Each variant keeps its own currency and shop for now: one shared wallet would mean changing Nuts & Bolts' saves.
- A new player lands in Nuts & Bolts, the variant that was already in the app; the lobby's switch shows Water right below the daily.

**Next**
- Play Water on a real phone: is the pour speed right, do the bottles feel big enough on Expert (13 bottles)?
- Decide whether Water ships in the next release build. It is in it now, because Sortery isn't marked experimental.
- Maybe a third variant: Ball Sort.

## 2026-11-29

**Done**
- **Unscrew realism: a corvette**, the first space model made in Blender (`blender/unscrew/corvette.py`): an original warship with a hammerhead bow. It floats, so it comes apart from every side, the bottom too. Inside: the bridge under a glass canopy, crew quarters with a mess, the medbay, engineering, storage, a cargo hold over the loading ramp, a hangar with two fighters, and the engine room with the reactor. 110 parts, about 170 to 250 screws, every part kept. See [docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-corvette).
- **Screws on the bottom by default in realism mode**: `finalize()` keeps screws facing down there (the 3D view still drops them). A flip button looks from below, and the first level with a screw underneath says so.
- **About 200 screws instead of 400 to 500** on the house: shutters and beams joined their window or wall, one tile strip per roof row, fewer apples and fence panels, more garden detail for the harder levels. A realism model now sets its screws per difficulty (`screws` in `real/real.js`, replacing `capMul`): the house 180/200/225/250, the corvette 170/200/230/260.
- **Looking around big models**: double-tap to zoom in on a spot (beside the model: all of it again), pinch and the wheel zoom towards the fingers, closer zoom, panning to the ends of a long model, a view button that frames what's left, a per-model starting view, and a starting view that frames long models closer.

- **Unscrew realism: an alien carrier**, the biggest model yet (`blender/unscrew/carrier.py`): an original alien warship about 14 by 11 units (the corvette is about 10 long), with a curved, purple hull of armour panels, crescent wings with cannons on their tips, a dorsal crest and glowing seams. Inside: the bridge in the head, barracks over an armoury, blade fighters on launch cradles and attack skimmers on racks over two twin-hull dropships in the hangar, and a crystal reactor at the back. 123 parts, 170 to 260 screws (the same as the corvette), every part kept. Four palettes: violet, bone and gold, emerald, crimson. See [docs/UNSCREW-BLENDER.md](docs/UNSCREW-BLENDER.md#the-alien-carrier).
- **Palettes recolour glowing materials too** (`paintMat` in `real/real.js`): a glow keeps its Blender colour as emission, so before this a recoloured glow mixed the old and new colours. This also changes how the corvette's palettes look.

- **Idea stored: a hidden-object game** (working title Nook & Cranny), from store screenshots of the genre: painted scenes, item pictures placed on top, a tray with counts, no timer. Plan, art pipeline and milestones in [docs/HIDDEN-OBJECTS.md](docs/HIDDEN-OBJECTS.md). Nothing built.

**Decided**
- Realism models aim at about 200 screws on normal, a little fewer on easy and more on expert. Every part keeps one screw, so that means fewer than about 200 parts.
- Realism models use their bottoms too, from now on.

**Next**
- Play the corvette and the lighter house on a phone: is 200 the right size, and does double-tap feel right?
- Play the alien carrier on a phone: is it too big to find the screws, and does it draw smoothly (70,000 triangles, more than the house)? If it plays well, it could have more screws than the corvette.
- More space models in realism (a space station, a shuttle), and a sloped bow or crew figures for the corvette.

## 2026-11-27

**Done**
- **New game: Bubbleworks**, a bubble shooter in space ([docs/BUBBLEWORKS.md](docs/BUBBLEWORKS.md)). Drag to aim, let go to fire, bounce off the walls; three of a colour pop and whatever hangs from them drops. Every colour has its own symbol.
  - Three modes on one engine: **Classic** (clear the screen; the ceiling drops after 8 shots that pop nothing; endless stages), **Levels** (a goal per level: clear the board, rescue the aliens or collect a colour, with a shot budget and stars) and **Endless** (a new row every few shots, faster as you go). Plus a **daily level**.
  - **Powers** collected on the board into a tray of three: Bomb, Prism, Laser, Comet, Black hole and Freeze. A power shot doesn't use a shot; in Classic and Endless a big drop earns a random one.
  - **Stardust** under the arcade's economy rules: new stars pay, Aim+ and +5 shots in a level cost stardust and a star. Classic and Endless pay once for new progress.
  - Levels are seeded and checked by an autoplayer, which also sets the shot budget; too-easy boards are made again. `npm run bubbleworks:levels` stores the results for levels 1–300, so a level starts instantly.
  - Tests: rules in Node, and an end-to-end run in a phone browser.
- **Graphite: Nonogram**, a fifth puzzle type. Fill the cells the row and column clues ask for, and a little picture appears. Four tiers (5×5, 8×8, 10×10, 12×12), endless seeded levels, a fifth daily.
  - Pictures are random noise smoothed into blobs, often mirrored, so they look like shapes. A picture is kept only if the line solver finishes it, which proves one solution and no guessing; harder tiers keep the picture that needs the most sweeps. Clues are capped (3 to 5 numbers per line) so they fit beside the board on a phone. Generating takes a few milliseconds.
  - Tap to fill, tap again to clear; drag to paint along a row or column. **Cross** mode marks cells that stay empty (optional; crosses disappear when the picture is done). Clues dim when their line matches, and turn red when they can't fit any more (with "Show clashes" on).
  - Hints settle one whole line: "Every way to fit 6 3 into this row fills the blinking cells."
  - Tests: unique solution, the clues match the picture, hints from an empty board only ever agree with the picture, fingerprints. The levels of the other four types are unchanged.
- **A new big game: Emberholm** (working title), a single-player open-world RPG for phones in landscape. Quests, levels, loot, gear and crafting, with survival (food, warmth, night) as the threat of the wilds. Nordic mood; a high chase camera; combat on **Attack** and **Parry** (a timed parry earns a riposte). The plan, scope and milestones are in [docs/EMBERHOLM.md](docs/EMBERHOLM.md).
- **Emberholm M0, walk** ([docs/EMBERHOLM.md](docs/EMBERHOLM.md#m0-as-built)): a Nordic island generated from a seed (coast, hills, the Fells, a bog) with ten hand-placed places (Wreck Beach, the village Brandvik with its great fire, barrows, a mill, a raider camp, a beacon hill…), low-poly trees and rocks, a hero animated in code, a high chase camera, a floating stick and camera drag in landscape, 24-minute days (14 light, 10 night) with a lantern at night, place names as you walk in, a minimap and a map of the whole island, quality and frame-rate settings and a performance overlay. Built on three.js r186 as ES modules (`shared/vendor/three-r186/`).
  - Tests: the island's fingerprints, places, walking blocked by deep water, trees and houses, the day's length (Node); stick, camera, keyboard, map, pause, saving and portrait in a phone browser.

**Decided**
- Nonogram takes Takuzu's place as the second tab; Takuzu moves to the end, after Calcudoku. Takuzu stays: its levels, progress and daily are unchanged.
- On phones the five "Today" cards show icon and difficulty only; the names didn't fit.
- Bubble shooter: named **Bubbleworks** (the name "Bubble Blast" is taken by another game), space theme, Endless pushes by shots rather than a clock, and stardust follows the arcade's economy rules.
- Emberholm: nights a little shorter than days (14 + 10 minutes); the death cairn stays as the sting; healing from food first, flasks later; a companion dog later.
- Emberholm is experimental for now, like Camper Crew: playable in `npm run dev` and in test builds, left out of release builds (with three.js r186, which is unminified at 2.1 MB) until it's further along.

**Next**
- Playtest Nonogram on the phone (see TODO).
- Emberholm: play M0 on the phone with "Show performance" on. Does it hold 30 fps on Medium? Then M1, fighting.

**Notes**
- Coin Dozer's e2e test fails 5 checks (timeouts) in the cloud test container, also on the commit before today's work: not caused by Emberholm, but worth a look.

## 2026-11-23

**Done**
- **Loopline: playtest feedback** (see [docs/LOOPLINE.md](docs/LOOPLINE.md)):
  - **A sure win plays itself out where you can see it**: instead of every block flying off at once (about 2 s, "huh, what happened?"), the critters keep riding and pop the last blocks live while fireworks go off (Orbit: one slow turn of the turntable). The last block pops after about 4 s (slow motion when little is left, fast forward when a lot is) and the result shows after 5 s at the earliest. Taps wait meanwhile.
  - **Buddies** in Critters and Orbit: two critters tied with a gold rope leave the lanes together. Both must be at the front of their lanes; tapping either sends both. Easy from level 4 (Orbit Easy from 3), more on Medium and Hard. A tip the first time.
  - Orbit's start and finish line lost its **flag on a pole**; the chequered strip on the rail stays.
  - Tests: buddies (rules, Pick, undo, the loop's room, levels with pairs stay solvable, the solver copes), the live play-out matches `playOut()`; e2e for buddies and a sure win that takes its time.

**Decided**
- Buddies are added on top of the existing levels (their own random stream, verified by replaying the made solution with each pair sent as one), so pictures, critters and lanes, and the fingerprints, stay the same; no new save key.
- Buddies only in neighbouring lanes, so the rope stays short and readable. Hard levels (many sends from bays) find fewer spots: 0-3 pairs.

## 2026-11-22

**Done**
- **Loopline: Orbit feedback** (see [docs/LOOPLINE.md](docs/LOOPLINE.md)):
  - A **chequered start and finish line** on the rail where every lap starts (Orbit also gets a little flag), in Critters and Orbit.
  - A **loop bar** over the bays: how many critters ride the loop, "1/4", one pip per place in the critter's colour.
  - **Repeat**: parked critters are sent round again by themselves until every one going round has done two laps without anything popping; then it stops.
  - **A sure win finishes itself**: once every critter left would find a free bay (so the level can't be lost) and half are done, the rest is played out at once: blocks fly off, the turntable spins, the result.
  - **Ten new models** (burger, turtle, strawberry, cupcake, ladybird, frog, castle, hot-air balloon, present, bee), after the first 22 on every Orbit track: 32 in all.
  - A **model gallery** in the lobby and the menu: every model in 3D on a turning turntable, at the size of each difficulty, with **test play** (a level-1-like test level; nothing saved, powers free).
  - Fixed: a kick during a frame could start a second animation loop, so frames ran twice.
  - Tests: the new models and their test levels, sure wins always win when played out; e2e for the loop bar, Repeat, a sure win, the gallery and test play.

**Decided**
- The model viewer is part of the game (a lobby and menu item), not a hidden dev page like Unscrew's inspector.
- New models go after the existing ones, so earlier Orbit levels stay the same; saved stars past them are kept.

## 2026-11-21

**Done**
- **Loopline**, a new colour-clearing puzzle with two modes on one engine (see [docs/LOOPLINE.md](docs/LOOPLINE.md)):
  - **Depot:** buses leave a jammed car park and pick up passengers of their colour on a loop round a pixel picture.
  - **Critters:** critters ride a belt from lanes and pop blocks of their colour.
  - Rules in `src/engine.js`: one cell per step, the first one a mover sees. Movers with room left park in bays, and a full set of bays loses. Free undo and hints.
  - Levels are built from a solution and replayed before use, so every level can be solved. 15 drawn pictures, then endless seeded ones.
  - Tests: rules and levels 1–60 per mode in Node (`npm run test:loopline`), plus a phone-browser e2e that clears levels with real taps.

**Decided**
- Name: **Loopline**. Buses (Depot) and shooters (Critters) first; 3D is for V2.
- One cell per step instead of a whole run per step: with runs, random tapping won ~95% of hard levels.

- **Loopline, second pass** (see [docs/LOOPLINE.md](docs/LOOPLINE.md)):
  - **Easy, Medium and Hard** tracks per mode, each with its own levels, progress and stars (difficulty tabs in the lobby).
  - **Depot reworked into a bus stop:** the picture's pixels leave by a left and a right door and ride a loop of trays; buses from the car park wait at docks by one stop, and pixels of their colour get on as they pass. A full bus drives away. Every dock taken and nothing can board: jammed. Rules in the new `src/depot.js`.
  - **A new look:** deep indigo board, light rails with running chevrons, the picture as voxel pixels, critters and buses as pixel sprites, Lilita One / Baloo 2, a red pill for the level, a red toolbar with Undo, Hint and Restart.
  - 14 bigger drawn pictures (16 wide) for Medium and Hard.
  - Save key `loopline.v2` (every level changed). Tests: rules for both modes, levels 1–30 of all six tracks solvable, e2e with difficulty tabs and the toolbar.

**Decided**
- Depot: one stop where pixels get on, with pixels looping and fed in from both sides (the playtester's own sketch), instead of buses driving round the picture.
- Difficulty as separate tracks the player picks, not badges inside one track.

- **Loopline: Orbit, Critters in 3D** (see [docs/LOOPLINE.md](docs/LOOPLINE.md)):
  - A third mode: a **voxel sculpture** of 1,000 to 4,900 blocks on a turntable, with the loop round its footprint. A critter looks in on **every layer at once** at each step and pops the first block it sees per layer. Peeling the outside shows what's inside: a planet's core, an apple's flesh, a geode's crystals.
  - 22 sculptures made from shapes in code (`src/sculptures.js`), each buildable at any size: about 1,000 blocks on Easy, 2,100+ on Medium, 3,400+ on Hard, then endless seeded ones (candy, worlds, rock strata, totems).
  - Rules in `src/orbit.js` (Critters' engine, in 3D); levels built and replayed like Critters, with critters of 40 to 150 pops.
  - Drawn with three.js (`src/render3d.js`): one instanced mesh for all blocks, voxel critters that face the sculpture, popped blocks fly to their critter, drag to turn the view. Bays and lanes stay flat and tappable under the view.
  - Tests: Orbit rules, every sculpture's size, levels 1-30 of all three Orbit tracks solvable (Depot and Critters levels unchanged), e2e with a tap, a drag, undo, a hint and a win.

**Decided**
- Orbit is a third mode of Loopline, not a new game: same lobby, HUD, toolbar, saves and rules.
- One pop per layer per step (not one per step): with 1,000+ blocks, one at a time would take hundreds of laps.

- **Loopline: 10,000-block Orbit, a harder Hard, coins and powers** (see [docs/LOOPLINE.md](docs/LOOPLINE.md)):
  - Orbit sculptures now have **10,000 to 16,000 blocks** (were 1,000–4,900), to see how phones cope. Critters pop 180–580; `sculptFor()` guesses the grid size from a small grid; up to 2,400 flying blocks.
  - **Hard measured and retuned.** A greedy stand-in player (send whatever pops the most) won 83–94% of Hard levels in every mode, and undo was free. Now Hard's made solutions lean away from the obvious move (`bias`), Depot and Critters Hard keep the hardest of 6–8 solvable candidates (`src/judge.js`), Critters Hard has 2 bays, and **undo on Hard costs coins**. Greedy now wins 40% (Depot), 57% (Critters), 69% (Orbit). Easy and Medium Depot and Critters levels are unchanged.
  - **Coins** (`games/loopline/economy.js`, shared rules in docs/ECONOMY.md): new stars pay, Orbit pays about twice the 2D modes. **Powers**: Hint, +1 Bay (+1 Dock), Pick (Tow: any bus out of the car park), Laser (pops through other colours; Depot: Magnet bus). Paid when used; undoing a send refunds its power.
  - Solver: better move order, and a shortcut through the level's made solution, so hints on big Hard levels are quick (and capped at 2.5 s, free if they find nothing).
  - Save key `loopline.v3`: v2's Easy and Medium Depot and Critters progress is kept, with the coins it would have earned; Hard and Orbit start over. Tests: powers, Hard vs Medium win rates, hints off the made path, e2e for coins, powers and paid undo.

**Decided**
- Hard's difficulty is measured with stand-in players, not random taps: random tapping never noticed that the obvious move always worked.
- Undo costs coins on Hard only. Easy and Medium keep free undo.
- Powers follow docs/ECONOMY.md (priced in levels of the tier, paid when used, never bought with money).

**Next**
- Playtest Loopline on the phone and tune `params()`: is Hard hard now, and are the powers worth their price?
- Orbit on a real phone with 10,000–16,000 blocks: frame rate, time to make a level, battery. Is it clear which side shows which colours?

## 2026-11-20

**Done**
- **Unscrew looks more polished** (issue U-3), after feedback with screenshots of a commercial screw game:
  - Lighting: a studio environment built in code gives soft light from every side and reflections (`studioScene()` and `LOOK` in `games/unscrew/game.js`). Parts are a bit glossier and rounder. Every model benefits; the effect is modest.
  - A new **pastel bedroom** replaces the old one: lockers with pearls, pleated curtains, a desk with a bunny-eared computer, a bed with a quilted duvet and gingham pillow, a nightstand lamp, a dresser under a poster, a bookcase with a piggy bank, a cat in its basket on a round rug, a suitcase, a plant and a pipe outside. Props snap to the wall panels. It keeps 96–98% of its parts (the old one 70–81%, see U-2).
  - New look helpers in `games/unscrew/models/kit.js` (`reskin`, `deco`, `puffGeo`, `quiltGeo`, `pleatGeo`, `beads`, `boxSet`, `canvasTex`): a part keeps a plain box or cylinder for its screws, so its look can be anything. Documented in [docs/UNSCREW-MODELS.md](docs/UNSCREW-MODELS.md).

**Decided**
- No filmic (ACES) tone mapping: it made the colours grey.
- Unscrew stays procedural for now. **Blender** for a few hero props (the cat, plush toys) is an option, not a decision: the pros, the cons and a suggested test are in U-3.

**Next**
- Bedroom variants: more themes and a random prop per spot, so every bedroom looks different (U-3).
- Decide on Blender after a one-prop test (U-3).

## 2026-11-18

**Done**
- **Starflip** (working title), a new game: space pinball with **missions that say exactly what to shoot**, and **bonus tables** to score fast. In the release builds and on the hub (not experimental). See [docs/STARFLIP.md](docs/STARFLIP.md).
  - The launch pad starts one of six missions (Liftoff, Asteroid Storm, Satellite Repair, Comet Chase, Black Hole Survey, First Contact). A banner above the table always says the current step ("Shoot the LEFT ORBIT", "Hit the BUMPERS 4/8") with the clock, and a gold arrow blinks at the shot.
  - A finished mission opens the wormhole to one of three 30-second bonus tables (Asteroid Belt, Gravity Well, UFO Attack), where losing the ball costs nothing. Reached bonus tables can be played on their own from the start screen. All six missions bring the Mothership, a 3-ball multiball with jackpots.
  - Plain 2D canvas with its own physics (`src/physics.js`, fixed 600 Hz, flippers move the ball with their real surface speed). Skill shot by plunger strength, lane change, multiplier, ball save, synthesised sound.
  - `npm run test:starflip` (rules and physics in Node, including whole autoplayed games where no ball may leave the table) and `tests/starflip/e2e.mjs` (real touches in a phone browser), both in `npm test`. `npm run starflip:sim` plays whole games for tuning.

**Decided**
- A mission carries over to the next ball; only its clock can fail it. Losing a ball shouldn't also wipe the work put into a mission.

**Next**
- Playtest Starflip on the phone: speed, mission length, how easy the wormhole is (questions in [docs/STARFLIP.md](docs/STARFLIP.md#open-questions)).

## 2026-11-16

**Done**
- **Inkfield** (working title), a new prototype: a territory game in the "draw a loop, claim the land" genre, against computer players, fully offline. Its own look: ink on paper, ink-blob heads with eyes. Leave your land, draw a trail, get home to claim everything inside; cross a trail and that player is out; win as the last one left. Three difficulties (5, 8 or 11 opponents). In the release builds (hub card marked "Prototype"), so it can be played on the phone. See [docs/INKFIELD.md](docs/INKFIELD.md).
  - Rules in `src/sim.js` on a 220 × 220 grid, capture by flood fill; bots in `src/bots.js` find their way home around their own trail (a breadth-first distance map plus short look-ahead with the real turning circle), which brought bots crashing into themselves down from about 60% of outs to about 20%.
  - The land is drawn smooth: a shader rounds the grid into a picture (only where it changed), and every frame cuts it crisply and adds a darker side for a bit of height.
  - `npm run test:inkfield`: rules and bot sanity tests; `npm run inkfield:sim` plays bots-only matches for tuning.
- Graphite, Star Battle: **hints now explain why the star goes there**, so you learn the technique instead of just getting a star. A small solver in `levels/stars.js` looks for the easiest star to see, the way a person would: the only free cell left in a row, column or region; crossing out cells that touch a star; a region squeezed into one row ("confined"); a star that would leave a region without room ("squeeze"); N regions inside N rows ("counting"); and as a last resort "try it and see". It prefers one easy step over two, and two easy steps over a hard one. The reasoning shows in a card below the board, one page per step: the units it talks about light up, the dots that step adds blink, and the hint places those dots for you. English and Dutch. `tests/puzzles.mjs` now solves every test puzzle with hints alone and fails if a hint ever points at a wrong star or dot.

**Noticed**
- Coin Dozer's browser test (`tests/coin-dozer/e2e.mjs`) has 4 failing checks (AC15, the collection, AC21, AC25): an overlay intercepts the clicks. They fail on a clean checkout too, so they're not from today's changes.

## 2026-11-14

**Done**
- Graphite, Star Battle: **Auto-dots now also dot the star's whole row and column**, not only the cells around it (existing stars and dots are left alone, and one undo removes the star with its dots). The setting note and rules text say so, in English and Dutch.

## 2026-11-13

**Done**
- Crystal Reels, **more to do besides spinning**: live challenges (and bet quests) from a strip above the reels, level chests every 5 levels, a lucky wheel for every finished daily mission, free-spins vouchers, six reel frames to collect, six gems per machine, a weekly chain of three goals, and an opt-in double-or-collect after small wins. Autoplay asks first while a challenge runs. None of it touches the odds, and nothing punishes a player who ignores it. The proposed active-play bonus was left out: paying more for tapping than for autoplay is adaptive odds (FAIR-03).
- Crystal Reels: **levels are per machine and never end**. XP, level and bet unlocks belong to each machine; Neon Tumble opens at Crystal Fortune level 4. Past level 30 a level earns a **rank** (title and badge colour: Rookie … Legend, then Legend II, III, …) instead of coins, and coin rewards stop growing at level 30. The lobby tiles and the profile show each machine's level, rank and XP. Old saves keep what they had (played machines start at the old total).
- Crystal Reels, after a player who made 400k at the start and then lost steadily to level 30 (a 89.6% return): the payout was fine (96% RTP at every bet), but the bets grow over 100-fold with the level while rewards stayed flat, and Max bet picked the highest bet the balance could pay. Now **rewards grow with the level** (×8.25 at level 30), **Max bet stays within 2% of the balance**, a **large bet is flagged** and a **session loss of 50%** gives a warning, and the **RTP target is 97.5%** (small pays raised on both machines; 10 million spins: 97.3% and 97.5%).
- **Autoplay can be unlimited (∞)**, with an optional loss limit, and the session reminder still interrupts it.
- **Settings → Export profile** shows the profile as JSON with a Copy button.
- On phones: **dialogs scroll** (the rules, settings, profile and autoplay dialogs were taller than the screen and could not be reached), the **controls fit** (Turbo ran off the right edge; now a stepper and Max bet / Turbo / Auto in three equal columns beside the spin button), and the **reels use the spare height** (cells up to 1.5× taller than wide, bigger jackpot panels and win amount on taller screens).
- The folder `games/slots` is now **`games/crystal-reels`** (the save key, test folder and npm script names are unchanged, so saved progress survives).

**Decided**
- Loss limits are a warning and an option, never a lock: nothing stops a player who chooses to keep playing with play money.

**Next**
- Look at the feel of the taller reels on a real phone.

## 2026-11-07

**Done**
- New game: **Coin Dozer**, a coin pusher built from its specification ([docs/COIN-DOZER.md](docs/COIN-DOZER.md)), all seven build steps. Real rigid-body physics with [Rapier](https://rapier.rs) (vendored in `shared/vendor/rapier/`, like three.js): coins as rounded cylinders that stack, slide and tip, a kinematic pusher on a 2.4 s cycle, sleeping bodies, a fixed 60 Hz step and a seeded board. Gold and lucky coins, four gem cuts and 32 figures over four machine themes (Classic, Space, Candy, Ocean), coin showers, fever, jackpots and the wide shelf, anti-stall that looks like normal physics, a lifeline so the bank never stays empty, credits, milestones, a Workshop and a collection. Instanced coins in three.js r128, synthesised sound limited to 12 voices, haptics, settings, saving of the whole board, offline install. English and Dutch. On the hub as a new card; the hub's version is now **v0.3**.
- Tests for the acceptance criteria, in `npm test`: `tests/coin-dozer/rules.test.mjs` (31 tests on the real physics), `sim.test.mjs` (the cascade rate over 200 advances) and `e2e.mjs` (a phone browser: start, aim, drop, buttons, Workshop, collection, settings, reload, corrupt save, landscape, offline). The 10,000-cycle stability run is a separate CI job. `npm run coin-dozer:sim` prints the cascade rate and payout.
- Tuning with the simulation found a loop: a big cascade starts a coin shower, whose coins start another big cascade. A cascade-triggered shower now waits 40 s after the last one.
- Coin Dozer, after feedback that it looked plain: a **new look** and **two machines**. Physically based metal lit by a reflected arcade hall; gold coins with a raised rim, a struck crown, beads and a reeded edge (the 5-coin is silver with blue enamel); brushed steel, a lacquered cabinet, a neon back panel per theme, chasing bulbs, LED counters and arcade push buttons. The new **pin wall** machine (the default) drops your coin through one of three slots and down a wall of brass pins, so where it lands is up to chance; the **free drop** is the old way, aimed by you. Each machine keeps its own board, and your bank comes along when you switch. Coin Dozer also got the arcade's back button and menu drawer (H-1), which it was missing. New tests for the pin wall; the simulation runs both machines.
- Coin Dozer, after feedback that the view was hard to watch and clicks didn't respond: a **new view**, like standing at a real pusher. A wide lens low and close to the front edge, so the shelf runs away from you in perspective with big coins in front and the pin wall facing you at the top, under a new lit marquee. Where coins go is now visible: a gold light along the front edge (won) and open gutters with a red light in front of the side rails (lost); the shelf no longer looks half a coin longer than it is. **A press drops a coin at once**, anywhere on the board and with a mouse (before, the coin waited for the release, and presses on the top half, where the pin wall's slots are, did nothing). The Workshop and collection open at once: their pictures are drawn by the game's renderer and fill in after the screen opens, instead of a second renderer freezing the first screen.

**Decided**
- Coin Dozer follows the arcade where the spec and the codebase differ (listed in docs/COIN-DOZER.md): English and Dutch, every button in the bottom bar (settings moved to the pause card), credits per game. A theme's 12 collectibles are its 4 gems and 8 figures.

**Next**
- The feel gate on a real phone, and the performance numbers that need one (see TODO).

## 2026-11-06

**Done**
- New game: **Wallbreaker**, a brick breaker built from the game plan and acceptance criteria ([docs/WALLBREAKER.md](docs/WALLBREAKER.md)), all six build slices at once: one engine (fixed 120 Hz, swept-circle collision so nothing tunnels) under seven modes (Classic, Zen, Descent, Run, Daily, Puzzle, Time Attack); level 1 fixed and every other level generated from a seed, checked for reachability and at most 15% steel; bosses every 10th level; ten brick types; 16 good capsules and 6 risky ones you catch or dodge; credits, boosts, a Workshop and 24 cosmetics; save export and import; settings for colour-blind colours, reduced motion, left-handed layout, haptics, auto-launch, aim assist and sensitivity; synthesised sound packs; offline install with a service worker. English and Dutch. On the hub as the seventh card, and the hub's version is now **v0.2**.
- 30 Puzzle walls, each proven solvable by a solver that plays them with the real engine (`npm run wallbreaker:puzzles`); 8 Time Attack walls.
- Tests for the acceptance criteria: `tests/wallbreaker/rules.test.mjs` (38 tests in Node) and `tests/wallbreaker/e2e.mjs` (a phone browser: every mode starts, relative drag, boosts, quitting, settings, offline), both in `npm test`. `npm run wallbreaker:sim` lets an autopilot play Classic and prints pay per level.
- An autopilot playing 150 levels found three ways a level could drag on forever; each got a small fix in the config: a ball that touches nothing useful for 10 s gets a small turn, a ball takes a portal at most twice per paddle hit, and with 3 bricks or fewer left for 15 s the ball leans toward them. Steel is never placed next to other steel, so it can't seal bricks off.
- [PRIVACY.md](PRIVACY.md) now names every game in the app, Graphite and Wallbreaker included.
- One way around every game (**H-1**, from player feedback: there was no way back to the main menu). Every game now has a **back button top left** (level → the game's menu → the arcade, and the Android back button does the same) and a **☰ menu top right**: a drawer from the right, like the hub's, with that game's options and always "Back to arcade". The plumbing is shared (`shared/js/gamenav.js`, `shared/css/gamenav.css`); the look is each game's own, through `--gn-*` variables. Settings and crowded top-bar buttons moved into the drawers, and the pause dialogs of Unscrew, Camper Crew and Wallbreaker became the drawer. The smoke test checks every game has both buttons. This also closes release issue 1 (no way back to the hub on iPhone).
- Every game's own menu now reads the same way (**H-2**): back top left, the balance and ☰ top right; then the daily, the variants side by side, the difficulties as tabs, a card with where you are and one big Play, and a grid of every level with its stars (the next one ringed, later ones locked). Shared parts in `shared/js/gamelobby.js` and `shared/css/gamelobby.css`, styled by each game through the same `--gn-*` variables as the drawer. Moved onto it: **Wallbreaker** (the mode cards became tabs and the per-mode screens one lobby; Classic, Zen, Descent and Puzzle got a level grid, Zen and Descent no longer forget later levels when you replay an earlier one, and the last mode is remembered), **Jade Pavilion** (the level stepper became a grid), **Nuts & Bolts** (the number box became a grid, and the game now opens on the workshop with the puzzle you were on behind it), **Unscrew** (2D/3D, difficulty, your run, and once you have progress the stars per level) and **Camper Crew** (the road picker became a grid of roads). Outbound, Graphite and Crystal Reels already had this layout; Outbound's points moved next to ☰ like everyone's balance.
- Fixed along the way: Jade's menu was 40 px wider than a phone screen (its padding came on top of `width: 100%`).
- Nuts & Bolts got a new level type from a player's idea (**N-1**): **Keyed bolts**, bolts with a coloured base and tag that only take nuts of their own colour. It replaces the second Mixed level in the cycle (levels 4, 9, 14, …) and joins the daily rotation; the solver and hints know the rule, and every other level is unchanged.
- New [docs/ISSUES.md](docs/ISSUES.md): issues and player feedback per game, with IDs (`U-1`, `J-1`, …). First issue: **U-1**, players find Unscrew's 3D models too few and too alike.
- Unscrew got two new 3D models in two new categories: a **villa** (two floors, flat roofs, a glass balustrade, solar panels, a pool with a screwed-on rim) and a **giraffe** (the first animal: spots that hide screws, a leaning neck with a mane, an acacia tree). Eight models now.
- New [docs/UNSCREW-MODELS.md](docs/UNSCREW-MODELS.md): the models sorted into nine categories with ideas for each, the rules a model must follow to keep all its parts, and a step-by-step recipe (and a ready prompt) for adding a model, so one model can be handed to an AI agent at a time.
- New `npm run unscrew:models`: generates every model at every difficulty and reports screws per level and the share of parts kept; `--shots` saves screenshots.
- Unscrew's models moved out of `game.js` (893 → 467 lines) into `games/unscrew/models/`: `kit.js` with the building blocks, one file per category, and `order.js`. Every one of 88 sample levels came out identical before and after the move.
- Four more models, filling the empty categories (U-1): a **camper van** (two-tone panels, sliding door, roof box, awning, camping table), a **water tower** (legs and beams, a ladder, a railed platform, a staved tank, a pump house), a **turtle** (a tiered shell of scutes with hexagonal plates on top) and a **Dutch canal house** (a row of one to three houses with stepped gables, hoist beams and sash windows). Twelve models in eight categories, all keeping 98–100% of their parts.
- Six more models (U-1), each built with depth, so taking it apart is a puzzle: a **lighthouse** (a door with a window plate on it, a railed gallery, a glass lamp room, a keeper's house), a **Mars rover** (capped wheels, a body on a chassis, a deck plate with a camera mast, a dish and an arm), a **steam train** (a boiler lying on its side, a cab, a tender and up to two wagons, with the wheels blocking the frames), a **wind turbine** (a hub that hides all three blade roots, a hatch plate with an anemometer), an **arcade cabinet** (coin door, screen bezel, a control deck whose buttons each stand on a screw, a marquee with stars) and a **layer cake** (tiers that each hide the screws of the one below, icing dollops, candles). The cake opens a ninth category, everyday objects (`models/objects.js`). Eighteen models; the new ones keep 92–100% of their parts.
- Six more Unscrew models (U-1), each a chain of covers rather than a pile: a **burger** (a paper wrapper over the bun's screws, a ring of onion dots, sesame seeds over the top bun's screws, fries and a cup), a **pagoda** (roof slabs whose screws all hide under the next floor, tile plates and lanterns on the rim), a **harbour crane with containers** (stacks that come apart top-down, legs and beams whose only screws hide under plates and parts above them), a **fire engine** (roller shutters with handle plates, a ladder over a rack plate, a light bar), a **robot dog** (legs as stacks of parts, hip caps, a battery plate, a visor and a sensor module) and a **kitchen** (units as wide as two wall panels, a pan with a lid on a hob, a fridge). Twenty-four models in nine categories; the new ones keep 95-100% of their parts.
- Three more rules for the model recipe: a cover's screw needs 0.42 of free space towards screws pointing another way (also those of the part above it), two top screws 0.4 apart on one part cost one of them, and anything floating just over a top screw blocks it.
- `cladCyl` takes a `keep` filter (for a cylinder lying on its side), and the model rules gained four lessons from these six: corner posts crowd narrow walls, panel rows need 0.52, keep wheels 0.14 clear of panels, and a cover's own screw must not crowd the anchor it hides. A new "Depth" section in [docs/UNSCREW-MODELS.md](docs/UNSCREW-MODELS.md) lists the ways to make a model a puzzle.
- New `tests/unscrew.mjs` (part of `npm test`): every model file is loaded, every model is in the order list and named in both languages, and the order list only grows at the end.
- New **model inspector** for Unscrew, development only (`games/unscrew/index.html?models` in `npm run dev`): any model at any difficulty, level and variant, with its dropped parts as red ghosts, unused slots, x-ray, an explode slider, tap-a-part to see what holds it, step-by-step taking apart, and "play this level". `npm run build` strips it, like the slots debug menu. See [docs/UNSCREW-MODELS.md](docs/UNSCREW-MODELS.md#the-inspector).
- The build's debug-block strip now handles CRLF line endings, so `npm run build` works on a Windows checkout again.
- The hub got a **menu** (the ☰ button top right) that slides in from the right with the language picker, **Our mission** (the promise from [MISSION.md](MISSION.md), short and in both languages) and **What's new** (a change log per version) and a **Source code** link to [the GitHub repo](https://github.com/Pakspul/GameDev), with the version (**v0.1**) quietly at the bottom. New releases go at the top of `CHANGES` in [index.html](index.html), with `version` in `package.json` raised to match.

**Decided**
- Wallbreaker keeps its own economy (fixed prices, boosts bought ahead, 3-star replays pay 50%) instead of the arcade's "levels of the tier" rules, because it has no help to buy and no tiers. Explained in [docs/ECONOMY.md](docs/ECONOMY.md) and [docs/WALLBREAKER.md](docs/WALLBREAKER.md).
- Wallbreaker is on the hub and in production builds, not behind the experimental flag, so it can be tried on a phone from the website. Its feel and pacing gates are still open (see TODO).
- Navigation is the same in every game, the style is not: back top left, menu top right, a drawer from the right. New games use `GameNav` from the start.
- A game's own menu is laid out the same way everywhere too (`GameLobby`): daily, variants, difficulties, Play, levels with stars, in that order, with the balance as the way into the shop. A game leaves out what it doesn't have. Games with runs (Unscrew, Wallbreaker's Run, Classic's checkpoints) show the grid but only let you start where the rules allow.
- Adding models reshuffles which object each 3D level number shows. Saves hold no objects, so the save key stays `unscrew.v2`.
- Grow the models one category at a time; vehicles and industry first, as they are still empty.
- The level order of the models is written down in one list (`MODEL_ORDER` in `models/order.js`), apart from the files, so moving a model between files or reordering script tags never changes a level. New models go at the end.

**Next**
- Wallbreaker's feel gate on a real phone, then the pacing playtest.
- Issue **U-2**: the report shows the older models silently drop 5–45% of their parts, some of them visibly (a gap in the cottage's wall). Fix model by model.
- U-1 step 3: with twenty-four models, make the level picker avoid two models of one category in a row.
- More models from the catalogue.
- Crystal Reels' end-to-end test fails "the pick feature screen appeared" on this machine, also on the commits before today's navigation work; find out why.
- Move Outbound's and Graphite's own lobby code onto `GameLobby` when they're next touched (they already look the part).
- `npm test` on Node 20 (this machine) stops at two steps that need Node 22: `tests/puzzles.mjs` (`require()` of an ES module) and `node --test` with a glob. Use Node 22 as `package.json` asks.

## 2026-11-04 (slots)

**Done**
- Built **Crystal Reels**, a full slot game from the acceptance criteria document ([docs/SLOTS.md](docs/SLOTS.md)): two machines (Crystal Fortune: 20 lines, free spins with sticky wilds, Hold & Spin, four jackpots; Neon Tumble: 243 ways, cascades, expanding wild, free spins with a choice of three, a pick bonus), a lobby with levels, daily missions, a free coin bonus, stats and achievements, English and Dutch.
- One engine for everything: the outcome is decided before the reels move, features are planned in full when they start, and the same `Session` code drives the game, the maths simulator and session replay. All odds live in one config per machine, validated at build time.
- A maths simulator (`npm run slots:sim`) and a tuning pass: both machines land on 96.0% RTP over 10 million spins (within ±0.5 points), with a hit frequency of about 31% and free spins every 160-180 spins.
- Tests: 87 unit tests (every paytable entry, edge cases, fairness source scans, saves, replay), an end-to-end run in a phone-sized browser, and the existing smoke test now covers the new game.

**Decided**
- Plain web technology without a bundler, like the rest of the arcade. No monetization, no cloud save, no analytics, no social features.
- The refill after running out of coins has **no waiting time** (the specification allows a 10 minute default; the project mission rules out timers that stop you playing). One number in `data/game.json` changes it.
- The volatility classes are low < 4, medium < 12, high otherwise (standard deviation of a round's return in bets).

**Next**
- Play it on a real phone: frame rate, input latency, how the music and haptics feel (not measurable in a headless test).
- Art pass: the symbols are drawn in code and are meant to be restyled.

## 2026-11-04

**Done**
- Wrote a release guide ([docs/RELEASE.md](docs/RELEASE.md)): one table per platform with every step, who can do it (you, Claude, testers, the store), its state and a remark, followed by the details per step.
- Listed the issues found along the way under **Release issues** in [TODO.md](TODO.md): four games without a way back to the hub, Outbound's direct `navigator.vibrate`, progress only in `localStorage`, and an out-of-date privacy policy.

**Decided**
- **Android first.** The iPhone release is on hold: it needs a Mac and US$99 per year. Its code fixes (release issues 1–3) are free and help Android too.

**Next**
- Create the Google Play account and find 12 testers; both take time.
- Choose the app ID, then let Claude add Capacitor.

## 2026-11-03

**Done**
- Wrote a game backlog ([docs/BACKLOG.md](docs/BACKLOG.md)): ten puzzle games, and three concepts for a chaotic single-player action game.
- Built a grey-box prototype of **Camper Crew**, the chosen action concept. You're the only crew on a self-driving camper: take the wheel in bends, refuel, cook for the passenger, put out fires, patch leaks and re-stow luggage, then reach camp before sunset. Roads are generated from a seed. Touch, keyboard and gamepad all work.
- Added the first work-in-progress versions of four games, each as a single HTML file: **Jade Pavilion** (mahjong), **Nuts & Bolts** (nut sorting), **Outbound** (arrow puzzle) and **Unscrew** (3D take-apart, in Dutch).
- Restructured the repository for a mobile app:
  - every game in its own folder under `games/`, split into HTML, CSS and JS (code unchanged)
  - three.js and all fonts now ship with the games, so they work fully offline
  - `shared/` for what all games use: three.js, a small platform layer for the Android back button and vibration, the icon
- Added a hub start screen (`index.html`) linking all four games, each card in its game's own style.
- Tooling: `npm run dev` (also prints an address to play on the phone over Wi-Fi), `npm run build`, and `npm test` (automatic check of every game at phone size, including "no internet requests").
- GitHub: tests run on every push; a workflow can publish the browser version to GitHub Pages.
- Wrote the [mission](MISSION.md), [privacy policy](PRIVACY.md), [Android guide](docs/ANDROID.md), [architecture notes](docs/ARCHITECTURE.md), [roadmap](docs/ROADMAP.md), [naming notes](docs/NAMING.md), the [to-do list](TODO.md) and this history file.

- Added a fifth game, **Graphite**: four pencil-and-paper logic puzzles in one, Sudoku, Takuzu (binary puzzle), Star Battle and Calcudoku. Four tiers each, endless seeded levels, four daily puzzles with a calm streak, notes, undo, hints that explain the next logical step, rule-clash marking, light/dark theme. Every puzzle is checked to have exactly one solution; Sudoku and Takuzu puzzles never need guessing.
- `npm test` now also checks the puzzle generators (`tests/puzzles.mjs`): unique solutions, and the same levels every time.
- Every game and the hub now come in **English and Dutch**. Pick the language on the hub (or in Graphite's Settings); English is the default. Unscrew, Dutch until now, is in English too. All text lives in one `strings.js` per game, on top of a small shared `shared/js/i18n.js`. `npm test` opens every page in both languages and fails on a missing translation.

**Decided**
- One app containing all games first; separate apps per game remain possible later (`npm run build -- --game <name>`).
- Package the app with Capacitor (Android first, iOS later).
- Keep three.js at r128 for the existing four games.
- "Honest Arcade" is a working title. The real name comes later ([docs/NAMING.md](docs/NAMING.md)).
- Every game in English and Dutch, English by default, one language choice for the whole app. More languages can be added the same way ([architecture notes](docs/ARCHITECTURE.md#5-languages)).
- The logic puzzles use their generic names (Calcudoku, not KenKen; Star Battle, not Queens; Takuzu, not Tango) to stay clear of trademarks. Murdoku-style whodunit puzzles stay on the idea list as a later, more original project.

**Next**
- Merge into `main`, turn on GitHub Pages, play everything on the phone.
- See [TODO.md](TODO.md).
