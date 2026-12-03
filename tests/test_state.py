"""
状态机与时间规则单元测试（适配真实时间戳与 petted 动作）
"""
import unittest

from src.config import config
from src.pet_state import PetMode, PetStateMachine


class TestPetStateMachine(unittest.TestCase):
    def setUp(self):
        self.sm = PetStateMachine()
        self.state_changes = []
        self.reminds = []
        self.work_ticks = []
        self.sm.state_changed.connect(lambda n, o: self.state_changes.append((n, o)))
        self.sm.remind_signal.connect(lambda msg: self.reminds.append(msg))
        self.sm.work_time_tick.connect(lambda sec: self.work_ticks.append(sec))

    def test_active_working_flow(self):
        # 初始为 IDLE
        self.assertEqual(self.sm.current_state, PetMode.IDLE)

        # 模拟用户持续活跃 (idle_sec = 0.5s <= 3 分钟)
        self.sm.update_tick(idle_seconds=0.5)
        self.assertEqual(self.sm.current_state, PetMode.WORKING)
        self.assertGreaterEqual(self.sm.continuous_work_seconds, 0)

    def test_resting_after_3min_inactivity(self):
        # 模拟在工作状态
        self.sm.update_tick(idle_seconds=10)
        self.assertEqual(self.sm.current_state, PetMode.WORKING)

        # 模拟空闲超过 180 秒 (3分钟)
        self.sm.update_tick(idle_seconds=config.work_idle_timeout + 1)
        self.assertEqual(self.sm.current_state, PetMode.RESTING)
        self.assertEqual(self.sm.continuous_work_seconds, 0)

    def test_work_reminder_at_limit(self):
        # 模拟快到工作上限
        self.sm.continuous_work_seconds = config.work_limit_time
        self.sm.current_state = PetMode.WORKING

        # 再次触发活跃心跳
        self.sm.update_tick(idle_seconds=2)
        self.assertEqual(self.sm.current_state, PetMode.REMINDING)
        self.assertEqual(len(self.reminds), 1)
        self.assertTrue(self.sm.reminded)

    def test_force_working_rearms_reminder(self):
        """回归：提醒后手动切回工作模式必须重置计时与提醒标记"""
        self.sm.current_state = PetMode.REMINDING
        self.sm.reminded = True
        self.sm.continuous_work_seconds = config.work_limit_time + 100

        self.sm.force_state("working")
        self.assertFalse(self.sm.reminded)
        self.assertEqual(self.sm.continuous_work_seconds, 0)

        # 新一轮累计到达阈值后应再次触发提醒
        self.sm.continuous_work_seconds = config.work_limit_time
        self.sm.update_tick(idle_seconds=1)
        self.assertEqual(self.sm.current_state, PetMode.REMINDING)
        self.assertEqual(len(self.reminds), 1)

    def test_force_reminding_emits_signal(self):
        """手动测试提醒：进入提醒状态并立即触发一次信号"""
        self.sm.force_state("reminding")
        self.assertEqual(self.sm.current_state, PetMode.REMINDING)
        self.assertTrue(self.sm.reminded)
        self.assertEqual(len(self.reminds), 1)

    def test_petted_interaction(self):
        """测试点击抚摸状态与恢复逻辑"""
        self.sm.force_state("working")
        self.assertEqual(self.sm.current_state, PetMode.WORKING)

        # 触发抚摸
        self.sm.trigger_petted()
        self.assertEqual(self.sm.current_state, PetMode.PETTED)

        # 从抚摸恢复
        self.sm.restore_from_petted()
        self.assertEqual(self.sm.current_state, PetMode.WORKING)


if __name__ == "__main__":
    unittest.main()
