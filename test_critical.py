import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
import main as game

class BattleTests(unittest.TestCase):
    def setUp(self):
        self.output = StringIO()
        self.context = redirect_stdout(self.output)
        self.context.__enter__()
        self.addCleanup(self.context.__exit__, None, None, None)

    def test_normal(self):
        a, b = game.create_monster('1'), game.create_monster('1')
        with patch('main.random.random', return_value=0.20):
            self.assertEqual(game.attack(a,b), (15, False))
        self.assertEqual(b['hp'],85)

    def test_critical(self):
        a, b = game.create_monster('1'), game.create_monster('1')
        with patch('main.random.random', return_value=0.19):
            self.assertEqual(game.attack(a,b), (30, True))
        self.assertEqual(b['hp'],70)

    def test_cpu_critical_and_log(self):
        a,b = game.create_monster('1'),game.create_monster('1')
        with patch('builtins.input', return_value=''), patch('main.random.random', side_effect=[0.9,0.1]+[0.9]*30):
            game.battle(a,b)
        self.assertIn('CPUのリザードマンの攻撃！\nクリティカル攻撃！\nプレイヤーのリザードマンに30ダメージ',self.output.getvalue())

    def test_critical_finish_no_counter(self):
        a,b = game.create_monster('1'),game.create_monster('1')
        b['hp']=8
        with patch('builtins.input',return_value=''),patch('main.random.random',return_value=0.0) as rng:
            self.assertEqual(game.battle(a,b),'win')
            self.assertEqual(rng.call_count,1)
        self.assertEqual((a['hp'],b['hp']),(100,0))
        self.assertIn('クリティカル攻撃！',self.output.getvalue())

    def test_damage_and_hp(self):
        self.assertEqual(game.calculate_damage(25,10),15)
        self.assertEqual(game.calculate_damage(5,10),1)
        self.assertEqual(game.calculate_damage(10,10),1)
        self.assertEqual(game.update_hp(8,15),0)
        self.assertEqual(game.update_hp(15,15),0)

    def test_regression_three_monsters(self):
        for choice,expected in [('1',('win',10,0,7)),('2',('lose',0,12,4)),('3',('win',30,0,10))]:
            with self.subTest(choice=choice):
                a,b=game.create_monster(choice),game.create_monster('1')
                with patch('builtins.input',return_value='') as key,patch('main.random.random',return_value=0.9):
                    result=game.battle(a,b)
                self.assertEqual((result,a['hp'],b['hp'],key.call_count),expected)

    def test_invalid_selection(self):
        with patch('builtins.input',side_effect=['9','abc','2']):
            self.assertEqual(game.select_monster()['name'],'ドラゴン')
        self.assertEqual(self.output.getvalue().count('入力が正しくありません'),2)

    def test_invalid_battle_input(self):
        a,b=game.create_monster('1'),game.create_monster('1')
        b['hp']=15
        with patch('builtins.input',side_effect=['abc','']),patch('main.random.random',return_value=0.9) as rng:
            self.assertEqual(game.battle(a,b),'win')
        self.assertEqual(rng.call_count,1)
        self.assertEqual(a['hp'],100)

    def test_independent_data(self):
        a,b=game.create_monster('1'),game.create_monster('1')
        with patch('main.random.random',return_value=0.1):
            game.attack(a,b)
        self.assertEqual(a['hp'],100)
        self.assertEqual(game.MONSTERS['1']['hp'],100)

    def test_title_exit(self):
        with patch('builtins.input',side_effect=['abc','0']),patch('main.random.random') as rng:
            game.main()
        rng.assert_not_called()
        self.assertIn('ゲーム終了',self.output.getvalue())

if __name__ == '__main__':
    unittest.main()
