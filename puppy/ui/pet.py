from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QMenu
from PyQt5.QtCore import Qt, QTimer, QPoint, QPropertyAnimation, QEasingCurve, pyqtSignal
from PyQt5.QtGui import QPixmap, QPainter, QColor, QFont, QPainter, QPalette, QMovie
from PyQt5.QtMultimedia import QSound
from datetime import datetime
import os


class TodoBubble(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(200, 150)
        self.setWindowFlags(Qt.ToolTip | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setup_ui()
    
    def setup_ui(self):
        self.setStyleSheet("""
            background-color: rgba(255, 255, 255, 240);
            border: 2px solid #FFB6C1;
            border-radius: 10px;
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        self.setLayout(layout)
        
        self.title_label = QLabel("📋 待办事项")
        self.title_label.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        self.title_label.setStyleSheet("color: #FF69B4;")
        layout.addWidget(self.title_label)
        
        self.content_label = QLabel()
        self.content_label.setFont(QFont("Microsoft YaHei", 9))
        self.content_label.setStyleSheet("color: #333333;")
        self.content_label.setWordWrap(True)
        layout.addWidget(self.content_label)
    
    def update_content(self, todos):
        if not todos:
            self.content_label.setText("✅ 所有任务已完成！")
            return
        
        priority_labels = {1: "🟢", 2: "🟡", 3: "🔴"}
        text = ""
        for i, todo in enumerate(todos, 1):
            priority = priority_labels.get(todo['priority'], "🟢")
            due_str = ""
            if todo['due_date']:
                due_str = f" ({todo['due_date'].strftime('%m-%d %H:%M')})"
            text += f"{i}. {priority} {todo['title']}{due_str}\n"
        
        self.content_label.setText(text.strip())


class DesktopPet(QWidget):
    MIN_MOOD = 0
    MAX_MOOD = 100
    
    state_changed = pyqtSignal(str)
    
    def __init__(self, todo_service=None):
        super().__init__()
        self.mood = 100
        self.state = "idle"
        self.is_following = False
        self.hearts = []
        self.click_count = 0
        self.dragging = False
        self.drag_position = None
        self.main_window_callback = None
        self.todo_service = todo_service
        self.todo_bubble = None
        self.bubble_timer = None
        
        self._setup_window()
        self._create_pet_label()
        self._setup_timers()
        self._setup_context_menu()
    
    def _setup_context_menu(self):
        self.context_menu = QMenu(self)
        
        self.hide_action = self.context_menu.addAction("隐藏宠物")
        self.hide_action.triggered.connect(self.hide)
        
        self.show_action = self.context_menu.addAction("显示宠物")
        self.show_action.triggered.connect(self.show)
        
        self.context_menu.addSeparator()
        
        self.quit_action = self.context_menu.addAction("退出")
        self.quit_action.triggered.connect(self.quit_app)
    
    def quit_app(self):
        self.hide()
        from PyQt5.QtWidgets import QApplication
        QApplication.instance().quit()
    
    def contextMenuEvent(self, event):
        self.context_menu.exec_(event.globalPos())
    
    def set_main_window_callback(self, callback):
        self.main_window_callback = callback
    
    def set_todo_service(self, todo_service):
        self.todo_service = todo_service
    
    def _setup_window(self):
        frames_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        pet_path = os.path.join(frames_dir, 'frames', 'pet.png')
        
        if os.path.exists(pet_path):
            self.animation_mode = 'image'
            self.pet_pixmap = QPixmap(pet_path)
            if self.pet_pixmap.width() > 400:
                self.pet_pixmap = self.pet_pixmap.scaled(200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.setFixedSize(self.pet_pixmap.width(), self.pet_pixmap.height())
        else:
            pet_gif_path = os.path.join(frames_dir, 'frames', 'pet.gif')
            if os.path.exists(pet_gif_path):
                self.animation_mode = 'gif'
                self.gif = QMovie(pet_gif_path)
                self.gif.setCacheMode(QMovie.CacheAll)
                size = self.gif.scaledSize()
                self.setFixedSize(size.width(), size.height())
            else:
                self.animation_mode = 'draw'
                self.setFixedSize(100, 100)
        
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.SubWindow
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.move_to_corner()
    
    def _create_pet_label(self):
        self.pet_label = QLabel(self)
        
        if hasattr(self, 'animation_mode'):
            if self.animation_mode == 'image':
                self.pet_label.setPixmap(self.pet_pixmap)
                self.pet_label.setFixedSize(self.pet_pixmap.width(), self.pet_pixmap.height())
                self.pet_label.setAlignment(Qt.AlignCenter)
            elif self.animation_mode == 'gif':
                self.pet_label.setMovie(self.gif)
                self.gif.start()
                size = self.gif.scaledSize()
                self.pet_label.setFixedSize(size.width(), size.height())
                self.pet_label.setAlignment(Qt.AlignCenter)
            else:
                self.pet_label.setFixedSize(100, 100)
                self.pet_label.setAlignment(Qt.AlignCenter)
                self._update_pet_image()
        else:
            self.pet_label.setFixedSize(100, 100)
            self.pet_label.setAlignment(Qt.AlignCenter)
            self._update_pet_image()
    
    def _setup_timers(self):
        self.animation_timer = QTimer()
        self.animation_timer.timeout.connect(self._on_animation_tick)
        self.animation_timer.start(200)
        
        self.heart_timer = QTimer()
        self.heart_timer.timeout.connect(self._update_hearts)
    
    def _update_pet_image(self):
        if hasattr(self, 'animation_mode') and self.animation_mode == 'image':
            return
        
        pixmap = QPixmap(100, 100)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        
        mood_color = self._get_mood_color()
        painter.setBrush(mood_color)
        painter.setPen(QColor(255, 105, 180))
        painter.drawEllipse(10, 10, 80, 80)
        
        painter.setBrush(QColor(255, 255, 255))
        painter.drawEllipse(30, 35, 15, 20)
        painter.drawEllipse(55, 35, 15, 20)
        
        painter.setBrush(QColor(0, 0, 0))
        painter.drawEllipse(35, 40, 8, 10)
        painter.drawEllipse(57, 40, 8, 10)
        
        if self.state == "happy":
            painter.setPen(QColor(255, 105, 180))
            painter.setBrush(QColor(255, 105, 180))
            painter.drawEllipse(35, 65, 30, 15)
        
        painter.end()
        self.pet_label.setPixmap(pixmap)
    
    def _get_mood_color(self):
        if self.mood >= 80:
            return QColor(255, 182, 193)
        elif self.mood >= 50:
            return QColor(255, 218, 185)
        else:
            return QColor(200, 200, 200)
    
    def move_to_corner(self):
        from PyQt5.QtWidgets import QDesktopWidget
        screen = QDesktopWidget().screenGeometry()
        x = screen.width() - 120
        y = screen.height() - 120
        self.move(x, y)
    
    def set_mood(self, mood: int):
        self.mood = max(self.MIN_MOOD, min(self.MAX_MOOD, mood))
        self._update_pet_image()
    
    def get_mood(self) -> int:
        return self.mood
    
    def _on_animation_tick(self):
        if self.state == "idle":
            pass
        elif self.state == "walking":
            self._animate_walking()
    
    def play_idle_animation(self):
        self.state = "idle"
        self._update_pet_image()
        self.state_changed.emit("idle")
    
    def play_hover_hearts(self):
        self.state = "happy"
        self._play_sound()
        self._update_pet_image()
        self._spawn_heart()
        self.state_changed.emit("happy")
        
        QTimer.singleShot(1000, lambda: self.play_idle_animation())
    
    def play_click_feedback(self):
        self.click_count += 1
        
        if self.click_count >= 10:
            self._spawn_dizzy_effect()
            self.click_count = 0
        else:
            effect_type = self.click_count % 4
            if effect_type == 0:
                self._spawn_heart()
            elif effect_type == 1:
                self._spawn_star()
            elif effect_type == 2:
                self._spawn_sparkle()
            else:
                self._spawn_hearts(count=3)
        
        self.state = "happy"
        self._play_sound()
        self.state_changed.emit("happy")
        
        QTimer.singleShot(500, lambda: self.play_idle_animation())
    
    def _play_sound(self):
        sound_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'sounds', 'dog.wav')
        
        if os.path.exists(sound_path):
            try:
                sound = QSound(sound_path)
                sound.play()
            except Exception as e:
                print(f"播放音效失败: {e}")
    
    def _spawn_heart(self):
        heart = QLabel(self)
        heart.setText("❤️")
        heart.setFont(QFont("Arial", 12))
        heart.setStyleSheet("background: transparent;")
        
        import random
        x = random.randint(20, 80)
        y = random.randint(20, 80)
        heart.setGeometry(x, y, 30, 30)
        
        heart.show()
        self.hearts.append({
            'label': heart,
            'y': y,
            'opacity': 1.0,
            'speed': 2,
            'type': 'heart'
        })
        
        if not self.heart_timer.isActive():
            self.heart_timer.start(50)
    
    def _spawn_star(self):
        star = QLabel(self)
        star.setText("⭐")
        star.setFont(QFont("Arial", 14))
        star.setStyleSheet("background: transparent;")
        
        import random
        x = random.randint(20, 80)
        y = random.randint(20, 80)
        star.setGeometry(x, y, 30, 30)
        
        star.show()
        self.hearts.append({
            'label': star,
            'y': y,
            'opacity': 1.0,
            'speed': 3,
            'type': 'star'
        })
        
        if not self.heart_timer.isActive():
            self.heart_timer.start(50)
    
    def _spawn_sparkle(self):
        sparkle = QLabel(self)
        sparkle.setText("✨")
        sparkle.setFont(QFont("Arial", 14))
        sparkle.setStyleSheet("background: transparent;")
        
        import random
        x = random.randint(20, 80)
        y = random.randint(20, 80)
        sparkle.setGeometry(x, y, 30, 30)
        
        sparkle.show()
        self.hearts.append({
            'label': sparkle,
            'y': y,
            'opacity': 1.0,
            'speed': 2,
            'type': 'sparkle'
        })
        
        if not self.heart_timer.isActive():
            self.heart_timer.start(50)
    
    def _spawn_hearts(self, count=3):
        import random
        for _ in range(count):
            heart = QLabel(self)
            heart.setText("💖")
            heart.setFont(QFont("Arial", 10))
            heart.setStyleSheet("background: transparent;")
            
            x = random.randint(20, 80)
            y = random.randint(20, 80)
            heart.setGeometry(x, y, 25, 25)
            
            heart.show()
            self.hearts.append({
                'label': heart,
                'y': y,
                'opacity': 1.0,
                'speed': 2,
                'type': 'hearts'
            })
        
        if not self.heart_timer.isActive():
            self.heart_timer.start(50)
    
    def _spawn_dizzy_effect(self):
        import random
        for i in range(5):
            effect = QLabel(self)
            texts = ["💫", "😵", "🌀", "💙", "🕊️"]
            effect.setText(random.choice(texts))
            effect.setFont(QFont("Arial", 16))
            effect.setStyleSheet("background: transparent;")
            
            x = random.randint(10, 70)
            y = random.randint(10, 70)
            effect.setGeometry(x, y, 30, 30)
            
            effect.show()
            self.hearts.append({
                'label': effect,
                'y': y,
                'opacity': 1.0,
                'speed': 1,
                'type': 'dizzy'
            })
        
        if not self.heart_timer.isActive():
            self.heart_timer.start(50)
    
    def _update_hearts(self):
        for heart_data in self.hearts[:]:
            speed = heart_data.get('speed', 2)
            heart_data['y'] -= speed
            heart_data['opacity'] -= 0.02
            
            heart_data['label'].move(heart_data['label'].x(), heart_data['y'])
            heart_data['label'].setWindowOpacity(heart_data['opacity'])
            
            if heart_data['opacity'] <= 0:
                heart_data['label'].deleteLater()
                self.hearts.remove(heart_data)
        
        if not self.hearts:
            self.heart_timer.stop()
    
    def _animate_walking(self):
        pass
    
    def follow_mouse(self, enabled: bool):
        self.is_following = enabled
    
    def _show_todo_bubble(self):
        if not self.todo_service:
            return
        
        todos = self.todo_service.get_incomplete_todos_for_display(limit=5)
        
        if self.todo_bubble is None:
            self.todo_bubble = TodoBubble()
        
        self.todo_bubble.update_content(todos)
        
        pet_pos = self.pos()
        bubble_x = pet_pos.x() + self.width() + 10
        bubble_y = pet_pos.y()
        
        from PyQt5.QtWidgets import QDesktopWidget
        screen = QDesktopWidget().screenGeometry()
        if bubble_x + self.todo_bubble.width() > screen.width():
            bubble_x = pet_pos.x() - self.todo_bubble.width() - 10
        
        self.todo_bubble.move(bubble_x, bubble_y)
        self.todo_bubble.show()
    
    def _hide_todo_bubble(self):
        if self.todo_bubble:
            self.todo_bubble.hide()
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            
            self._hide_todo_bubble()
            
            if self.main_window_callback:
                self.main_window_callback()
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        if self.dragging and event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self.drag_position)
            self._hide_todo_bubble()
        super().mouseMoveEvent(event)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            if self.dragging:
                self.play_click_feedback()
            self.dragging = False
        super().mouseReleaseEvent(event)
    
    def enterEvent(self, event):
        # 关闭鼠标悬停时的任何动画和通知
        # self.play_hover_hearts()
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        self._hide_todo_bubble()
        super().leaveEvent(event)
    
    def close(self):
        self._hide_todo_bubble()
        for heart_data in self.hearts:
            heart_data['label'].deleteLater()
        self.hearts.clear()
        if self.todo_bubble:
            self.todo_bubble.close()
        super().close()
