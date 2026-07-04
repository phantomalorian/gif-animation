import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk, ImageSequence
import sys
import os

class GIFWallpaperApp:
    def __init__(self, root, gif_path=None):
        self.root = root
        self.root.overrideredirect(True)
        self.root.bind('<Escape>', lambda e: self.root.destroy())
        
        #настройки окна
        self.root.geometry("300x200+100+100")
        self.root.configure(bg='black')
        self.root.attributes('-transparentcolor', 'black')
        self.root.attributes('-topmost', True)
        self.center_window()

        self.resizing = False
        self.resize_direction = None
        self.start_x = 0
        self.start_y = 0
        self.start_width = 0
        self.start_height = 0
        self.start_win_x = 0
        self.start_win_y = 0
        
        #Основной контейнер для gif
        self.gif_label = tk.Label(root, bg='black', cursor="fleur")
        self.gif_label.pack(expand=True, fill='both')
        
        #Фреймы для кнопок
        self.button_frame = tk.Frame(root, bg='black')
        self.button_frame.place(relx=1.0, rely=1.0, x=-5, y=-5, anchor='se')
        
        #Кнопка Load GIF
        self.load_gif_button = tk.Button(
            self.button_frame, 
            text="📁 Load GIF", 
            command=self.load_gif,
            bg='#2C2C2C',
            fg='white',
            relief='flat',
            border=0,
            font=('Times new roman', 12),
            width=10
        )
        self.load_gif_button.pack(side=tk.LEFT, padx=(0, 5))
        
        #Кнопка Exit
        self.exit_button = tk.Button(
            self.button_frame, 
            text="Exit", 
            command=self.root.destroy,
            bg='#2C2C2C',
            fg='white',
            relief='flat',
            border=0,
            font=('Times new roman', 12),
            width=10
        )
        self.exit_button.pack(side=tk.LEFT)
        
        #Переменные для анимации
        self.current_gif = None
        self.gif_frames = []
        self.gif_delays = []  
        self.gif_index = 0
        self.animation_id = None  
        
        #обработчики для перемещения окна
        self.gif_label.bind("<ButtonPress-1>", self.start_drag)
        self.gif_label.bind("<B1-Motion>", self.on_drag)
        
        #создание видимых элементов для изменения размера
        self.create_resize_handles()
        self.root.after(3000, self.hide_buttons)
        
        #показываем кнопки при наведении мыши
        self.gif_label.bind("<Enter>", self.show_buttons)
        self.gif_label.bind("<Leave>", self.hide_buttons_delayed)
        
        if gif_path and os.path.exists(gif_path):
            self.play_gif(gif_path)
    
    def center_window(self):
        #обновление окна для получения актуальных размеров
        self.root.update_idletasks()
        
        #получение размеров экрана
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        #получение размеров окна
        window_width = self.root.winfo_width()
        window_height = self.root.winfo_height()

        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2

        self.root.geometry(f"+{x}+{y}")
    
    def create_resize_handles(self):
        #видимые элементы для изменения размера
        self.resize_handles = {}
        
        #Углы 
        corners = [
            ("nw", 0, 0, "size_nw_se"),
            ("ne", 1.0, 0, "size_ne_sw"),
            ("sw", 0, 1.0, "size_ne_sw"),
            ("se", 1.0, 1.0, "size_nw_se")
        ]
        
        #Края
        edges = [
            ("n", 0.5, 0, "size_ns"),
            ("s", 0.5, 1.0, "size_ns"),
            ("w", 0, 0.5, "size_we"),
            ("e", 1.0, 0.5, "size_we")
        ]
        
        #создание фрейма для всех углов и краев
        for direction, relx, rely, cursor in corners:
            frame = tk.Frame(self.root, bg='gray', width=10, height=10, cursor=cursor)
            frame.place(relx=relx, rely=rely, anchor='center')
            frame.bind("<ButtonPress-1>", lambda e, dir=direction: self.start_resize(e, dir))
            frame.bind("<B1-Motion>", self.on_resize)
            frame.bind("<ButtonRelease-1>", self.stop_resize)
            self.resize_handles[direction] = frame
        
        for direction, relx, rely, cursor in edges:
            if direction in ["n", "s"]:
                frame = tk.Frame(self.root, bg='gray', width=30, height=5, cursor=cursor)
            else:
                frame = tk.Frame(self.root, bg='gray', width=5, height=30, cursor=cursor)
            frame.place(relx=relx, rely=rely, anchor='center')
            frame.bind("<ButtonPress-1>", lambda e, dir=direction: self.start_resize(e, dir))
            frame.bind("<B1-Motion>", self.on_resize)
            frame.bind("<ButtonRelease-1>", self.stop_resize)
            self.resize_handles[direction] = frame
    
    def start_resize(self, event, direction):
        self.resizing = True
        self.resize_direction = direction
        self.start_x = event.x_root
        self.start_y = event.y_root
        self.start_width = self.root.winfo_width()
        self.start_height = self.root.winfo_height()
        self.start_win_x = self.root.winfo_x()
        self.start_win_y = self.root.winfo_y()
    
    def on_resize(self, event):
        if not self.resizing:
            return
            
        #вычисление изменения размера
        delta_x = event.x_root - self.start_x
        delta_y = event.y_root - self.start_y
        
        #получение текущего размера
        width = self.start_width
        height = self.start_height
        x = self.start_win_x
        y = self.start_win_y
        
        #изменение размера в зависимости от направления
        if "e" in self.resize_direction:
            width = max(100, self.start_width + delta_x)
        elif "w" in self.resize_direction:
            width = max(100, self.start_width - delta_x)
            x = self.start_win_x + delta_x
        
        if "s" in self.resize_direction:
            height = max(100, self.start_height + delta_y)
        elif "n" in self.resize_direction:
            height = max(100, self.start_height - delta_y)
            y = self.start_win_y + delta_y
        
        # Применяем новые размеры и позицию
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def stop_resize(self, event):
        self.resizing = False
        self.resize_direction = None
    
    def load_gif(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("GIF files", "*.gif"), ("All files", "*.*")]
        )
        if file_path:
            self.play_gif(file_path)
    
    def play_gif(self, file_path):
        try:
            if self.animation_id:
                self.root.after_cancel(self.animation_id)
                self.animation_id = None

            self.gif_frames = []
            self.gif_delays = []
            self.gif_index = 0
            
            #загрузка нового GIF
            gif = Image.open(file_path)
            
            #получения размера GIF
            width, height = gif.size
            
            #установка размера окна под размер GIF
            self.root.geometry(f"{width}x{height}")
            
            #загрузка всех кадров GIF и их задержки
            for frame in ImageSequence.Iterator(gif):
                delay = frame.info.get('duration', 100)
                
                #преобразуем кадр в формат PhotoImage
                photo = ImageTk.PhotoImage(frame.convert('RGBA'))

                self.gif_frames.append(photo)
                self.gif_delays.append(delay)
            self.gif_index = 0
            self.animate_gif()
        except Exception as e:
            print(f"Error loading GIF: {e}")
    
    def animate_gif(self):
        if self.gif_frames and self.gif_index < len(self.gif_frames):
            self.gif_label.configure(image=self.gif_frames[self.gif_index])
            delay = self.gif_delays[self.gif_index]
            self.gif_index = (self.gif_index + 1) % len(self.gif_frames)
            self.animation_id = self.root.after(delay, self.animate_gif)
    
    def start_drag(self, event):
        if not self.resizing:
            self.x = event.x
            self.y = event.y
    
    def on_drag(self, event):
        if not self.resizing:
            deltax = event.x - self.x
            deltay = event.y - self.y
            new_x = self.root.winfo_x() + deltax
            new_y = self.root.winfo_y() + deltay
            self.root.geometry(f"+{new_x}+{new_y}")
    
    def hide_buttons(self):
        self.button_frame.place_forget()
        for handle in self.resize_handles.values():
            handle.place_forget()
    
    def show_buttons(self, event=None):
        self.button_frame.place(relx=1.0, rely=1.0, x=-5, y=-5, anchor='se')
        for direction, handle in self.resize_handles.items():
            if direction == "nw":
                handle.place(relx=0, rely=0, anchor='center')
            elif direction == "ne":
                handle.place(relx=1.0, rely=0, anchor='center')
            elif direction == "sw":
                handle.place(relx=0, rely=1.0, anchor='center')
            elif direction == "se":
                handle.place(relx=1.0, rely=1.0, anchor='center')
            elif direction == "n":
                handle.place(relx=0.5, rely=0, anchor='center')
            elif direction == "s":
                handle.place(relx=0.5, rely=1.0, anchor='center')
            elif direction == "w":
                handle.place(relx=0, rely=0.5, anchor='center')
            elif direction == "e":
                handle.place(relx=1.0, rely=0.5, anchor='center')
        
        #перезапуск таймера скрытия
        self.root.after(3000, self.hide_buttons)
    
    def hide_buttons_delayed(self, event=None):
        #время ожидания отклика пользователя
        self.root.after(3000, self.hide_buttons)

def main():
    gif_path = None #проверка аргументов
    if len(sys.argv) > 1:
        gif_path = sys.argv[1]
    
    root = tk.Tk()
    app = GIFWallpaperApp(root, gif_path)
    root.mainloop()

if __name__ == "__main__":
    main()