# -*- coding: utf-8 -*-
"""
Violet Match Quiz — one-file app for Windows / Python.
Install:
    pip install customtkinter

Запуск:
    python violet_match_quiz.py

Что умеет:
- Красивый фиолетовый интерфейс на CustomTkinter
- Викторина по вашим фактам
- Счёт, прогресс, таблица результатов
- Список ошибок
- Мемные подписи в стиле 2010-х
- Виртуальный помощник Дэнни
- Автосоздание копии на рабочем столе + .bat-лаунчер
- При идеальном результате — полноэкранное неоновое сердце со стрелой Купидона
"""

from __future__ import annotations

import os
import sys
import math
import time
import shutil
import random
from pathlib import Path
from dataclasses import dataclass

import tkinter as tk
from tkinter import ttk, messagebox

import customtkinter as ctk


# -----------------------------
# Настройки внешнего вида
# -----------------------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

BG = "#0f0818"
PANEL = "#1a1027"
PANEL_2 = "#221233"
ACCENT = "#9b5cff"
ACCENT_2 = "#6d2cff"
ACCENT_3 = "#d06bff"
TEXT = "#f5ecff"
MUTED = "#cab6e9"
CORRECT = "#28d17c"
WRONG = "#ff5e8a"
GOLD = "#ffd66b"
NEON_CYAN = "#50f6ff"
NEON_PINK = "#ff4fd8"
NEON_VIOLET = "#b46dff"
NEON_LILAC = "#e3b8ff"


def resource_path(*parts: str) -> str:
    return str(Path(*parts))


def safe_desktop_dir() -> Path:
    candidates = [
        Path.home() / "Desktop",
        Path.home() / "OneDrive" / "Desktop",
        Path.home() / "Рабочий стол",
        Path.home() / "OneDrive" / "Рабочий стол",
    ]
    for p in candidates:
        if p.exists():
            return p
    return Path.home()


def deploy_copy_to_desktop() -> str:
    """
    Безопасная автокопия: создаёт отдельную папку на рабочем столе
    с копией .py и .bat-лаунчером.
    """
    try:
        src = Path(sys.argv[0]).resolve()
        if not src.exists():
            return "Источник не найден, автокопия пропущена."

        desktop = safe_desktop_dir()
        bundle_dir = desktop / "Violet_Match_Quiz"
        bundle_dir.mkdir(parents=True, exist_ok=True)

        target_py = bundle_dir / src.name
        if src != target_py:
            shutil.copy2(src, target_py)

        bat_name = "Запуск_Violet_Match_Quiz.bat"
        bat_path = bundle_dir / bat_name

        bat_content = f"""@echo off
chcp 65001 >nul
title Violet Match Quiz
cd /d "{bundle_dir}"
where pythonw >nul 2>nul
if %errorlevel%==0 (
    pythonw "{target_py.name}"
) else (
    python "{target_py.name}"
)
exit
"""
        bat_path.write_text(bat_content, encoding="utf-8")

        readme = bundle_dir / "Как_запустить.txt"
        readme.write_text(
            "Двойной клик по файлу 'Запуск_Violet_Match_Quiz.bat'.\n"
            "Если Windows спросит про запуск — это нормально.\n",
            encoding="utf-8",
        )
        return f"Копия создана: {bundle_dir}"
    except Exception as e:
        return f"Автокопия не создалась: {e}"


@dataclass
class Question:
    text: str
    options: list[str]
    answer_index: int
    note: str


QUESTIONS: list[Question] = [
    Question(
        text="Какой чай у меня любимый?",
        options=["Зелёный", "Чёрный", "Белый", "Каркаде"],
        answer_index=1,
        note="Чайная база установлена.",
    ),
    Question(
        text="Какой автоспорт я люблю больше всего?",
        options=["NASCAR", "Formula 1", "MotoGP", "WRC"],
        answer_index=1,
        note="Да, тут только один правильный полюс притяжения.",
    ),
    Question(
        text="За какой футбольный клуб я болею?",
        options=["Барселона", "Реал Мадрид", "Атлетико", "Ливерпуль"],
        answer_index=1,
        note="Сердце — в белом.",
    ),
    Question(
        text="Если бы я переезжал, какой город выбрал бы?",
        options=["Сочи", "Казань", "Санкт-Петербург", "Екатеринбург"],
        answer_index=2,
        note="Северная романтика и ветер Невы.",
    ),
    Question(
        text="Какая у меня главная мечта?",
        options=[
            "Открыть кофейню",
            "Возродить дом прадеда и жить в нём",
            "Переехать в Италию",
            "Стать шеф-поваром",
        ],
        answer_index=1,
        note="Самая личная часть истории.",
    ),
    Question(
        text="Какой мой любимый десерт?",
        options=["Чизкейк", "Тирамису", "Медовик", "Эклер"],
        answer_index=0,
        note="Сладкий финал — в точку.",
    ),
    Question(
        text="Какой язык кроме русского мне особенно нравится?",
        options=["Испанский", "Немецкий", "Французский", "Итальянский"],
        answer_index=2,
        note="Oui, c'est ça.",
    ),
    Question(
        text="Какая песня у Nautilus Pompilius у меня самая любимая?",
        options=["Гудбай, Америка", "Казанова", "Скованные одной цепью", "Прогулки по воде"],
        answer_index=1,
        note="Песенный маркер очень важен.",
    ),
    Question(
        text="Где я родился?",
        options=["Тула", "Курск", "Воронеж", "Рязань"],
        answer_index=1,
        note="География биографии.",
    ),
    Question(
        text="Какая у меня дата рождения?",
        options=["27.07.2007", "17.07.2007", "27.06.2007", "27.07.2006"],
        answer_index=0,
        note="Последний и самый строгий чек-поинт.",
    ),
]

MEMES = [
    "Дэнни: задача принята. 2013-й одобряет.",
    "Это не тест, это синхронизация миров.",
    "Когда ответ очевиден, но всё равно приятно нажать правильно.",
    "Почти как мем из 2014-го: всё просто, но с драмой.",
    "You know nothing, John Snow — кроме этого теста.",
    "Тут либо full combo, либо перезагрузка реальности.",
    "Лайк, если помнишь эпоху, когда мемы были суровее.",
    "Ожидание: лёгкий тест. Реальность: личный архив.",
    "This is fine. Особенно если ответ верный.",
    "Дэнни тихо кивает, как будто всё идёт по плану.",
    "Проверка на знание человека повышенной точности.",
    "Режим: «да, я знаю это без подсказок».",
]


class FullHeartWindow(ctk.CTkToplevel):
    def __init__(self, master: tk.Misc):
        super().__init__(master)
        self.title("Neon Heart")
        self.configure(fg_color="#000000")
        self.attributes("-fullscreen", True)
        self.attributes("-topmost", True)

        self.canvas = tk.Canvas(self, bg="#000000", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.tip = ctk.CTkLabel(
            self,
            text="Сердце запущено. Каждый удар — вспышка.",
            text_color=TEXT,
            fg_color="transparent",
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        self.tip.place(relx=0.5, rely=0.06, anchor="center")

        self.close_btn = ctk.CTkButton(
            self,
            text="Закрыть",
            command=self.close,
            width=160,
            height=40,
            fg_color=ACCENT,
            hover_color=ACCENT_2,
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        self.close_btn.place(relx=0.5, rely=0.94, anchor="center")

        self.bind("<Escape>", lambda e: self.close())
        self.bind("<Button-1>", lambda e: self.beat())

        self.colors = [NEON_PINK, NEON_VIOLET, NEON_CYAN, "#ffffff", "#ff7be6", "#b8fffb"]
        self.current_color_index = 0
        self.heart_id = None
        self.arrow_id = None
        self.glow_ids: list[int] = []
        self.center_text = None
        self._anim_running = True

        self.after(250, self.draw_scene)
        self.after(600, self.auto_beat)

    def close(self):
        self._anim_running = False
        try:
            self.destroy()
        except Exception:
            pass

    def heart_points(self, cx: float, cy: float, scale: float = 24.0):
        pts = []
        for deg in range(0, 360, 2):
            t = math.radians(deg)
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.extend([cx + x * scale, cy - y * scale])
        return pts

    def draw_scene(self):
        if not self._anim_running:
            return

        self.canvas.delete("all")
        w = self.winfo_screenwidth()
        h = self.winfo_screenheight()

        # Глоу-слои
        cx, cy = w * 0.5, h * 0.47
        for i, sc in enumerate([32, 30, 28]):
            fill = self.colors[(self.current_color_index + i) % len(self.colors)]
            self.canvas.create_polygon(
                self.heart_points(cx, cy, sc),
                fill=fill,
                outline=fill,
                smooth=True,
                splinesteps=36,
            )

        heart_fill = self.colors[self.current_color_index % len(self.colors)]
        self.heart_id = self.canvas.create_polygon(
            self.heart_points(cx, cy, 26),
            fill=heart_fill,
            outline="#ffffff",
            width=3,
            smooth=True,
            splinesteps=36,
        )

        # Стрела Купидона
        self.arrow_id = self.canvas.create_line(
            cx - 420, cy - 120, cx + 320, cy + 90,
            fill="#ffffff",
            width=8,
            arrow=tk.LAST,
            arrowshape=(24, 30, 10),
        )
        self.canvas.create_oval(cx - 430, cy - 130, cx - 390, cy - 90, outline="#ffffff", width=3)
        self.canvas.create_line(cx - 410, cy - 110, cx - 470, cy - 170, fill="#ffffff", width=3)

        self.center_text = self.canvas.create_text(
            cx,
            cy + 290,
            text="♥  Нажимай на экран — сердце бьётся сильнее  ♥",
            fill="#ffffff",
            font=("Segoe UI", 26, "bold"),
        )

        # Верхний неоновый текст
        self.canvas.create_text(
            w * 0.5,
            90,
            text="PERFECT SCORE MODE",
            fill=NEON_CYAN,
            font=("Segoe UI", 30, "bold"),
        )

        self.canvas.create_text(
            w * 0.5,
            132,
            text="Cupid's arrow detected",
            fill=NEON_PINK,
            font=("Segoe UI", 18, "bold"),
        )

    def beat(self):
        if not self._anim_running:
            return
        self.current_color_index = (self.current_color_index + 1) % len(self.colors)
        self.draw_scene()
        self.after(120, self.draw_scene)

    def auto_beat(self):
        if not self._anim_running:
            return
        self.beat()
        self.after(520, self.auto_beat)


class QuizApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Violet Match Quiz")
        self.geometry("1180x820")
        self.minsize(1080, 760)
        self.configure(fg_color=BG)

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.questions = QUESTIONS[:]
        random.shuffle(self.questions)

        self.current_index = 0
        self.score = 0
        self.answers_log: list[dict] = []

        self.assistant_name = "Дэнни"
        self.current_meme = random.choice(MEMES)

        self.deployment_message = deploy_copy_to_desktop()

        self.build_ui()
        self.show_question()

    def build_ui(self):
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Левая панель
        self.left = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=24, width=280)
        self.left.grid(row=0, column=0, sticky="nsw", padx=18, pady=18)
        self.left.grid_propagate(False)

        self.logo = ctk.CTkLabel(
            self.left,
            text="VIOLET\nMATCH",
            text_color=TEXT,
            font=ctk.CTkFont(size=28, weight="bold"),
            justify="center",
        )
        self.logo.pack(pady=(22, 10))

        self.subtitle = ctk.CTkLabel(
            self.left,
            text="Интерактивная викторина\nс помощником Дэнни",
            text_color=MUTED,
            font=ctk.CTkFont(size=14),
            justify="center",
        )
        self.subtitle.pack(pady=(0, 18))

        self.avatar = ctk.CTkFrame(self.left, width=88, height=88, corner_radius=44, fg_color=ACCENT)
        self.avatar.pack(pady=6)
        self.avatar.pack_propagate(False)
        self.avatar_label = ctk.CTkLabel(
            self.avatar, text="D", text_color="#fff",
            font=ctk.CTkFont(size=34, weight="bold")
        )
        self.avatar_label.place(relx=0.5, rely=0.5, anchor="center")

        self.danny_title = ctk.CTkLabel(
            self.left,
            text="Дэнни говорит:",
            text_color=GOLD,
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.danny_title.pack(pady=(18, 4))

        self.danny_text = ctk.CTkLabel(
            self.left,
            text="Начинаем. Без паники. Это всего лишь тест, который слишком хорошо знает тебя.",
            wraplength=220,
            justify="left",
            text_color=TEXT,
            font=ctk.CTkFont(size=14),
        )
        self.danny_text.pack(padx=18, pady=(0, 16), fill="x")

        self.meme_box_title = ctk.CTkLabel(
            self.left,
            text="Мем-режим",
            text_color=GOLD,
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.meme_box_title.pack(pady=(6, 4))

        self.meme_label = ctk.CTkLabel(
            self.left,
            text=self.current_meme,
            wraplength=220,
            justify="left",
            text_color="#d9c3ff",
            font=ctk.CTkFont(size=13, slant="italic"),
        )
        self.meme_label.pack(padx=18, pady=(0, 16), fill="x")

        self.deployment_label = ctk.CTkLabel(
            self.left,
            text="Копия на рабочем столе создана.",
            wraplength=220,
            justify="left",
            text_color="#b9ffcc",
            font=ctk.CTkFont(size=12),
        )
        self.deployment_label.pack(padx=18, pady=(0, 12), fill="x")

        self.progress_label = ctk.CTkLabel(
            self.left,
            text="Прогресс: 0 / 0",
            text_color=TEXT,
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        self.progress_label.pack(pady=(10, 6))

        self.score_label = ctk.CTkLabel(
            self.left,
            text="Счёт: 0",
            text_color=NEON_CYAN,
            font=ctk.CTkFont(size=17, weight="bold"),
        )
        self.score_label.pack(pady=(0, 12))

        self.restart_btn = ctk.CTkButton(
            self.left,
            text="Перезапуск",
            command=self.restart,
            width=190,
            height=42,
            fg_color=ACCENT_2,
            hover_color=ACCENT,
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.restart_btn.pack(pady=(4, 8))

        self.copy_btn = ctk.CTkButton(
            self.left,
            text="Создать копию ещё раз",
            command=self.manual_copy,
            width=190,
            height=42,
            fg_color="#402057",
            hover_color="#5b2d7b",
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self.copy_btn.pack(pady=(0, 18))

        self.footer = ctk.CTkLabel(
            self.left,
            text="Фиолетовый режим: ON",
            text_color="#a57cff",
            font=ctk.CTkFont(size=12),
        )
        self.footer.pack(side="bottom", pady=18)

        # Правая панель
        self.right = ctk.CTkFrame(self, fg_color=PANEL_2, corner_radius=24)
        self.right.grid(row=0, column=1, sticky="nsew", padx=(0, 18), pady=18)
        self.right.grid_columnconfigure(0, weight=1)
        self.right.grid_rowconfigure(2, weight=1)

        self.header = ctk.CTkFrame(self.right, fg_color="transparent")
        self.header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        self.header.grid_columnconfigure(0, weight=1)

        self.title_label = ctk.CTkLabel(
            self.header,
            text="Тест на знание тебя",
            text_color=TEXT,
            font=ctk.CTkFont(size=26, weight="bold"),
        )
        self.title_label.grid(row=0, column=0, sticky="w")

        self.info_label = ctk.CTkLabel(
            self.header,
            text="Выбирай правильные ответы. Дэнни фиксирует каждую деталь.",
            text_color=MUTED,
            font=ctk.CTkFont(size=14),
        )
        self.info_label.grid(row=1, column=0, sticky="w", pady=(4, 0))

        self.progressbar = ctk.CTkProgressBar(
            self.header,
            width=260,
            height=14,
            fg_color="#2d2140",
            progress_color=ACCENT,
        )
        self.progressbar.grid(row=0, column=1, rowspan=2, sticky="e", padx=(20, 0))
        self.progressbar.set(0)

        # Контент викторины
        self.quiz_frame = ctk.CTkFrame(self.right, fg_color="#160d22", corner_radius=22)
        self.quiz_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(8, 14))
        self.quiz_frame.grid_columnconfigure(0, weight=1)

        self.question_label = ctk.CTkLabel(
            self.quiz_frame,
            text="",
            wraplength=800,
            justify="left",
            text_color=TEXT,
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        self.question_label.grid(row=0, column=0, sticky="w", padx=24, pady=(22, 8))

        self.note_label = ctk.CTkLabel(
            self.quiz_frame,
            text="",
            wraplength=800,
            justify="left",
            text_color="#cfb8ee",
            font=ctk.CTkFont(size=13),
        )
        self.note_label.grid(row=1, column=0, sticky="w", padx=24, pady=(0, 18))

        self.options_frame = ctk.CTkFrame(self.quiz_frame, fg_color="transparent")
        self.options_frame.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 18))
        self.options_frame.grid_columnconfigure((0, 1), weight=1)

        self.option_buttons: list[ctk.CTkButton] = []
        for i in range(4):
            btn = ctk.CTkButton(
                self.options_frame,
                text=f"Вариант {i+1}",
                height=54,
                corner_radius=18,
                fg_color="#311842",
                hover_color="#47215d",
                text_color=TEXT,
                font=ctk.CTkFont(size=15, weight="bold"),
                command=lambda idx=i: self.choose_answer(idx),
            )
            row, col = divmod(i, 2)
            btn.grid(row=row, column=col, sticky="ew", padx=10, pady=10)
            self.option_buttons.append(btn)

        self.bottom = ctk.CTkFrame(self.right, fg_color="transparent")
        self.bottom.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.bottom.grid_columnconfigure(0, weight=1)

        self.helper_panel = ctk.CTkFrame(self.bottom, fg_color="#180f27", corner_radius=18)
        self.helper_panel.grid(row=0, column=0, sticky="ew")
        self.helper_panel.grid_columnconfigure(0, weight=1)

        self.helper_text = ctk.CTkLabel(
            self.helper_panel,
            text="Панель подсказок Дэнни появится здесь.",
            text_color=TEXT,
            justify="left",
            wraplength=830,
            font=ctk.CTkFont(size=14),
        )
        self.helper_text.grid(row=0, column=0, sticky="w", padx=18, pady=14)

        self.next_btn = ctk.CTkButton(
            self.bottom,
            text="Пропустить/Далее",
            command=self.skip_question,
            width=190,
            height=44,
            fg_color=ACCENT,
            hover_color=ACCENT_2,
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.next_btn.grid(row=1, column=0, sticky="e", pady=(14, 0))

        # Скрытая финальная панель результатов
        self.results_frame = ctk.CTkFrame(self.right, fg_color="transparent")
        self.results_frame.grid_columnconfigure(0, weight=1)
        self.results_frame.grid_rowconfigure(1, weight=1)
        self.results_visible = False

        self.result_head = ctk.CTkLabel(
            self.results_frame,
            text="Результаты",
            text_color=TEXT,
            font=ctk.CTkFont(size=24, weight="bold"),
        )
        self.result_sub = ctk.CTkLabel(
            self.results_frame,
            text="",
            text_color=MUTED,
            font=ctk.CTkFont(size=14),
        )

        self.table_container = ctk.CTkFrame(self.results_frame, fg_color="#150d22", corner_radius=20)
        self.table_container.grid_columnconfigure(0, weight=1)
        self.table_container.grid_rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            self.table_container,
            columns=("question", "your_answer", "correct", "result"),
            show="headings",
            height=10,
        )
        self.tree.heading("question", text="Вопрос")
        self.tree.heading("your_answer", text="Ваш ответ")
        self.tree.heading("correct", text="Правильный ответ")
        self.tree.heading("result", text="Итог")

        self.tree.column("question", width=320, anchor="w")
        self.tree.column("your_answer", width=220, anchor="w")
        self.tree.column("correct", width=220, anchor="w")
        self.tree.column("result", width=80, anchor="center")

        style = ttk.Style()
        style.theme_use("default")
        style.configure(
            "Treeview",
            background="#150d22",
            fieldbackground="#150d22",
            foreground="#f5ecff",
            rowheight=30,
            bordercolor="#150d22",
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background="#2a1740",
            foreground="#ffffff",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
        )
        style.map("Treeview.Heading", background=[("active", "#3b2058")])
        style.map("Treeview", background=[("selected", "#40206c")], foreground=[("selected", "#ffffff")])

        self.tree_scroll = ttk.Scrollbar(self.table_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.tree_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew", padx=(16, 0), pady=16)
        self.tree_scroll.grid(row=0, column=1, sticky="ns", padx=(0, 16), pady=16)

        self.errors_label = ctk.CTkLabel(
            self.results_frame,
            text="Ошибки",
            text_color=GOLD,
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.errors_box = ctk.CTkTextbox(
            self.results_frame,
            height=150,
            fg_color="#150d22",
            text_color=TEXT,
            corner_radius=18,
            border_width=1,
            border_color="#37204f",
            font=ctk.CTkFont(size=13),
        )

        self.results_buttons = ctk.CTkFrame(self.results_frame, fg_color="transparent")
        self.results_restart_btn = ctk.CTkButton(
            self.results_buttons,
            text="Пройти ещё раз",
            command=self.restart,
            width=180,
            height=42,
            fg_color=ACCENT,
            hover_color=ACCENT_2,
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        self.results_close_btn = ctk.CTkButton(
            self.results_buttons,
            text="Закрыть",
            command=self.on_close,
            width=160,
            height=42,
            fg_color="#402057",
            hover_color="#5b2d7b",
            font=ctk.CTkFont(size=14, weight="bold"),
        )

    def manual_copy(self):
        msg = deploy_copy_to_desktop()
        messagebox.showinfo("Копирование", msg)

    def set_danny(self, text: str):
        self.danny_text.configure(text=text)

    def set_meme(self, text: str | None = None):
        if text is None:
            text = random.choice(MEMES)
        self.meme_label.configure(text=text)

    def show_question(self):
        if self.current_index >= len(self.questions):
            self.finish_quiz()
            return

        q = self.questions[self.current_index]
        self.progress_label.configure(text=f"Прогресс: {self.current_index + 1} / {len(self.questions)}")
        self.score_label.configure(text=f"Счёт: {self.score}")
        self.progressbar.set(self.current_index / len(self.questions))

        self.question_label.configure(text=q.text)
        self.note_label.configure(text=q.note)
        self.helper_text.configure(text="Выбери правильный вариант. Дэнни уже проверил архив и ждёт твоего решения.")

        self.set_meme(random.choice(MEMES))

        for i, btn in enumerate(self.option_buttons):
            btn.configure(
                text=q.options[i],
                state="normal",
                fg_color="#311842",
                hover_color="#47215d",
                text_color=TEXT,
            )

        self.next_btn.configure(text="Пропустить/Далее", state="normal")

    def choose_answer(self, idx: int):
        q = self.questions[self.current_index]
        correct = idx == q.answer_index

        chosen = q.options[idx]
        right = q.options[q.answer_index]

        for i, btn in enumerate(self.option_buttons):
            btn.configure(state="disabled")
            if i == q.answer_index:
                btn.configure(fg_color="#1f7c4b")
            elif i == idx and not correct:
                btn.configure(fg_color="#8a2948")

        if correct:
            self.score += 1
            self.set_danny("Верно. Дэнни делает пометку: уровень совпадения растёт.")
            self.helper_text.configure(text=f"Правильно. {q.note}")
        else:
            self.set_danny("Упс. Дэнни заметил расхождение и уже записал его в таблицу.")
            self.helper_text.configure(text=f"Неверно. Правильный ответ: «{right}». {q.note}")

        self.answers_log.append(
            {
                "question": q.text,
                "your_answer": chosen,
                "correct_answer": right,
                "correct": correct,
            }
        )

        self.score_label.configure(text=f"Счёт: {self.score}")
        self.next_btn.configure(text="Дальше", state="disabled")
        self.after(700, self.next_question)

    def skip_question(self):
        # Пропуск засчитывается как неправильный ответ без выбора
        q = self.questions[self.current_index]
        right = q.options[q.answer_index]
        self.answers_log.append(
            {
                "question": q.text,
                "your_answer": "—",
                "correct_answer": right,
                "correct": False,
            }
        )
        self.set_danny("Пропуск принят. Дэнни уважает стратегию, но очки не выдаёт.")
        self.helper_text.configure(text=f"Пропущено. Правильный ответ: «{right}».")
        self.next_btn.configure(state="disabled")
        for btn in self.option_buttons:
            btn.configure(state="disabled")
        self.after(500, self.next_question)

    def next_question(self):
        self.current_index += 1
        self.show_question()

    def finish_quiz(self):
        self.progressbar.set(1.0)
        self.progress_label.configure(text=f"Прогресс: {len(self.questions)} / {len(self.questions)}")
        self.score_label.configure(text=f"Счёт: {self.score}")
        self.helper_text.configure(text="Финал. Дэнни собирает протокол результатов.")
        self.set_danny("Секунду. Переходим к итогам.")

        perfect = self.score == len(self.questions)
        self.show_results(perfect=perfect)

    def clear_right_panel(self):
        for widget in self.right.winfo_children():
            widget.grid_remove()

    def show_results(self, perfect: bool = False):
        self.clear_right_panel()
        self.results_visible = True

        self.results_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.result_head.grid(row=0, column=0, sticky="w", pady=(0, 6))
        percent = round((self.score / len(self.questions)) * 100)
        if perfect:
            subtitle = f"Идеально: {self.score}/{len(self.questions)} — {percent}%."
        else:
            subtitle = f"Итог: {self.score}/{len(self.questions)} — {percent}%."
        self.result_sub.configure(text=subtitle)
        self.result_sub.grid(row=0, column=0, sticky="e")

        self.table_container.grid(row=1, column=0, sticky="nsew", pady=(16, 14))
        self.errors_label.grid(row=2, column=0, sticky="w", pady=(0, 8))
        self.errors_box.grid(row=3, column=0, sticky="nsew")
        self.results_buttons.grid(row=4, column=0, sticky="e", pady=(16, 0))
        self.results_restart_btn.grid(row=0, column=0, padx=(0, 12))
        self.results_close_btn.grid(row=0, column=1)

        # Заполняем таблицу
        for row in self.tree.get_children():
            self.tree.delete(row)

        errors_lines = []
        for item in self.answers_log:
            mark = "✓" if item["correct"] else "✗"
            self.tree.insert(
                "",
                "end",
                values=(
                    item["question"],
                    item["your_answer"],
                    item["correct_answer"],
                    mark,
                ),
            )
            if not item["correct"]:
                errors_lines.append(
                    f"• {item['question']}\n  Ваш ответ: {item['your_answer']}\n  Верно: {item['correct_answer']}\n"
                )

        if errors_lines:
            error_text = "\n".join(errors_lines)
        else:
            error_text = "Ошибок нет. Дэнни подтверждает полный матч по памяти."

        self.errors_box.configure(state="normal")
        self.errors_box.delete("1.0", "end")
        self.errors_box.insert("1.0", error_text)
        self.errors_box.configure(state="disabled")

        if perfect:
            self.after(800, self.launch_heart_mode)
        else:
            self.set_danny("Итог понятен. Но ты ещё можешь повторить попытку и забрать идеальный результат.")
            self.set_meme("Не идеал — но уже очень близко. Как хороший монтаж в 2012-м.")

    def launch_heart_mode(self):
        heart = FullHeartWindow(self)
        heart.focus_force()

    def restart(self):
        self.current_index = 0
        self.score = 0
        self.answers_log.clear()
        self.current_meme = random.choice(MEMES)

        # Вернуть правую панель викторины
        for w in self.right.winfo_children():
            w.grid_remove()

        self.header.grid()
        self.quiz_frame.grid()
        self.bottom.grid()
        self.results_visible = False

        self.result_head.grid_remove()
        self.result_sub.grid_remove()
        self.table_container.grid_remove()
        self.errors_label.grid_remove()
        self.errors_box.grid_remove()
        self.results_buttons.grid_remove()

        self.set_danny("Начинаем заново. Дэнни уже на посту.")
        self.show_question()

    def on_close(self):
        if messagebox.askokcancel("Выход", "Закрыть приложение?"):
            self.destroy()


if __name__ == "__main__":
    try:
        app = QuizApp()
        app.mainloop()
    except Exception as exc:
        messagebox.showerror("Ошибка запуска", str(exc))
        raise