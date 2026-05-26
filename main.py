import json
import os
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk
from tkcalendar import DateEntry

DATA_FILE = "trainings.json"


class TrainingPlanner:

    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner — План тренировок")
        self.root.geometry("800x600")

        # Доступные типы тренировок
        self.workout_types = [
            "Все типы",
            "Кардио",
            "Силовая",
            "Растяжка",
            "Йога",
            "Кроссфит",
            "Другое",
        ]
        self.trainings = []

        self.setup_ui()
        self.load_data()
        self.refresh_table(self.trainings)

    def setup_ui(self):
        # --- Левая панель: Форма добавления ---
        form_frame = ttk.LabelFrame(
            self.root, text=" Добавить тренировку ", padding=15
        )
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        # Выбор даты
        ttk.Label(form_frame, text="Дата:").pack(anchor=tk.W, pady=2)
        self.date_entry = DateEntry(
            form_frame, width=15, background="darkblue", date_pattern="yyyy-mm-dd"
        )
        self.date_entry.pack(fill=tk.X, pady=5)

        # Выбор типа тренировки
        ttk.Label(form_frame, text="Тип тренировки:").pack(
            anchor=tk.W, pady=2
        )
        self.type_box = ttk.Combobox(
            form_frame, values=self.workout_types[1:], state="readonly"
        )
        self.type_box.pack(fill=tk.X, pady=5)
        self.type_box.current(0)

        # Ввод длительности
        ttk.Label(form_frame, text="Длительность (мин):").pack(
            anchor=tk.W, pady=2
        )
        self.duration_entry = ttk.Entry(form_frame)
        self.duration_entry.pack(fill=tk.X, pady=5)

        # Кнопка добавления
        add_btn = ttk.Button(
            form_frame, text="Добавить тренировку", command=self.add_training
        )
        add_btn.pack(fill=tk.X, pady=15)

        # --- Правая панель: Фильтры и Таблица ---
        right_frame = ttk.Frame(self.root, padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Блок фильтрации
        filter_frame = ttk.LabelFrame(right_frame, text=" Фильтры ", padding=10)
        filter_frame.pack(fill=tk.X, pady=5)

        ttk.Label(filter_frame, text="Тип:").grid(
            row=0, column=0, padx=5, pady=5, sticky=tk.W
        )
        self.filter_type = ttk.Combobox(
            filter_frame, values=self.workout_types, state="readonly", width=12
        )
        self.filter_type.grid(row=0, column=1, padx=5, pady=5)
        self.filter_type.current(0)

        ttk.Label(filter_frame, text="С:").grid(row=0, column=2, padx=5, pady=5)
        self.filter_start = DateEntry(
            filter_frame, width=10, date_pattern="yyyy-mm-dd"
        )
        self.filter_start.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(filter_frame, text="По:").grid(
            row=0, column=4, padx=5, pady=5
        )
        self.filter_end = DateEntry(
            filter_frame, width=10, date_pattern="yyyy-mm-dd"
        )
        self.filter_end.grid(row=0, column=5, padx=5, pady=5)

        # Кнопки управления фильтрами
        filter_btn = ttk.Button(
            filter_frame, text="Применить", command=self.apply_filters
        )
        filter_btn.grid(row=1, column=0, columnspan=3, pady=10, sticky=tk.EW)

        reset_btn = ttk.Button(
            filter_frame, text="Сбросить", command=self.reset_filters
        )
        reset_btn.grid(row=1, column=3, columnspan=3, pady=10, sticky=tk.EW)

        # Таблица записей
        self.tree = ttk.Treeview(
            right_frame, columns=("Дата", "Тип", "Длительность"), show="headings"
        )
        self.tree.heading("Дата", text="Дата тренировки", anchor=tk.W)
        self.tree.heading("Тип", text="Тип", anchor=tk.W)
        self.tree.heading("Длительность", text="Длительность (мин)", anchor=tk.W)
        self.tree.pack(fill=tk.BOTH, expand=True, pady=5)

    # --- Бизнес-логика ---

    def add_training(self):
        duration_str = self.duration_entry.get().strip()

        # Валидация длительности (положительное целое число)
        try:
            duration = int(duration_str)
            if duration <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Ошибка ввода",
                "Длительность должна быть положительным целым числом!",
            )
            return

        # Валидация корректности формата даты
        date_str = self.date_entry.get()
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror(
                "Ошибка ввода", "Неверный формат даты (требуется YYYY-MM-DD)."
            )
            return

        workout_type = self.type_box.get()

        # Создание записи
        training = {
            "date": date_str,
            "type": workout_type,
            "duration": duration,
        }

        self.trainings.append(training)
        self.save_data()
        self.reset_filters()  # Сброс фильтров для отображения новой записи
        self.duration_entry.delete(0, tk.END)

    def apply_filters(self):
        selected_type = self.filter_type.get()
        start_str = self.filter_start.get()
        end_str = self.filter_end.get()

        start_date = datetime.strptime(start_str, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_str, "%Y-%m-%d").date()

        if start_date > end_date:
            messagebox.showerror(
                "Ошибка фильтра", "Дата начала не может быть позже даты конца!"
            )
            return

        filtered_list = []
        for t in self.trainings:
            t_date = datetime.strptime(t["date"], "%Y-%m-%d").date()

            # Сортировка по типу
            if selected_type != "Все типы" and t["type"] != selected_type:
                continue

            # Фильтрация по временному периоду
            if not (start_date <= t_date <= end_date):
                continue

            filtered_list.append(t)

        self.refresh_table(filtered_list)

    def reset_filters(self):
        self.filter_type.current(0)
        self.filter_start.set_date(datetime.now())
        self.filter_end.set_date(datetime.now())
        self.refresh_table(self.trainings)

    def refresh_table(self, data_list):
        # Очистка текущих строк UI
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Сортировка по дате (от свежих к старым)
        sorted_data = sorted(
            data_list,
            key=lambda x: datetime.strptime(x["date"], "%Y-%m-%d"),
            reverse=True,
        )

        for t in sorted_data:
            self.tree.insert(
                "", "end", values=(t["date"], t["type"], f"{t['duration']} мин")
            )

    # --- Работа со структурами данных JSON ---

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.trainings, f, indent=4, ensure_ascii=False)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.trainings = json.load(f)
            except json.JSONDecodeError:
                self.trainings = []
                messagebox.showwarning(
                    "Внимание",
                    "Файл сохранений поврежден. Создана чистая база данных.",
                )


if __name__ == "__main__":
    root = tk.Tk()
    app = TrainingPlanner(root)
    root.mainloop()
