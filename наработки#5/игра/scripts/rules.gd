extends RefCounted
## Правила боя по «баланс.txt»: формулы от уровня, классы, архетипы мобов, атаки.
## Файл ничего не знает про графику и режим боя; main.gd вызывает его одинаково для героев и мобов.

# ---------------- общие формулы (уровень 1-20)
static func P(L: int) -> int: return 2 + (L - 1) / 4                       # мастерство +2..+6
static func M(L: int) -> int: return 3 if L <= 3 else (4 if L <= 7 else 5) # модификатор
static func ND(L: int) -> int: return 1 if L <= 4 else (2 if L <= 10 else (3 if L <= 16 else 4))   # число костей
static func DC(L: int) -> int: return 8 + P(L) + M(L)
static func XP_NEXT(L: int) -> int: return 100 * L

# ---------------- классы героев: ОЗ база + рост, КБ база, кость оружия, бонус спаса, основная атака (радиус, кд в с, снаряд)
const CLASSES := {
	"fighter": {"hp": 34, "g": 6, "ac": 17, "die": 8, "sv": 1, "r": 26, "cd": 0.45, "proj": "", "cone": true},
	"paladin": {"hp": 36, "g": 6, "ac": 18, "die": 10, "sv": 1, "r": 28, "cd": 0.55, "proj": ""},
	"barbarian": {"hp": 40, "g": 7, "ac": 14, "die": 12, "sv": 0, "r": 28, "cd": 0.6, "proj": "", "cone": true},
	"rogue": {"hp": 26, "g": 5, "ac": 15, "die": 6, "sv": 2, "r": 24, "cd": 0.3, "proj": ""},
	"mage": {"hp": 22, "g": 4, "ac": 13, "die": 10, "sv": 1, "r": 150, "cd": 0.55, "proj": "bolt"},
	"cleric": {"hp": 30, "g": 5, "ac": 16, "die": 6, "sv": 2, "r": 26, "cd": 0.5, "proj": ""},
	"ranger": {"hp": 28, "g": 5, "ac": 14, "die": 8, "sv": 1, "r": 165, "cd": 0.5, "proj": "arrow"},
	"necro": {"hp": 24, "g": 4, "ac": 13, "die": 8, "sv": 1, "r": 145, "cd": 0.55, "proj": "soul"}}
# кулдауны усиленных атак (обычный режим, секунды): [У1, У2]
const SKILL_CD := {"fighter": [6.0, 15.0], "paladin": [7.0, 20.0], "barbarian": [7.0, 20.0], "rogue": [6.0, 12.0],
	"mage": [7.0, 22.0], "cleric": [8.0, 45.0], "ranger": [6.0, 20.0], "necro": [9.0, 24.0]}

# ---------------- архетипы мобов: множитель ОЗ, КБ база, кость, спас, кд атаки (с), вес
const ARCH := {
	"minion": {"hpm": 0.5, "ac": 12, "die": 6, "sv": 0, "cd": 1.0, "w": 0.5},
	"soldier": {"hpm": 1.0, "ac": 13, "die": 8, "sv": 1, "cd": 1.3, "w": 1.0},
	"frail": {"hpm": 0.7, "ac": 12, "die": 10, "sv": 1, "cd": 1.8, "w": 1.0},
	"elite": {"hpm": 2.0, "ac": 15, "die": 10, "sv": 2, "cd": 1.2, "w": 2.0},
	"boss": {"hpm": 4.0, "ac": 16, "die": 12, "sv": 2, "cd": 0.6, "w": 4.0}}
# мобы главы 1: уровень, архетип, радиус ближней атаки
const MOBS := {
	"cultist": {"lvl": 2, "arch": "soldier", "r": 24},
	"cultmage": {"lvl": 2, "arch": "frail", "r": 22, "range": 130},
	"skeleton": {"lvl": 1, "arch": "minion", "r": 22},
	"dwarf": {"lvl": 2, "arch": "soldier", "r": 20, "die": 6}}

# ---------------- статы бойца: всё считается от уровня и шаблона
static func hero_stats(k: String, L: int) -> Dictionary:
	var c: Dictionary = CLASSES[k]
	return {"lvl": L, "maxhp": float(c.hp + c.g * (L - 1)), "ac": c.ac + (L - 1) / 5, "hit": P(L) + M(L), "mm": M(L), "nd": ND(L), "die": c.die,
		"dc": DC(L), "sv": P(L) + c.sv, "r": c.r, "acd": c.cd, "proj": c.proj}
static func mob_stats(k: String, L := -1) -> Dictionary:
	var m: Dictionary = MOBS.get(k, MOBS.skeleton); var a: Dictionary = ARCH[m.arch]
	if L < 1: L = m.lvl
	return {"lvl": L, "maxhp": roundf((26 + 5 * (L - 1)) * a.hpm), "ac": a.ac + (L - 1) / 5, "hit": P(L) + M(L), "mm": M(L), "nd": ND(L), "die": m.get("die", a.die),
		"dc": DC(L), "sv": P(L) + a.sv, "r": m.r, "acd": a.cd, "proj": "", "w": a.w}
static func xp_for(k: String, L: int, party_L: int) -> int:   # 10 x ур. моба x вес x (1 + 0.1 x разница), не меньше x0.2
	var w: float = ARCH[MOBS.get(k, MOBS.skeleton).arch].w
	return int(round(10 * L * w * maxf(0.2, 1.0 + 0.1 * (L - party_L))))
static func roll(n: int, d: int) -> int:
	var s := 0
	for i in n: s += randi_range(1, d)
	return s
