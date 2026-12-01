"""
状态机与时间规则单元测试
"""
import unittest
from unittest.mock import MagicMock
from src.pet_state import PetStateMachine, PetMode
from src import config


class TestPetStateMachine(unittest.TestCase):
    def setUp(self):
        self.sm = PetStateMachine()
        self.state_changes = []
        self.reminds = []
        self.sm.state_changed.connect(lambda n, o: self.state_changes.append((n, o)))
        self.sm.remind_signal.connect(lambda msg: self.reminds.append(msg))

    def test_active_working_flow(self):
        # 初始为 IDLE
        self.assertEqual(self.sm.current_state, PetMode.IDLE)

        # 模拟用户持续活跃 (idle_sec = 0.5s <= 180s)
        self.sm.update_tick(idle_seconds=0.5)
        self.assertEqual(self.sm.current_state, PetMode.WORKING)
        self.assertEqual(self.sm.continuous_work_seconds, 1)

    def test_resting_after_3min_inactivity(self):
        # 模拟在工作状态
        self.sm.update_tick(idle_seconds=10)
        self.assertEqual(self.sm.current_state, PetMode.WORKING)

        # 模拟空闲超过 180 秒 (3分钟)
        self.sm.update_tick(idle_seconds=181)
        self.assertEqual(self.sm.current_state, PetMode.RESTING)
        self.assertEqual(self.sm.continuous_work_seconds, 0)

    def test_work_reminder_at_45min(self):
        # 模拟快到 45 分钟
        self.sm.continuous_work_seconds = config.WORK_LIMIT_TIME - 1
        self.sm.current_state = PetMode.WORKING

        # 再次触发活跃心跳
        self.sm.update_tick(idle_seconds=2)
        self.assertEqual(self.sm.current_state, PetMode.REMINDING)
        self.assertEqual(len(self.reminds), 1)
        self.assertTrue(self.sm.reminded)


if __name__ == "__main__":
    unittest.main()
