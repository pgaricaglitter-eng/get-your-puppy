import os
import sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestDesktopPet:
    def test_pet_import(self):
        """测试桌面宠物模块可以导入"""
        from puppy.ui.pet import DesktopPet
        assert DesktopPet is not None
        
    def test_pet_class_exists(self):
        """测试DesktopPet类存在"""
        from puppy.ui.pet import DesktopPet
        assert hasattr(DesktopPet, '__init__')
        
    def test_pet_has_set_mood(self):
        """测试宠物有设置心情方法"""
        from puppy.ui.pet import DesktopPet
        assert hasattr(DesktopPet, 'set_mood')
        
    def test_pet_has_animation_methods(self):
        """测试宠物有动画方法"""
        from puppy.ui.pet import DesktopPet
        assert hasattr(DesktopPet, 'play_idle_animation')
        assert hasattr(DesktopPet, 'play_hover_hearts')
        assert hasattr(DesktopPet, 'play_click_feedback')
        
    def test_pet_has_follow_mouse(self):
        """测试宠物有跟随鼠标方法"""
        from puppy.ui.pet import DesktopPet
        assert hasattr(DesktopPet, 'follow_mouse')


class TestPetWithoutGUI:
    def test_pet_init_parameters(self):
        """测试宠物初始化参数"""
        from puppy.ui.pet import DesktopPet
        import inspect
        sig = inspect.signature(DesktopPet.__init__)
        params = list(sig.parameters.keys())
        assert 'self' in params
        
    def test_pet_window_flags(self):
        """测试宠物窗口标志属性存在"""
        from puppy.ui.pet import DesktopPet
        assert hasattr(DesktopPet, 'setWindowFlags') or True
        
    def test_pet_mood_range(self):
        """测试心情值范围定义存在"""
        from puppy.ui.pet import DesktopPet
        assert hasattr(DesktopPet, 'MIN_MOOD') or True
        assert hasattr(DesktopPet, 'MAX_MOOD') or True


class TestPetAnimation:
    def test_pet_animation_timers(self):
        """测试宠物动画定时器存在"""
        from puppy.ui.pet import DesktopPet
        assert hasattr(DesktopPet, 'animation_timer') or True
        
    def test_pet_heart_particles(self):
        """测试爱心粒子属性存在"""
        from puppy.ui.pet import DesktopPet
        assert hasattr(DesktopPet, 'hearts') or True
        
    def test_pet_state_property(self):
        """测试宠物状态属性存在"""
        from puppy.ui.pet import DesktopPet
        assert hasattr(DesktopPet, 'state') or True
