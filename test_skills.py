import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
import main as game

class SkillTests(unittest.TestCase):
    def setUp(self):
        ctx = redirect_stdout(StringIO())
        ctx.__enter__()
        self.addCleanup(ctx.__exit__, None, None, None)

    def test_heal(self):
        p,c = game.create_monster('1'),game.create_monster('1')
        p['hp']=50
        self.assertTrue(game.use_skill(p,c))
        self.assertEqual(p['hp'],70)
        self.assertFalse(game.use_skill(p,c))
        self.assertEqual(p['hp'],70)

    def test_heal_cap(self):
        p,c = game.create_monster('1'),game.create_monster('1')
        p['hp']=95
        game.use_skill(p,c)
        self.assertEqual(p['hp'],100)

    def test_fire(self):
        p,c = game.create_monster('2'),game.create_monster('1')
        with patch('main.random.random') as rng:
            game.use_skill(p,c)
            rng.assert_not_called()
        self.assertEqual(c['hp'],45)

    def test_fire_finish(self):
        p,c = game.create_monster('2'),game.create_monster('1')
        c['hp']=8
        with patch('builtins.input',return_value='2'),patch('main.random.random') as rng:
            self.assertEqual(game.battle(p,c),'win')
            rng.assert_not_called()
        self.assertEqual((p['hp'],c['hp']),(80,0))

    def test_guard_once(self):
        p,c = game.create_monster('3'),game.create_monster('1')
        game.use_skill(p,c)
        with patch('main.random.random',return_value=.9):
            self.assertEqual(game.attack(c,p),(5,False))
            self.assertEqual(game.attack(c,p),(10,False))
        self.assertFalse(p['guard'])

    def test_guard_critical(self):
        p,c = game.create_monster('3'),game.create_monster('1')
        game.use_skill(p,c)
        with patch('main.random.random',return_value=.1):
            self.assertEqual(game.attack(c,p),(10,True))

    def test_skill_turn_and_reuse(self):
        p,c = game.create_monster('1'),game.create_monster('1')
        p['hp']=50
        c['hp']=15
        with patch('builtins.input',side_effect=['2','2','1']),patch('main.random.random',return_value=.9) as rng:
            self.assertEqual(game.battle(p,c),'win')
            self.assertEqual(rng.call_count,2)
        self.assertEqual(p['hp'],55)
        self.assertFalse(c['skill_used'])

    def test_new_monster_resets_skill(self):
        p,c = game.create_monster('1'),game.create_monster('1')
        game.use_skill(p,c)
        self.assertFalse(game.create_monster('1')['skill_used'])
        self.assertFalse(c['skill_used'])

if __name__ == '__main__':
    unittest.main()
