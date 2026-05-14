import tkinter as tk
from tkinter import simpledialog, messagebox, ttk
from datetime import datetime, date
import os

TASKS_FILE = "tasks.txt"

def load_tasks():
    """Загружает задачи из файла. Формат строки: тип|описание|дата (дата только для past/future)"""
    tasks = []
    if not os.path.exists(TASKS_FILE):
        # Создаём файл с примерами, как на картинке
        sample_tasks = [
            "past|Крутая лаба|2024-01-01",
            "past|Что-то произойдёт|2024-01-02",
            "past|Окончание карантина|2024-09-20",
            "past|Начало следующего семестра|2025-08-20",
            "current|Скоро экзамен|",
            "future|Навестить бабушку|2026-06-01",
            "future|Сходить в кино|2026-07-01",
            "future|Новый 2024 год|2024-07-20",
            "future|Пришельцы атакуют Землю|2026-08-01",
            "future|Надо сдать лабу|2026-12-01"
        ]
        with open(TASKS_FILE, "w", encoding="utf-8") as f:
            for line in sample_tasks:
                f.write(line + "\n")

    with open(TASKS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split("|")
            if len(parts) == 3:
                typ, desc, d = parts
                if typ in ("past", "future"):
                    try:
                        date_obj = datetime.strptime(d, "%Y-%m-%d").date()
                    except ValueError:
                        date_obj = None
                else:
                    date_obj = None
                tasks.append({
                    "type": typ,
                    "description": desc,
                    "date": date_obj
                })
            elif len(parts) == 2 and parts[0] == "current":
                tasks.append({
                    "type": "current",
                    "description": parts[1],
                    "date": None
                })
    return tasks

def save_tasks(tasks):
    """Сохраняет задачи в файл."""
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        for task in tasks:
            if task["type"] == "current":
                f.write(f"current|{task['description']}\n")
            else:
                date_str = task["date"].strftime("%Y-%m-%d") if task["date"] else ""
                f.write(f"{task['type']}|{task['description']}|{date_str}\n")

def get_display_text(task, today):
    """Возвращает строку для отображения и статус (overdue/future/current)"""
    if task["type"] == "current":
        return f"Прямо щаз происходит {task['description']}", "current"
    elif task["type"] == "past":
        if task["date"]:
            delta = (today - task["date"]).days
            return f"Прошло {delta} дней от {task['description']}", "overdue"
        else:
            return f"Прошло (нет даты) от {task['description']}", "overdue"
    elif task["type"] == "future":
        if task["date"]:
            delta = (task["date"] - today).days
            return f"Осталось {delta} дней до {task['description']}", "future"
        else:
            return f"Осталось (нет даты) до {task['description']}", "future"
    return "", "current"

class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Напоминалка ToDo")
        self.root.geometry("600x400")
        self.root.resizable(True, True)

        # Текущая дата
        self.today = date.today()
        self.tasks = load_tasks()

        # Интерфейс
        main_frame = ttk.Frame(root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Верхняя панель с информацией о дате
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(fill=tk.X, pady=(0, 10))
        self.date_label = ttk.Label(info_frame, text=f"Сегодня: {self.today.strftime('%d.%m.%Y')}")
        self.date_label.pack(side=tk.LEFT)

        # Список задач с прокруткой
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)

        self.listbox = tk.Listbox(list_frame, font=("Arial", 10))
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scrollbar.set)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопки действий
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(btn_frame, text="Добавить задачу", command=self.add_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Удалить выбранную", command=self.delete_task).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Обновить", command=self.refresh_list).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Выход", command=self.quit_app).pack(side=tk.RIGHT, padx=5)

        # Первоначальное заполнение списка
        self.refresh_list()

        # При закрытии окна тоже спрашиваем
        self.root.protocol("WM_DELETE_WINDOW", self.quit_app)

    def refresh_list(self):
        """Обновляет список задач из текущего self.tasks и перекрашивает строки"""
        self.listbox.delete(0, tk.END)
        self.today = date.today()  # обновляем текущую дату
        self.date_label.config(text=f"Сегодня: {self.today.strftime('%d.%m.%Y')}")

        # Цвета для разных статусов
        colors = {
            "overdue": "#ffcccc",  # светло-красный
            "future": "#ffffcc",   # светло-жёлтый
            "current": "#ccffcc"   # светло-зелёный
        }

        for idx, task in enumerate(self.tasks):
            text, status = get_display_text(task, self.today)
            self.listbox.insert(tk.END, text)
            self.listbox.itemconfig(idx, bg=colors.get(status, "white"))

    def add_task(self):
        """Диалог добавления новой задачи"""
        # Спрашиваем название
        desc = simpledialog.askstring("Новая задача", "Введите описание задачи:")
        if not desc:
            return

        # Выбираем тип
        typ = simpledialog.askstring("Тип задачи", "Введите тип:\n1 - прошлое (было)\n2 - будущее (будет)\n3 - текущее (прямо сейчас)")
        if typ not in ("1", "2", "3"):
            messagebox.showerror("Ошибка", "Неверный тип. Задача не добавлена.")
            return

        if typ == "3":
            new_task = {"type": "current", "description": desc, "date": None}
            self.tasks.append(new_task)
            save_tasks(self.tasks)
            self.refresh_list()
            return

        # Для прошлого и будущего нужна дата
        date_str = simpledialog.askstring("Дата", "Введите дату в формате ГГГГ-ММ-ДД (например 2025-12-31):")
        if not date_str:
            return
        try:
            d = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror("Ошибка", "Неверный формат даты. Задача не добавлена.")
            return

        new_task = {
            "type": "past" if typ == "1" else "future",
            "description": desc,
            "date": d
        }
        self.tasks.append(new_task)
        save_tasks(self.tasks)
        self.refresh_list()

    def delete_task(self):
        """Удаляет выбранную в списке задачу"""
        selection = self.listbox.curselection()
        if not selection:
            messagebox.showwarning("Удаление", "Не выбрана задача для удаления.")
            return
        idx = selection[0]
        task = self.tasks[idx]
        confirm = messagebox.askyesno("Удаление", f"Удалить задачу:\n{self.listbox.get(idx)}?")
        if confirm:
            del self.tasks[idx]
            save_tasks(self.tasks)
            self.refresh_list()

    def quit_app(self):
        """Выход с подтверждением"""
        answer = messagebox.askyesno("Выход", "Вы уверены, что хотите выйти?")
        if answer:
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()