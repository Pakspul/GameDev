// Unscrew's 3D models: made in Blender and loaded as glTF (.glb) files. The view is called 'real' in the code and in saves
// (it began as "realism", next to 3D models built in code; they are all gone).
// How to make one: docs/UNSCREW-BLENDER.md; the Blender side is in blender/unscrew/.
// What a .glb must look like (blender/unscrew/unscrew_kit.py says the same from Blender's side):
//   - every top-level object is a part: one mesh with one material; custom property static=1 for the ground
//   - its children: empties named "screw…" are screw slots (their arrow, local +Z in Blender, points out; force=1
//     makes an anchor), a mesh named "…_proxy" is its closed collision shape, any other mesh is decoration
//   - minCx on a part, decoration or slot leaves it out below that complexity (cfgFor() in game.js)
//   - material names are palette keys, so a level can recolour them
// A model still changes from level to level: finalize() picks the screws and their colours and proves the level
// solvable, minCx adds detail as the difficulty goes up, and palettes recolour it.
// A model's file loads the first time that model is shown (REAL.load(name)), so nobody downloads a model they don't see.

// Append new models at the end and never reorder: the position decides which model each level shows.
// palettes: one is picked per level; null keeps the colours from Blender.
// screws: the most screws a level has on easy, normal, hard and expert (instead of the difficulty's cap in cfgFor()). Every part
//   keeps at least one screw, so a model with more parts than that has more screws: keep the parts below these numbers.
// view: where the camera starts, {az, pol} in radians (game.js, VIEW0), e.g. side-on for a long model.
// look: its own light and backdrop (LOOKS in game.js): 'space' for ships, 'orbit' high above the earth, 'harbour', 'airport', 'circuit', 'station', 'polder', 'desert', 'valley', 'alps', 'woodland', 'riviera', 'city', 'canal', 'lakeside', 'offshore', 'temple' and 'suburb' for models on a slice of land or sea, 'home' for a room indoors, 'patisserie' for a pastry shop, 'picnic' for a park, 'mars' for the red planet, 'arcade' for a dim games hall, 'funfair' for a fair at dusk. Without it, the studio of the 2D and 3D views.
// Every model may use its bottom: screws may face down.
const REAL_MODELS=[
  {name:'owl',cat:'animals',file:'real/owl.glb',palettes:[null,
    {owl_main:'#efe9df',owl_dark:'#8c8378',owl_light:'#ffffff',owl_face:'#ffffff',owl_eye:'#ffd23f'},
    {owl_main:'#a3aab3',owl_dark:'#5f6873',owl_light:'#e3e7ec',owl_face:'#f2f4f7',owl_eye:'#ff9f1c'},
    {owl_main:'#c4b0e2',owl_dark:'#8a70bb',owl_light:'#f4edfc',owl_face:'#fcf9ff',owl_eye:'#8fd61f',owl_beak:'#ff9d5c'}]},
  // The medieval house: it's bath day at De Ooievaar, once a year. The whole street is queueing with towels, and the knight has been in for three hours.
  // Its palettes repaint the house and the street's towels, and change the season: a golden autumn, blossom in spring, and snow (the queue is no shorter).
  {name:'house',cat:'houses',file:'real/house.glb',screws:[180,204,228,258],view:{az:0.46,pol:1.12},look:'oldtown',palettes:[
    {plaster:'#efc47c',timber:'#4d2e20',timber_b:'#6d4630',roof:'#6f5a50',roof_b:'#877062',roof_c:'#574640',shutter:'#a83a30',leaf:'#e08c34',leaf_b:'#f0b448',leaf_c:'#b9602a',bloom:'#f6c240',stone:'#c3ad8e',stone_b:'#a9926f',cobble:'#b59f84',cobble_b:'#9c866c',cobble_c:'#cab596',street:'#857058',towel:'#d9763a',towel_b:'#7d8f4e',towel_c:'#e9c05a',soil:'#75543f',soil_b:'#604332',soil_c:'#8f6b4e'},
    {plaster:'#fbf3ea',timber:'#5a5f86',timber_b:'#7a80a8',roof:'#3f8f96',roof_b:'#5cabae',roof_c:'#2f7280',shutter:'#d9627f',leaf:'#f4b2c4',leaf_b:'#fbd8e0',leaf_c:'#de8fa8',bloom:'#fff0b8',fruit:'#fff3f0',stone:'#d9d0cc',stone_b:'#bfb6b8',cobble:'#c4bcc0',cobble_b:'#aea6ae',cobble_c:'#d8d0d0',street:'#948c94',towel:'#8f7fd0',towel_b:'#f2a35e',towel_c:'#a6dba0',soil:'#a27a5a',soil_b:'#8a6448',soil_c:'#bb936f'},
    {plaster:'#d9a08a',timber:'#3d2c33',timber_b:'#5a444a',roof:'#eaf1f5',roof_b:'#f8fbfc',roof_c:'#cfdde6',shutter:'#2f5f8f',leaf:'#dbe8ec',leaf_b:'#f6fafb',leaf_c:'#aec6cc',bloom:'#d8403c',stone:'#aeb4bd',stone_b:'#969da8',cobble:'#dfe7ec',cobble_b:'#cbd6de',cobble_c:'#f2f6f8',street:'#a9b6c0',towel:'#c93f4a',towel_b:'#3f7fb8',towel_c:'#f0c060',soil:'#6d5a5c',soil_b:'#58484c',soil_c:'#87716f'},null]},
  // The corvette Kolibrie: the fastest ship in the galaxy, on holiday with a caravan behind it. A hummingbird with a beach on one wing and a
  // campsite on the other; the engine is on holiday too. It floats, screws all round
  {name:'corvette',cat:'space',file:'real/corvette.glb',screws:[189,213,237,261],view:{az:0.5,pol:0.95},look:'milkyway',palettes:[null,
    {hull:'#e8643c',hull_b:'#f58a56',belly:'#fff1d6',throat:'#2b6fb0',feather:'#a83a52',feather_b:'#ffd05a',beak_m:'#4a2c3c',van:'#fff6e4',van_b:'#f2b04a',canvas:'#4fa8a0',tent_b:'#f3f7e6',curtain:'#3f8f9c',tent:'#7a5cb0',turf:'#a8b84a',turf_b:'#8c9c38',saucer_b:'#2f9a8c'},
    {hull:'#6a5bd0',hull_b:'#8b7ee6',belly:'#f1eefc',throat:'#f0a030',feather:'#37357c',feather_b:'#ff7fa8',beak_m:'#2a2850',van:'#fdeef2',van_b:'#f08fae',canvas:'#6cc0d8',tent_b:'#fdf6ff',curtain:'#7a5cc0',tent:'#f0b23c',turf:'#58b08c',turf_b:'#469474',saucer_b:'#d8557a',sand:'#f2c39a',sand_b:'#dc9a78'},
    {hull:'#ebe6da',hull_b:'#9fb4d0',belly:'#b9c6d6',throat:'#e0452f',feather:'#2c4f86',feather_b:'#e0452f',beak_m:'#e0a63c',van:'#f7f3e8',van_b:'#4c7fb4',canvas:'#e0a63c',tent_b:'#fff4d4',curtain:'#2c4f86',tent:'#3f9a62',turf:'#6fa858',turf_b:'#5a9046',saucer_b:'#e08a3c'}]},
  // The alien carrier: a big curved warship with crescent wings; inside a bridge, barracks, an armoury, hangar decks with
  // fighters, skimmers and dropships, and a crystal reactor. Bigger than the corvette, for more detail. It floats, screws all round
  {name:'carrier',cat:'space',file:'real/carrier.glb',screws:[170,200,230,260],view:{az:0.5,pol:0.9},look:'space',palettes:[null,
    {hull:'#d8ccb4',hull_light:'#ece3d0',hull_dark:'#8a7c64',trim:'#c9a14a',frame:'#5c5140',deck:'#6e6452',deck_dark:'#4a4234',glow:'#ff9a3c',light:'#ffd47a',plasma:'#ffb35c',reactor:'#ffd9a0',
      fighter:'#d8ccb4',fighter_b:'#c9a14a',skimmer:'#b9ab90',skimmer_b:'#e6d3a5',dropship:'#a8987a',dropship_b:'#d8ccb4'},
    {hull:'#2f6b55',hull_light:'#4c9677',hull_dark:'#1c3d31',trim:'#cfd86a',frame:'#24372f',deck:'#3a5047',deck_dark:'#25332d',glow:'#c8ff4d',light:'#fff07a',plasma:'#d6ff6b',reactor:'#eaffb0',
      fighter:'#3f8566',fighter_b:'#cfd86a',skimmer:'#2f6b55',skimmer_b:'#8fc7a8',dropship:'#356f59',dropship_b:'#6fae8e'},
    {hull:'#7d2a36',hull_light:'#a8465a',hull_dark:'#41161d',trim:'#e0c3a8',frame:'#3b2226',deck:'#553338',deck_dark:'#341f22',glow:'#4fe3ff',light:'#a6f4ff',plasma:'#6ff0ff',reactor:'#c8f8ff',
      fighter:'#8f3341',fighter_b:'#e0c3a8',skimmer:'#6e2430',skimmer_b:'#d18a8a',dropship:'#7d2a36',dropship_b:'#b8606c'}]},
  // The bedroom: Klaas Vaak's sand put Dad to sleep, so the bed has put out to sea as a pirate ship. Its palettes repaint the walls, the sea, the
  // cardboard of the ship, the duvet, the sails and the hall.
  {name:'room',cat:'rooms',file:'real/room.glb',screws:[150,180,215,245],view:{az:0.5,pol:1.05},look:'bedtime',palettes:[null,
    {wall:'#4f9a94',wall_b:'#62aba4',hall:'#6f6aa6',hall_b:'#807bb6',siding:'#a85a4c',siding_b:'#994f42',seam:'#6f352d',sea:'#3f63b8',sea_b:'#7596dc',duvet:'#f0a63a',duvet_b:'#fff3dc',towel:'#ef6f6a',curtain:'#8c3f6a',chair:'#c9584a',pyjama:'#d96f94',drawer:'#8fc4b4',card:'#d2a878'},
    {wall:'#b27fb8',wall_b:'#c293c6',hall:'#4f8f86',hall_b:'#63a096',siding:'#d8a24a',siding_b:'#c9923c',seam:'#8f6424',sea:'#2f9a8c',sea_b:'#6cc4b2',duvet:'#4a78c4',duvet_b:'#eef2fb',towel:'#f27f4f',curtain:'#4a3f86',chair:'#4a78a8',pyjama:'#f0b03f',drawer:'#9a8ad0',floor:'#c99a6e',floor_b:'#bb8c60',floor_c:'#d6a97e'},
    {wall:'#e08a62',wall_b:'#ea9d76',hall:'#5a83b4',hall_b:'#6d94c2',siding:'#5f8a5c',siding_b:'#547c52',seam:'#36573a',sea:'#4657a8',sea_b:'#7a8ad2',duvet:'#3f9a7c',duvet_b:'#f6f1dc',towel:'#f5c542',curtain:'#3f6f8c',chair:'#8a5a9c',pyjama:'#5f8fd0',drawer:'#e8b04f',grass:'#6a7f4a',grass_b:'#7f945a'}]},
  // The arcade cabinet of the 3D view, remade twice: a game costs one coin, so the characters of Nova Run have left the screen for a tea break. Its
  // palettes repaint the cabinet, the marquee, the carpet, the stool, the floorboards and the soil
  {name:'arcade',cat:'machines',file:'real/arcade.glb',screws:[165,192,225,258],view:{az:-0.45,pol:1.12},look:'arcade',palettes:[null,
    {side:'#c9333f',molding:'#fff1d6',art_a:'#ffb03c',art_c:'#27357d',art_d:'#4a1330',marquee:'#2f55d8',vinyl:'#2f7fd8',carpet:'#25365f',boards:'#a07c50',boards_b:'#8a6940',soil:'#5f5348',soil_b:'#4e443a',soil_c:'#726457'},
    {side:'#12958a',molding:'#ff8d4c',art_a:'#ffd15a',art_b:'#fff1c4',art_c:'#ff7a59',art_d:'#0b4750',marquee:'#8a3fd0',vinyl:'#ff8d4c',carpet:'#3f2c6c',boards:'#b07a56',boards_b:'#986545',soil:'#46507a',soil_b:'#394266',soil_c:'#57628e'},
    {side:'#7c3cc4',molding:'#56e0cf',art_a:'#ff6fb0',art_b:'#ffd15a',art_c:'#36b8e0',art_d:'#33145e',marquee:'#e2378f',vinyl:'#37b9dc',carpet:'#1e3564',boards:'#8a6f94',boards_b:'#765d80',soil:'#6c4358',soil_b:'#593549',soil_c:'#80566c'}]},
  // The space shuttle, instead of the 3D view's rocket: the whole launch stack in flight. Two astronauts in the cabin, a telescope
  // and a robot arm under the payload doors, fuel tanks under the foam. It flies, so it has screws all round, underneath too
  {name:'shuttle',cat:'space',file:'real/shuttle.glb',screws:[140,170,200,230],view:{az:0.6,pol:1.2},look:'orbit',palettes:[null,
    {tank:'#e9e4d8',tank_b:'#d3ccbc',accent:'#0f8a8a',accent_b:'#f08a24',booster:'#f4f2ec',tank_in:'#9fc3c9'},
    {tank:'#a8452f',tank_b:'#8d3524',accent:'#f0a51f',accent_b:'#7d2f8f',white:'#f6ecd9',blanket:'#e8dcc4',tile_w:'#e3d5ba',booster:'#f6ecd9',booster_b:'#d9c7a4'},
    {tank:'#3f5f94',tank_b:'#314c7a',accent:'#e2378f',accent_b:'#2fb7c9',white:'#e6ebf2',blanket:'#cfd8e4',booster:'#e6ebf2',booster_b:'#a9b7ca',tank_in:'#d8c79a'}]},
  // The harbour crane, instead of the 3D view's: it unloads a small ship. Winches in the machinery house, a captain in the wheelhouse,
  // containers under the hatches, rubber ducks on the lorry. Quay, water and sea bed come apart too: screws all round, underneath too
  {name:'harbourcrane',cat:'industry',file:'real/harbourcrane.glb',screws:[140,175,210,240],view:{az:0.62,pol:1.18},look:'harbour',palettes:[null,
    {crane:'#2b6cb0',crane_b:'#22568d',hull:'#b8372f',boot:'#2f3a4a',truck:'#e08a2c',hatch:'#4f8f86',funnel:'#f4efe2',sea:'#2c8a86',sea_b:'#62bdb0'},
    {crane:'#f0b02e',crane_b:'#cf9220',hull:'#1f6b57',boot:'#8d3a34',yellow:'#e2574a',truck:'#c8433a',house:'#eef0ee',house_b:'#bfc6c8',hatch:'#b9674a',funnel:'#e2574a'},
    {crane:'#2f9a8a',crane_b:'#247a6e',hull:'#4a3f78',boot:'#b4483f',truck:'#f0b02e',hatch:'#d9a13f',funnel:'#ef7f62',sea:'#3a7fb0',sea_b:'#74b2d8'}]},
  // The windmill, instead of the 3D view's: a Dutch corn mill on a slice of polder. Behind the thatch and the bricks are its wheels and
  // millstones, the miller and a cat, and an owl in the attic. Grass, ditch and clay come apart too: screws all round, underneath too
  {name:'mill',cat:'landmarks',file:'real/mill.glb',screws:[140,175,210,240],view:{az:0.55,pol:1.2},look:'polder',palettes:[null,
    {brick:'#c9a06a',brick_b:'#a9804f',brick_c:'#dcb984',thatch:'#6f6a5c',thatch_cap:'#5c574b',ridge:'#474238',paint:'#b7372f',paint_b:'#2f6b4f',cloth:'#a5472f',cloth_b:'#7d3322',boat:'#2f6b4f',tulip_a:'#f28a2b',tulip_b:'#e2413f',tulip_c:'#f4efe2'},
    {brick:'#8f4a3c',brick_b:'#743a30',brick_c:'#a8604a',thatch:'#b59a63',thatch_cap:'#a1864f',paint:'#2f5f9a',paint_b:'#2f5f9a',cloth:'#f7f3e8',boat:'#b7372f',tulip_a:'#8a4fb0',tulip_b:'#f4efe2',tulip_c:'#e2413f',smock:'#b7372f'},
    {brick:'#b5b0a6',brick_b:'#97928a',brick_c:'#cbc6bb',mortar:'#8d8980',thatch:'#8a7a5a',paint:'#3d3f46',paint_b:'#d98b2b',cloth:'#d9a441',cloth_b:'#b07f2c',grass:'#a5a552',grass_b:'#8a8a3e',leaf:'#d9a441',leaf_b:'#c07a35',tulip_a:'#f6c531',tulip_b:'#e2413f',tulip_c:'#f6c531'}]},
  // The water tower, instead of the 3D view's: a wooden tank on steel legs beside a desert railway. Somebody is swimming in it, the pump
  // house has an engine, and the water main lies under the sand. Sand, clay and rock come apart too: screws all round, underneath too
  {name:'watertower',cat:'industry',file:'real/watertower.glb',screws:[140,175,210,240],view:{az:0.55,pol:1.2},look:'desert',palettes:[null,
    {steel:'#4f7f86',steel_b:'#3d666d',stave:'#c08a55',shingle:'#a5563f',shingle_b:'#bd6c50',shingle_c:'#84412f',sign:'#a5382f',trim:'#a5382f',house:'#f0e6cf',cart:'#f2efe4',coat:'#7d2f2b',saddle:'#2f6f8f'},
    {steel:'#5a5f69',steel_b:'#454a53',stave:'#e6dcc3',stave_b:'#b9ab8d',hoop:'#8a3a30',shingle:'#5f7f78',shingle_b:'#76968d',shingle_c:'#4b6761',sign:'#2b2d33',trim:'#4f7a5a',house:'#c9b48a',cart:'#d9562f',horse:'#c9a77c',mane:'#6b4a34'},
    {steel:'#c9942f',steel_b:'#a67722',stave:'#8a5a44',stave_b:'#6b4333',shingle:'#4a5568',shingle_b:'#5d6980',shingle_c:'#3a4354',sign:'#5b3b78',trim:'#5b3b78',sand:'#e8a77a',clay:'#a4553f',cart:'#f1ede2',horse:'#4a3a34',mane:'#1f1a18',saddle:'#d9a441'}]},
  // The castle, instead of the 3D view's: Drakenstein on its crag in a moat. A furnished keep with a ghost in the attic, the king and queen at
  // table, a prisoner, a wizard, and a dragon asleep on its gold under the courtyard. It floats: screws all round, underneath too
  {name:'castle',cat:'landmarks',file:'real/castle.glb',screws:[145,175,210,240],view:{az:0.5,pol:1.12},look:'valley',palettes:[null,
    {stone:'#dcc08c',stone_b:'#c8a670',trim:'#f3e6c8',mortar:'#b39a6f',roof:'#b5533c',roof_b:'#c96a4e',roof_c:'#96402e',banner:'#2f5f9a',rock:'#b09a78',rock_b:'#c4b08e',royal:'#2f5f9a',saddle:'#2f5f9a',dragon:'#b8432f',dragon_b:'#f0b552',wing:'#8d2f26'},
    {stone:'#d9d5cc',stone_b:'#c2beb6',trim:'#f6f4ee',mortar:'#aba79e',roof:'#4f9a86',roof_b:'#66b09b',roof_c:'#3c7d6c',banner:'#d98b2b',banner_b:'#fbf8ef',plaster:'#f2e3c4',timber:'#6b4632',dragon:'#4a78b8',dragon_b:'#dfe6ee',wing:'#355a91',saddle:'#2f7f6b'},
    {stone:'#9a93a0',stone_b:'#837c8c',trim:'#cbc4cd',mortar:'#746e7c',roof:'#6a3f78',roof_b:'#7f5290',roof_c:'#532f60',banner:'#2f8a72',banner_b:'#e8d9a0',rock:'#77727c',rock_b:'#8d8892',grass:'#a5a04f',grass_b:'#8a803c',leaf:'#d98f3a',leaf_b:'#e8b04a',ivy:'#a8452f',dragon:'#7a4aa8',dragon_b:'#e8b84a',wing:'#5b3585'}]},
  // The steam train, instead of the 3D view's: the Edelweiss with its tender and a first-class carriage on a viaduct in the Alps. Fire tubes in the
  // boiler, a burning firebox, travellers in the carriage and a bear asleep under the line. It floats: screws all round, underneath too
  {name:'steamtrain',cat:'vehicles',file:'real/steamtrain.glb',screws:[145,175,210,240],view:{az:0.5,pol:1.2},look:'alps',palettes:[null,
    {livery:'#1f5fa8',livery_b:'#174679',coach:'#1f5fa8',coach_b:'#f6ecd2',wheel:'#d8433a',frame:'#b5352d',velvet:'#c58a2f',smoke:'#2b2f38',dress:'#c9493f',signal:'#e23b30'},
    {livery:'#a62f35',livery_b:'#7a2027',coach:'#7d2430',coach_b:'#f0dcb4',wheel:'#33363d',frame:'#33363d',velvet:'#2f6b5f',smoke:'#2a2b30',roof:'#8f9aa3',roof_b:'#737e88',fir:'#4f7f4a',fir_b:'#6a9a5a'},
    {livery:'#33363d',livery_b:'#24262b',coach:'#5b3f86',coach_b:'#e9e2f0',wheel:'#d98b2b',frame:'#b56d1f',lining:'#f0c04e',velvet:'#3f7f9a',smoke:'#23252a',grass:'#b5a552',grass_b:'#96853c',fir:'#4a7a5f',stone:'#b8a58a',stone_b:'#a08c70'}]},
  // The cottage, instead of the 3D view's: Grandmother's, thatched, at the edge of the wood. The wolf is in her bed, she is in the
  // wardrobe and Little Red Riding Hood is at the gate; mice in the cellar, rabbits under the carrots, a mole under the tree
  {name:'cottage',cat:'houses',file:'real/cottage.glb',screws:[150,180,210,240],view:{az:0.4,pol:1.15},look:'woodland',palettes:[null,
    {mortar:'#d9d3c6',stone:'#cfc6b6',stone_b:'#b9ae9c',trim:'#f4f0e6',thatch:'#9a8862',ridge:'#b39f73',straw_b:'#76653f',paint:'#5c86b4',paint_b:'#41678f',rose:'#f4ead2',rose_b:'#ffd98a',blossom:'#fbf3ee',blossom_b:'#ffffff',chair:'#c27a4e'},
    {mortar:'#f0e6d6',stone:'#f8f1e4',stone_b:'#efe3cf',trim:'#c98f6b',thatch:'#a8824e',ridge:'#c2995c',straw_b:'#7d5c33',paint:'#b8453f',paint_b:'#8f322f',rose:'#f08a3c',rose_b:'#ffc46b',blossom:'#e8893a',blossom_b:'#f4b64a',leaf:'#b5813a',leaf_b:'#d3a043',grass:'#a3ad55',grass_b:'#858f3f',fir:'#4c7350',tile:'#a85a40',chair:'#8a5a7c'},
    {mortar:'#c98f7a',stone:'#c5705a',stone_b:'#ad5a47',trim:'#ecdcc0',thatch:'#c0a467',ridge:'#d9bd7c',straw_b:'#94783f',paint:'#8a6bb0',paint_b:'#6a4d90',rose:'#a65fc4',rose_b:'#d9b0ea',blossom:'#d3b4ee',blossom_b:'#f0e2fa',chair:'#d59a3f'}]},
  // The villa, instead of the 3D view's: white and modern, above the sea, with an infinity pool and a hot tub on the roof terrace.
  // The owner used to be a secret agent: a red roadster in the garage, and a yellow submarine in the sea cave under the living room
  {name:'villa',cat:'houses',file:'real/villa.glb',screws:[130,160,190,220],view:{az:-0.45,pol:1.12},look:'riviera',palettes:[null,
    {white:'#f3e4cf',plaster:'#ecd3b4',stone:'#d99b72',stone_b:'#c58459',wood:'#7d4b34',wood_b:'#633826',deck:'#a4694a',rock:'#c98a62',rock_b:'#ad6f4b',rock_c:'#dda47c',paving:'#f0d9bd',car:'#e9e4d8',vespa:'#f0b63c',cushion:'#c9433f',cushion_b:'#e0a22f',throw:'#c9433f',bloom:'#f08a2c',bloom_b:'#ffc05a'},
    {white:'#f4f8fa',plaster:'#dbe7ec',stone:'#9fb0b8',stone_b:'#879aa4',wood:'#6f8fa6',wood_b:'#587890',deck:'#b9a88f',rock:'#b9b3a8',rock_b:'#9c958a',rock_c:'#d0cabf',paving:'#e9ecec',car:'#1f6fb5',vespa:'#f27f6b',cushion:'#1f6fb5',cushion_b:'#f27f6b',throw:'#1f6fb5',towel:'#f27f6b',bloom:'#6a5fd0',bloom_b:'#a79bf0',sub:'#f0643c',sub_b:'#f4f1e8'},
    {white:'#4a5058',plaster:'#c9c2b6',stone:'#8a7f73',stone_b:'#73695f',wood:'#d39a5a',wood_b:'#bd8446',frame:'#24272c',deck:'#c79a68',rock:'#a99e90',rock_b:'#8c8174',rock_c:'#c4b9a9',paving:'#cfc8bc',car:'#f2b42a',vespa:'#c9433f',cushion:'#f2b42a',cushion_b:'#6d8f5a',throw:'#6d8f5a',bloom:'#f4f1ea',bloom_b:'#ffe3ea',sub:'#3fb8a8',sub_b:'#f2b42a'}]},
  // The fire engine: a Dutch ladder truck, number 112, out for a cat in a tree. Under the shutters the gear, under the road a sewer with a crocodile
  {name:'fireengine',cat:'vehicles',file:'real/fireengine.glb',screws:[145,170,200,230],view:{az:0.62,pol:1.13},look:'city',palettes:[null,
    {red:'#f2c21f',red_b:'#c9971a',band:'#ffffff',band_b:'#c9362c',helmet:'#f2f0e8',leaf:'#d98f3a',leaf_b:'#ebb14c',leaf_c:'#bd6a2c',trim:'#33383f',cat:'#8f8a84'},
    {red:'#9fbf2f',red_b:'#7d9a24',hi:'#ff8a3a',band_b:'#2d6d5a',helmet:'#ff7f3a',leaf:'#eda3bd',leaf_b:'#f8cfdc',leaf_c:'#d97d9f',cat:'#f3efe6',cat_b:'#8a8178',tile:'#c9a08a',tile_b:'#ab8069'},
    {red:'#2d62b3',red_b:'#234c8c',band_b:'#d8392f',hi:'#ffd83a',helmet:'#ef5a3a',leaf:'#4f8f6a',leaf_b:'#6bab82',leaf_c:'#3a7355',cat:'#4a4643',cat_b:'#e08a3c',asphalt:'#8a7f78',asphalt_b:'#756b65'}]},
  // The canal houses: three gables on an Amsterdam canal on moving day, a piano on the hoisting beam, a cheese shop, a studio, somebody in the bath
  {name:'canalhouse',cat:'houses',file:'real/canalhouse.glb',screws:[160,185,215,240],view:{az:0.48,pol:1.2},look:'canal',palettes:[null,
    {red:'#c9a25e',red_b:'#b58c4a',red_c:'#dab878',brown:'#4f5a60',brown_b:'#434d52',brown_c:'#626d73',stucco:'#a9c8d8',tile:'#5f6873',tile_b:'#4e5661',slate:'#a4553a',slate_b:'#8c452f',door:'#8a2f2f',shutter:'#2f6b57',door_b:'#e0a22f',boat:'#8a2f2f',ghost:'#3f5f86',bloom:'#f08a2c',bloom_c:'#8a62c8',bike:'#2d8a7a'},
    {red:'#d9d2c4',red_b:'#c6bdac',red_c:'#e8e2d6',brown:'#a34a36',brown_b:'#8d3d2c',brown_c:'#b86049',stucco:'#b9cba6',mortar_b:'#c3b5a0',tile:'#7a5a48',tile_b:'#67493a',door:'#24476f',shutter:'#26536b',door_b:'#2c5a45',boat:'#24476f',leaf:'#d98f3a',leaf_b:'#ebb14c',leaf_c:'#bd6a2c',grass:'#a5b04c',ghost:'#5c6f52',sofa:'#c9713c'},
    {red:'#5b6e86',red_b:'#4d5f76',red_c:'#6f8298',brown:'#c78f52',brown_b:'#b07a42',brown_c:'#d6a56c',stucco:'#efb3a0',mortar_b:'#d8c8ad',tile:'#8c3f35',tile_b:'#76332b',slate:'#6b5a52',slate_b:'#594a43',door:'#1f6a70',shutter:'#4a7a3a',door_b:'#a83a32',boat:'#d9a23a',boat_b:'#fbf7ea',leaf:'#eda3bd',leaf_b:'#f8cfdc',leaf_c:'#6f9a45',cobble:'#9a9388',cobble_b:'#877f74',joint:'#6e675d',ghost:'#8a4a5a',sofa:'#7a5ab0'}]},
  // the camper van's paint, canvas and awning, and the time of year: a teal van in summer, a red one by a deep blue lake, a yellow one in autumn, a blue one with pink canvas in spring
  {name:'camper',cat:'vehicles',file:'real/camper.glb',screws:[140,155,170,180],view:{az:0.5,pol:1.12},look:'lakeside',palettes:[null,
    {paint:'#c9402f',paint_b:'#a33024',cream:'#fbf3e2',canvas_b:'#3f8fa8',awn_b:'#2f86a0',seat:'#4f9fb0',seat_b:'#37798a',fridge:'#8cc4b8',tent:'#5fa8c0',tent_b:'#4788a0',quilt:'#3f7fa8',canoe:'#2f8a72',cooler:'#d8584a',coat_b:'#2f7f96'},
    {paint:'#e3a52b',paint_b:'#bd8420',cream:'#fdf6e6',canvas_b:'#6a9a4c',awn_b:'#4f8a4a',seat:'#7fa85a',seat_b:'#5f8540',fridge:'#e07a4a',tent:'#d8654a',tent_b:'#b84f38',quilt:'#7d9a48',grass:'#a8a94e',grass_b:'#8c8a3c',grass_c:'#c4b75c',fir:'#4a7a4a',fir_b:'#d0953a',bloom:'#e88a3a',bloom_b:'#c9502f',canoe:'#3f7fb5'},
    {paint:'#4a86c8',paint_b:'#376aa3',cream:'#f6f6f2',canvas:'#fbeef0',canvas_b:'#e07f9c',awn_b:'#e0708f',seat:'#e58fa6',seat_b:'#c26a84',fridge:'#f3a7b8',tent:'#8fbf6a',tent_b:'#74a350',quilt:'#c86a94',grass:'#84b45a',grass_b:'#689a42',grass_c:'#a3c76e',bloom_b:'#f48fb4',canoe:'#e0a030'}]},
  // the kitchen's cupboards, tiles and enamel: sage green with brass, dark blue with copper lamps, terracotta and pink, a yellow one from the fifties
  {name:'kitchen',cat:'rooms',file:'real/kitchen.glb',screws:[150,175,205,235],view:{az:0.5,pol:1.05},look:'home',palettes:[null,
    {paint:'#34507c',paint_b:'#2a4166',enamel:'#e8a33a',floor_b:'#4f5f78',cloth:'#4f86c4',wall:'#e9ecea',brick:'#8f8a86',brick_b:'#7b7672',brick_c:'#a39d97',terra:'#6f93b5',blue:'#d9772f',steel:'#c9ced3'},
    {paint:'#d9826a',paint_b:'#bd6a54',enamel:'#7fb8ae',floor_b:'#c98f77',floor:'#f7eadc',cloth:'#5fa093',wall:'#f7e3da',brick:'#d9b48f',brick_b:'#c79f79',brick_c:'#e6c8a6',oak:'#c98f5c',oak_b:'#9c6a3f',blue:'#4f9a94',pink:'#f2c14e'},
    {paint:'#f0c54e',paint_b:'#d1a436',enamel:'#4fa8a6',floor_b:'#3f474f',floor:'#fbf8f0',cloth:'#e0503f',wall:'#dcecea',brick:'#f0eadf',brick_b:'#ded6c8',brick_c:'#fbf7ef',mortar:'#b9b1a3',oak:'#b98553',oak_b:'#8d6038',blue:'#d9584a',cream:'#fbf5e8'}]},
  // the wind turbine's foundation, blade tips and crew boat, and the colour of the sea: yellow with an orange boat, red with a blue one in a green sea, blue with a yellow one in tropical water, orange with a green one in a grey sea
  {name:'windturbine',cat:'industry',file:'real/windturbine.glb',screws:[155,180,205,230],view:{az:0.5,pol:1.2},look:'offshore',palettes:[null,
    {tp:'#d8432f',tp_b:'#b23525',rail:'#e8584a',accent:'#2c4f8f',tip:'#2c5fb0',boat:'#2f6fb8',keel:'#c9402f',gunwale:'#f3f1ea',hoist:'#f2c02f',cast:'#7d8f5a',cast_b:'#67784a',spar:'#c9b48c',suit:'#d9e04a',suit_b:'#c9402f',case:'#e0a030',water:'#2f8f74',coral:'#f2a83f',coral_b:'#f7dc8a',octopus:'#e0703a',octopus_b:'#f7c79a',tail:'#7a62c4',cloth:'#e59aa8'},
    {tp:'#2f8fc4',tp_b:'#2474a3',rail:'#f3f6f7',accent:'#e0702f',tip:'#f08a2c',boat:'#f2c02f',keel:'#2c4a68',gunwale:'#2f6f8f',hoist:'#2f8fc4',cast:'#a8563f',cast_b:'#8c4533',spar:'#9fc4d6',suit:'#ef5b8a',suit_b:'#3a9a72',case:'#c9402f',water:'#22b0b8',sand:'#f3e3bd',sand_b:'#e2cc9c',sand_c:'#cfb684',coral:'#e0508a',coral_b:'#b58ae0',octopus:'#8a5fd0',octopus_b:'#cdb4f2',fish:'#3f7fe0',tail:'#ef8a5a',red:'#2f6fb0',cloth:'#f2d36a'},
    {tp:'#f07f2a',tp_b:'#cf661a',rail:'#f59a4a',accent:'#4a5a6e',tip:'#d8432f',nacelle:'#dfe6ea',boat:'#3a8a5f',keel:'#2f3a40',gunwale:'#e8e2d2',hoist:'#3a8a5f',cast:'#5a6a86',cast_b:'#48566f',spar:'#d6b06a',suit:'#f2c02f',suit_b:'#7a5ab0',case:'#d8584a',water:'#3f6f8c',sand:'#cdbf9f',sand_b:'#b5a684',sand_c:'#9c8d6e',coral:'#c9584a',octopus:'#d8504a',octopus_b:'#f2a99a',fish:'#f2d04a',tail:'#3f7fc0'}]},
  // the pagoda's timber, tiles and the season: vermilion under grey tiles in spring, dark wood under green copper in autumn, all gold in summer, and dark red under snow
  {name:'pagoda',cat:'landmarks',file:'real/pagoda.glb',screws:[150,180,205,230],view:{az:0.5,pol:1.2},look:'temple',palettes:[null,
    {verm:'#7d4b33',verm_b:'#633a28',plaster:'#f1e4c8',under:'#dcc7a2',tile:'#4f9a86',tile_b:'#6bb39d',tile_c:'#377564',green:'#c8503a',door:'#4f2f22',floor:'#b9874f',blossom:'#e2572f',blossom_b:'#f0882f',blossom_c:'#c23a2a',bloom_b:'#f2b03a',grass:'#a9ac52',grass_b:'#8d8e3f',grass_c:'#c6bd62',bamboo:'#b8b04a',bamboo_b:'#97903a',kimono:'#7a5aa8',kimono_b:'#d98a2f',robe:'#c9402f',robe_b:'#8f2a2a',water:'#4a8a94',bronze:'#5a8f80',dragon:'#c8503a',dragon_c:'#e88a4f',mane:'#f2c04a'},
    {verm:'#e2a932',verm_b:'#c08a22',plaster:'#fbe7a8',under:'#f7dc92',tile:'#6b4a3a',tile_b:'#86604c',tile_c:'#50372b',gold:'#fff0b0',green:'#8f3a2a',door:'#7a3b22',floor:'#a8683f',floor_b:'#8a5230',blossom:'#5fa04a',blossom_b:'#8cc25a',blossom_c:'#48843c',bloom_b:'#8a7af0',grass:'#6fae4e',grass_b:'#538f3a',grass_c:'#92c661',water:'#2f8fb0',kimono:'#d8506a',kimono_b:'#4f8fd0',red:'#3f7fc4',robe:'#a83a4a',robe_b:'#7a2838',bronze:'#5f6f6a',dragon:'#4a7fd0',dragon_c:'#86b4ee',mane:'#f2e6c8',shirt:'#f07f3a'},
    {verm:'#a8323a',verm_b:'#87262e',plaster:'#f6f3ee',tile:'#e9eff5',tile_b:'#fbfdff',tile_c:'#7f8fa3',gold:'#e6b65a',green:'#3a5f86',door:'#5a2230',floor:'#a78566',floor_b:'#87694e',blossom:'#f4f8fc',blossom_b:'#ffffff',blossom_c:'#d6e2ee',bloom:'#e4ecf4',bloom_b:'#d2404a',grass:'#eef3f8',grass_b:'#d3dee8',grass_c:'#fbfdff',moss:'#f4f8fb',gravel:'#dfe6ec',gravel_b:'#c3ced8',pine:'#4f8272',pine_b:'#e8f0f4',bamboo:'#7fa06a',bamboo_b:'#dde8ea',water:'#6fa9c4',lily:'#7f9f8a',soil:'#75614f',soil_b:'#625040',soil_c:'#8a7461',kimono:'#3f6f9a',kimono_b:'#8a4aa0',robe:'#e0762f',dragon:'#8a6fd0',dragon_c:'#b9a4ee',mane:'#f2c04a'}]},
  // the cake's icing, glaze and flowers, and the cupboard it stands on: cream and pink with raspberry on mint, pistachio with chocolate, blue with lemon, chocolate with orange
  {name:'cake',cat:'objects',file:'real/cake.glb',screws:[150,180,205,230],view:{az:0.5,pol:1.15},look:'patisserie',palettes:[null,
    {icing:'#e4edc6',icing_b:'#f3e3c4',glaze:'#6b3f28',choc:'#8fb05a',choc_b:'#6f8f42',sponge:'#e9c58c',jam:'#7a4a2c',lemon:'#c9dc7a',rose:'#f4b08a',rose_b:'#fbe3cc',leaf:'#5f8a45',paint:'#d98f72',paint_b:'#c07759',marble:'#f3ede2',vein:'#d8c6ac',china_b:'#6f9a5a',mac:'#b98be0',mac_b:'#8a5638',cane_b:'#5f9a4a',gum:'#a8d08a',gum_b:'#f0a26a',marsh_b:'#d6e8b8',coat_b:'#7a9a4a',coat_c:'#d9704a',match:'#b8503a',velvet:'#7a3a4a'},
    {icing:'#dcecf7',icing_b:'#f9e58a',glaze:'#f2c531',choc:'#3f78b8',choc_b:'#2f5f98',sponge_b:'#f1d28c',sponge_c:'#6f9fd4',cream:'#ffffff',jam:'#e9a92c',lemon:'#f7dd62',rose:'#5f93d4',rose_b:'#d6e6f8',gold:'#d8dde2',paint:'#f1ede2',paint_b:'#dcd6c6',oak_b:'#8a6a4a',marble:'#dfe7ec',vein:'#a9bac6',china_b:'#e0b030',mac:'#f2a0b4',mac_b:'#7fc6d8',cane_b:'#3f7fc4',gum:'#f5d860',gum_b:'#ef8aa4',marsh_b:'#c5def2',coat_b:'#e0803a',coat_c:'#e2607a',match:'#d8503f',velvet:'#a8324a'},
    {icing:'#7a4c33',icing_b:'#f7b469',glaze:'#ef7f24',choc:'#3f241a',choc_b:'#5f3a28',pearl:'#fff1d6',sponge:'#8a5a3c',sponge_b:'#f0b25a',sponge_c:'#d96a2a',cream:'#fff1dc',jam:'#e8761f',lemon:'#f59a3a',rose:'#e2592c',rose_b:'#f9c48a',leaf:'#7a8f45',paint:'#7a5a9a',paint_b:'#66488a',marble:'#4a4a52',vein:'#6f6f7a',china_b:'#d9702a',lace:'#f9ecd8',mac:'#e2506a',mac_b:'#8ac0a8',cane_b:'#e8761f',gum:'#b58ad8',gum_b:'#f0c040',marsh_b:'#f9cfa0',coat_b:'#8a6fc0',coat_c:'#4fa08f',match:'#3f8f7a',velvet:'#2f6a5f'}]},
  // the robot dog's tin, its collar and the kennel: orange and cream with a teal collar, mint with a red one, steel blue with a yellow one, pink with a purple one
  {name:'robotdog',cat:'machines',file:'real/robotdog.glb',screws:[150,180,205,230],view:{az:0.5,pol:1.2},look:'suburb',palettes:[null,
    {tin:'#7cc4ae',tin_b:'#58a08c',belly:'#fbf5e6',belly_b:'#dcd9c4',rivet:'#eef3ea',patch:'#e89a4c',iron:'#4a5560',collar:'#d8483a',collar_b:'#b23529',tongue:'#f08a9a',kennel:'#e8b23f',kennel_b:'#c8932c',slate:'#a8503f',slate_b:'#bd6350',cat:'#c98a52',cat_b:'#5a4a42',cat_c:'#a9adb3',pup:'#6a4a38',post:'#3f7fc0',coat_a:'#3f7fc0',hydrant:'#e8b23f',bloom:'#f07fa8',rose:'#f2c04a',coat_b:'#d8583f',cloth:'#e0705a',red:'#4f7fc4'},
    {tin:'#5b83b8',tin_b:'#446899',belly:'#e4e9ee',belly_b:'#c3ccd6',rivet:'#dfe6ee',patch:'#e0604a',iron:'#3d434e',iron_b:'#59616e',collar:'#f0bd3a',collar_b:'#d09e22',tongue:'#f08ca0',copper:'#d9a04a',kennel:'#5fa27a',kennel_b:'#4b8763',slate:'#7a4f42',slate_b:'#8f6152',cat:'#efe3cf',cat_b:'#d08a48',cat_c:'#55565e',pup:'#ddb87a',pup_b:'#fdf5e4',post:'#d8432f',coat_a:'#d8432f',hydrant:'#e8762f',grass:'#93b04e',grass_b:'#78963c',grass_c:'#b3c866',bloom:'#e86a5a',rose:'#f6f0e4',cloth:'#e8a83f',coat_c:'#8a5fb0'},
    {tin:'#ea8fa6',tin_b:'#cf6f8a',belly:'#fdf3ef',belly_b:'#ecd3cf',rivet:'#fbe3d2',patch:'#8fcbd8',iron:'#5a5068',iron_b:'#7d7290',collar:'#7a55b0',collar_b:'#624292',tongue:'#e2506e',copper:'#b58ad0',kennel:'#5f9ccc',kennel_b:'#4a83b2',slate:'#6a5a80',slate_b:'#7f6e96',cat:'#8a6a58',cat_b:'#f2ece0',cat_c:'#4b4750',pup:'#e9e2d4',pup_b:'#ffffff',post:'#3f9a78',coat_a:'#3f9a78',hydrant:'#7a55b0',grass:'#78bd72',grass_b:'#5ea45a',grass_c:'#9bd48c',bloom:'#fbf3f8',bloom_b:'#c9a6ea',rose:'#f59ab8',cloth:'#f2b85a',coat_b:'#e0607a'}]},
  // the robot: petrol and cream with a red bow tie, tomato red with a teal one, mustard with a blue one, lilac with a mint one
  {name:'robot',cat:'machines',file:'real/robot.glb',screws:[150,180,205,230],view:{az:0.5,pol:1.24},look:'workshop',palettes:[null,
    {shell:'#d2503c',shell_b:'#ad3c2c',cream:'#fbf0da',cream_b:'#e2cfa8',rivet:'#f3dcae',iron:'#46505c',iron_b:'#66747f',tie:'#2f9a94',tie_b:'#f4dfa8',wing:'#4aa3c8',wing_b:'#f2b53c',wing_c:'#fbf3e2',petal_b:'#f2b53c',floor:'#a87c56',floor_b:'#7c5636',brick:'#8f6a5c',brick_b:'#7b584c',brick_c:'#a67f6d',hazard:'#fbf3e2',bench:'#4f8f78',samovar:'#8fc6c0',copper:'#d9a34e',china_b:'#4f7fc0',red:'#3f7fa8',yellow:'#7fae5c',coat_b:'#d08a3c',coat_c:'#5f6fa8',cloth:'#4f8f8a',cloth_b:'#3d726e',parrot:'#3f9a5c',parrot_b:'#e8b23f',board:'#3a4650'},
    {shell:'#e6b13a',shell_b:'#c8922a',cream:'#f4f1ea',cream_b:'#d3d2c8',rivet:'#fbe6b4',iron:'#4a4e58',iron_b:'#6d727e',brass:'#d98f52',tie:'#3a69b8',tie_b:'#f3ead2',wing:'#d8507a',wing_b:'#3aa39a',wing_c:'#fdf6e6',petal_b:'#7f6ac0',floor:'#8f9aa3',floor_b:'#6b757e',brick:'#c9bfae',brick_b:'#b5aa97',brick_c:'#dad2c3',mortar:'#a79c8a',stone:'#8b8f96',hazard:'#d9473f',bench:'#c4573f',samovar:'#d8dde2',copper:'#5f86b8',china_b:'#3a69b8',red:'#4f9a72',yellow:'#c4573f',coat_b:'#b8486a',coat_c:'#3f8a86',cloth:'#b8543f',cloth_b:'#964232',parrot:'#3f7fc4',parrot_b:'#f0c040',oak:'#b98654',oak_b:'#855a38',board:'#4a4452'},
    {shell:'#a893d4',shell_b:'#8a74bb',cream:'#fdf7f4',cream_b:'#e6d8e0',rivet:'#f6e3d0',iron:'#544d68',iron_b:'#776f8e',brass:'#e2a48c',tie:'#46b092',tie_b:'#fdf7e8',wing:'#f2c04a',wing_b:'#f08a9c',wing_c:'#8fd4c4',petal_b:'#a06ad0',floor:'#d9bd98',floor_b:'#b0906a',brick:'#7f8fa8',brick_b:'#6c7b94',brick_c:'#97a6bc',mortar:'#cfd3da',stone:'#efe6e2',hazard:'#f08a9c',bench:'#e09a86',samovar:'#f0b8a4',copper:'#7fb8a8',china_b:'#8a5fb0',red:'#46a08a',yellow:'#f0a0b0',coat_b:'#5f86c4',coat_c:'#d9688a',cloth:'#e0a63f',cloth_b:'#bd8730',parrot:'#46a08a',parrot_b:'#f2c04a',board:'#4f5f86'}]},
  // the giraffe's coat, its scarf and the season: straw with a red scarf, cream and chestnut with a blue one after the rains, gold and dark brown with a purple one on red earth, lilac spots with a yellow one
  {name:'giraffe',cat:'animals',file:'real/giraffe.glb',screws:[150,175,195,215],view:{az:0.42,pol:1.26},look:'savanna',palettes:[null,
    {coat:'#fbf1dd',spot:'#8f4a30',belly:'#fffaf0',mane:'#6b3524',muzzle:'#e8cdb0',wool:'#3f7fb5',wool_b:'#fdf6e6',grass:'#a9b85a',grass_b:'#8a9c42',grass_c:'#c6cf7a',bloom:'#e86a9a',soil:'#b8794e',soil_b:'#a06541',soil_c:'#cb9166',cloth:'#d8664a',cloth_b:'#b44f37',frame:'#d8923c',mound:'#a8623f',mound_b:'#8e5034',honey:'#e8902a',flamingo:'#f2766a',snake:'#d0843c',snake_b:'#f6e3b0',fleece:'#6a5a50',fleece_b:'#847264',face:'#e9d8c4',hippo:'#8f9aa8',leather:'#5f6f4a',coat_b:'#c9764a'},
    {coat:'#eebd62',spot:'#6b3b22',belly:'#faeccb',mane:'#40251a',muzzle:'#d8a264',wool:'#7a4fa8',wool_b:'#f4d35e',grass:'#d9a34e',grass_b:'#bd8636',grass_c:'#edc277',bloom:'#fbf4e2',bloom_b:'#e8623f',soil:'#b5583a',soil_b:'#9b472d',soil_c:'#c9714f',rock:'#8c7470',mound:'#d68a4e',mound_b:'#b8713a',cloth:'#3f7fa8',cloth_b:'#2f6488',frame:'#c4523f',flamingo:'#fbb3a8',flamingo_b:'#fde0d6',snake:'#3f9a8c',snake_b:'#f08a4c',hippo:'#b08a8c',honey:'#f4b83a',leather:'#4b3a34',leaf:'#94a84a',leaf_b:'#b4c162',leaf_c:'#748a36',water:'#5fa8b8'},
    {coat:'#fdeef0',spot:'#b387cf',belly:'#ffffff',hoof:'#6b5480',mane:'#8a5fae',muzzle:'#f3d3dc',ear:'#f6a8bc',tongue:'#4f86c4',horn:'#6b5480',wool:'#f2b53c',wool_b:'#fdf8ea',grass:'#a5d49a',grass_b:'#84bb7e',grass_c:'#c7e6b4',bloom:'#f58fa8',soil:'#c79a86',soil_b:'#b28571',soil_c:'#dab4a0',bark:'#8f7288',bark_b:'#745a70',leaf:'#6fb89a',leaf_b:'#92cfae',leaf_c:'#549c80',mound:'#e0957e',mound_b:'#c97e68',cloth:'#e0708c',cloth_b:'#c05672',frame:'#5f9ccc',hippo:'#8fa8cc',hippo_b:'#f6c0c8',snake:'#e07a9a',snake_b:'#fbe08a',flamingo:'#fba6c4',meerkat:'#d9b08c',leather:'#8a5fae',honey:'#f7b63c',wood:'#dfb588',wood_b:'#bd9068',coat_b:'#46a08a'}]},
  // The great burger heist: a double cheeseburger on a picnic rug, with a mine in one patty, a safe in the other, a banquet under the bun and a nest under the lawn
  // the bun, the filling, the rug and the ants: the classic on red gingham, a black bun on blue, a pink one with red cabbage on green, rye with cheddar on yellow in autumn
  {name:'burger',cat:'objects',file:'real/burger.glb',screws:[150,180,205,230],view:{az:0.5,pol:1.2},look:'picnic',palettes:[null,
    {bun:'#6a5f6e',crumb:'#d9cfd6',toast:'#a898a4',seed:'#fff8e4',patty:'#8a4a2c',cheese:'#ffd045',lettuce:'#a6d64a',lettuce_b:'#e6f5ae',rug_b:'#2f6fb8',rug_c:'#97b8dc',ant:'#c4622c',ant_b:'#5a2f22',carton:'#2f6fb8',cup:'#2f6fb8',print:'#2f6fb8',cloth:'#e0503c',red:'#e0503c',board:'#a87a52',board_b:'#7c5636',snail:'#c9c2b4',shell:'#4f86a8',soil:'#7a5a4a',soil_b:'#674a3c',soil_c:'#937062',grass:'#7ab25a',grass_b:'#5f9845',grass_c:'#a0ce74'},
    {bun:'#f2a0b4',crumb:'#fff0ee',toast:'#f3bfc0',seed:'#fffaf0',patty:'#a8663a',patty_b:'#7c4526',cheese:'#fdf0cf',lettuce:'#a565b4',lettuce_b:'#f0d9f2',tomato:'#f08a2c',tomato_b:'#f8b05e',bacon:'#c9524e',pickle:'#94b84a',sauce:'#8fc04a',mayo:'#fff6e0',rug_b:'#3a9a72',rug_c:'#9ccfb8',ant:'#7a4a9c',ant_b:'#3c3258',carton:'#3a9a72',cup:'#3a9a72',print:'#3a9a72',red:'#e0507c',cloth:'#e0507c',cloth_b:'#f7c04a',board:'#d9b080',board_b:'#b08a5c',shell:'#e07a9a',shell_b:'#fbe0c8',snail:'#f0d8b0',grass:'#9ccc6a',grass_b:'#7fb250',grass_c:'#c2e28e',soil:'#a47a62',soil_b:'#8e6650',soil_c:'#bc9480'},
    {bun:'#cf8a4e',crumb:'#ecd2a6',toast:'#c08f58',seed:'#f7c95a',patty:'#5f3a2c',patty_b:'#3c241c',cheese:'#f7862a',lettuce:'#5f9c4a',lettuce_b:'#b6d68c',tomato:'#c9302c',onion:'#e6c4dc',rug_b:'#eeae2c',rug_c:'#f6d694',ant:'#3f6ea4',ant_b:'#2c3652',carton:'#2f7f80',cup:'#2f7f80',print:'#c9542c',red:'#c9542c',cloth:'#2f7f80',cloth_b:'#c9542c',board:'#8a5a3a',board_b:'#66402a',snail:'#b8a08a',shell:'#8a4a3a',grass:'#bcae4e',grass_b:'#a0903a',grass_c:'#d8c874',daisy:'#f2a0a8',soil:'#6f5040',soil_b:'#5c4033',soil_c:'#8a6856',larva:'#fbe6c0'}]},
  // The rover: it reports an empty planet, because the Martians hold a painted desert in front of its camera; their homes are underground, and it has a hen on board
  // the sand, the foil and the Martians: gold on red with green ones, blue foil on pale ochre with blue and orange ones, copper on dark red with pink and lilac ones, silver on purple rock with yellow and mint ones
  {name:'rover',cat:'space',file:'real/rover.glb',screws:[150,180,205,230],view:{az:0.55,pol:1.2},look:'mars',palettes:[null,
    {sand:'#e3b06c',sand_b:'#cc9552',sand_c:'#f3cf98',soil:'#bd8850',soil_b:'#a67340',soil_c:'#d3a269',rock:'#8a7564',rock_b:'#b8a088',foil:'#6fa0dc',accent:'#2f6fb0',mars:'#4a9be0',mars_b:'#f28a48',mars_c:'#d8f0ff',pet:'#d8584a',chute:'#3f7fc0',cable:'#2f6fb0',cloth:'#e0604a',cloth_b:'#58b08a',dune:'#d9a765',dune_b:'#bf8b4c',sky:'#f2d3a6',clamp:'#f7c531',eye:'#3f8a5a',saucer:'#d9d3c4'},
    {sand:'#ab4238',sand_b:'#933329',sand_c:'#c9604e',soil:'#7f2f2c',soil_b:'#6a2423',soil_c:'#98423b',rock:'#6a4a4e',rock_b:'#94706e',foil:'#ea9a68',body:'#efeaf4',deck:'#d9d5e4',accent:'#7450c4',mars:'#f584b0',mars_b:'#b08cea',mars_c:'#ffe0ec',pet:'#58b0a0',chute:'#8a62d0',cable:'#7450c4',cloth:'#46a08a',cloth_b:'#f2b53c',dune:'#a8483a',dune_b:'#8c382e',sky:'#eab594',petal:'#ffd24a',soup:'#f0903c',eye:'#7a4ac0',wood:'#c98f5e'},
    {sand:'#a9749f',sand_b:'#905d87',sand_c:'#c996bc',soil:'#80527e',soil_b:'#6c4269',soil_c:'#976694',rock:'#5f5270',rock_b:'#8a7c9c',foil:'#d3dae4',body:'#fbf6e6',deck:'#ece6d2',accent:'#239488',mars:'#f5c63e',mars_b:'#5ed0ac',mars_c:'#fff3b8',pet:'#f07a5a',chute:'#239488',cable:'#e0709a',cloth:'#e0709a',cloth_b:'#6f8fe0',dune:'#a8709c',dune_b:'#8c5882',sky:'#eec8c0',clamp:'#ff9a3c',soup:'#f07ab0',eye:'#239488',red:'#c93f6a',copper:'#d9a05a'}]},
  // The lighthouse: the night its lamp went out. The keeper collects fireflies, an anglerfish applies for the job, and a mouse in the back cave has pulled out the plug
  // the bands, the dome and the door, the house and the ship: red and white by dark blue sea, blue and white with a yellow ship, black and white with brass, green and white under a copper dome
  {name:'lighthouse',cat:'landmarks',file:'real/lighthouse.glb',screws:[150,175,198,215],view:{az:0.45,pol:1.22},look:'nightcoast',palettes:[null,
    {band:'#2f6cb8',dome:'#2a5a96',dome_b:'#21487a',door:'#e0912f',tile:'#a8503c',tile_b:'#8c4030',frame:'#d8a13a',hull:'#e2b02e',keel:'#2f4a68',funnel:'#d2433a',rock:'#7d7288',rock_b:'#968ba0',rock_c:'#5f566b',bed:'#544c60',heather:'#e8c84a',water:'#1f8086',oilskin:'#f08a2c',moth:'#e0b6c4',moth_b:'#f8dfe6',moth_c:'#a8607c',angler:'#3f7a8c',angler_b:'#2f5f70',jelly:'#a7d8ff',eel:'#ef8a3a',cloth:'#c9604a',plum:'#3f8a7a'},
    {band:'#2d3138',dome:'#3a3f48',dome_b:'#2b2f36',door:'#c9402f',lantern:'#f3c23c',rail:'#f3c23c',tile:'#8a4a5a',tile_b:'#733c4b',frame:'#b8433a',hull:'#8f2f35',keel:'#2f343c',funnel:'#f1ede2',rock:'#8a7a68',rock_b:'#a3927e',rock_c:'#6b5d4e',bed:'#5c5044',turf:'#8a8a45',turf_b:'#a8a558',heather:'#e07a92',water:'#2a5f8f',oilskin:'#e2574a',moth:'#a9b8c9',moth_b:'#dfe8f0',moth_c:'#64788f',angler:'#a8563f',angler_b:'#853f2e',jelly:'#c9ffb8',eel:'#6fa8dc',cloth:'#8fae5a',coral:'#c98ae0'},
    {band:'#2f8a62',dome:'#5fb39a',dome_b:'#4a9480',door:'#8a3f6a',tile:'#c9803f',tile_b:'#ad6a30',frame:'#7a5aa8',hull:'#f0ece2',keel:'#2f7a6a',funnel:'#2c4a78',rock:'#5a6f78',rock_b:'#738a92',rock_c:'#43555e',bed:'#3c4c55',turf:'#4a8a6a',turf_b:'#68a884',heather:'#f0f0f4',water:'#2a5a9a',oilskin:'#8fd04a',moth:'#c9b0e0',moth_b:'#eadcf6',moth_c:'#8060a4',angler:'#d8783a',angler_b:'#b25c28',jelly:'#ffe28a',eel:'#e05a7a',cloth:'#e0a040',cloth_b:'#6fc0d8',plum:'#c9503f'}]},
  // The tortoise and the hare: the rematch. The tortoise walks through the finish with a home in its shell, and the hare's alarm clock on the table there
  // the shell, the ribbon and the banner, the hare: brown with yellow stars and red; a green shell with orange and a grey hare; a blue-grey shell with violet and a white hare; a red-brown shell with teal and a brown hare
  {name:'turtle',cat:'animals',file:'real/turtle.glb',screws:[125,140,152,162],view:{az:0.4,pol:1.15},look:'derby',palettes:[null,
    {scute:'#3f7a4a',star:'#d8e88a',rim:'#4f8f58',hide:'#c9a36a',hide_b:'#a07d48',hide_c:'#e6cc98',plate:'#efdca0',plate_b:'#cdb06c',ribbon:'#f08a2c',banner:'#ef7f28',cloth:'#c9504a',plush:'#4a8fa8',green:'#b0603f',hare:'#a3a7ad',hare_b:'#eef0f2',cap:'#e8903a',snail_b:'#5a8fc9',snail_c:'#d95a7a',track:'#c98f6a',turf:'#8dbb4e',turf_b:'#abd168',soil:'#7d5a48',soil_b:'#69493a',soil_c:'#97705a',bug:'#f0a22c'},
    {scute:'#4a5f80',star:'#a9d8e8',rim:'#587094',hide:'#8fae9a',hide_b:'#6a8c78',hide_c:'#bcd4c2',plate:'#e8dcc4',plate_b:'#c4b393',ribbon:'#8a55b8',banner:'#7d4bb0',cloth:'#e0a03a',cloth_b:'#f7efe0',plush:'#d9704a',green:'#5a6fb0',hare:'#efe9df',hare_b:'#ffffff',cap:'#a85ac0',snail_b:'#e2b23c',snail_c:'#3f9a8a',track:'#d8b48a',turf:'#6fae62',turf_b:'#8ec67c',soil:'#8d6a50',soil_b:'#775640',soil_c:'#a8826a',sloth:'#b98f5e',sloth_b:'#f0dcb4'},
    {scute:'#9a4a34',star:'#ffc98a',rim:'#ab5c40',hide:'#7f9a8a',hide_b:'#5f7a6c',hide_c:'#aec4b4',plate:'#f0d7a8',plate_b:'#cfa873',ribbon:'#1f9a98',banner:'#1d8f92',cloth:'#e6c04a',cloth_b:'#fdf8ea',plush:'#6a5aa8',green:'#c9803a',hare:'#8a6248',hare_b:'#e8cfae',cap:'#d85a7a',snail_b:'#7ab04a',snail_c:'#e07a3a',track:'#cfa05a',turf:'#93b04c',turf_b:'#b2c964',soil:'#94603a',soil_b:'#7c4e2e',soil_c:'#b07a4e',yolk:'#ff9f45'}]},
  // The airport, the harbour crane's sister: the Gierzwaluw at gate 7. Passengers under the plane's crown, a hold with ducks, engines under
  // their cowls, a terminal and a control tower to look into, a baggage basement and moles with ear defenders. Screws all round, underneath too
  // the plane's colours, the terminal's frames, tower and vehicles: blue and orange; green and yellow; red and grey-blue; violet and teal
  {name:'airport',cat:'industry',file:'real/airport.glb',screws:[150,185,220,255],view:{az:0.62,pol:1.08},look:'airport',palettes:[null,
    {livery:'#1f7a5c',livery_b:'#f2c230',seat:'#3f8f6a',carpet:'#5b5a4a',frame:'#7a4a34',tower_b:'#2f7f8c',roof:'#a08f7c',truck:'#2f6cb3',van:'#c9503f',tug:'#e9e4d4'},
    {livery:'#b8322f',livery_b:'#4f7f9f',seat:'#a8433c',carpet:'#6a6f78',frame:'#34507a',tower_b:'#b8322f',wall:'#e4e9ec',wall_b:'#bcc7cf',tower:'#eef0f0',truck:'#f0b02e',van:'#2f6cb3',tug:'#6fae62'},
    {livery:'#5a4596',livery_b:'#27a69a',seat:'#6a55a6',carpet:'#4a4660',frame:'#5a4a72',tower_b:'#27a69a',wall:'#f3dfc4',wall_b:'#d8b48f',roof:'#7f7a90',truck:'#ef7f62',van:'#5a4596',tug:'#f0b02e'}]},
  // The pit stop: the Slechtvalk on its jacks, with a hamster for an engine, third behind a snail and a bath tub. Garages with a storey over
  // them, a timing tower, a basement with spare engines, and mice with a pit stop of their own. Screws all round, underneath too
  // the cars, the teams, the building and the tower: red and white; green and yellow; blue and orange; black and gold
  {name:'pitstop',cat:'vehicles',file:'real/pitstop.glb',screws:[150,185,220,255],view:{az:0.5,pol:0.98},look:'circuit',palettes:[null,
    {car:'#1f8a5c',car_c:'#f7d046',crew:'#1f8a5c',crew_b:'#d9603f',frame:'#6a4a34',tower:'#4a3a30',roof:'#9a8f80',wall:'#f3e6cc',wall_b:'#d8c4a0',shell:'#8a5a9a'},
    {car:'#2768b8',car_c:'#ff8f3a',crew:'#2768b8',crew_b:'#2a8f86',frame:'#3f4650',tower:'#27405f',roof:'#7f8fa0',wall:'#e9eef0',wall_b:'#c2ccd2',shell:'#c25a4a',asphalt:'#6a6d78'},
    {car:'#2f3038',car_b:'#e8c878',car_c:'#d9a441',crew:'#d9a441',crew_b:'#7a4fa0',frame:'#7a3f4c',tower:'#4a3040',roof:'#8f8790',wall:'#efe4dc',wall_b:'#cdbab0',shell:'#4f9a8a'}]},
  // The funfair at dusk: a Ferris wheel, a carousel whose organ an octopus plays, a ghost train and stalls. Underneath, the ghosts have their
  // tea break and a skeleton on a bicycle makes the electricity. Screws all round, underneath too
  // the canvas, the wheel, the ghost train and the stalls: red and cream with violet; blue with green; pink and mint with wine red; orange and turquoise with blue
  {name:'funfair',cat:'landmarks',file:'real/funfair.glb',screws:[160,190,225,260],view:{az:-0.36,pol:1.08},look:'funfair',palettes:[null,
    {canvas_a:'#2f5fa8',canvas_b:'#fbf3df',wheel:'#eaf0f2',wheel_b:'#2f5fa8',stall:'#c9773a',spook:'#35614f',spook_b:'#1f3b33',spook_c:'#f0b43a',neon:'#ffd35a',neon_p:'#ff8f5a',wine:'#a8542f',gond_a:'#2f6cb3',gond_c:'#3f9a62',gond_d:'#e0793a',deck:'#8f6a50'},
    {canvas_a:'#d9659a',canvas_b:'#e6f6ea',wheel:'#e2f3ea',wheel_b:'#c9508a',stall:'#5fae98',spook:'#7a3550',spook_b:'#451f35',spook_c:'#7fd0c0',neon:'#8affe0',neon_p:'#ffc14f',wine:'#3f6f8a',gond_a:'#d9659a',gond_b:'#f2cf6a',gond_c:'#5fbfa8',gond_d:'#8f78c9',paving:'#8f8899',paving_b:'#797286'},
    {canvas_a:'#ee7a30',canvas_b:'#fff0d0',wheel:'#ffe3b0',wheel_b:'#1f8a92',stall:'#b8443c',spook:'#2f4f86',spook_b:'#1c2f55',spook_c:'#ff9a5a',neon:'#7fe8ff',neon_p:'#ffe05a',wine:'#8a3a2f',gond_a:'#ee7a30',gond_b:'#f4d04f',gond_c:'#1f9aa2',gond_d:'#c0486a',deck:'#7f5a48'}]},
  // The station, third of the family: the IJsvogel under the glass at platform 7, a goods train beside it (a container in a container in a
  // container, cheese with a mouse, a shunter with a goat), a bicycle garage under the platforms and the badgers that hold everything up.
  // Its palettes repaint the train, the brick, the ironwork and the platforms.
  {name:'station',cat:'industry',file:'real/station.glb',screws:[180,201,228,261],view:{az:0.62,pol:1.08},look:'station',palettes:[null,
    {train:'#b3322f',train_b:'#e8b04a',brick:'#c9a06a',brick_b:'#b4884f',stone:'#f3ead6',iron_b:'#3b4a5c',door:'#3b4a5c',slate:'#7a4a42',slate_b:'#8a584e',c_teal:'#3f7fb5',shunter:'#4f8f5a',platform:'#b98a63',platform_b:'#a57850'},
    {train:'#2f7d55',train_b:'#e9d9a6',train_c:'#fbf6e8',brick:'#8f4a3d',brick_b:'#7b3c31',iron_b:'#7a2f35',door:'#7a2f35',seat:'#3f6f9c',c_teal:'#d98a3a',shunter:'#d2553f',copper:'#7fb89a'},
    {train:'#5d3f86',train_b:'#efc04c',brick:'#dcb978',brick_b:'#c9a25e',stone:'#fbf5e6',iron:'#e6ecef',iron_b:'#35508a',door:'#35508a',slate:'#4a5a78',slate_b:'#596a88',seat:'#d08a3a',c_teal:'#c9543f',shunter:'#3d97a8',platform:'#9a7a6a',platform_b:'#866758'}]},
  // The living room: the family is on holiday and the pets throw a party; when the family calls, they hold a painting of a tidy room in front of
  // the camera. Its palettes repaint the walls, the sofa, the rug, the brick and the front door.
  {name:'livingroom',cat:'rooms',file:'real/livingroom.glb',screws:[155,185,220,250],view:{az:0.5,pol:1.05},look:'party',palettes:[null,
    {wall:'#b9566b',wall_b:'#cb7080',sofa:'#3f8f7d',sofa_b:'#337767',cushion:'#f6b7a0',rug_a:'#fbe9d0',rug_b:'#e59a3a',rug_c:'#8c3f55',chair:'#c98a3a',brick:'#d8c3a0',brick_b:'#c7b08b',brick_c:'#e6d5b7',door:'#2f6f78',plum:'#3f6fa0'},
    {wall:'#e2ab45',wall_b:'#edc069',sofa:'#3f6ea8',sofa_b:'#335b8d',cushion:'#ef7a5a',rug_a:'#f7efe0',rug_b:'#3f8f8a',rug_c:'#d9653f',chair:'#a8485a',brick:'#8f8a86',brick_b:'#7b7672',brick_c:'#a39d97',door:'#c9483f',plum:'#4f8f5a'},
    {wall:'#4a5f96',wall_b:'#6277ad',sofa:'#efb13d',sofa_b:'#d3962a',cushion:'#e8657a',rug_a:'#f4e4d4',rug_b:'#5a4a8c',rug_c:'#e0813f',chair:'#3d8a80',brick:'#f0eadf',brick_b:'#ded6c8',brick_c:'#fbf7ef',mortar:'#b9b1a3',door:'#4f9a6a',plum:'#c9503f',parquet:'#b98a5f',parquet_b:'#a87a50',parquet_c:'#c79c74'}]},
  // The slots are for docs/UNSCREW-MODEL-ROUND.md: each model goes under its own, with a comma at the end
  // slot: snowglobe
  // slot: elephant
  // slot: washingmachine
  // The washing machine: the odd socks were never lost, they live in it, and today the other half of a pair comes looking.
  // Its palettes repaint the machine, the tiles, the brick, the ironing board and the towel.
  {name:'washingmachine',cat:'objects',file:'real/washingmachine.glb',screws:[180,204,228,258],view:{az:0.5,pol:1.08},look:'laundry',palettes:[null,
    {shell:'#f6b9b6',shell_b:'#dc9a99',dash:'#7c3f58',knob:'#f4c65a',gasket:'#6b5560',tile_a:'#fdf1e4',tile_b:'#e98f8b',plaster:'#fff2dc',wtile:'#8ea9d2',wtile_b:'#a5bce0',brick:'#e9d8c4',brick_b:'#d9c5ae',brick_c:'#f5e8d8',mortar:'#fffaf0',board:'#74a7a0',board_b:'#d8ece4',iron:'#f0a63f',iron_b:'#cd8427',towel:'#8a5a9e'},
    {shell:'#f2c14b',shell_b:'#d9a437',dash:'#2f4b6e',knob:'#e2574c',gasket:'#4d5563',tile_a:'#e9eef2',tile_b:'#4f86b5',plaster:'#e3eef4',wtile:'#f2f4ef',wtile_b:'#dfe7e6',brick:'#8d96a3',brick_b:'#7c8593',brick_c:'#a3abb6',mortar:'#c7ccd2',board:'#e2574c',board_b:'#fbe3d6',iron:'#35a394',iron_b:'#25806f',towel:'#f4f1e6',towel_b:'#e2574c'},
    {shell:'#6fae9c',shell_b:'#588f80',dash:'#4a352c',knob:'#e98a3a',gasket:'#3f4b4a',tile_a:'#efe0bd',tile_b:'#c8743c',plaster:'#e8b95d',wtile:'#a95a34',wtile_b:'#bd6c43',brick:'#77513d',brick_b:'#664331',brick_c:'#8b644e',mortar:'#b79d88',board:'#8f4f6b',board_b:'#e9c9cf',iron:'#c9483c',iron_b:'#a23a30',towel:'#e98a3a',towel_b:'#fbeed2'}]},
  // slot: dinosaur
  // The dinosaur: she has been put together, the museum opens in an hour, and there's one bone left over.
  // Its palettes repaint the bones, the rock she stands on, the painted wall, the floor, the scaffolding and the front of the museum.
  {name:'dinosaur',cat:'animals',file:'real/dinosaur.glb',screws:[180,204,228,258],view:{az:0.5,pol:1.12},look:'museum',palettes:[null,
    {bone:'#f6f1e6',bone_b:'#dcd3c2',rock:'#b98a7a',sand:'#e3c3a2',sky:'#35497e',sky_b:'#4c65a0',hill:'#6b4f86',hill_b:'#83649c',fern:'#4f9a8c',floor:'#7d3f3a',floor_b:'#93504a',floor_c:'#6c3531',tube:'#f2b632',stone:'#d9d3cc',stone_b:'#c0b9b2',door:'#8f2f3c',banner:'#f2b632'},
    {bone:'#8a6248',bone_b:'#6f4c37',rock:'#c9c3b4',sand:'#efe2c3',sky:'#f3d9b0',sky_b:'#f8e7c9',hill:'#d98a62',hill_b:'#e6a57c',fern:'#7d9a56',floor:'#5f7f86',floor_b:'#6f9097',floor_c:'#517078',tube:'#2a8f94',stone:'#c98a68',stone_b:'#b27557',door:'#2f5e62',banner:'#f6e7c4'},
    {bone:'#efb665',bone_b:'#d09645',rock:'#6f7b8c',sand:'#aeb8bf',sky:'#6c3f66',sky_b:'#875480',hill:'#b8586c',hill_b:'#cf7280',fern:'#d9a441',floor:'#d9c9b0',floor_b:'#cbb99c',floor_c:'#e6d9c4',tube:'#6cc0a2',stone:'#a9b7a4',stone_b:'#93a38f',door:'#4a2f52',banner:'#6cc0a2'}]},
  // slot: cuckooclock
  // The cuckoo clock: the cuckoo is on holiday and everybody in the clock auditions for the job.
  // Its palettes repaint the wall, the clock, its roof, its carving and its dial, and the logs outside.
  {name:'cuckooclock',cat:'objects',file:'real/cuckooclock.glb',screws:[180,204,228,258],view:{az:0.5,pol:1.12},look:'blackforest',palettes:[null,
    {wall:'#4f6f9c',wall_b:'#3f5a82',case:'#f0e4cc',case_b:'#d8c6a4',case_c:'#fbf5e6',trim:'#8a6a4a',roof:'#3f5f8f',roof_b:'#344f7a',roof_c:'#5276a8',carved:'#c9483c',carved_b:'#e0705a',dial:'#2f4468',shelf:'#b97f52',shelf_b:'#99653c',log:'#a08a72',log_b:'#8a7560',shutter:'#c9483c'},
    {wall:'#8a6590',wall_b:'#735079',case:'#d9ab74',case_b:'#b98a54',case_c:'#f2dcb4',trim:'#6f4a32',roof:'#2f8a86',roof_b:'#267471',roof_c:'#45a39c',carved:'#d9795c',carved_b:'#eda07c',dial:'#5a3350',shelf:'#e0b782',shelf_b:'#bd9060',log:'#8f8a80',log_b:'#76716a',log_c:'#a8a294',shutter:'#a5486a',cloth:'#a5486a'},
    {wall:'#e2b355',wall_b:'#c6963e',case:'#6f4a38',case_b:'#573829',case_c:'#c08d5c',trim:'#3d2a22',roof:'#5d8f4f',roof_b:'#4d7a42',roof_c:'#74a862',carved:'#f0c25a',carved_b:'#f7d98c',dial:'#2f3f3a',shelf:'#a86f45',shelf_b:'#8a5836',log:'#9c5a3c',log_b:'#7f472f',log_c:'#b36c49',shutter:'#c8553a'}]},
  // slot: excavator
  // The excavator (Grutto 7): a lapwing is sitting on her eggs in the bucket, so the whole building site works on tiptoe.
  // Its palettes repaint the machine, the bricks, the site hut and the ground.
  {name:'excavator',cat:'machines',file:'real/excavator.glb',screws:[180,207,234,270],view:{az:0.5,pol:1.08},look:'buildsite',palettes:[null,
    {digger:'#ef7f2f',digger_b:'#cf6420',stripe:'#3a3340',brick:'#e6c58c',brick_b:'#d0a96c',mortar:'#fff4dc',hut:'#5f9a63',hut_b:'#4b7f50',tile:'#a9503c',orange:'#3f7fc1'},
    {digger:'#4f9f8f',digger_b:'#3a8375',stripe:'#23373c',brick:'#b9b4ae',brick_b:'#a29d97',mortar:'#f1ede5',hut:'#e0a03c',hut_b:'#c5862a',tile:'#8a4a3a',mud:'#c2a077',mud_b:'#ab8a62'},
    {digger:'#4c7fc0',digger_b:'#3a68a4',stripe:'#f3ead6',brick:'#96503f',brick_b:'#7d4033',mortar:'#dcc9b4',hut:'#d95f4c',hut_b:'#bd4b3a',tile:'#3f4a55',mud:'#a98a6a',mud_b:'#937556'}]},
  // slot: piano
  // The grand piano: the concert starts in seven minutes, and the pianist has stage fright and is hiding in the piano.
  // Its palettes repaint the piano, the wood inside its lid, the curtain, the stage and the box.
  {name:'piano',cat:'objects',file:'real/piano.glb',screws:[180,204,228,258],view:{az:-0.62,pol:1.06},look:'concert',palettes:[null,
    {piano:'#f6f2ea',veneer:'#e0b277',veneer_b:'#c4925a',curtain:'#2f4f9a',curtain_b:'#233c78',fringe:'#f0d28a',fascia:'#233c78',loge:'#e8ecf2',loge_b:'#2f4f9a',stage:'#a97450',stage_b:'#996544',stage_c:'#b9845e',joint:'#5f3f2c'},
    {piano:'#7a1f34',veneer:'#e8a45c',veneer_b:'#c9823f',curtain:'#1f7a63',curtain_b:'#175c4b',fascia:'#175c4b',loge:'#f3e2bd',loge_b:'#1f7a63',stage:'#d9b07a',stage_b:'#caa06a',stage_c:'#e5bf8b',joint:'#8f6a42'},
    {piano:'#33507f',veneer:'#f0d9b0',veneer_b:'#d9ba86',curtain:'#e0963a',curtain_b:'#b97427',fringe:'#fff0c4',fascia:'#6b3f63',loge:'#f7e6da',loge_b:'#6b3f63',stage:'#8f6a63',stage_b:'#805d57',stage_c:'#9d7870',joint:'#4d3632'}]},
  // slot: whale
  // The whale has the hiccups, and that's bad news for the café in its belly.
  // Its palettes repaint the whale, the sea, the houses in its belly, the awning and the boats.
  {name:'whale',cat:'animals',file:'real/whale.glb',screws:[180,204,228,258],view:{az:-0.42,pol:1.12},look:'ocean',palettes:[null,
    {whale:'#7a6fa8',whale_b:'#5d5390',belly:'#f6ead9',belly_b:'#cdb9c2',sea:'#3f7fb8',sea_b:'#6fa5d0',deep:'#5b9ad0',bay:'#4a86ad',wall:'#fbf3e4',wall_b:'#f0987a',wall_c:'#f3cf7a',roof:'#5f6fa0',roof_b:'#4c5a86',awning:'#f0a63c',boat:'#f0a63c',boat_c:'#7b3f61',door:'#a8443c'},
    {whale:'#dde4e6',whale_b:'#94adbb',belly:'#fbf3ea',belly_b:'#e3b9ae',sea:'#1f9a8d',sea_b:'#58bfa9',deep:'#3fb8a6',bay:'#2f8f86',wall:'#f7e3cf',wall_b:'#e07a5f',wall_c:'#81b29a',roof:'#3d5a80',roof_b:'#2f4766',awning:'#2a6fa8',boat:'#2a6fa8',boat_c:'#c8553d',door:'#e0a030'},
    {whale:'#2f8f8a',whale_b:'#20706e',belly:'#f8efd4',belly_b:'#cfcfa6',sea:'#4a68a8',sea_b:'#7c93c8',deep:'#6a86cc',bay:'#5674a8',wall:'#fdf4ea',wall_b:'#f2b5c0',wall_c:'#a9d3c5',roof:'#a8466a',roof_b:'#8a3656',awning:'#a8466a',boat:'#f2c14e',boat_c:'#7a2f4f',door:'#3b6ea0'}]},
  // slot: icecream
  // The ice-cream cart (Meeuw 7): it's 37 degrees, and the penguins only took the job for its freezer. Its palettes repaint the tricycle, its
  // canopy, the bathing hut, the towels and the sea.
  {name:'icecream',cat:'objects',file:'real/icecream.glb',screws:[180,204,228,258],view:{az:-0.55,pol:1.08},look:'beach',palettes:[null,
    {cart:'#23a7ad',cart_b:'#fff6df',trim:'#ee7a4f',awn:'#f9c13c',awn_b:'#fffaf0',hut:'#e8694a',hut_b:'#fdf6e6',towel:'#ea5f7d',sea:'#3a8fce',sea_b:'#86bfe6',deep:'#74b4e8'},
    {cart:'#d5402f',cart_b:'#fdf6ea',trim:'#2f4f86',awn:'#2f4f86',awn_b:'#fffaf0',hut:'#4fa07a',hut_b:'#fbf4dc',towel:'#f0b63a',sea:'#4cc0a8',sea_b:'#94ddc9',deep:'#7ddcc6'},
    {cart:'#f4c02e',cart_b:'#fff8e2',trim:'#7d5bb0',awn:'#8a63bd',awn_b:'#fff9ee',hut:'#ef7f9f',hut_b:'#fff6ec',towel:'#3f9fd6',sea:'#2f7fb8',sea_b:'#6fb0dc',deep:'#66a8e0'}]},
  // slot: ufo
  // The UFO (Villa Klara 7): the aliens are bringing the cow back, she was too much work. Its palettes repaint the saucer and its patches, her
  // curtains and wallpaper, the aliens and the meadow.
  {name:'ufo',cat:'space',file:'real/ufo.glb',screws:[180,204,228,258],view:{az:-0.5,pol:1.12},look:'meadow',palettes:[null,
    {hull:'#f4d06a',ring:'#2f9a9a',trim:'#f2874e',patch:'#4b3a4f',cloth:'#3aa39b',cloth_b:'#fff6df',paperwall:'#bfe0cf',alien:'#b58ad6',alien_b:'#ee86a8',beam:'#ffe08a',grass:'#4f9471',grass_b:'#3a7664',grass_c:'#79b57b'},
    {hull:'#c9b5ea',ring:'#ee7d3e',trim:'#5fc4b6',patch:'#fff4e2',cloth:'#7d5bb5',cloth_b:'#fff4dd',paperwall:'#f6d59a',alien:'#6cc7d8',alien_b:'#f0c04a',beam:'#c6b6ff',grass:'#6f9c55',grass_b:'#557f49',grass_c:'#9cba63'},
    {hull:'#e2574c',ring:'#33508a',trim:'#f3d27a',patch:'#fdf1dc',cloth:'#33508a',cloth_b:'#fdf3de',paperwall:'#b9d3ec',alien:'#a4d65e',alien_b:'#f29a4a',beam:'#9fe8ff',grass:'#4d8b85',grass_b:'#386c70',grass_c:'#77b09b'}]},
  // slot: jukebox
  // The jukebox: as big as a house, in the wall of a night café. A band of crickets plays everything live, and somebody has picked the same song
  // for the hundredth time. Its palettes repaint the jukebox and its light, the café's walls, floor and leather, and the van in the alley.
  {name:'jukebox',cat:'machines',file:'real/jukebox.glb',screws:[168,192,228,258],view:{az:0.42,pol:1.12},look:'diner',palettes:[null,
    {body:'#1f8f97',body_b:'#14646f',trim:'#fdf1dc',cloth:'#7a4a6a',tube:'#ff7ac0',tube_b:'#ffd257',neon:'#ffe066',neon_p:'#7af0ff',curtain:'#a8324a',tiles:'#f4e6e0',tiles_b:'#8c3f56',plaster:'#e58f74',plaster_b:'#fbe9d2',brick:'#6a5c84',brick_b:'#5a4d74',mortar:'#4a3f63',seat:'#1f8f97',bar:'#c9566a',awning:'#e9d8a8',van:'#d9803a',booth:'#2f8f6a'},
    {body:'#8a5230',body_b:'#623820',trim:'#f1dfb4',cloth:'#4f6a3a',tube:'#b8f05a',tube_b:'#ffb43c',neon:'#ffb454',neon_p:'#9dff8a',curtain:'#2f6a5a',tiles:'#efe3c4',tiles_b:'#6f5236',plaster:'#5f8455',plaster_b:'#efe2be',brick:'#a0624a',brick_b:'#8e543f',mortar:'#744536',seat:'#d99a2e',bar:'#7f4a30',awning:'#c8553a',van:'#4f8a5a',booth:'#d9a02e'},
    {body:'#4a3f9c',body_b:'#332a74',trim:'#e6e8fb',cloth:'#5a3a78',tube:'#54e2ff',tube_b:'#ff62d0',neon:'#ff86e0',neon_p:'#8fa8ff',curtain:'#25407c',tiles:'#dfe2f2',tiles_b:'#4a4478',plaster:'#8a72b8',plaster_b:'#ece4f6',brick:'#47607e',brick_b:'#3b526e',mortar:'#2f435c',seat:'#ee7f5e',bar:'#3d8fa8',awning:'#f0a48c',van:'#c94f86',booth:'#3f62b8'}]},
  // slot: farm
  // farm: a pumpkin as big as the barn it grew out of, with the barn's roof for a hat. Its palettes repaint the pumpkin, the barn, the tractor and the land
  {name:'farm',cat:'houses',file:'real/farm.glb',screws:[168,192,228,258],view:{az:0.42,pol:1.08},look:'harvest',palettes:[null,
    {pumpkin:'#e9e3d3',pumpkin_b:'#cfc7b4',flesh:'#f7c987',stem:'#8a9a5a',barn:'#2f4a52',barn_b:'#243b42',trim:'#f4efe2',tiles:'#d0703c',tiles_b:'#b85c30',ridge:'#a04e2a',letter:'#fff3d6',tractor:'#d8482f',tractor_b:'#2f5f8a',rim:'#f6efe0',grass:'#a3a84c',grass_b:'#8c923e',autumn:'#d9482f',autumn_b:'#b5352c',autumn_c:'#ef8f35'},
    {pumpkin:'#d9a521',pumpkin_b:'#bd8a16',flesh:'#ffe08a',stem:'#6f8f45',barn:'#4f7a4a',barn_b:'#41683e',trim:'#fbf2dc',tiles:'#6f5a8a',tiles_b:'#5e4b78',ridge:'#4f3f68',letter:'#ffe9b8',tractor:'#3b76b5',tractor_b:'#e8a23a',rim:'#d8452f',grass:'#8fae5a',grass_b:'#7a9a4a',autumn:'#c9702a',autumn_b:'#a84f2a',autumn_c:'#e3a03a'},
    {pumpkin:'#5f8f86',pumpkin_b:'#4b766f',flesh:'#ffb45e',stem:'#a3934a',barn:'#3a3431',barn_b:'#2b2725',trim:'#f2e4c4',tiles:'#c9524a',tiles_b:'#ae423d',ridge:'#933733',letter:'#ffeec4',tractor:'#ef8a2b',tractor_b:'#5a3f7a',rim:'#fdf0d2',grass:'#b0a455',grass_b:'#988d45',autumn:'#b5406a',autumn_b:'#8f3a6a',autumn_c:'#e07a4a'}]},
  // slot: duckfactory
  // The duck factory: where all the rubber ducks come from. One in ten thousand comes out real, and today it's number 70.000's turn.
  // Its palettes repaint the tiles, the saw-tooth roof, the chimneys, the brick, the truck and the machines; the ducks stay yellow.
  {name:'duckfactory',cat:'industry',file:'real/duckfactory.glb',screws:[189,210,231,264],view:{az:0.55,pol:1.05},look:'factory',palettes:[null,
    {tile:'#f2b0b4',tile_j:'#fdeeea',tile_d:'#a8506a',roof:'#2f8f8a',roof_b:'#257873',stack_b:'#2f8f8a',sign:'#6b2f4c',brick:'#d9b48a',brick_b:'#c9a277',brick_j:'#f3e3cc',truck:'#3f9a72',machine:'#7f6a9a',machine_b:'#ef8a5a',overall:'#a8506a',c_orange:'#2f8f8a'},
    {tile:'#f3e3c0',tile_j:'#fffaf0',tile_d:'#2c4a78',roof:'#33588c',roof_b:'#294873',stack_b:'#d9503f',sign:'#b8382f',brick:'#8d9098',brick_b:'#7c808a',brick_j:'#c9ccd0',truck:'#d9503f',machine:'#3f6f9c',machine_b:'#e0b13c',overall:'#33588c',paving:'#beb196',paving_b:'#9d9076'},
    {tile:'#4f9a78',tile_j:'#a9d6bd',tile_d:'#20503f',roof:'#7a4470',roof_b:'#66375e',stack_b:'#ef8a3a',sign:'#4a2348',brick:'#efe0c6',brick_b:'#e0cfb0',brick_j:'#fffaf0',truck:'#ef8a3a',machine:'#54618c',machine_b:'#e2647a',overall:'#7a4470',floor:'#d2c6ba',paving:'#aca5a1',paving_b:'#8b8480'}]},
  // slot: treehouse
  // The treehouse: GEEN KINDEREN (no children). The parents have locked themselves in, and the children are calling them down to dinner.
  // Its palettes change the season with the leaves and the grass, and repaint the huts, their roofs, the slide and the awning.
  {name:'treehouse',cat:'houses',file:'real/treehouse.glb',screws:[180,204,228,261],view:{az:0.5,pol:1.02},look:'treetops',palettes:[null,
    {leaf:'#e08a34',leaf_b:'#efb343',leaf_c:'#c2602c',grass:'#a9ac58',grass_b:'#8c9145',hut:'#3f7f86',hut_b:'#356e75',hut2:'#b5493c',hut2_b:'#a03f34',roof:'#6b4030',roof_b:'#5a3527',roof2:'#5b7f4a',roof2_b:'#4d6d3e',slide:'#4fa3b8',slide_b:'#f0b43c',awning:'#3f7f86',cloth_b:'#e0913a',scooter:'#c9483c'},
    {leaf:'#f2a3b8',leaf_b:'#fbc9d3',leaf_c:'#dc7f9c',grass:'#9cc873',grass_b:'#82b05c',hut:'#4f8fd0',hut_b:'#447fbb',hut2:'#f0c04a',hut2_b:'#dfad38',roof:'#f4ead8',roof_b:'#e2d4bc',roof2:'#7a5aa0',roof2_b:'#6a4c8e',slide:'#e2566a',slide_b:'#4f8fd0',awning:'#7a5aa0',cloth_b:'#4f8fd0',scooter:'#e2566a',bark:'#7a5a52',bark_b:'#634740'},
    {leaf:'#3f8f7a',leaf_b:'#63ad86',leaf_c:'#2f7568',grass:'#6fa57a',grass_b:'#5a8d66',hut:'#f0e6cf',hut_b:'#dccfb2',hut2:'#e27a3f',hut2_b:'#cf6b33',roof:'#b8433f',roof_b:'#a03835',roof2:'#2f5d7c',roof2_b:'#274f6a',slide:'#8a5aa6',slide_b:'#f0b43c',awning:'#b8433f',cloth_b:'#3f8f7a',scooter:'#f0b43c'}]},
  // slot: submarine
  // The submarine: the Aalscholver 7 is looking for the ocean and has been lost in the village pond for a week. Nobody has the heart to tell the crew.
  // Its palettes repaint the submarine and the crowd's things, and change the season: a misty summer, a golden autumn, blossom in spring, and snow (nobody will tell them in winter either).
  {name:'submarine',cat:'vehicles',file:'real/submarine.glb',screws:[180,204,228,258],view:{az:-0.42,pol:1.08},look:'pond',palettes:[null,
    {hull:'#f0b52f',hull_b:'#fbf4e2',keel:'#2f4b6b',deck:'#8f5f40',bill:'#e0703a',pond:'#4f7f8c',pond_b:'#9dbcba',deep:'#7aa6a8',grass:'#b0a24c',grass_b:'#8f8038',leaf:'#dd8d36',leaf_b:'#ecb04c',leaf_c:'#bb642a',reed:'#a58c46',lily:'#8f9a48',bloom:'#c9584a',soil:'#75543f',soil_b:'#604332',soil_c:'#8f6b4e',cart:'#a8443c',awn:'#a8443c',cloth:'#5f7fa0'},
    {hull:'#23858c',hull_b:'#f6e2c6',keel:'#5a2f45',deck:'#d9b284',bill:'#f2a08a',pond:'#4aa3b8',pond_b:'#a2d8dc',deep:'#6cc2d0',grass:'#9ccd68',grass_b:'#7fb352',leaf:'#f0aabd',leaf_b:'#fad2db',leaf_c:'#d98aa2',reed:'#6fa85a',lily:'#5fb06a',bloom:'#fff0c4',soil:'#a27a5a',soil_b:'#8a6448',soil_c:'#bb936f',cart:'#e07a94',awn:'#e07a94',cloth:'#7a8fd0'},
    {hull:'#3f568f',hull_b:'#f4dcd2',keel:'#8c2f3a',deck:'#a98a78',bill:'#f2c14e',pond:'#7fb0c8',pond_b:'#d2e8f0',deep:'#94c4d8',grass:'#dbe6ec',grass_b:'#bccdd8',leaf:'#d3e2e6',leaf_b:'#f2f7f8',leaf_c:'#a9c2c8',reed:'#b79f74',lily:'#c4dcdc',bloom:'#e8788a',soil:'#6d5a5c',soil_b:'#58484c',soil_c:'#87716f',cart:'#d0483c',awn:'#d0483c',cloth:'#4f8f86'}]},
  // slot: classroom
  // classroom: a papier-mâché volcano for the science fair that turns out to work. Its palettes repaint the volcano, the lava, the walls and the floor
  {name:'classroom',cat:'rooms',file:'real/classroom.glb',screws:[168,192,225,258],view:{az:0.5,pol:1.05},look:'school',palettes:[null,
    {wall:'#f3d98c',wall_b:'#c9823f',mount:'#6f6a86',mount_b:'#5d5873',lava:'#6fbf2c',lava_b:'#d3f060',crust:'#4f9a2a',lino:'#cdbfa6',lino_b:'#b9a98d',hall:'#e8a58a',hall_b:'#b5574a',brick:'#c8a06a',brick_b:'#b78d57',brick_c:'#d6b27e',door:'#3f6f8c',trim:'#6b4a3a'},
    {wall:'#a9c4e8',wall_b:'#5f7fc0',mount:'#7a4a5c',mount_b:'#663a4c',lava:'#e23a80',lava_b:'#ffb3d2',crust:'#c22f74',lino:'#e6d8c8',lino_b:'#d2c0ac',hall:'#cfc0e6',hall_b:'#7d68ac',brick:'#8a8f9c',brick_b:'#7a7f8c',brick_c:'#9ca1ad',door:'#f0b43c',trim:'#f6f1ea'},
    {wall:'#f0b7a4',wall_b:'#a84a58',mount:'#3f5f6a',mount_b:'#33505a',lava:'#f09a12',lava_b:'#ffe07a',crust:'#b9600c',lino:'#a9bcb4',lino_b:'#93a89f',hall:'#f1dfb0',hall_b:'#d99a3a',brick:'#e9e0d0',brick_b:'#d8cdb9',brick_c:'#f5eee2',door:'#3f8a72',trim:'#4f3d4a'}]},
  // slot: balloon
  // The hot-air balloon: the Leeuwerik is stuck on the church spire and leaks, and only the hot air of the mayor's speech keeps it up. Its palettes
  // repaint the balloon and the church, and change the season: spring, high summer, a golden autumn and a pale blossom morning.
  {name:'balloon',cat:'vehicles',file:'real/balloon.glb',screws:[180,204,228,258],view:{az:-0.4,pol:1.12},look:'village',palettes:[null,
    {bal:'#1f8f96',bal_b:'#ffd45e',band:'#7a2f3f',band_t:'#fbf0da',wall:'#fbf6ee',brick:'#c9a06b',brick_b:'#b58a56',spire:'#6d7fa0',slate:'#a8553f',slate_b:'#bd6a50',door:'#7a2f3f',leaf:'#4f9a5a',leaf_b:'#6db56a',grass:'#8fb552',paving:'#c4b6a4',paving_b:'#a89986',cloth:'#1f8f96',crypt:'#8fa3a5',crypt_b:'#768b8e',pew:'#7d5238'},
    {bal:'#8658ad',bal_b:'#f9cbd8',band:'#e0a02f',band_t:'#4a2f63',wall:'#f7dfc0',brick:'#a8697a',brick_b:'#925667',spire:'#4f9a80',slate:'#6a5f86',slate_b:'#7d7299',door:'#5b3f7c',leaf:'#f0a8bf',leaf_b:'#fbd3de',grass:'#94c46a',paving:'#cfc2c4',paving_b:'#b3a4a8',cloth:'#8658ad',crypt:'#a39a86',crypt_b:'#8b8270',pew:'#b57a4c'},
    {bal:'#3f8f56',bal_b:'#fbe3b0',band:'#c9502f',band_t:'#fff1cf',wall:'#ead9b8',brick:'#8b8f98',brick_b:'#797d87',spire:'#c08a4a',slate:'#5b4a44',slate_b:'#6d5a52',door:'#a8442f',leaf:'#e0912f',leaf_b:'#efb850',grass:'#a9ad55',paving:'#c0b199',paving_b:'#a5957c',cloth:'#c9502f',crypt:'#a88f86',crypt_b:'#91786f',pew:'#6f4a34'}]},
];

// A model's bytes. The build gzips the .glb files (scripts/build.mjs) under the same name, to about a third; the source folder has
// them as they are. The first two bytes tell which it is.
async function fetchGlb(url){
  const r=await fetch(url);if(!r.ok)throw new Error(`HTTP ${r.status}`);
  const b=await r.arrayBuffer(),h=new Uint8Array(b,0,Math.min(2,b.byteLength));if(h[0]!==0x1f||h[1]!==0x8b)return b;
  return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}

const REAL={parts:{},loads:{},has(name){return!!this.parts[name]},
  // One model, or every model without a name (the inspector and the scripts)
  load(name){
    if(!name)return Promise.all(REAL_MODELS.map(m=>this.load(m.name)));
    if(this.loads[name])return this.loads[name];
    const m=REAL_MODELS.find(m=>m.name===name);if(!m)return Promise.reject(new Error(`Unscrew: no 3D model "${name}"`));
    const p=this.loads[name]=new Promise((res,rej)=>fetchGlb(m.file).then(b=>new THREE.GLTFLoader().parse(b,'',g=>{try{this.parts[name]=prepReal(g.scene,m.file);res()}catch(e){rej(e)}},rej))
      .catch(rej)).catch(e=>{throw new Error(`Unscrew: couldn't load ${m.file} (${e&&e.message||e})`)});
    p.catch(e=>{console.error(e);if(this.loads[name]===p)delete this.loads[name]}); // a later call tries again
    return p}};

// The loaded scene as templates: geometry stays shared between levels (disposeTree() leaves it alone),
// every level gets its own materials, because a falling part fades its own.
const realName=o=>o.userData.name||o.name;
function shareGeo(g){g.userData.shared=true;return g}
function prepReal(scene,file){
  scene.updateMatrixWorld(true);const parts=[];
  for(const node of scene.children){
    if(!node.isMesh)throw new Error(`${file}: part "${realName(node)}" must be one mesh with one material`);
    const t={name:realName(node),geo:shareGeo(node.geometry),mat:node.material,pos:node.position.clone(),quat:node.quaternion.clone(),scale:node.scale.clone(),
      static:!!node.userData.static,minCx:+node.userData.minCx||0,slots:[],decor:[],proxy:null};
    for(const c of node.children){const nm=realName(c);
      if(/^screw/i.test(nm))t.slots.push({p:c.position.clone(),n:V(0,1,0).applyQuaternion(c.quaternion).normalize(),force:!!c.userData.force,minCx:+c.userData.minCx||0});
      else if(/_proxy$/.test(nm)&&c.isMesh){c.updateMatrix();const g=c.geometry.clone();g.applyMatrix4(c.matrix);t.proxy=shareGeo(g)}
      else{c.traverse(o=>{if(o.isMesh)shareGeo(o.geometry)});t.decor.push(c)}}
    parts.push(t)}
  return parts}
// A glowing material (emission in Blender) glows in its own colour, so a palette recolours the glow too
function paintMat(m,pal){const c=m.clone();if(pal&&pal[m.name]){c.color.copy(srgb(pal[m.name]));if(c.emissive&&c.emissive.getHex())c.emissive.copy(c.color)}return c}

// The generator for a model: gen(R, cfg) fills BLD (kit.js) with its parts
function realGen(m){return(R,cfg)=>{
  const parts=REAL.parts[m.name];if(!parts)throw new Error(`Unscrew: ${m.file} isn't loaded yet (REAL.load('${m.name}'))`);
  const pal=m.palettes?R.pick(m.palettes):null,keep=o=>!(+o.userData.minCx>cfg.cx);BLD.cap=m.screws||null;BLD.view=m.view||null;BLD.look=m.look||null;
  for(const t of parts){if(t.minCx>cfg.cx)continue;
    const mesh=new THREE.Mesh(t.geo,paintMat(t.mat,pal));mesh.position.copy(t.pos);mesh.quaternion.copy(t.quat);mesh.scale.copy(t.scale);mesh.name=t.name;
    const p=regPart(mesh,t.proxy||t.geo,{static:t.static});p.label=t.name;if(mesh.material.transparent)mesh.castShadow=false; // glass
    for(const s of t.slots)if(s.minCx<=cfg.cx)addSlot(p,s.p,s.n,s.force);
    for(const d of t.decor){if(!keep(d))continue;const c=d.clone(true),drop=[];
      c.traverse(o=>{if(o!==c&&!keep(o))drop.push(o);if(o.isMesh){o.material=paintMat(o.material,pal);o.receiveShadow=true;o.castShadow=!o.material.transparent}});
      drop.forEach(o=>o.parent&&o.parent.remove(o));mesh.add(c)}
    mesh.updateMatrixWorld(true)}}}

const GENS_REAL=REAL_MODELS.map(m=>[m.name,realGen(m),m.cat]);
