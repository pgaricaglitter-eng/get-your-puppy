from PyQt5.QtWidgets import QSystemTrayIcon, QMenu, QAction
from PyQt5.QtCore import pyqtSignal, Qt
from PyQt5.QtGui import QIcon


class SystemTray(QSystemTrayIcon):
    activated = pyqtSignal()
    
    DoubleClickTrigger = QSystemTrayIcon.Trigger
    
    def __init__(self, main_window, pet=None):
        super().__init__()
        self.main_window = main_window
        self.pet = pet
        self._setup_icon()
        self._setup_menu()
        self._connect_signals()
    
    def _setup_menu(self):
        self.menu = QMenu()
        
        self.show_window_action = QAction("显示主窗口", self.menu)
        self.menu.addAction(self.show_window_action)
        
        if self.pet:
            self.show_pet_action = QAction("显示宠物", self.menu)
            self.menu.addAction(self.show_pet_action)
            
            self.hide_pet_action = QAction("隐藏宠物", self.menu)
            self.menu.addAction(self.hide_pet_action)
        
        self.menu.addSeparator()
        
        self.quit_action = QAction("退出", self.menu)
        self.menu.addAction(self.quit_action)
        
        self.setContextMenu(self.menu)
    
    def _setup_icon(self):
        self.setIcon(self._create_default_icon())
        self.setToolTip("桌面小助手")
    
    def _create_default_icon(self):
        from PyQt5.QtGui import QPixmap, QPainter, QColor, QFont
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setBrush(QColor(255, 182, 193))
        painter.setPen(QColor(255, 105, 180))
        painter.drawEllipse(4, 4, 24, 24)
        painter.setFont(QFont("Arial", 14, QFont.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignCenter, "P")
        painter.end()
        return QIcon(pixmap)
    
    def _connect_signals(self):
        self.activated.connect(self._on_activated)
        self.show_window_action.triggered.connect(self._on_show_window)
        
        if self.pet:
            self.show_pet_action.triggered.connect(self._on_show_pet)
            self.hide_pet_action.triggered.connect(self._on_hide_pet)
        
        self.quit_action.triggered.connect(self._on_quit)
    
    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            if self.main_window.isVisible():
                self.main_window.hide()
            else:
                self.main_window.show()
                self.main_window.activateWindow()
    
    def _on_show_window(self):
        self.main_window.show()
        self.main_window.activateWindow()
    
    def _on_show_pet(self):
        if self.pet:
            self.pet.show()
    
    def _on_hide_pet(self):
        if self.pet:
            self.pet.hide()
    
    def _on_quit(self):
        self.hide()
        from PyQt5.QtWidgets import QApplication
        QApplication.instance().quit()
    
    def update_tooltip(self, text: str):
        self.setToolTip(text)
    
    def show_message(self, title: str, message: str, icon=QSystemTrayIcon.Information, duration=3000):
        self.showMessage(title, message, icon, duration)
