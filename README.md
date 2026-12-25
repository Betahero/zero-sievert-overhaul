# ZS Overhaul (v0.16.0, for ZERO Sievert 1.5.2)

Install: copy the twelve folders in `Mods` into `ZERO Sievert\Mods`, then switch them on in the game's Mods screen.
Each folder is separate, so any part can be switched off. For co-op, every player needs the same folders.
Then close the game and double-click `Screen files\Install screen files.bat`. See "Screen files" below.

Blueprints: keep one in your backpack or stash, then craft at the hideout workbench under Extras (needs the Workshop module).
The blueprint is not used up. Machined Gun Parts are sold by the traders.

Screen files (the `Screen files` folder): a mod can't change the game's own screens, so this part changes five of the game's screen files.
It gives you the bigger bag, putting items away with H, the settings page, the "Test map" button on the travel screen, and tracked items that lose their mark once you have enough.
- Install: close the game, double-click `Install screen files.bat`. It looks for the game by itself and only changes files of game version 1.5.2.
  The game's own files are kept in `ZS Overhaul backups` in the game folder. `Remove screen files.bat` puts them back.
- For co-op, every player runs it. The game compares these files when somebody joins.
- A game update, or "Verify" in Steam, takes the changes out again. Just run it again. If it says the game version is different, wait for a new
  version of the overhaul. The mod works without the screen files too: the bag then has its normal size, and what lay in the extra rows moves up.
- Start the game through Steam as always. Keep `Screen files` anywhere you like, it doesn't have to be in the game folder.

Hold H (part of the Loot folder): with a container, a body or the stash open, move the mouse over items to pick them up. Over the items in your
bag it puts them away. Without the screen files it only picks up from containers and bodies. Quest items only go into the stash.
To use another key, open the settings page, or click the bar under a container's grid and press a letter or a mouse button (3 is the middle
button, 4 and 5 are the side buttons).

Settings page: Settings in the main menu or the pause menu, then the button "ZS Overhaul settings". It has the loot key, whether it also puts
items away, how much tiered gear turns up, and how many raids have a boss. In co-op the host's settings count, only the loot key is your own.

Tracked items: the heart and the yellow border go away once your bag, worn gear and stash cover everything that asks for the item, and come back
when you have too few again. A trader's guns, ammo and attachments keep the mark.

Tiers (the Tiers folder): found weapons, armor, backpacks and attachments can be T1 to T5, 10% to 50% better than normal.
A badge in the corner shows the tier. A gun with an asterisk is normal but has an upgraded part (T1 to T3) you can take off.
Each of the game's nine bosses has a 1% chance to carry a named legendary (T6, 60% better) weapon, and 1% to drop a named legendary backpack.
A boss with a legendary weapon fights with it, hits 60% harder, and leaves that same gun behind.
Upgraded gear is only found: no recipes, not sold by traders. Rate of fire never changes, a mod can't set it for one single gun.
Traders pay the normal price for tiered guns and armor. Lasers and torches have no tiers. Collection quests want normal items.
For more or less of it, use the settings page. For anything finer, edit the numbers at the top of `Mods/ZS Overhaul - Tiers/init.script`.
With the Tiers folder off, tiered guns and armor turn normal. The game sets tiered backpacks (with what is in them), upgraded
attachments and legendaries aside in the save, and puts them in your stash in your own hideout when the folder is on again.

Bigger bag: a T1 to T6 backpack makes the bag 1 to 6 rows bigger while you wear it, 8 slots a row. Scroll with the mouse wheel. If you change to a
smaller backpack, rows with items in them stay until they are empty. Items the game hands out by itself (quest rewards, buying from a trader) only
use the first 11 rows. A trade is then refused and nothing is lost: move something down and try again.
Without the screen files the slots are pockets on a screen of their own: wear the backpack, right-click it and pick Open pockets. What is still in
pockets from an older version stays there, and Open pockets is offered until they are empty. If you sell the backpack, the items come back.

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
Change it on the settings page. In co-op only the host's choice counts.
In co-op a dead one shows one of the game's own bodies, because the game can't send a mod's picture safely.

Bunker (the Bunker folder): Object 12, a sealed bunker under the Industrial Area map. A message tells you which way the hatch lies when you
leave the train. It moves from raid to raid, and it opens with an Object 12 keycard. The Bar has one for 45,000
on the 7th, 14th, 21st and 28th day of the month, after the 7:00 restock. Otherwise it is a rare find: 3% on the game's own bosses, 5% on The
Warden, 0.3% in a safe. One card opens the hatch once, for everybody in the raid.
Behind it: a guard post held by armored bandits, dark labs full of mutants, and a vault. Opening the vault wakes The Warden or the Broodmother and
sets off an alarm: three groups of guards arrive in the rooms behind you, the last one with a Juggernaut. The vault holds two containers of its own
with good guns, armor and backpacks. About half of that gear is T1 to T5 (needs the Tiers folder), and blueprints turn up too.
To play without the keycard, set `zsk_keycard = false` at the top of `Mods/ZS Overhaul - Bunker/init.script`. The price, the sale days, the odds, the maps, the darkness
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

Test map (the Test Map folder): a tiny clearing for trying things out, with nobody in it. Press "Test map" at the top of the conductor's travel screen (needs the screen files).
The train stops there and two exits, marked by green smoke, are a few steps away. Stand in one for 5 seconds. In a squad the host picks the map.
- Inside the game the trip still counts as the Forest: same loading picture and weather, and Forest quests can count it.
- The size, the exits and the train stop are at the top of the folder's `init.script`. In co-op everybody needs the same numbers.

Co-op (the Co-op folder): when a player who joined sleeps, the clock moves for the whole squad and everybody gets a message with the new time.
In the plain game only the host's sleep does that. If several players sleep at the same moment, the longest sleep counts, they don't add up.
If the host is in a raid while you sleep in the hideout, the clock stays as it is. The host and the sleeper both need this folder.

New in v0.16.0: a tiny test map with its own button on the travel screen (new Test Map folder). Run `Install screen files.bat` again to get the button.
New in v0.15.4: fixes a second crash while loading into the Industrial Area (Last Train folder), and bosses that sometimes never showed up, such as the Behemoth at the Makeshift Camp (Bosses folder).

New in v0.15.3: fixes a crash while loading into a raid on any map (Bosses folder).
New in v0.15.2: a boss that has a legendary weapon fights with it, before it only sat in the loot (Tiers folder). Every player needs the update.
New in v0.15.1: Object 12 keycards are much rarer. Before, three traders each had two of them every morning (Bunker folder).
New in v0.15.0: the screen files (bigger bag, H puts items away, settings page, tracked items). Loot, Tiers and Bosses folders are new too.
New in v0.14.1: the Test Room folder is gone, the Bunker took its place. Delete `ZS Overhaul - Test Room` from your `Mods` folder. In co-op, every player does.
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
The Bunker folder: draw the plan in `tools/build_bunker.py`, run it, then run `node tools/test_bunker.js`. Its pictures are drawn by `tools/bunker/props.py`.
The Last Train folder: draw the depot's plan in `tools/build_last_train.py`, run it, then run `node tools/test_last_train.js`. Its pictures are drawn by `tools/last_train/pictures.py`.
The Co-op folder is written by hand: change its `init.script`, then run `node tools/test_coop.js`.
The Test Map folder is written by hand too: change its `init.script`, then run `node tools/test_testmap.js`.
Weapon Looks has its own too: `tools/build_looks.py <reference folder>` and `node tools/test_looks.js <reference folder>`. The pictures are
drawn as text in `tools/looks/`, the names are in `tools/weapon_names.json` and `tools/build_looks.py`. The reference folder holds the
game's own data and pictures, which are not in this repository.
Screen files: change the `.ui` files in `Screen files/files`. After a game update, check the five edits in `screens.ps1` against the new files and
replace the version and the checksums there. The script stops without changing anything while they don't match.
