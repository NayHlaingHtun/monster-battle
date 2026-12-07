"""演習03：独立レビューで不足していたテストを追加する。"""
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

import main as game


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.output = StringIO()
        context = redirect_stdout(self.output)
        context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)

    def test_critical_lower_boundary(self):
        # 0.20 の境界は既存の test_normal で確認済み。
        player, cpu = game.create_monster('1'), game.create_monster('1')
        with patch('main.random.random', return_value=0.0):
            self.assertEqual(game.attack(player, cpu), (30, True))
        self.assertEqual(cpu['hp'], 70)

    def test_guard_minimum_damage(self):
        # 通常のステータスでは発生しない境界条件をテスト用データで作る。
        for random_value, critical in [(0.9, False), (0.0, True)]:
            with self.subTest(critical=critical):
                player, cpu = game.create_monster('3'), game.create_monster('1')
                cpu['atk'] = player['def']
                self.assertTrue(game.use_skill(player, cpu))
                with patch('main.random.random', return_value=random_value):
                    self.assertEqual(game.attack(cpu, player), (1, critical))
                self.assertEqual(player['hp'], 119)
                self.assertFalse(player['guard'])

    def test_cpu_wins_after_skill(self):
        player, cpu = game.create_monster('2'), game.create_monster('1')
        player['hp'] = 20
        with patch('builtins.input', side_effect=['2']) as keys, \
                patch('main.random.random', return_value=0.9) as rng:
            self.assertEqual(game.battle(player, cpu), 'lose')
        self.assertEqual((player['hp'], cpu['hp']), (0, 45))
        self.assertTrue(player['skill_used'])
        self.assertFalse(cpu['skill_used'])
        self.assertEqual(keys.call_count, 1)
        self.assertEqual(rng.call_count, 1)

    def test_invalid_title_then_start(self):
        with patch('builtins.input', side_effect=['abc', '1', '1'] + [''] * 7) as keys, \
                patch('main.random.random', return_value=0.9):
            game.main()
        output = self.output.getvalue()
        self.assertEqual(output.count('入力が正しくありません'), 1)
        self.assertIn('=== モンスター選択 ===', output)
        self.assertIn('=== 戦闘開始 ===', output)
        self.assertIn('プレイヤーの勝利！', output)
        self.assertIn('ゲーム終了', output)
        self.assertEqual(keys.call_count, 10)

    def check_full_battle(self, choice, actions, expected_hp, skill_log, rng_calls):
        player, cpu = game.create_monster(choice), game.create_monster('1')
        with patch('builtins.input', side_effect=actions) as keys, \
                patch('main.random.random', return_value=0.9) as rng:
            self.assertEqual(game.battle(player, cpu), 'win')
        self.assertEqual((player['hp'], cpu['hp']), (expected_hp, 0))
        self.assertTrue(player['skill_used'])
        self.assertFalse(cpu['skill_used'])
        self.assertFalse(player['guard'])
        self.assertEqual(keys.call_count, len(actions))
        self.assertEqual(rng.call_count, rng_calls)
        self.assertIn(skill_log, self.output.getvalue())

    def test_full_battle_lizardman(self):
        self.check_full_battle('1', ['1', '1', '2'] + ['1'] * 5,
                               15, 'HPが20回復！', 14)

    def test_full_battle_dragon(self):
        self.check_full_battle('2', ['2'] + ['1'] * 3,
                               20, 'CPUに55ダメージ！', 6)

    def test_full_battle_golem(self):
        self.check_full_battle('3', ['2'] + ['1'] * 10,
                               25, '強化防御でダメージを軽減！', 20)


if __name__ == '__main__':
    unittest.main()
