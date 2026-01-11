import tkinter as tk
from tkinter import ttk, messagebox
import itertools
import json
import math


class LogicGateSimulatorFinal:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Система моделирования логических вентилей")
        self.root.geometry("1400x800")

        # Данные приложения
        self.gates = []
        self.connections = []
        self.selected_gate = None
        self.current_gate_type = "AND"
        self.connecting = False
        self.temp_line = None
        self.start_gate = None
        self.start_point = None
        self.start_is_output = False

        # Для перемещения элементов
        self.dragging = False
        self.drag_offset_x = 0
        self.drag_offset_y = 0

        # Цветовая схема
        self.colors = {
            'bg': '#f8f5f0',
            'header': '#e8dcc8',
            'panel': '#f0ebe0',
            'button': '#d8c8a8',
            'gate': '#f0e6d8',
            'wire': '#a89068',
            'wire_high': '#d87040',
            'wire_low': '#7088a0',
            'table_header': '#b89058',
            'table_row1': '#f8f5f0',
            'table_row2': '#f0ebe0',
            'input': '#e0f0f8',
            'output': '#f8e0e0',
            'canvas_bg': '#ffffff',
            'grid': '#e0d8d0',
            'text': '#584830',
            'selected': '#d87040',
            'dragging': '#ffaa00',
            'clear_btn': '#d9534f'
        }

        # Создание интерфейса
        self.create_interface()

        # Загрузка демо-схемы
        self.create_demo_circuit()

        # Обновляем таблицу при запуске
        self.update_truth_table()

    def create_interface(self):
        """Создание интерфейса"""
        # Основной контейнер
        main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # ВЕРХНЯЯ ЧАСТЬ
        header_frame = tk.Frame(main_frame, bg=self.colors['header'], height=45)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        title = tk.Label(header_frame,
                         text="СИСТЕМА МОДЕЛИРОВАНИЯ ЛОГИЧЕСКИХ ВЕНТИЛЕЙ",
                         font=('Arial', 14, 'bold'),
                         bg=self.colors['header'],
                         fg=self.colors['text'])
        title.pack(expand=True, pady=10)

        # ОСНОВНАЯ ЧАСТЬ
        content_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        content_frame.pack(fill=tk.BOTH, expand=True, pady=8)

        # ЛЕВАЯ КОЛОНКА - УВЕЛИЧЕНА
        left_panel = tk.Frame(content_frame, bg=self.colors['panel'], width=420)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        left_panel.pack_propagate(False)

        # ПРАВАЯ КОЛОНКА
        right_panel = tk.Frame(content_frame, bg=self.colors['bg'])
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # === ЛЕВАЯ ПАНЕЛЬ ===

        # 1. Таблица истинности
        truth_frame = tk.LabelFrame(left_panel,
                                    text="ТАБЛИЦА ИСТИННОСТИ",
                                    font=('Arial', 12, 'bold'),
                                    bg=self.colors['panel'],
                                    fg=self.colors['table_header'])
        truth_frame.pack(fill=tk.BOTH, padx=8, pady=6, expand=True)

        # Фрейм для заголовков таблицы
        self.table_header_frame = tk.Frame(truth_frame, bg=self.colors['panel'])
        self.table_header_frame.pack(fill=tk.X, padx=5, pady=(5, 0))

        # Динамические заголовки будут создаваться здесь
        self.table_headers_label = tk.Label(self.table_header_frame,
                                            text="IN1 | IN2 | IN3 | OUT",
                                            bg=self.colors['panel'],
                                            fg=self.colors['text'],
                                            font=('Arial', 10, 'bold'))
        self.table_headers_label.pack()

        # Контейнер для таблицы с увеличенной высотой
        table_container = tk.Frame(truth_frame, bg='white')
        table_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Создаем Treeview с увеличенной высотой
        style = ttk.Style()
        style.configure("Custom.Treeview",
                        background=self.colors['table_row1'],
                        foreground=self.colors['text'],
                        rowheight=28)
        style.configure("Custom.Treeview.Heading",
                        background=self.colors['table_header'],
                        foreground=self.colors['text'],
                        font=('Arial', 11, 'bold'))

        # Инициализируем таблицу пустой, колонки добавим динамически
        self.truth_table = ttk.Treeview(table_container,
                                        show="headings",
                                        height=12,
                                        style="Custom.Treeview")

        scrollbar = ttk.Scrollbar(table_container, command=self.truth_table.yview)
        self.truth_table.configure(yscrollcommand=scrollbar.set)

        self.truth_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопки под таблицей
        table_buttons_frame = tk.Frame(truth_frame, bg=self.colors['panel'])
        table_buttons_frame.pack(fill=tk.X, pady=6)

        tk.Button(table_buttons_frame,
                  text="ОБНОВИТЬ ТАБЛИЦУ",
                  command=self.update_truth_table,
                  bg=self.colors['button'],
                  fg=self.colors['text'],
                  font=('Arial', 10),
                  width=18).pack(side=tk.LEFT, padx=2)

        # 2. Вентили
        gates_frame = tk.LabelFrame(left_panel,
                                    text="ВЕНТИЛИ",
                                    font=('Arial', 12, 'bold'),
                                    bg=self.colors['panel'],
                                    fg=self.colors['table_header'])
        gates_frame.pack(fill=tk.BOTH, padx=8, pady=6)

        gate_buttons = [
            ("AND", "AND"),
            ("OR", "OR"),
            ("NOT", "NOT"),
            ("XOR", "XOR"),
            ("NAND", "NAND"),
            ("NOR", "NOR"),
            ("INPUT", "ВХОД"),
            ("OUTPUT", "ВЫХОД")
        ]

        buttons_frame = tk.Frame(gates_frame, bg=self.colors['panel'])
        buttons_frame.pack(fill=tk.BOTH, padx=5, pady=8)

        for i, (gate_type, label) in enumerate(gate_buttons):
            row = i // 2
            col = i % 2

            color = self.colors['button']
            if gate_type in ["INPUT", "OUTPUT"]:
                color = self.colors['wire_low'] if gate_type == "INPUT" else self.colors['wire_high']

            btn = tk.Button(buttons_frame,
                            text=label,
                            command=lambda gt=gate_type: self.select_gate_type(gt),
                            bg=color,
                            fg=self.colors['text'],
                            font=('Arial', 10),
                            relief='raised',
                            width=12,
                            height=1)
            btn.grid(row=row, column=col, padx=4, pady=4, sticky='ew')
            buttons_frame.grid_columnconfigure(col, weight=1)

        # 3. Управление
        control_frame = tk.LabelFrame(left_panel,
                                      text="УПРАВЛЕНИЕ",
                                      font=('Arial', 12, 'bold'),
                                      bg=self.colors['panel'],
                                      fg=self.colors['table_header'])
        control_frame.pack(fill=tk.BOTH, padx=8, pady=6)

        # Кнопка соединений
        self.connect_btn = tk.Button(control_frame,
                                     text="🔗 РЕЖИМ СОЕДИНЕНИЙ",
                                     command=self.toggle_connection_mode,
                                     bg="#a57236",
                                     fg='white',
                                     font=('Arial', 11, 'bold'),
                                     relief='raised',
                                     width=22,
                                     height=2)
        self.connect_btn.pack(pady=8)

        # Кнопка ОЧИСТИТЬ ВСЁ
        tk.Button(control_frame,
                  text="🗑️ ОЧИСТИТЬ ВСЁ",
                  command=self.clear_everything,
                  bg=self.colors['clear_btn'],
                  fg='white',
                  font=('Arial', 11, 'bold'),
                  relief='raised',
                  width=22,
                  height=2).pack(pady=8)

        # Остальные кнопки управления
        other_buttons = [
            ("АНАЛИЗ", self.run_analysis),
            ("ИНФО", self.analyze_circuit),
            ("СОХРАНИТЬ", self.save_circuit),
            ("ЗАГРУЗИТЬ", self.load_circuit)
        ]

        for text, command in other_buttons:
            btn = tk.Button(control_frame,
                            text=text,
                            command=command,
                            bg=self.colors['button'],
                            fg=self.colors['text'],
                            font=('Arial', 10),
                            width=18)
            btn.pack(pady=4)

        self.mode_label = tk.Label(control_frame,
                                   text="Режим: Добавление элементов",
                                   bg=self.colors['panel'],
                                   fg=self.colors['text'],
                                   font=('Arial', 10))
        self.mode_label.pack(pady=8)

        # === ПРАВАЯ ПАНЕЛЬ ===

        info_frame = tk.Frame(right_panel, bg=self.colors['panel'], height=40)
        info_frame.pack(fill=tk.X, pady=(0, 8))
        info_frame.pack_propagate(False)

        self.selection_info = tk.Label(info_frame,
                                       text="Выберите элемент слева и кликните на рабочей области",
                                       bg=self.colors['panel'],
                                       fg=self.colors['text'],
                                       font=('Arial', 11))
        self.selection_info.pack(expand=True)

        tk.Button(info_frame,
                  text="УДАЛИТЬ (DEL)",
                  command=self.delete_selected,
                  bg="#a57236",
                  fg='white',
                  font=('Arial', 10)).pack(side=tk.RIGHT, padx=5)

        # Рабочая область
        canvas_container = tk.LabelFrame(right_panel,
                                         text="РАБОЧАЯ ОБЛАСТЬ",
                                         font=('Arial', 12, 'bold'),
                                         bg=self.colors['bg'],
                                         fg=self.colors['table_header'])
        canvas_container.pack(fill=tk.BOTH, expand=True)

        canvas_frame = tk.Frame(canvas_container, bg=self.colors['canvas_bg'])
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.canvas = tk.Canvas(canvas_frame,
                                bg=self.colors['canvas_bg'],
                                scrollregion=(0, 0, 1600, 1600))

        v_scroll = tk.Scrollbar(canvas_frame, command=self.canvas.yview)
        h_scroll = tk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.canvas.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')

        canvas_frame.grid_rowconfigure(0, weight=1)
        canvas_frame.grid_columnconfigure(0, weight=1)

        # Привязка событий для перемещения
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)
        self.canvas.bind("<Button-3>", self.on_canvas_right_click)
        self.root.bind("<Delete>", self.delete_selected)

    def draw_grid(self):
        """Рисует сетку"""
        grid_size = 20
        x2, y2 = 1600, 1600

        for x in range(0, x2 + grid_size, grid_size):
            self.canvas.create_line(x, 0, x, y2, fill=self.colors['grid'], width=0.5)

        for y in range(0, y2 + grid_size, grid_size):
            self.canvas.create_line(0, y, x2, y, fill=self.colors['grid'], width=0.5)

    def create_demo_circuit(self):
        """Создание демо-схемы"""
        self.gates.clear()
        self.connections.clear()

        # Простая демо-схема
        input1 = InputSource("IN1", False, 150, 150)
        input2 = InputSource("IN2", False, 150, 250)
        and_gate = LogicGate("AND1", "AND", 300, 200)
        output = OutputDisplay("OUT1", 450, 200)

        for gate in [input1, input2, and_gate, output]:
            self.add_gate(gate)

        # Соединяем
        self.add_connection(input1, 0, and_gate, 0)
        self.add_connection(input2, 0, and_gate, 1)
        self.add_connection(and_gate, 0, output, 0)

        # Рисуем
        self.draw_all()

    def add_gate(self, gate):
        """Добавление вентиля"""
        self.gates.append(gate)

    def select_gate_type(self, gate_type):
        """Выбор типа вентиля"""
        self.current_gate_type = gate_type
        self.mode_label.config(text=f"Режим: Добавление {gate_type}")
        self.selection_info.config(text=f"Выбран: {gate_type}. Кликните на рабочей области")

    def toggle_connection_mode(self):
        """Переключение режима соединений"""
        self.connecting = not self.connecting
        if self.connecting:
            self.mode_label.config(text="Режим: СОЕДИНЕНИЕ")
            self.selection_info.config(text="Кликайте на ВЫХОД, затем на ВХОД. Правый клик для отмены")
            self.connect_btn.config(bg="#d87040", fg='white')
        else:
            self.mode_label.config(text="Режим: Добавление элементов")
            self.selection_info.config(text="Выберите элемент слева и кликните на рабочей области")
            self.connect_btn.config(bg="#a57236", fg='white')

    def clear_everything(self):
        """Очистить абсолютно всё"""
        if messagebox.askyesno("Очистка всего",
                               "Вы уверены, что хотите удалить ВСЮ схему и очистить таблицу истинности?"):
            self.gates.clear()
            self.connections.clear()
            self.selected_gate = None
            self.current_gate_type = "AND"
            self.connecting = False

            # Очищаем таблицу
            for item in self.truth_table.get_children():
                self.truth_table.delete(item)

            # Сбрасываем заголовки таблицы
            self.table_headers_label.config(text="IN1 | IN2 | IN3 | OUT")

            # Сбрасываем режим
            self.mode_label.config(text="Режим: Добавление элементов")
            self.selection_info.config(text="Схема полностью очищена. Выберите элемент слева.")

            # Перерисовываем
            self.draw_all()

            messagebox.showinfo("Очистка", "Вся схема и таблица истинности очищены")

    def on_canvas_click(self, event):
        """Обработчик клика на холсте с улучшенным соединением"""
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)

        clicked_gate = self.find_gate_at(x, y)

        # Если в режиме соединений
        if self.connecting:
            if clicked_gate:
                # Проверяем, кликнули ли на выход
                if not self.start_gate and self.is_output_click(clicked_gate, x, y):
                    # Начинаем соединение с выхода
                    self.start_gate = clicked_gate
                    self.start_point = (x, y)
                    self.start_is_output = True
                    self.selection_info.config(text=f"Начат провод от {clicked_gate.name}. Кликните на ВХОД")
                    self.temp_line = self.canvas.create_line(
                        x, y, x, y,
                        fill=self.colors['wire_high'],
                        width=3,
                        dash=(5, 2)
                    )

                # Проверяем, кликнули ли на вход
                elif self.start_gate and self.start_is_output:
                    input_idx = self.get_input_index(clicked_gate, x, y)
                    if input_idx is not None:
                        # Завершаем соединение
                        self.add_connection(self.start_gate, 0, clicked_gate, input_idx)
                        self.selection_info.config(
                            text=f"Создано соединение: {self.start_gate.name} → {clicked_gate.name}")
                        # Обновляем таблицу
                        self.update_truth_table()

                    # Сбрасываем
                    if self.temp_line:
                        self.canvas.delete(self.temp_line)
                        self.temp_line = None
                    self.start_gate = None
                    self.start_point = None
                    self.start_is_output = False

            # Если кликнули не на элементе, но есть начатое соединение - отменяем
            elif self.start_gate:
                if self.temp_line:
                    self.canvas.delete(self.temp_line)
                    self.temp_line = None
                self.start_gate = None
                self.start_point = None
                self.start_is_output = False
                self.selection_info.config(text="Соединение отменено")

            return

        # Если не в режиме соединений
        if clicked_gate:
            # Выделяем элемент
            for gate in self.gates:
                gate.selected = False
            clicked_gate.selected = True
            self.selected_gate = clicked_gate
            self.selection_info.config(text=f"Выбран: {clicked_gate.name}. Зажмите для перемещения")

            # Начинаем перемещение
            self.dragging = True
            self.drag_offset_x = x - clicked_gate.x
            self.drag_offset_y = y - clicked_gate.y

            self.draw_all()
        else:
            # Создаем новый элемент
            if self.current_gate_type:
                grid_size = 20
                x = round(x / grid_size) * grid_size
                y = round(y / grid_size) * grid_size

                if self.current_gate_type == "INPUT":
                    gate = InputSource(f"IN{len([g for g in self.gates if g.gate_type == 'INPUT']) + 1}",
                                       False, x - 30, y - 20)
                elif self.current_gate_type == "OUTPUT":
                    gate = OutputDisplay(f"OUT{len([g for g in self.gates if g.gate_type == 'OUTPUT']) + 1}",
                                         x - 30, y - 20)
                else:
                    gate = LogicGate(
                        f"{self.current_gate_type}{len([g for g in self.gates if g.gate_type == self.current_gate_type]) + 1}",
                        self.current_gate_type, x - 40, y - 30)

                self.add_gate(gate)
                self.selection_info.config(text=f"Создан: {gate.name}")
                self.draw_all()
                # Обновляем таблицу после добавления элемента
                self.update_truth_table()

    def on_canvas_drag(self, event):
        """Обработчик перетаскивания для перемещения элементов"""
        if self.connecting and self.start_point and self.temp_line:
            # Перетаскивание временной линии в режиме соединений
            x = self.canvas.canvasx(event.x)
            y = self.canvas.canvasy(event.y)

            self.canvas.coords(self.temp_line,
                               self.start_point[0], self.start_point[1], x, y)

        elif self.dragging and self.selected_gate:
            # Перемещение элемента
            x = self.canvas.canvasx(event.x)
            y = self.canvas.canvasy(event.y)

            grid_size = 20
            new_x = round((x - self.drag_offset_x) / grid_size) * grid_size
            new_y = round((y - self.drag_offset_y) / grid_size) * grid_size

            # Ограничиваем позицию
            new_x = max(0, new_x)
            new_y = max(0, new_y)

            # Перемещаем элемент
            self.selected_gate.x = new_x
            self.selected_gate.y = new_y

            # Обновляем отображение
            self.draw_all()

    def on_canvas_release(self, event):
        """Обработчик отпускания мыши"""
        if self.dragging:
            self.dragging = False
            self.selection_info.config(text=f"Перемещен: {self.selected_gate.name}")

    def on_canvas_right_click(self, event):
        """Правый клик - переключение INPUT или отмена соединения"""
        if self.connecting:
            if self.temp_line:
                self.canvas.delete(self.temp_line)
                self.temp_line = None
            self.start_gate = None
            self.start_point = None
            self.start_is_output = False
            self.selection_info.config(text="Соединение отменено")
            return

        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)

        clicked_gate = self.find_gate_at(x, y)
        if clicked_gate and clicked_gate.gate_type == "INPUT":
            clicked_gate.toggle()
            self.propagate_signal(clicked_gate)
            self.draw_all()
            self.update_truth_table()

    def is_output_click(self, gate, x, y):
        """Проверка, кликнули ли на выход"""
        if gate.gate_type == "INPUT":
            output_x, output_y = gate.get_output_position()
        else:
            output_x, output_y = gate.get_output_position()

        return math.sqrt((x - output_x) ** 2 + (y - output_y) ** 2) < 12

    def get_input_index(self, gate, x, y):
        """Получение индекса входа"""
        for i in range(gate.input_count):
            input_x, input_y = gate.get_input_position(i)
            if math.sqrt((x - input_x) ** 2 + (y - input_y) ** 2) < 12:
                return i
        return None

    def find_gate_at(self, x, y):
        """Находит вентиль по координатам"""
        for gate in reversed(self.gates):
            if (gate.x <= x <= gate.x + gate.width and
                    gate.y <= y <= gate.y + gate.height):
                return gate
        return None

    def add_connection(self, from_gate, from_index, to_gate, to_index):
        """Добавление соединения"""
        for conn in self.connections[:]:
            if conn['to_gate'] == to_gate and conn['to_index'] == to_index:
                self.connections.remove(conn)

        connection = {
            'from_gate': from_gate,
            'from_index': from_index,
            'to_gate': to_gate,
            'to_index': to_index
        }

        self.connections.append(connection)
        to_gate.input_values[to_index] = from_gate.output_value
        self.propagate_signal(from_gate)

        self.draw_all()

    def propagate_signal(self, start_gate):
        """Распространение сигнала"""
        start_gate.compute_output()

        for conn in self.connections:
            if conn['from_gate'] == start_gate:
                to_gate = conn['to_gate']
                to_index = conn['to_index']
                to_gate.input_values[to_index] = start_gate.output_value
                to_gate.compute_output()
                self.propagate_signal(to_gate)

    def draw_all(self):
        """Рисование всех элементов"""
        self.canvas.delete("all")
        self.draw_grid()

        # Рисуем соединения с плавными линиями
        for conn in self.connections:
            self.draw_connection_smooth(conn)

        # Рисуем вентили
        for gate in self.gates:
            self.draw_gate(gate)

    def draw_gate(self, gate):
        """Рисование вентиля"""
        if gate.gate_type == "INPUT":
            fill_color = self.colors['input']
            text_color = '#1e88e5'
        elif gate.gate_type == "OUTPUT":
            fill_color = self.colors['output']
            text_color = '#d81b60'
        else:
            fill_color = self.colors['gate']
            text_color = self.colors['text']

        # Цвет выделения при перемещении
        if gate == self.selected_gate and self.dragging:
            outline_color = self.colors['dragging']
            outline_width = 3
        elif gate.selected:
            outline_color = self.colors['selected']
            outline_width = 2
        else:
            outline_color = self.colors['wire']
            outline_width = 1

        # Закругленный прямоугольник
        radius = 8
        points = [
            gate.x + radius, gate.y,
            gate.x + gate.width - radius, gate.y,
            gate.x + gate.width, gate.y + radius,
            gate.x + gate.width, gate.y + gate.height - radius,
            gate.x + gate.width - radius, gate.y + gate.height,
            gate.x + radius, gate.y + gate.height,
            gate.x, gate.y + gate.height - radius,
            gate.x, gate.y + radius,
            gate.x + radius, gate.y
        ]

        self.canvas.create_polygon(points, fill=fill_color, outline=outline_color,
                                   width=outline_width, smooth=True)

        # Название
        self.canvas.create_text(
            gate.x + gate.width / 2, gate.y + gate.height / 2,
            text=gate.gate_type,
            font=('Arial', 10, 'bold'),
            fill=text_color
        )

        # Имя
        self.canvas.create_text(
            gate.x + gate.width / 2, gate.y - 12,
            text=gate.name,
            font=('Arial', 9, 'bold'),
            fill=self.colors['text']
        )

        # Входные точки (слева) - рисуем БОЛЬШЕ
        for i in range(gate.input_count):
            x, y = gate.get_input_position(i)
            self.canvas.create_oval(
                x - 8, y - 8, x + 8, y + 8,
                fill='white', outline=self.colors['wire'],
                width=2
            )

            # Подпись для входов
            if gate.input_count > 1:
                self.canvas.create_text(
                    x - 15, y,
                    text=f"In{i + 1}",
                    font=('Arial', 8),
                    fill=self.colors['text']
                )

        # Выходная точка (справа) - рисуем БОЛЬШЕ
        if gate.gate_type != "INPUT":
            x, y = gate.get_output_position()
            self.canvas.create_oval(
                x - 8, y - 8, x + 8, y + 8,
                fill='white', outline=self.colors['wire'],
                width=2
            )

        # Значения
        if gate.gate_type == "INPUT":
            value = "1" if gate.output_value else "0"
            color = self.colors['wire_high'] if gate.output_value else self.colors['wire_low']
            self.canvas.create_text(
                gate.x + gate.width / 2, gate.y + gate.height + 12,
                text=f"= {value}",
                font=('Arial', 11, 'bold'),
                fill=color
            )

        elif gate.gate_type == "OUTPUT" and gate.output_value is not None:
            value = "1" if gate.output_value else "0"
            color = self.colors['wire_high'] if gate.output_value else self.colors['wire_low']
            self.canvas.create_text(
                gate.x + gate.width / 2, gate.y + gate.height + 12,
                text=f"= {value}",
                font=('Arial', 11, 'bold'),
                fill=color
            )

    def draw_connection_smooth(self, connection):
        """Рисование сглаженного соединения"""
        from_gate = connection['from_gate']
        to_gate = connection['to_gate']

        from_x, from_y = from_gate.get_output_position()
        to_x, to_y = to_gate.get_input_position(connection['to_index'])

        if from_gate.output_value is not None:
            color = self.colors['wire_high'] if from_gate.output_value else self.colors['wire_low']
            width = 3
        else:
            color = self.colors['wire']
            width = 2

        # Простая прямая линия со сглаживанием
        self.canvas.create_line(
            from_x, from_y, to_x, to_y,
            fill=color,
            width=width,
            smooth=True
        )

        # Значение на проводе
        if from_gate.output_value is not None:
            mid_x = (from_x + to_x) / 2
            mid_y = (from_y + to_y) / 2

            value = "1" if from_gate.output_value else "0"
            # Фон для лучшей читаемости
            self.canvas.create_oval(
                mid_x - 12, mid_y - 12, mid_x + 12, mid_y + 12,
                fill='white', outline=color, width=1
            )
            self.canvas.create_text(
                mid_x, mid_y,
                text=value,
                font=('Arial', 10, 'bold'),
                fill=color
            )

    def update_truth_table(self):
        """Обновление таблицы истинности"""
        # Очищаем таблицу
        for item in self.truth_table.get_children():
            self.truth_table.delete(item)

        # Находим все входы и выходы
        inputs = [g for g in self.gates if g.gate_type == "INPUT"]
        outputs = [g for g in self.gates if g.gate_type == "OUTPUT"]

        # Сортируем по имени для порядка
        inputs.sort(key=lambda x: x.name)
        outputs.sort(key=lambda x: x.name)

        if not inputs:
            # Если нет входов, показываем сообщение
            self.table_headers_label.config(text="Добавьте INPUT элементы")
            return

        # Создаем динамические заголовки колонок
        input_names = [inp.name for inp in inputs]
        output_names = [out.name for out in outputs]

        # Формируем заголовки
        all_headers = input_names + output_names
        self.table_headers_label.config(text=" | ".join(all_headers))

        # Настраиваем колонки таблицы
        columns = all_headers
        self.truth_table['columns'] = columns

        # Очищаем старые заголовки
        for col in self.truth_table['columns']:
            self.truth_table.heading(col, text='')
            self.truth_table.column(col, width=0)

        # Устанавливаем новые заголовки
        for col in columns:
            self.truth_table.heading(col, text=col)
            self.truth_table.column(col, width=80, anchor='center')

        # Сохраняем текущие значения входов
        original_values = {inp.name: inp.output_value for inp in inputs}

        # Генерируем все комбинации входов
        input_count = len(inputs)
        combos = list(itertools.product([False, True], repeat=input_count))

        for i, combo in enumerate(combos):
            # Устанавливаем значения входов
            for j, inp in enumerate(inputs):
                inp.output_value = combo[j]
                inp.compute_output()

            # Распространяем сигнал от всех входов
            for inp in inputs:
                self.propagate_signal(inp)

            # Формируем строку таблицы
            row_values = []

            # Добавляем значения входов
            for val in combo:
                row_values.append("1" if val else "0")

            # Добавляем значения выходов
            for out in outputs:
                if out.output_value is None:
                    row_values.append("?")
                else:
                    row_values.append("1" if out.output_value else "0")

            # Вставляем строку в таблицу
            tags = ('even',) if i % 2 == 0 else ('odd',)
            self.truth_table.insert("", tk.END, values=row_values, tags=tags)

        # Восстанавливаем исходные значения
        for inp in inputs:
            inp.output_value = original_values[inp.name]

        for inp in inputs:
            self.propagate_signal(inp)

        # Настраиваем цвета строк
        self.truth_table.tag_configure('even', background=self.colors['table_row1'])
        self.truth_table.tag_configure('odd', background=self.colors['table_row2'])

        # Обновляем отображение
        self.draw_all()

    def run_analysis(self):
        self.update_truth_table()
        messagebox.showinfo("Анализ", "Таблица истинности обновлена")

    def analyze_circuit(self):
        inputs = len([g for g in self.gates if g.gate_type == "INPUT"])
        outputs = len([g for g in self.gates if g.gate_type == "OUTPUT"])
        gates = len([g for g in self.gates if g.gate_type not in ["INPUT", "OUTPUT"]])

        info = f"""Статистика схемы:

Всего элементов: {len(self.gates)}
Входы (INPUT): {inputs}
Выходы (OUTPUT): {outputs}
Логические вентили: {gates}
Соединений: {len(self.connections)}

Таблица истинности будет показывать:
{inputs} вход(ов) и {outputs} выход(ов)"""

        messagebox.showinfo("Информация о схеме", info)

    def clear_circuit(self):
        """Очистить только схему (старая функция)"""
        if messagebox.askyesno("Очистка схемы", "Удалить схему?"):
            self.gates.clear()
            self.connections.clear()
            self.selected_gate = None
            self.draw_all()
            self.update_truth_table()
            self.selection_info.config(text="Схема очищена")

    def delete_selected(self, event=None):
        if self.selected_gate:
            self.connections = [conn for conn in self.connections
                                if conn['from_gate'] != self.selected_gate
                                and conn['to_gate'] != self.selected_gate]

            self.gates.remove(self.selected_gate)
            self.selected_gate = None

            self.draw_all()
            self.update_truth_table()
            self.selection_info.config(text="Элемент удален")

    def save_circuit(self):
        filename = tk.filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON файлы", "*.json")],
            initialfile="схема.json"
        )

        if filename:
            circuit_data = {
                'gates': [gate.to_dict() for gate in self.gates],
                'connections': []
            }

            for conn in self.connections:
                circuit_data['connections'].append({
                    'from_gate_name': conn['from_gate'].name,
                    'to_gate_name': conn['to_gate'].name,
                    'to_index': conn['to_index']
                })

            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(circuit_data, f, indent=2, ensure_ascii=False)

            messagebox.showinfo("Сохранение", "Схема сохранена")

    def load_circuit(self):
        filename = tk.filedialog.askopenfilename(
            filetypes=[("JSON файлы", "*.json")]
        )

        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    circuit_data = json.load(f)

                self.gates.clear()
                self.connections.clear()
                self.selected_gate = None

                name_to_gate = {}
                for gate_data in circuit_data['gates']:
                    if gate_data['gate_type'] == "INPUT":
                        gate = InputSource(gate_data['name'], False,
                                           gate_data['x'], gate_data['y'])
                    elif gate_data['gate_type'] == "OUTPUT":
                        gate = OutputDisplay(gate_data['name'],
                                             gate_data['x'], gate_data['y'])
                    else:
                        gate = LogicGate(gate_data['name'], gate_data['gate_type'],
                                         gate_data['x'], gate_data['y'])

                    self.add_gate(gate)
                    name_to_gate[gate.name] = gate

                for conn_data in circuit_data['connections']:
                    from_gate = name_to_gate.get(conn_data['from_gate_name'])
                    to_gate = name_to_gate.get(conn_data['to_gate_name'])

                    if from_gate and to_gate:
                        self.add_connection(from_gate, 0, to_gate, conn_data['to_index'])

                self.draw_all()
                self.update_truth_table()
                self.selection_info.config(text="Схема загружена")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить: {str(e)}")

    def run(self):
        self.root.mainloop()


# Классы вентилей
class LogicGate:
    def __init__(self, name, gate_type, x=0, y=0):
        self.name = name
        self.gate_type = gate_type
        self.x = x
        self.y = y
        self.width = 75
        self.height = 55
        self.inputs = []
        self.input_values = {}
        self.output_value = None
        self.selected = False

        if gate_type == "NOT":
            self.input_count = 1
        elif gate_type in ["AND", "OR", "XOR", "NAND", "NOR"]:
            self.input_count = 2
        else:
            self.input_count = 0

    def compute_output(self):
        if len(self.input_values) < self.input_count:
            self.output_value = None
            return None

        input_vals = list(self.input_values.values())

        if self.gate_type == "AND":
            self.output_value = all(input_vals)
        elif self.gate_type == "OR":
            self.output_value = any(input_vals)
        elif self.gate_type == "NOT":
            self.output_value = not input_vals[0]
        elif self.gate_type == "XOR":
            self.output_value = (input_vals[0] != input_vals[1])
        elif self.gate_type == "NAND":
            self.output_value = not all(input_vals)
        elif self.gate_type == "NOR":
            self.output_value = not any(input_vals)
        else:
            self.output_value = None

        return self.output_value

    def get_input_position(self, index):
        spacing = self.height / (self.input_count + 1)
        y = self.y + spacing * (index + 1)
        return self.x, y

    def get_output_position(self):
        return self.x + self.width, self.y + self.height / 2

    def to_dict(self):
        return {
            'name': self.name,
            'gate_type': self.gate_type,
            'x': self.x,
            'y': self.y
        }


class InputSource(LogicGate):
    def __init__(self, name, value=False, x=0, y=0):
        super().__init__(name, "INPUT", x, y)
        self.output_value = value
        self.width = 65
        self.height = 45

    def compute_output(self):
        return self.output_value

    def toggle(self):
        self.output_value = not self.output_value
        return self.output_value


class OutputDisplay(LogicGate):
    def __init__(self, name, x=0, y=0):
        super().__init__(name, "OUTPUT", x, y)
        self.input_count = 1
        self.width = 65
        self.height = 45

    def compute_output(self):
        if self.input_values:
            self.output_value = list(self.input_values.values())[0]
        else:
            self.output_value = None
        return self.output_value


# Запуск
if __name__ == "__main__":
    print("=" * 60)
    print("Инструкция по соединению элементов:")
    print("1. Нажмите кнопку 'РЕЖИМ СОЕДИНЕНИЙ'")
    print("2. Кликните на ВЫХОД (большой кружок СПРАВА)")
    print("3. Кликните на ВХОД (большой кружок СЛЕВА)")
    print("4. Провод появится автоматически")
    print("5. Нажмите 'ОЧИСТИТЬ ВСЁ' для полной очистки")
    print("=" * 60)

    app = LogicGateSimulatorFinal()
    app.run()