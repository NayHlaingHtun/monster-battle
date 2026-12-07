# モンスターバトル v1.1（クリティカル攻撃）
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


def battle(player, cpu):
    print("\n=== 戦闘開始 ===")
    while True:
        show_status(player, cpu)
        read_choice("Enterキーで攻撃してください：", ("",))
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
