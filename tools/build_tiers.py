"""Writes the module "ZS Overhaul - Tiers". Change numbers here, then run:
   python3 build_tiers.py <game gamedata folder>
Drop rates can also be changed at the top of the finished init.script."""
import json, math, os, re, struct, sys, zlib
GD = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Mods', 'ZS Overhaul - Tiers')
VER = 'v0.15.2'

def load(f):
    s = open(os.path.join(GD, f), encoding='utf-8-sig').read()
    s = re.sub(r'^\s*//.*$', '', s, flags=re.M)
    return json.loads(re.sub(r',(\s*[}\]])', r'\1', s))['data']

# ---------------- numbers to tune ----------------
BONUS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]        # T1 to T6
GEAR = [3, 1.3, 0.5, 0.15, 0.05]              # % of found weapons, armor and loose attachments that are T1 to T5
PACKS = [6, 2.6, 1, 0.3, 0.1]                 # % of found backpacks
POCKETS = [1, 2, 3, 4, 5, 6]                   # rows of 8 extra slots in T1 to T6 backpacks (a normal bag has 11 rows)
GUN_PARTS = 5                                 # % of found guns with one upgraded part, T1 to T3
LEGEND = 1                                    # % per boss for its legendary weapon, and again for a legendary backpack
MAX_CLASS = 8                                 # highest armor class a tier can reach (the best normal armor is 6)
PRICE = [1.5, 2, 3, 4.5, 6, 10]               # price of upgraded attachments and backpacks, times normal
VAULT = [24, 16, 9, 4, 1.5]                      # the same for everything in the Object 12 vault's own containers (Bunker folder)
NO_TIER_PACKS = ['backpack_santa']            # its huge joke stats would break with a bonus on top
# boss containers: legendary weapons {base: (name, text)}, legendary backpacks {base: name}
LEGENDS = {
 'arman': ({'vintar_bc':('Whisper',"Arman's own rifle. Nobody who heard it told the tale.")},
           {'backpack13':"Smuggler's Oath",'backpack1':'Humble Beginnings'}),
 'bandit_boss_lazar': ({'as_val':('Lazarus',"Lazar swore it would bring him back. It didn't.")},
           {'backpack9':'Last Day of School','backpack2':'Quickstep'}),
 'bandit_boss_valentin': ({'pkm':('Broken Heart','A gift from Valentin, one belt at a time.'),'groza_4':('Thunderhead','The storm that kept Zakov quiet.')},
           {'backpack15':"Valentin's Hoard",'backpack5':'Heavy Heart'}),
 'boss_condo': ({'hunt12':('Night Shift','Dvornik cleaned more than the stairwell.')},
           {'backpack3':"Caretaker's Burden",'backpack6':'Master Key'}),
 'bandit_boss_outpost': ({'svd':('Eagle Eye','Orel never needed a second shot.')},
           {'backpack8':'Featherweight','backpack4':'Nest Egg','backpack14':'High Perch'}),
 'killa': ({'rpk':('Closing Time','The last thing heard in the mall.')},
           {'backpack7':'Clearance Sale','backpack_un':'Lost Property'}),
 'phantom': ({'m1a':('Afterimage','You see the flash long after you should have ducked.')},
           {'backpack_ga_1':'Ghost Trail','backpack_cc_1':'Second Shadow'}),
 'commander_voss': ({'ak_74':('Event Horizon','Horizon issue, one of one. There is no way back from it.'),'barret_m82':('Final Argument','Voss kept it for conversations that had gone on too long.')},
           {'backpack11':"Commander's Reserve",'backpack_cc_2':'Horizon Line','backpack_cc_3':'Black Budget'}),
 'rotking': ({'ppsh_41_1':("Crown of Rot",'Seventy years in the dark, and still hungry.')},
           {'backpack10':'Plague Bearer','backpack_ga_2':"King's Ransom",'backpack_ga_3':'Throne Carrier'}),
}
# who leaves which boss container
BOSS = {'arman':'arman','bandit_boss_lazar':'bandit_boss','bandit_boss_valentin':'bandit_boss_city','boss_condo':'boss_condo','bandit_boss_outpost':'bandit_boss_outpost',
 'killa':'killa','phantom':'phantom','commander_voss':'horizon_commander_voss','rotking':'rotking'}
TINT = '#FFD98A'                              # legendary guns get a gold shine
# -------------------------------------------------
BADGES = ['#6FD06F', '#5AA9FF', '#C58BFF', '#FFA53D', '#FF5A4F', '#FFD54A']

weapons, parts, armors, packs, chests, npcs = (load(f) for f in ('weapon.json','w_mod.json','armor.json','backpack.json','chest.json','npc.json'))
guns = [k for k,v in weapons.items() if v['basic']['category'] == 'weapon' and 'weapon' in v]
legend_guns = {b:n for w,_ in LEGENDS.values() for b,n in w.items()}
legend_packs = {b:n for _,p in LEGENDS.values() for b,n in p.items()}
# Lasers and torches carry data that no mod function can copy. Lasers without it stop the game, so both stay normal.
SKIP = {'laser','torch'}

def lua(v):
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, (list, tuple)): return '[' + ','.join(lua(x) for x in v) + ']'
    if isinstance(v, str): return json.dumps(v)
    return str(int(v)) if v == int(v) else repr(v)

def slots(h):
    """The part's own attachment slots, then the free ones a high tier adds, in the order they open."""
    own = [[k,p['x'],p['y']] for k,p in sorted(h.items())]
    low = next((h[k]['y'] for k in ('att_1','att_2') if k in h), 4)
    top = next((h[k]['y'] for k in ('att_4','att_3') if k in h), low - 4)
    left = next((h[k]['x'] for k in ('att_1','att_3') if k in h), 5)
    right = next((h[k]['x'] for k in ('att_2',) if k in h), left + 7)
    guess = {'att_1':[left,low],'att_3':[left,low-3 if 'att_4' in h else top],'att_2':[right,low],'att_4':[right,min(top,low-4)]}
    return own, [[k]+guess[k] for k in ('att_1','att_3','att_2','att_4') if k not in h]

rows, compat = [], []
for k,v in parts.items():
    m = v['weapon_mod']; t = m['type']
    fits = [] if m['weapon_all'] else list(m['weapon_id'])
    extra_fit = ['zso_t6_'+g for g in fits if g in legend_guns]
    if extra_fit: compat.append([k, fits + extra_fit])
    if t in SKIP: continue
    stats = [m['acc'],m['damage'],m['ergo'],m['recoil'],m['reload_speed']]
    x = 0
    if t == 'magazine': x = m['magazine_size']
    if t == 'handguard': x = list(slots(m['handguard']))
    if t == 'silencer': x = m['silencer_sound']
    if t == 'scope': x = [m['scope_optic'],m['scope_glance_mouse_dis_mult'],m['scope_extend_view'],m['scope_mult_eff_range'],m['scope_image'] if m['scope_optic'] else 's_vuoto']
    if t not in ('magazine','handguard') and not any(stats): continue
    # A foregrip only fits a slot when its type is the slot's own name (the game's creator function never sets the slot).
    rows.append([k, 'att_1' if t == 'foregrip' else t] + stats + [x, v['basic']['sprite_inv'], v['basic']['sprite_ingame'], v['basic']['weight'], fits + extra_fit])

pack_rows = [[k, v['backpack']['weight'], v['backpack']['ergonomic'], v['backpack']['movement_speed'], v['basic']['sprite_inv'], v['basic']['sprite_ingame']]
             for k,v in packs.items() if k not in NO_TIER_PACKS]
armor_rows = [[k, v['armor']['class'], v['armor']['pierce'], v['armor']['anomaly']] for k,v in armors.items()]
gun_rows = [[b, n, d, weapons[b]['basic']['sprite_inv'], weapons[b]['basic']['sprite_ingame']] for b,(n,d) in legend_guns.items()]
drops = [[c, 'zso_t6_'+b, round(LEGEND/len(g), 3)] for c,(_,g) in LEGENDS.items() for b in g]
# The game picks an enemy's rounds by its gun, but always gives Voss his 5.45, so his other gun needs its own.
def rounds(npc, gun):
    w = weapons[gun]['weapon']
    return w['ammo'] if npc == 'horizon_commander_voss' and w['caliber'] != 'a545x39' else ''
boss_guns = [[BOSS[c], 'zso_t6_'+b, round(LEGEND/len(g), 3), rounds(BOSS[c], b)] for c,(g,_) in LEGENDS.items() for b in g]

def table(r): return ',\n'.join('    ' + lua(x) for x in r)

script = '''-- ZS Overhaul: Tiers
-- Found weapons, armor, backpacks and attachments can be T1 to T5. Bosses can drop named T6 gear.
if ( ModApiGetVersion() < 5 ) {
    ShowMessage("ZS Overhaul needs ZERO Sievert 1.5 or newer.")
    return
}

-- ---------- drop rates, safe to change ----------
-- Chance in percent for T1, T2, T3, T4, T5. The rest stays normal.
zso_gear_rates = @GEAR@
zso_pack_rates = @PACKS@
-- The same for containers in the vault of Object 12.
zso_vault_rates = @VAULT@
-- Chance in percent that a found gun has one upgraded part (T1 to T3).
zso_gun_part_chance = @GUN_PARTS@
-- Chance in percent that a boss fights with (and drops) its legendary weapon, and again for a legendary backpack: multiply by this.
zso_legend_luck = 1
-- Rows of pockets in T1 to T6 backpacks, for players without the overhaul's screen files. A row is 8 slots.
-- With the screen files the bag itself grows by 1 to 6 rows (that number is in ZS_vanilla/ui/zso_bag.ui).
zso_pocket_rows = @POCKETS@
-- Bonus of T1 to T6. 0.1 is 10%.
zso_bonus = @BONUS@
-- The highest armor class a tier can reach.
zso_max_class = @MAX_CLASS@
-- ------------------------------------------------

-- Everything below without "let" is on purpose: event functions can only see mod variables.
zso_price = @PRICE@
zso_colours = @BADGES@
zso_ready = false

-- attachment, type, accuracy, damage, ergonomics, recoil, reload, extra data, sprites, weight, guns it fits (none: all)
zso_parts = [
@PARTS@
]
-- backpack, carry weight, ergonomics, speed, sprites
zso_packs = [
@PACKROWS@
]
-- armor, class, melee protection, anomaly protection
zso_armors = [
@ARMORS@
]
-- legendary gun: made from, name, text, sprites
zso_guns = [
@GUNS@
]
-- legendary backpack: made from, name
zso_pack_names = [
@PACKNAMES@
]
-- normal attachments that also fit a legendary gun
zso_also_fits = [
@COMPAT@
]

zso_tenth = func(_v) {
    return Round(_v * 10) / 10
}
-- Good values grow, bad values shrink. "_low" is for stats where less is better.
zso_better = func(_v,_bonus,_low) {
    let _good = _v > 0
    if ( _low ) {
        _good = _v < 0
    }
    if ( _good ) {
        return zso_tenth(_v * (1 + _bonus))
    }
    return zso_tenth(_v * (1 - _bonus))
}

-- The game stops a loop when its function has run for a second, and the clock of the whole script starts at the top.
-- So every loop is in a function of its own, with one call per tier.
let _make_parts = func(_tier) {
    let _bonus = zso_bonus[_tier - 1]
    let _n = 0
    while ( _n < ArrayLength(zso_parts) ) {
        let _r = zso_parts[_n]
        let _id = "zso_t" + String(_tier) + "_" + _r[0]
        if ( ItemExists(_id) == false ) {
            let _slots = []
            if ( _r[1] == "handguard" ) {
                let _s = 0
                while ( _s < ArrayLength(_r[7][0]) ) {
                    ArrayPush(_slots,_r[7][0][_s])
                    _s += 1
                }
                -- T3 and T4 open one more slot, T5 two.
                let _more = 0
                if ( _tier > 2 ) { _more = 1 }
                if ( _tier > 4 ) { _more = 2 }
                _s = 0
                while ( _s < _more and _s < ArrayLength(_r[7][1]) ) {
                    ArrayPush(_slots,_r[7][1][_s])
                    _s += 1
                }
            }
            let _ergo = zso_better(_r[4],_bonus,false)
            if ( _r[1] == "handguard" and _r[4] == 0 ) {
                _ergo = _tier
            }
            -- It fits "bandage", so nothing, until zso_finish: that keeps upgraded parts off the enemies' own guns.
            WeaponModCreate(_id,_r[1],zso_better(_r[2],_bonus,false),zso_better(_r[3],_bonus,false),_ergo,zso_better(_r[5],_bonus,true),zso_better(_r[6],_bonus,true),false,["bandage"],_slots)
            if ( _r[1] == "magazine" ) {
                WeaponModMagazineConfigure(_id,_ergo,Ceil(_r[7] * (1 + _bonus)),zso_better(_r[6],_bonus,true))
            }
            if ( _r[1] == "silencer" ) {
                WeaponModSilencerConfigure(_id,_r[7])
            }
            if ( _r[1] == "scope" ) {
                WeaponModScopeConfigure(_id,_r[7][0],_r[7][1],_r[7][2],1 + (_r[7][3] - 1) * (1 + _bonus),_r[7][4])
            }
            ItemSetSpriteInventory(_id,_r[8])
            ItemSetSpriteIngame(_id,_r[9])
            ItemSetWeight(_id,_r[10])
            ItemSetPriceValue(_id,Round(ItemGetPriceValue(_r[0]) * zso_price[_tier - 1]))
            ItemSetName(_id,"T" + String(_tier) + " " + ItemGetName(_r[0]))
            ItemSetDescription(_id,"Upgraded part: " + String(Round(_bonus * 100)) + "% better than the normal one.")
        }
        _n += 1
    }
}
_make_parts(1)
_make_parts(2)
_make_parts(3)
_make_parts(4)
_make_parts(5)

zso_pack_ids = []
let _make_packs = func(_tier) {
    let _bonus = zso_bonus[_tier - 1]
    let _n = 0
    while ( _n < ArrayLength(zso_packs) ) {
        let _r = zso_packs[_n]
        let _id = "zso_t" + String(_tier) + "_" + _r[0]
        let _name = "T" + String(_tier) + " " + ItemGetName(_r[0])
        if ( _tier == 6 ) {
            _name = ""
            let _m = 0
            while ( _m < ArrayLength(zso_pack_names) ) {
                if ( zso_pack_names[_m][0] == _r[0] ) {
                    _name = zso_pack_names[_m][1]
                }
                _m += 1
            }
        }
        if ( _name != "" and ItemExists(_id) == false ) {
            -- This copies any kind of item, not only weapons.
            WeaponCopy(_id,_r[0])
            -- Scrapping would destroy what is in the pockets.
            ItemSetScrap(_id,"none")
            ItemActionAdd("Open pockets",_id)
            ArrayPush(zso_pack_ids,_id)
            ItemSetName(_id,_name)
            ItemSetDescription(_id,String(Round(_bonus * 100)) + "% better than a normal " + ItemGetName(_r[0]) + ".")
            ItemSetSpriteInventory(_id,_r[4])
            ItemSetSpriteIngame(_id,_r[5])
            ItemSetPriceValue(_id,Round(ItemGetPriceValue(_r[0]) * zso_price[_tier - 1]))
            ItemBackpackSetWeight(_id,zso_better(_r[1],_bonus,false))
            ItemBackpackSetErgonomic(_id,zso_better(_r[2],_bonus,false))
            ItemBackpackSetMovementSpeed(_id,zso_better(_r[3],_bonus,false))
        }
        _n += 1
    }
}
_make_packs(1)
_make_packs(2)
_make_packs(3)
_make_packs(4)
_make_packs(5)
_make_packs(6)
HookScope("loot_weight",zso_pack_ids)
HookScope("inventory_item_hover",zso_pack_ids)

let _make_guns = func() {
    let _g = 0
    while ( _g < ArrayLength(zso_guns) ) {
        let _r = zso_guns[_g]
        let _id = "zso_t6_" + _r[0]
        if ( ItemExists(_id) == false ) {
            WeaponCopy(_id,_r[0])
            ItemSetName(_id,_r[1])
            ItemSetDescription(_id,_r[2])
            ItemSetSpriteInventory(_id,_r[3])
            ItemSetSpriteIngame(_id,_r[4])
            ItemSetPriceValue(_id,Round(ItemGetPriceValue(_r[0]) * zso_price[5]))
        }
        _g += 1
    }
}
_make_guns()

-- Also done here, so that a boss can get the same attachments on a legendary gun as on its normal one.
let _fit_guns = func() {
    let _n = 0
    while ( _n < ArrayLength(zso_also_fits) ) {
        WeaponModCompatibleWeaponsConfigure(zso_also_fits[_n][0],zso_also_fits[_n][1])
        _n += 1
    }
}
_fit_guns()

-- boss, legendary gun, chance %, ammo if the game would pick a wrong kind
zso_boss_guns = [
@BOSSGUNS@
]
-- boss container, legendary backpack, chance %
zso_drops = [
@DROPS@
]
let _add_drops = func() {
    let _d = 0
    while ( _d < ArrayLength(zso_drops) ) {
        if ( ChestExists(zso_drops[_d][0]) ) {
            ChestAddSpecialItem(zso_drops[_d][0],zso_drops[_d][1],zso_drops[_d][2] * zso_legend_luck)
        }
        _d += 1
    }
}
_add_drops()

-- Badges for the corner of an item: "T1" to "T6" and the asterisk.
let _draw_badge = func(_key,_rows,_w) {
    let _pixels = []
    let _y = 0
    while ( _y < ArrayLength(_rows) ) {
        let _x = 0
        while ( _x < _w ) {
            let _p = _rows[_y][_x]
            let _c = 0
            if ( _p == 1 ) { _c = 4278190080 }
            if ( _p == 2 ) { _c = 4294967295 }
            ArrayPush(_pixels,_c)
            _x += 1
        }
        _y += 1
    }
    SpriteCreateFromPixels(_key,_w,ArrayLength(_rows),[_pixels],0,0)
}
@BADGEROWS@

-- ---------- what the game calls ----------
-- Runs once, when the first hideout or raid loads. By then every other module has set its names and stats.
zso_finish_parts = func(_tier) {
    let _n = 0
    while ( _n < ArrayLength(zso_parts) ) {
        let _r = zso_parts[_n]
        let _id = "zso_t" + String(_tier) + "_" + _r[0]
        ItemSetName(_id,"T" + String(_tier) + " " + ItemGetName(_r[0]))
        WeaponModCompatibleWeaponsConfigure(_id,_r[11])
        _n += 1
    }
}
zso_finish_packs = func(_tier) {
    let _n = 0
    while ( _n < ArrayLength(zso_packs) ) {
        let _from = ItemGetName(zso_packs[_n][0])
        let _id = "zso_t" + String(_tier) + "_" + zso_packs[_n][0]
        if ( ItemExists(_id) ) {
            if ( _tier < 6 ) {
                ItemSetName(_id,"T" + String(_tier) + " " + _from)
            }
            ItemSetDescription(_id,String(Round(zso_bonus[_tier - 1] * 100)) + "% better than a normal " + _from + ".")
        }
        _n += 1
    }
}
zso_finish = func() {
    if ( zso_ready ) {
        return
    }
    zso_ready = true
    zso_finish_parts(1)
    zso_finish_parts(2)
    zso_finish_parts(3)
    zso_finish_parts(4)
    zso_finish_parts(5)
    let _n = 1
    while ( _n < 7 ) {
        zso_finish_packs(_n)
        _n += 1
    }
    _n = 0
    while ( _n < ArrayLength(zso_also_fits) ) {
        WeaponModCompatibleWeaponsConfigure(zso_also_fits[_n][0],zso_also_fits[_n][1])
        _n += 1
    }
    -- A legendary gun starts from the normal gun as the other modules left it. Its bonus is put on the item when it drops.
    _n = 0
    while ( _n < ArrayLength(zso_guns) ) {
        let _from = zso_guns[_n][0]
        let _id = "zso_t6_" + _from
        WeaponSetDamage(_id,WeaponGetDamage(_from))
        WeaponSetRecoil(_id,WeaponGetRecoil(_from))
        WeaponSetPrecision(_id,WeaponGetPrecision(_from))
        WeaponSetErgonomics(_id,WeaponGetErgonomics(_from))
        WeaponSetReloadTime(_id,WeaponGetReloadTime(_from))
        WeaponSetRateOfFire(_id,WeaponGetRateOfFire(_from))
        _n += 1
    }
}
EventAssignFunction("enter_hub",func() {
    zso_finish()
    TimerCreate(2,func(_t) { zso_give_back([]) })
})
EventAssignFunction("enter_raid",func() { zso_finish() })
EventAssignFunction("player_spawn",func() { zso_finish() })

-- 0 is normal, 1 to 5 is a tier.
zso_roll = func(_rates) {
    -- The "Tiered gear" setting makes finds rarer or more common.
    let _left = Random(100) / CoopGetSetting("drops")
    let _n = 0
    while ( _n < ArrayLength(_rates) ) {
        if ( _left < _rates[_n] ) {
            return _n + 1
        }
        _left -= _rates[_n]
        _n += 1
    }
    return 0
}

zso_badge = func(_loot,_tier) {
    LootSetData(_loot,"zso_tier",_tier)
    LootSetBadge(_loot,"tr","zso_badge_" + String(_tier),zso_colours[_tier - 1],0.5)
}

-- Accuracy and ergonomics stop at 100, so a tier closes part of the gap to 100 instead.
zso_upgrade_gun = func(_loot,_tier) {
    let _b = zso_bonus[_tier - 1]
    LootSetStat(_loot,"damage",1 + _b,0)
    LootSetStat(_loot,"accuracy",1 - _b,100 * _b)
    LootSetStat(_loot,"ergonomics",1 - _b,100 * _b)
    LootSetStat(_loot,"recoil",1 - _b,0)
    LootSetStat(_loot,"reload_time",1 - _b,0)
    zso_badge(_loot,_tier)
}

zso_armor_row = func(_id) {
    let _n = 0
    while ( _n < ArrayLength(zso_armors) ) {
        if ( zso_armors[_n][0] == _id ) {
            return zso_armors[_n]
        }
        _n += 1
    }
    return undefined
}

-- Protection a tier gives. Never the full 100%.
zso_guard = func(_v,_bonus) {
    let _new = _v * (1 + _bonus)
    if ( _new > 0.95 ) { _new = 0.95 }
    if ( _new < _v ) { _new = _v }
    return _new
}

zso_upgrade_armor = func(_loot,_tier) {
    let _r = zso_armor_row(_loot.item)
    if ( _r == undefined ) {
        return
    }
    let _b = zso_bonus[_tier - 1]
    let _class = _r[1] * (1 + _b)
    if ( _class > zso_max_class ) {
        _class = zso_max_class
    }
    LootSetStat(_loot,"class",1,zso_tenth(_class - _r[1]))
    LootSetStat(_loot,"fragility",1 - _b,0)
    LootSetStat(_loot,"radiation",1 + _b,0)
    -- The game only shows these two. The filter further down makes them real.
    LootSetStat(_loot,"melee",1,zso_guard(_r[2],_b) - _r[2])
    LootSetStat(_loot,"anomaly",1,100 * (zso_guard(_r[3] / 100,_b) - _r[3] / 100))
    zso_badge(_loot,_tier)
}

-- Puts one upgraded part (T1 to T3) on a gun. Returns true when it did.
zso_upgrade_part = func(_loot) {
    if ( StructExists(_loot,"mods") == false ) {
        return false
    }
    let _names = StructGetNames(_loot.mods)
    let _able = []
    let _n = 0
    while ( _n < ArrayLength(_names) ) {
        let _part = StructGet(_loot.mods,_names[_n])
        if ( IsString(_part) ) {
            if ( ItemExists("zso_t1_" + _part) ) {
                ArrayPush(_able,_names[_n])
            }
        }
        _n += 1
    }
    if ( ArrayLength(_able) == 0 ) {
        return false
    }
    let _where = _able[Irandom(ArrayLength(_able) - 1)]
    let _left = Random(zso_gear_rates[0] + zso_gear_rates[1] + zso_gear_rates[2])
    let _tier = 1
    if ( _left >= zso_gear_rates[0] ) { _tier = 2 }
    if ( _left >= zso_gear_rates[0] + zso_gear_rates[1] ) { _tier = 3 }
    StructSet(_loot.mods,_where,"zso_t" + String(_tier) + "_" + StructGet(_loot.mods,_where))
    return true
}

-- Runs when a human is made, on the host, just before it gets its gun. A boss that is lucky fights with its
-- legendary gun instead of the normal one. Its body has the gun it fought with, so there is only ever one.
FilterAssignFunction("npc_loadout",func(_gear,_npc) {
    let _found = ObjectGetAllInstances(_npc)
    if ( ArrayLength(_found) == 0 ) {
        return undefined
    }
    let _boss = _found[0]
    -- The game's own random number of this enemy. Rolling a new one here could make co-op maps differ between players.
    let _left = (_boss.weapon_seed % 100000) / 1000
    let _n = 0
    while ( _n < ArrayLength(zso_boss_guns) ) {
        let _r = zso_boss_guns[_n]
        if ( _r[0] == _boss.npc_id ) {
            if ( _left < _r[2] * zso_legend_luck ) {
                zso_finish()
                _gear.weapon = _r[1]
                if ( _r[3] != "" ) {
                    _gear.ammo = _r[3]
                }
                return _gear
            }
            _left -= _r[2] * zso_legend_luck
        }
        _n += 1
    }
    return undefined
})

-- Runs once for every container and body, on the host, before anyone sees what is inside.
EventAssignFunction("loot_generated",func(_chest,_chest_id,_loot) {
    zso_finish()
    -- Quest and story containers stay as they are.
    if ( StringPos("quest",_chest_id) > 0 or StringPos("prologue",_chest_id) > 0 ) {
        return
    }
    let _gear = zso_gear_rates
    let _packs = zso_pack_rates
    if ( StringPos("zso_vault",_chest_id) == 1 ) {
        _gear = zso_vault_rates
        _packs = zso_vault_rates
    }
    let _n = 0
    while ( _n < ArrayLength(_loot) ) {
        let _e = _loot[_n]
        let _old = LootGetData(_e,"zso_tier",0)
        if ( _e.quantity > 0 and _old == 0 and ItemExists(_e.item) ) {
            let _kind = ItemGetCategory(_e.item)
            let _tier = 0
            if ( StringPos("zso_t6_",_e.item) == 1 ) {
                _tier = 6
                if ( _kind == "weapon" ) {
                    zso_upgrade_gun(_e,6)
                    LootSetColour(_e,"@TINT@")
                } else {
                    zso_badge(_e,6)
                }
            } else {
                if ( _kind == "weapon" ) {
                    _tier = zso_roll(_gear)
                    if ( _tier > 0 ) {
                        zso_upgrade_gun(_e,_tier)
                    }
                    if ( WeaponIsModdable(_e.item) and Random(100) < zso_gun_part_chance ) {
                        if ( zso_upgrade_part(_e) and _tier == 0 ) {
                            LootSetBadge(_e,"tr","zso_badge_star","#FFFFFF",0.5)
                            LootSetData(_e,"zso_star",1)
                        }
                    }
                }
                if ( _kind == "armor" ) {
                    _tier = zso_roll(_gear)
                    if ( _tier > 0 ) {
                        zso_upgrade_armor(_e,_tier)
                    }
                }
                if ( _kind == "backpack" or _kind == "w_mod" ) {
                    if ( _kind == "backpack" ) {
                        _tier = zso_roll(_packs)
                    } else {
                        _tier = zso_roll(_gear)
                    }
                    let _id = "zso_t" + String(_tier) + "_" + _e.item
                    -- The item a quest asks for is always put in first and visible.
                    let _asked = _n == 0 and _e.seen
                    if ( _tier > 0 and _asked == false and ItemExists(_id) ) {
                        _e.item = _id
                        zso_badge(_e,_tier)
                    } else {
                        _tier = 0
                    }
                }
            }
            -- A rarer reveal colour and sound while searching.
            if ( _tier > 0 and _e.seen == false ) {
                let _glow = _tier
                if ( _glow > 4 ) { _glow = 4 }
                _e.search_tier = _glow
            }
        }
        _n += 1
    }
})

-- Mutant bites and anomalies read the armor's normal protection, so the tier's share is taken off here.
FilterAssignFunction("player_damage",func(_value,_player,_source,_cause) {
    -- A boss with its legendary gun: the damage bonus sits on the item you find, so its bullets get it here.
    if ( _cause == "human_gunfire" ) {
        let _bullet = ObjectGetAllInstances(_source)
        if ( ArrayLength(_bullet) > 0 ) {
            let _n = 0
            while ( _n < ArrayLength(zso_boss_guns) ) {
                if ( zso_boss_guns[_n][0] == _bullet[0].npc_id and zso_boss_guns[_n][1] == _bullet[0].weapon_used ) {
                    return _value * (1 + zso_bonus[5])
                }
                _n += 1
            }
        }
        return undefined
    }
    if ( _cause != "mutant_melee" and _cause != "anomaly" ) {
        return undefined
    }
    let _worn = EquipmentGet("armor")
    if ( _worn == undefined ) {
        return undefined
    }
    let _tier = LootGetData(_worn,"zso_tier",0)
    if ( _tier < 1 ) {
        return undefined
    }
    let _r = zso_armor_row(_worn.item)
    if ( _r == undefined ) {
        return undefined
    }
    let _was = _r[2]
    if ( _cause == "anomaly" ) {
        _was = _r[3] / 100
    }
    if ( _was >= 0.95 ) {
        return undefined
    }
    return _value * (1 - zso_guard(_was,zso_bonus[_tier - 1])) / (1 - _was)
})

FilterAssignFunction("item_tooltip_lines",func(_lines,_loot) {
    let _tier = LootGetData(_loot,"zso_tier",0)
    let _kind = ItemGetCategory(_loot.item)
    if ( _tier > 0 and ( _kind == "weapon" or _kind == "armor" ) ) {
        if ( _tier == 6 ) {
            ArrayPush(_lines,"LEGENDARY: " + String(Round(zso_bonus[5] * 100)) + "% better")
        } else {
            ArrayPush(_lines,"TIER " + String(_tier) + ": " + String(Round(zso_bonus[_tier - 1] * 100)) + "% better than normal")
        }
    }
    if ( _kind == "weapon" and StructExists(_loot,"mods") ) {
        let _names = StructGetNames(_loot.mods)
        let _found = 0
        let _n = 0
        while ( _n < ArrayLength(_names) ) {
            let _part = StructGet(_loot.mods,_names[_n])
            if ( IsString(_part) ) {
                if ( StringPos("zso_t",_part) == 1 ) {
                    ArrayPush(_lines,"* " + ItemGetName(_part))
                    _found += 1
                }
            }
            _n += 1
        }
        -- The asterisk goes once the good parts are taken off.
        if ( _found == 0 and LootGetData(_loot,"zso_star",0) == 1 ) {
            LootSetBadge(_loot,"tr")
            LootSetData(_loot,"zso_star",undefined)
        }
    }
    let _rows = zso_rows_of(_loot.item)
    if ( _rows > 0 ) {
        let _items = LootGetData(_loot,"zso_pockets",[])
        if ( zso_big_bag ) {
            ArrayPush(_lines,"BAG: " + String(StringPos(StringCharAt(_loot.item,6),"123456") * 8) + " extra slots while you wear it")
            if ( ArrayLength(_items) > 0 ) {
                ArrayPush(_lines,"OLD POCKETS: " + String(ArrayLength(_items)) + " items inside. Right-click to take them out")
            }
        } else {
            ArrayPush(_lines,"POCKETS: " + String(_rows * 8) + " extra slots, " + String(ArrayLength(_items)) + " items inside")
            ArrayPush(_lines,"Wear it, then right-click it to open them")
        }
    }
    return _lines
})

-- ---------- pockets ----------
-- The overhaul's screen files make the bag itself bigger. Without them the bag is always 8 x 11 slots, and tiered backpacks
-- get their extra slots on a container screen of their own.
-- What is in the pockets is kept on the backpack itself, so it goes wherever the backpack goes.
zso_pockets_open = 0
zso_open_id = -1
zso_big_bag = false
-- How many frames the open bag has shown no sign of the screen files. -1 = no longer counting.
zso_no_rows = 0
CoopSettingRegister("drops",{ label: "Tiered gear", values: [1,2,0.5], labels: ["Normal","More (x2)","Less (half)"], default: 1 })

-- The screen files write zso_rows on the worn backpack in every step the inventory is open.
zso_check_bag = func() {
    let _worn = EquipmentGet("backpack")
    if ( _worn == undefined ) {
        return
    }
    zso_big_bag = StructExists(_worn,"zso_rows")
    if ( zso_big_bag ) {
        StructRemove(_worn,"zso_rows")
        -- One can be left in the save, so finding it once proves nothing.
        zso_no_rows = 0
    } else {
        if ( zso_no_rows >= 0 ) {
            zso_no_rows += 1
        }
        if ( zso_no_rows == 20 ) {
            zso_no_rows = -1
            zso_show_hidden()
        }
    }
}

-- The screen files are gone, for example after a game update. The game doesn't show what lies in the extra rows then,
-- so those items move up to the first 11. What finds no room stays, and is tried again at the next opening.
zso_show_hidden = func() {
    let _items = InventoryGetItems()
    let _moved = 0
    let _stuck = 0
    let _n = 0
    while ( _n < ArrayLength(_items) ) {
        let _e = _items[_n]
        if ( _e.placement == "player inventory" and Floor(_e.y / 16) + zso_size(_e)[1] > 11 ) {
            if ( InventoryAdd(_e) ) {
                InventoryRemove(_e)
                _moved += 1
            } else {
                _stuck += 1
            }
        }
        _n += 1
    }
    if ( _stuck > 0 ) {
        CoopNotice("Hidden in your bag's extra rows: " + String(_stuck) + ". Make room and open the bag again.",5)
    } else {
        if ( _moved > 0 ) {
            CoopNotice("Moved up from your bag's extra rows: " + String(_moved),3)
        }
    }
}

zso_rows_of = func(_id) {
    let _n = 1
    while ( _n < 7 ) {
        if ( StringPos("zso_t" + String(_n) + "_",_id) == 1 ) {
            if ( ItemGetCategory(_id) == "backpack" ) {
                return zso_pocket_rows[_n - 1]
            }
            return 0
        }
        _n += 1
    }
    return 0
}

-- Width and height in slots, the way the item lies.
zso_size = func(_e) {
    let _s = ItemGetSize(_e.item)
    if ( _e.rotation == 90 ) {
        return [_s[1],_s[0]]
    }
    return [_s[0],_s[1]]
}

zso_mark = func(_used,_x,_y,_w,_h) {
    let _b = 0
    while ( _b < _h ) {
        let _a = 0
        while ( _a < _w ) {
            _used[(_y + _b) * 8 + _x + _a] = 1
            _a += 1
        }
        _b += 1
    }
}

zso_is_free = func(_used,_x,_y,_w,_h) {
    let _b = 0
    while ( _b < _h ) {
        let _a = 0
        while ( _a < _w ) {
            if ( _used[(_y + _b) * 8 + _x + _a] == 1 ) {
                return false
            }
            _a += 1
        }
        _b += 1
    }
    return true
}

-- Moves an item to the first free place in the pockets. Returns false when there is none.
zso_place = func(_e,_used,_rows,_w,_h,_turn) {
    let _y = 0
    while ( _y + _h <= _rows ) {
        let _x = 0
        while ( _x + _w <= 8 ) {
            if ( zso_is_free(_used,_x,_y,_w,_h) ) {
                zso_mark(_used,_x,_y,_w,_h)
                _e.x = _x * 16
                _e.y = _y * 16
                _e.rotation = _turn
                return true
            }
            _x += 1
        }
        _y += 1
    }
    return false
}

-- Finds the backpack whose pockets were open, also when it was taken off meanwhile.
zso_opened_pack = func() {
    let _all = InventoryGetItems()
    let _worn = EquipmentGet("backpack")
    if ( _worn != undefined ) {
        ArrayPush(_all,_worn)
    }
    let _n = 0
    while ( _n < ArrayLength(_all) ) {
        if ( LootGetData(_all[_n],"zso_pack_id",0) == zso_open_id ) {
            return _all[_n]
        }
        _n += 1
    }
    return undefined
}

-- The game's container screen always has 11 rows. What lies below the pockets' own rows moves up, or back to the bag.
zso_pockets_closed = func(_ok) {
    zso_pockets_open = 0
    let _pack = zso_opened_pack()
    if ( _pack == undefined ) {
        return
    }
    let _rows = zso_rows_of(_pack.item)
    let _items = LootGetData(_pack,"zso_pockets",[])
    let _keep = []
    let _over = []
    let _used = []
    let _n = 0
    while ( _n < 88 ) {
        ArrayPush(_used,0)
        _n += 1
    }
    _n = 0
    while ( _n < ArrayLength(_items) ) {
        let _e = _items[_n]
        let _s = zso_size(_e)
        if ( ItemGetCategory(_e.item) == "backpack" or Floor(_e.y / 16) + _s[1] > _rows ) {
            ArrayPush(_over,_e)
        } else {
            zso_mark(_used,Floor(_e.x / 16),Floor(_e.y / 16),_s[0],_s[1])
            ArrayPush(_keep,_e)
        }
        _n += 1
    }
    if ( ArrayLength(_over) == 0 ) {
        return
    }
    let _out = 0
    let _stuck = 0
    _n = 0
    while ( _n < ArrayLength(_over) ) {
        let _e = _over[_n]
        let _s = ItemGetSize(_e.item)
        let _fits = false
        if ( ItemGetCategory(_e.item) != "backpack" ) {
            _fits = zso_place(_e,_used,_rows,_s[0],_s[1],0)
            if ( _fits == false ) {
                _fits = zso_place(_e,_used,_rows,_s[1],_s[0],90)
            }
        }
        if ( _fits ) {
            ArrayPush(_keep,_e)
        } else {
            if ( InventoryAdd(_e) ) {
                _out += 1
            } else {
                -- No room anywhere. It stays in the pockets, because nothing may get lost.
                ArrayPush(_keep,_e)
                _stuck += 1
            }
        }
        _n += 1
    }
    LootSetData(_pack,"zso_pockets",_keep)
    if ( _stuck > 0 ) {
        CoopNotice("Pockets and bag are full. Make some room.",3)
    } else {
        if ( _out > 0 ) {
            CoopNotice("Didn't fit in the pockets, moved to your bag: " + String(_out),3)
        }
    }
}

EventAssignFunction("item_action",func(_loot,_action) {
    if ( _action != "Open pockets" ) {
        return
    }
    let _worn = EquipmentGet("backpack")
    if ( _worn == undefined ) {
        CoopNotice("Wear the backpack to open its pockets.",2)
        return
    }
    if ( _worn != _loot ) {
        CoopNotice("Wear the backpack to open its pockets.",2)
        return
    }
    if ( LootGetData(_loot,"zso_pack_id",0) == 0 ) {
        LootSetData(_loot,"zso_pack_id",1 + Irandom(2000000000))
    }
    zso_open_id = LootGetData(_loot,"zso_pack_id",0)
    let _rows = zso_rows_of(_loot.item)
    if ( ContainerOpen(_loot,"zso_pockets","Backpack pockets",zso_pockets_closed) ) {
        zso_pockets_open = _rows
    }
})

-- A backpack weighs what it holds. While its pockets are open, the old list is out of date, so it isn't counted.
FilterAssignFunction("loot_weight",func(_weight,_loot) {
    if ( StructExists(_loot,"mod_data") == false ) {
        return undefined
    }
    let _data = _loot.mod_data
    if ( IsStruct(_data) == false ) {
        return undefined
    }
    if ( StructExists(_data,"zso_pockets") == false or StructExists(_data,"__mods5_win") ) {
        return undefined
    }
    let _items = _data.zso_pockets
    let _n = 0
    while ( _n < ArrayLength(_items) ) {
        if ( ItemExists(_items[_n].item) ) {
            _weight += ItemGetWeight(_items[_n].item) * _items[_n].quantity
        }
        _n += 1
    }
    return _weight
})

-- A trader keeps nothing that is on a sold item. So remember full backpacks while the inventory is open.
zso_full_packs = []
EventAssignFunction("inventory_item_hover",func(_loot,_where) {
    if ( zso_pockets_open > 0 or zso_rows_of(_loot.item) == 0 ) {
        return
    }
    let _items = LootGetData(_loot,"zso_pockets",[])
    -- With the bigger bag, pockets are only offered while something from an older version is still in them.
    if ( zso_big_bag and ArrayLength(_items) == 0 ) {
        ItemActionRemove("Open pockets",_loot.item)
    } else {
        ItemActionAdd("Open pockets",_loot.item)
    }
    let _id = LootGetData(_loot,"zso_pack_id",0)
    if ( ArrayLength(_items) == 0 or _id == 0 ) {
        return
    }
    let _n = 0
    while ( _n < ArrayLength(zso_full_packs) ) {
        if ( zso_full_packs[_n][0] == _id ) {
            return
        }
        _n += 1
    }
    ArrayPush(zso_full_packs,[_id,_items])
})

-- Puts items in the bag. What doesn't fit is kept in the save and tried again in the hideout and after a trade.
zso_give_back = func(_more) {
    let _all = FileDataRead("zso_owed",[])
    let _had = ArrayLength(_all)
    if ( _had == 0 and ArrayLength(_more) == 0 ) {
        return
    }
    let _left = []
    let _n = 0
    while ( _n < _had ) {
        if ( InventoryAdd(_all[_n]) == false ) {
            ArrayPush(_left,_all[_n])
        }
        _n += 1
    }
    _n = 0
    while ( _n < ArrayLength(_more) ) {
        if ( InventoryAdd(_more[_n]) == false ) {
            ArrayPush(_left,_more[_n])
        }
        _n += 1
    }
    FileDataWrite("zso_owed",_left)
    if ( ArrayLength(_left) > 0 ) {
        CoopNotice("No room for " + String(ArrayLength(_left)) + " items from a sold backpack. Make room and visit the hideout.",4)
    }
}

EventAssignFunction("trade_completed",func() {
    let _mine = InventoryGetItems()
    let _worn = EquipmentGet("backpack")
    if ( _worn != undefined ) {
        ArrayPush(_mine,_worn)
    }
    let _back = []
    let _kept = []
    let _n = 0
    while ( _n < ArrayLength(zso_full_packs) ) {
        let _here = false
        let _m = 0
        while ( _m < ArrayLength(_mine) ) {
            if ( LootGetData(_mine[_m],"zso_pack_id",0) == zso_full_packs[_n][0] ) {
                _here = true
            }
            _m += 1
        }
        if ( _here ) {
            ArrayPush(_kept,zso_full_packs[_n])
        } else {
            _m = 0
            while ( _m < ArrayLength(zso_full_packs[_n][1]) ) {
                ArrayPush(_back,zso_full_packs[_n][1][_m])
                _m += 1
            }
        }
        _n += 1
    }
    zso_full_packs = _kept
    zso_give_back(_back)
})

-- Shades the rows the pockets don't have. The grid starts at 1208, 224 and a slot is 64 wide.
EventAssignFunction("draw_gui",func() {
    if ( InventoryIsOpen() == false ) {
        if ( ArrayLength(zso_full_packs) > 0 ) {
            zso_full_packs = []
        }
        zso_no_rows = 0
        return
    }
    zso_check_bag()
    if ( zso_pockets_open > 0 and zso_pockets_open < 11 ) {
        let _top = 224 + 64 * zso_pockets_open
        DrawRectangle(1208,_top,1720,928,"#0C0A0A",0.8)
        DrawText(1464,_top + 34,String(zso_pockets_open * 8) + " slots in this backpack","#B8AFA8",1,1,fa_center,fa_middle)
    }
})
ShowDebugMessage("[ZS Overhaul] tiers loaded")
'''
FONT = {'T':['222','020','020','020','020'],'1':['020','220','020','020','222'],'2':['222','002','222','200','222'],'3':['222','002','022','002','222'],
 '4':['202','202','222','002','002'],'5':['222','200','222','002','222'],'6':['222','200','222','202','222'],'*':['20202','02220','22222','02220','20202']}
def badge(text):
    rows5 = ['0'.join(FONT[c][y] for c in text) for y in range(5)]
    w = len(rows5[0]) + 2
    g = [[0]*w] + [[0]+[int(c) for c in r]+[0] for r in rows5] + [[0]*w]
    lit = {(x,y) for y in range(7) for x in range(w) if g[y][x] == 2}
    return [[2 if (x,y) in lit else 1 if any((x+a,y+b) in lit for a in (-1,0,1) for b in (-1,0,1)) else 0 for x in range(w)] for y in range(7)], w
badge_rows = '\n'.join('_draw_badge("zso_badge_%s",%s,%d)' % (('star' if t == '*' else t[1],) + (lambda b: (lua(b[0]), b[1]))(badge(t))) for t in ('T1','T2','T3','T4','T5','T6','*'))
for k,v in {'GEAR':lua(GEAR),'PACKS':lua(PACKS),'VAULT':lua(VAULT),'POCKETS':lua(POCKETS),'GUN_PARTS':lua(GUN_PARTS),'BONUS':lua(BONUS),'MAX_CLASS':lua(MAX_CLASS),'PRICE':lua(PRICE),'BADGES':lua(BADGES),
            'PARTS':table(rows),'PACKROWS':table(pack_rows),'ARMORS':table(armor_rows),'GUNS':table(gun_rows),'PACKNAMES':table(legend_packs.items()),
            'COMPAT':table(compat),'DROPS':table(drops),'BOSSGUNS':table(boss_guns),'BADGEROWS':badge_rows,'TINT':TINT}.items():
    script = script.replace('@%s@' % k, v)

# ---------------- checks ----------------
err = []
err += ['no container '+c for c in LEGENDS if c not in chests]
err += ['wrong boss for '+c for c in LEGENDS if npcs[BOSS[c]]['chest_dropped'] != c]
err += ['no gun '+b for b in legend_guns if b not in guns] + ['no backpack '+b for b in legend_packs if b not in packs or b in NO_TIER_PACKS]
err += ['gun not moddable '+b for b in legend_guns if not weapons[b]['weapon']['moddable']]
if sum(len(p) for _,p in LEGENDS.values()) != len(legend_packs): err.append('a legendary backpack is used twice')
names = [n for n,_ in legend_guns.values()] + list(legend_packs.values())
if len(set(names)) != len(names): err.append('a legendary name is used twice')
if '@' in script: err.append('a placeholder was not filled')
if any(not 0 < r <= 11 for r in POCKETS): err.append('pockets need 1 to 11 rows')
if max(map(sum, (GEAR, PACKS, VAULT))) >= 100: err.append('rates add up to 100 or more')
if err: sys.exit('\n'.join(err))

def png(rgb):
    n = 256; d = b''
    for y in range(n):
        r = b'\0'
        for x in range(n):
            bar = (x - 40) // 30; up = 200 - y
            r += bytes(rgb if 0 <= bar < 6 and (x - 40) % 30 < 22 and 0 <= up < 30 + 25 * bar else (24,26,24))
        d += r
    c = lambda t,b: struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
    return b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+c(b'IDAT',zlib.compress(d))+c(b'IEND',b'')
os.makedirs(OUT, exist_ok=True)
meta = '[mod]\nname=ZS Overhaul - Tiers\ndescription=Rare T1 to T5 weapons, armor, backpacks and attachments, and named legendaries from bosses.\nversion=%s\nauthor=Eriq\ntags=items,loot,overhaul\nid=zsoverhaul.tiers\ncoop=required\n\n' % VER
open(os.path.join(OUT,'meta.ini'),'w',newline='\n').write(meta)
open(os.path.join(OUT,'init.script'),'w',newline='\n').write(script)
open(os.path.join(OUT,'icon.png'),'wb').write(png((255,196,64)))
print('guns %d, armors %d, attachments %d x 5 = %d, backpacks %d x 5, legendary guns %d, legendary backpacks %d, script %d KB' %
      (len(guns), len(armor_rows), len(rows), len(rows)*5, len(pack_rows), len(legend_guns), len(legend_packs), len(script)//1024))
