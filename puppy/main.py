import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from puppy.database import init_database
from puppy.ui.main_window import MainWindow
from puppy.ui.tray import SystemTray
from puppy.ui.pet import DesktopPet


class PuppyApp:
    def __init__(self):
        init_database()
        
        self.app = QApplication(sys.argv)
        self.app.setQuitOnLastWindowClosed(False)
        
        self.main_window = MainWindow()
        
        self.pet = DesktopPet(todo_service=self.main_window.todo_service)
        self.pet.set_main_window_callback(self.show_main_window)
        self.pet.show()
        
        self.tray = SystemTray(self.main_window, self.pet)
        self.tray.show()
        
        self.main_window.show()
        
        self._connect_pet_to_main()
    
    def show_main_window(self):
        if self.pet.isVisible():
            pet_pos = self.pet.pos()
            new_x = pet_pos.x() - 650
            if new_x < 0:
                new_x = 50
            self.main_window.move(new_x, pet_pos.y())
        self.main_window.show()
        self.main_window.activateWindow()
    
    def _connect_pet_to_main(self):
        # 关闭宠物状态变化时的通知
        # self.pet.state_changed.connect(self.on_pet_state_changed)
        pass
    
    def on_pet_state_changed(self, state):
        pass
        # if state == "happy":
        #     stats = self.main_window.todo_service.get_statistics()
        #     incomplete = stats.get('incomplete', 0)
            
        #     if incomplete == 0:
        #         message = "太棒了！所有任务都完成了！🎉"
        #     else:
        #         message = f"还有 {incomplete} 个任务要完成，加油！💪"
            
        #     self.tray.show_message("小企鹅", message)
    
    def run(self):
        sys.exit(self.app.exec_())


def main():
    puppy = PuppyApp()
    puppy.run()


if __name__ == "__main__":
    main()
