# モンスターバトル v1.2（モンスター固有スキル）
import random

CRITICAL_RATE = 0.20
CRITICAL_MULTIPLIER = 2

MONSTERS = {
    "1": {"name": "リザードマン", "type": "バランス型", "hp": 100, "atk": 25, "def": 10},
    "2": {"name": "ドラゴン", "type": "パワー型", "hp": 80, "atk": 32, "def": 5},
    "3": {"name": "ゴーレム", "type": "守備型", "hp": 120, "atk": 20, "def": 15},
}


def create_monster(choice):
    # 元データと戦闘中のデータを分離する
    monster = MONSTERS[choice].copy()
    monster["max_hp"] = monster["hp"]
    monster["skill_used"] = False
    monster["guard"] = False
    return monster


def calculate_damage(atk, defense):
    return max(1, atk - defense)


def update_hp(hp, damage):
    return max(0, hp - damage)


def attack(attacker, defender):
    damage = calculate_damage(attacker["atk"], defender["def"])
    is_critical = random.random() < CRITICAL_RATE
    if is_critical:
        damage *= CRITICAL_MULTIPLIER
    if defender.get("guard", False):
        damage = max(1, damage // 2)
        defender["guard"] = False
        print("強化防御でダメージを軽減！")
    defender["hp"] = update_hp(defender["hp"], damage)
    return damage, is_critical


def judge_result(player, cpu):
    if cpu["hp"] == 0:
        return "win"
    if player["hp"] == 0:
        return "lose"
    return None


def read_choice(prompt, choices):
    while True:
        choice = input(prompt)
        if choice in choices:
            return choice
        print("入力が正しくありません。もう一度入力してください。")


def select_monster():
    print("\n=== モンスター選択 ===")
    for key, monster in MONSTERS.items():
        print(f'{key}: {monster["name"]}（{monster["type"]}） '
              f'HP: {monster["hp"]} / ATK: {monster["atk"]} / DEF: {monster["def"]}')
    print("対戦相手：リザードマン（固定）")
    return create_monster(read_choice("番号を入力してください（1〜3）：", MONSTERS))


def show_status(player, cpu):
    for label, monster in (("プレイヤー", player), ("CPU", cpu)):
        print(f'{label}：{monster["name"]} '
              f'HP: {monster["hp"]}/{monster["max_hp"]} '
              f'ATK: {monster["atk"]} DEF: {monster["def"]}')


def show_attack(attacker, defender, damage, label, target_label, is_critical):
    print(f'{label}の{attacker["name"]}の攻撃！')
    if is_critical:
        print("クリティカル攻撃！")
    print(f'{target_label}の{defender["name"]}に{damage}ダメージ！ '
          f'残りHP：{defender["hp"]}')


SKILL_NAMES = {"リザードマン": "回復", "ドラゴン": "火炎攻撃", "ゴーレム": "強化防御"}


def use_skill(player, cpu):
    if player["skill_used"]:
        print("固有スキルは使用済みです。")
        return False
    name = player["name"]
    print(f'{name}の{SKILL_NAMES[name]}！')
    if name == "リザードマン":
        old_hp = player["hp"]
        player["hp"] = min(player["max_hp"], old_hp + 20)
        print(f'HPが{player["hp"] - old_hp}回復！ 残りHP：{player["hp"]}')
    elif name == "ドラゴン":
        damage = calculate_damage(player["atk"], cpu["def"]) * 5 // 2
        cpu["hp"] = update_hp(cpu["hp"], damage)
        print(f'CPUに{damage}ダメージ！ 残りHP：{cpu["hp"]}')
    elif name == "ゴーレム":
        player["guard"] = True
        print("次の攻撃のダメージを半減します。")
    player["skill_used"] = True
    return True


def battle(player, cpu):
    print("\n=== 戦闘開始 ===")
    while True:
        show_status(player, cpu)
        print("1: 通常攻撃（Enterでも可）")
        remaining = 0 if player["skill_used"] else 1
        print(f'2: {SKILL_NAMES[player["name"]]}（残り{remaining}回）')
        choice = read_choice("行動を選択してください：", ("", "1", "2"))
        if choice == "2":
            if not use_skill(player, cpu):
                continue
        else:
            damage, is_critical = attack(player, cpu)
            show_attack(player, cpu, damage, "プレイヤー", "CPU", is_critical)
        result = judge_result(player, cpu)
        if result is not None:
            return result
        damage, is_critical = attack(cpu, player)
        show_attack(cpu, player, damage, "CPU", "プレイヤー", is_critical)
        result = judge_result(player, cpu)
        if result is not None:
            return result
        print()


def main():
    print("=== モンスターバトル ===")
    print("1: ゲームスタート")
    print("0: 終了")
    if read_choice("番号を入力してください：", ("1", "0")) == "0":
        print("ゲーム終了")
        return
    player = select_monster()
    cpu = create_monster("1")
    result = battle(player, cpu)
    print("\n=== 戦闘結果 ===")
    if result == "win":
        print("プレイヤーの勝利！")
    else:
        print("プレイヤーの敗北！")
    print("ゲーム終了")


if __name__ == "__main__":
    main()
