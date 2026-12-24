# ZS Overhaul (v0.14.0, for ZERO Sievert 1.5.2)

Install: copy the twelve folders in `Mods` into `ZERO Sievert\Mods`, then switch them on in the game's Mods screen.
Each folder is separate, so any part can be switched off. For co-op, every player needs the same folders.

Blueprints: keep one in your backpack or stash, then craft at the hideout workbench under Extras (needs the Workshop module).
The blueprint is not used up. Machined Gun Parts are sold by the traders.

Hold H with a container or body open and move the mouse over items to pick them up (part of the Loot folder).
To use another key, open any container, click the bar under its grid and press a letter or a mouse button
(3 is the middle button, 4 and 5 are the side buttons). Click the bar again to cancel. The key is kept per save.
It only picks up: mods have no safe way to put items into a container. Ctrl+click or double-click does that in the normal game.

Tiers (the Tiers folder): found weapons, armor, backpacks and attachments can be T1 to T5, 10% to 50% better than normal.
A badge in the corner shows the tier. A gun with an asterisk is normal but has an upgraded part (T1 to T3) you can take off.
Each of the nine bosses has a 1% chance to drop a named legendary (T6, 60% better) weapon, and 1% for a named legendary backpack.
Upgraded gear is only found: no recipes, not sold by traders. Rate of fire never changes, a mod can't set it for one single gun.
Traders pay the normal price for tiered guns and armor. Lasers and torches have no tiers. Collection quests want normal items.
To change the drop rates, edit the numbers at the top of `Mods/ZS Overhaul - Tiers/init.script`.
With the Tiers folder off, tiered guns and armor turn normal. The game sets tiered backpacks (with what is in them), upgraded
attachments and legendaries aside in the save, and puts them in your stash in your own hideout when the folder is on again.

Pockets: T1 to T6 backpacks have 8, 16, 24, 32, 40 or 48 extra slots. The game's own bag can't grow, so they are on a screen of their own:
wear the backpack, right-click it and pick Open pockets. What is in the pockets has its normal weight and stays with that backpack when
you take it off, drop it or lose it. If you sell the backpack, the items come back to your bag. Backpacks don't go into pockets.
The number of rows is at the top of the Tiers `init.script`.

Weapon Looks (the Weapon Looks folder): new pictures and real names for all 72 guns and 291 attachments. It only changes looks and names,
so it can be switched on or off at any time. Quest texts and other written text still use the game's own gun names.

Bosses (the Bosses folder): five big enemies with their own pictures (see `new-bosses.png`).
- Brute: a giant mutant. About half of the raids outside the mall and the power plant have one.
- Behemoth (boss): slams the ground when you are close. A dark mark on the ground shows it almost a second before. Step back.
- Broodmother (boss): throws acid, hatches three spiders at two thirds and again at one third of its health, and its bite slows you.
  She lives in a nest on the Forest and Swamp maps (see `boss-nest.png`). It is there every raid, at another place each time, and never close to the
  train or an exit. When she is home a message says which way it lies, the egg sacs glow, and a pack with better loot lies behind her. She never leaves
  the nest: back off and she lets you go. Her webs slow you a little. When she is out, six smaller spiders keep the nest, with ordinary loot.
  To have her home every time, set `zsb_always = "zso_broodmother"` at the top of the Bosses `init.script`.
- Where our bosses live: Broodmother in the Forest and Swamp, Behemoth in the Makeshift Camp and Power Plant Outskirts, The Warden in the Industrial
  Area, City and Power Plant Outskirts. Only the Broodmother has a home of her own so far.
- Juggernaut: a big bandit with a PKM. His plates stop half of the damage from the front. Shoot him from the side or behind.
- The Warden (boss): plates stop more than half from the front, until half of his health is gone. Then they break and he calls three guards.
How often there is a boss: about one raid in four, and never two at once. That covers the game's own bosses too (Lazar, Orel, Arman, Phantom,
Kibba, Devil, Valentin, Dvornik, Commander Voss, Rot King), which the plain game puts in almost every raid. When a boss stays away, normal enemies
or the new variants hold its spot. A boss that one of your active quests needs is always there. The bunker's vault boss is not part of this.
Change `zsb_boss_chance` at the top of `Mods/ZS Overhaul - Bosses/init.script`. In co-op only the host's number counts.
In co-op a dead one shows one of the game's own bodies, because the game can't send a mod's picture safely.

Bunker (the Bunker folder): Object 12, a sealed bunker under the Industrial Area map. A message tells you which way the hatch lies when you
leave the train. It moves from raid to raid, and it opens with an Object 12 keycard: 45,000 at the Bar, Green Army and Crimson traders (it shows
up when they restock), or a rare find on bosses and in safes. One card opens the hatch once, for everybody in the raid.
Behind it: a guard post held by armored bandits, dark labs full of mutants, and a vault. Opening the vault wakes The Warden or the Broodmother and
sets off an alarm: three groups of guards arrive in the rooms behind you, the last one with a Juggernaut. The vault holds two containers of its own
with good guns, armor and backpacks. About half of that gear is T1 to T5 (needs the Tiers folder), and blueprints turn up too.
To play without the keycard, set `zsk_keycard = false` at the top of `Mods/ZS Overhaul - Bunker/init.script`. The price, the maps, the darkness
and the alarm times are there as well. In co-op everybody needs the same numbers.

Last Train (the Last Train folder): a freight yard around the train stop of the Industrial Area map. Use the red station phone near the train to call
the night train. Leave the phone alone and it is a normal raid.
- The clock is at the top of the screen: the train comes in after 5 minutes and leaves 2 minutes later, with a radiation storm building behind it.
- Three ways out: the train (close and fast, but only for those 2 minutes), or one of the two far gates, open all the time and each held by three bandits.
- Sealed wagons unlock when you call. Ghouls come at 4:00, 5:30 and 6:30, and it gets dark.
- The depot has the best loot (rare and legendary weapon boxes and a strongbox) and three guards. It needs power from the signal box: the switch holds
  for 45 seconds, or as long as somebody stays beside it. The depot also keeps the storm out if you miss the train.
The times, the darkness and the number of enemies are at the top of `tools/last_train/init.script` and of the folder's own `init.script`.
In co-op everybody needs the same numbers.

Co-op (the Co-op folder): when a player who joined sleeps, the clock moves for the whole squad and everybody gets a message with the new time.
In the plain game only the host's sleep does that. If several players sleep at the same moment, the longest sleep counts, they don't add up.
If the host is in a raid while you sleep in the hideout, the clock stays as it is. The host and the sleeper both need this folder.

Test Room (the Test Room folder): a plain underground room for trying out walls before the real bunker is built. No key and no loot.
On the Forest, Makeshift Camp, Industrial Area and Swamp maps an open hatch lies near the train. Two ghouls wait in the left
part and a bandit in the right part, and they are sent to you every 15 seconds. The box on the left of the screen shows a room
code. In co-op it also says if your room is the same as the host's. Switch the folder off when you don't need it.

New in v0.14.0: the Broodmother's nest, and each of our bosses keeps to its own maps (Bosses folder).
New in v0.13.0: the Last Train folder. The other folders are unchanged.
New in v0.12.0: bosses in about one raid in four instead of every raid, other enemies in the empty spots (Bosses folder).
New in v0.11.0: the Co-op folder. The other folders are unchanged.
New in v0.10.1: all guns and attachments redrawn with cleaner, more detailed shapes (Weapon Looks folder). The other folders are unchanged.
New in v0.10.0: the Bunker folder, and better tier odds in its vault (Tiers folder). The other folders are unchanged.
New in v0.9.1: the bandit in the test room wakes up, moves and shoots (Test Room folder). Every player needs the update.
New in v0.9.0: the Test Room folder. The other folders are unchanged.
New in v0.8.0: tiered backpacks have pockets with extra slots (Tiers folder).
New in v0.7.2: in co-op, the joining player sees the new squads, the new mutants and their bodies correctly (Enemies folder).
New in v0.7.1: a Bloater's burst stays at its body instead of sliding to the right (Enemies folder).
New in v0.7.0: the Bosses folder. The other folders are unchanged.
New in v0.6.3: fixes the co-op crash when a Bloater bursts (Enemies folder). Every player needs the update.
New in v0.6.2: Weapon Looks loads again. The game refused a script line that was too long.
New in v0.6.1: every bandage, the anti-rad pills and the anti bleed gel stack to 4 (Loot folder).
New in v0.6.0: the Weapon Looks folder.
New in v0.5.0: the Tiers folder.
New in v0.4.3: bigger stacks (Loot folder). One-cell first aid kits 5, the four-cell Professional medikit 2, injectors 3,
one-cell food 3, bigger food and drinks 2. Bandages, pills, grenades and anything that already stacked higher are unchanged.
New in v0.4.2: the loot key can be a mouse button.
New in v0.4.1: the loot key can be changed.
New in v0.4.0: hold H to loot.
New in v0.3.2: the new mutants keep their colours in every pose, and the Alpha Wolf fights alone instead of running away.
New in v0.3.1: fixes the crash when learning a blueprint, and recipes that never showed at the workbench.
New in v0.3.0: six new mutants (Howler, Bloater, Blood Blink, Alpha Wolf, Venom Spider, Ironhide Boar), recoloured clothes for the
six new human squads, those squads show up about twice as often, and blueprints drop from more places.

Tune: change the numbers at the top of `tools/build.py`, run it, then run `tools/test_scripts.js`.
The Tiers folder has its own pair: `tools/build_tiers.py` and `tools/test_tiers.js`.
The Bosses folder too: `tools/build_bosses.py` and `tools/test_bosses.js`. Its pictures are drawn by `tools/bosses/art.py`.
The Test Room folder: draw the plan in `tools/build_room.py`, run it, then run `node tools/test_room.js`.
The Bunker folder: draw the plan in `tools/build_bunker.py`, run it, then run `node tools/test_bunker.js`. Its pictures are drawn by `tools/bunker/props.py`.
The Last Train folder: draw the depot's plan in `tools/build_last_train.py`, run it, then run `node tools/test_last_train.js`. Its pictures are drawn by `tools/last_train/pictures.py`.
The Co-op folder is written by hand: change its `init.script`, then run `node tools/test_coop.js`.
Weapon Looks has its own too: `tools/build_looks.py <reference folder>` and `node tools/test_looks.js <reference folder>`. The pictures are
drawn as text in `tools/looks/`, the names are in `tools/weapon_names.json` and `tools/build_looks.py`. The reference folder holds the
game's own data and pictures, which are not in this repository.
