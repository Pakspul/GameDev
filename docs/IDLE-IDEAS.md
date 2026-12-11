# Idle games: what makes them fun, and what to avoid

Notes from a discussion on 5 December 2026, after Skyloop, the arcade's first idle game. They are the yardstick for every idle game we make. The first game built on them is [Driftlight](DRIFTLIGHT.md).

## Why Skyloop goes flat

At hour 5 of Skyloop you do exactly what you did in minute 5. There is one action (merge), one currency (coins) and one decision (buy the top plane). The airfields change the scenery but not the rules. Progress means bigger numbers on the same loop.

Candy Box is the opposite. The candy counter only gets things started. What you remember is the shop appearing, then the map, your first quest, the lollipop farm. **What makes an idle game fun isn't the numbers. It's the game changing as you play.**

## What makes idle progression feel good

Good idle games have most of these five things. AdVenture Capitalist has about one.

1. **The game keeps unfolding.** Every so often a whole new thing to do appears, and the screen itself grows. The best feeling in the genre is "wait, there's *more*?" (Candy Box, A Dark Room, Universal Paperclips.)
2. **You can see what's coming, but not clearly.** There's a greyed-out "???" building, a locked door on the map, a rumour. That gives you a goal that isn't a number.
3. **Automation is a promotion.** The job you did by hand becomes a machine's job, and you get a new job. Your attention keeps moving to whatever is new and never has to repeat itself. This is the "feeling of doing stuff and adding value".
4. **More than one resource, so spending is a choice.** Candy Box's candies can be eaten for health, thrown, or spent in the shop. With a single currency, the decision makes itself.
5. **An active part that spends what idling earned.** Candy Box's quests and A Dark Room's expeditions work like this. Idle time builds up supplies, a short active mode uses them, and it pays back things idling can't make: new resources, recipes, map areas, people. That loop drives the whole game: **idle time prepares, adventures discover, discoveries unlock new idle income.**

There's also one structural trick: **expand instead of resetting.** When you move to a new area, the old one keeps running on its own, so your world grows instead of starting over. (Skyloop's airfields could have worked this way.)

## Prestige: when it works

| Works | Doesn't |
|---|---|
| A reset unlocks new rules, a new branch or challenges | A reset gives ×1.5 and you replay the same two hours |
| The next run is fast, and you skip what you already know | Grinding the reset currency becomes the main content |
| You choose when to reset, and you can see what you'll get | Prestige is the only way past a wall the designer put there |

Prefer expansion to prestige. If a game has a reset at all, it should change the game, and nothing you built should be lost for nothing.

## Dark patterns specific to idle games

The [mission](../MISSION.md) already rules out ads, timers that stop you, notifications and anything for sale. These ones are specific to idle games:

| Dark pattern | Honest alternative |
|---|---|
| Waiting walls: the best move is closing the game for hours | While the game is open there's always something useful to do. When waiting really is the move, the game says how long |
| Offline earnings capped at about 2 h, so you check in all day | A long cap (Skyloop: 8 h) or a whole day, so nobody has to come back often |
| Number inflation: 1.4e57 coins that mean nothing | Several resources in readable ranges. Add a new resource instead of a bigger exponent |
| Endless +5% upgrades you buy because you can | Fewer, bigger upgrades that change how things work |
| No end, so you play until you burn out | An ending, or endless content that is really new (new places, new rules), not the same numbers made bigger |
| Decay, or losing things while you're away | Never |
| Hidden maths | Show the rates, and what an upgrade will do before you buy it |

The test for every design decision: **is the game ever better closed than open?**

## Three directions we discussed

**A. Base camp and expeditions** (the Candy Box / A Dark Room line). **Chosen**, set in space: see [DRIFTLIGHT.md](DRIFTLIGHT.md).
- A camp idles in resources. You pack an expedition with what you've gathered and travel a map in fog, with short encounters and finds.
- Discoveries bring new resources, recipes, and specialists. New outposts keep producing after you move on.
- The fog on the map is literally the horizon.

**B. The workshop that grows** (the Paperclips line: phases). Kept for later.
- A tinkerer makes parts by tapping, then builds machines that make parts, then machines that build machines, then fills orders for towns on a map.
- Each phase changes the screen, and each earlier phase shrinks to one line ("Gears: 340/s, automated").
- If we build it: no free placement of conveyors (see the preferences below). The "layout" phase would have to be a puzzle with fixed spots, or be left out.

**C. A deeper Skyloop** (the cheapest path). Kept for later.
- Merging stays the first thing you do.
- Add routes on a world map to destinations that ask for certain planes. Routes pay in things coins can't buy: parts, passengers, new plane families.
- Airfields you leave stay open and keep flying. Research turns parts into rule changes: a bigger apron, automatic merging of low tiers.
- It might work better as a sequel or a second variant than as a change to Skyloop.

## The player's preferences (5 December 2026)

- **Automation yes, logistics no.** Dyson Sphere Program's automation is great, but placing logistics isn't: it's hard to decide "this goes here, because I can build that later". So **no belts, no routing and no free placement**: what a place makes is available everywhere, buildings grow in place instead of needing room, and taking something down refunds it fully, so an early choice can never be wrong for good.
- **Endless is fine** if there are a lot of hours of real content before the game starts to repeat itself.
- **Both kinds of session**: an hour on the couch, or five minutes a day for a few days. **Both must feel like adding value.** A short visit should always have a meaningful decision waiting (time away fills the stock), and a long one should have plenty to do.
- **Somewhat visual**, with Blender to make it look nice later.
- **Space**: galaxies, star systems, planets, black holes. Space is made for expansion.

## Practical notes

- **Content is the bottleneck, not code.** Every new layer is designed by hand. Keep content as data (places, buildings, research, encounters) so a new layer is mostly writing and numbers.
- **Pacing:** something new to *do* about every 5 minutes in the first hour, and every 20–40 minutes later on.
- **Balance with an autoplayer**, like Skyloop's: a bot plays the rules in Node, and the tests hold its pace to bands, so a change to a number can't quietly break the game.
