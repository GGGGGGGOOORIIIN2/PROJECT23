import json
import os
import tkinter as tk
from tkinter import ttk, messagebox

DATA_FILE = "books.json"

class BookTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Tracker — Трекер прочитанных книг")
        self.root.geometry("850x550")
        self.root.resizable(True, True)

        self.books = []
        self.load_data()

        # Переменные для фильтров
        self.filter_genre = tk.StringVar()
        self.filter_pages = tk.StringVar()
        self.pages_threshold = tk.IntVar(value=200)

        self.create_widgets()
        self.refresh_table()

    def create_widgets(self):
        # === Форма ввода ===
        input_frame = ttk.LabelFrame(self.root, text="📖 Добавить книгу", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        # Название
        ttk.Label(input_frame, text="Название книги:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="w", pady=2)
        self.title_entry = ttk.Entry(input_frame, width=35)
        self.title_entry.grid(row=0, column=1, padx=5, pady=2)

        # Автор
        ttk.Label(input_frame, text="Автор:", font=("Arial", 10, "bold")).grid(row=0, column=2, sticky="w", pady=2, padx=(10,0))
        self.author_entry = ttk.Entry(input_frame, width=25)
        self.author_entry.grid(row=0, column=3, padx=5, pady=2)

        # Жанр
        ttk.Label(input_frame, text="Жанр:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky="w", pady=2)
        self.genre_entry = ttk.Entry(input_frame, width=35)
        self.genre_entry.grid(row=1, column=1, padx=5, pady=2)

        # Количество страниц
        ttk.Label(input_frame, text="Страниц:", font=("Arial", 10, "bold")).grid(row=1, column=2, sticky="w", pady=2, padx=(10,0))
        self.pages_entry = ttk.Entry(input_frame, width=15)
        self.pages_entry.grid(row=1, column=3, padx=5, pady=2)

        # Кнопка добавления
        add_btn = ttk.Button(input_frame, text="➕ Добавить книгу", command=self.add_book, style="Accent.TButton")
        add_btn.grid(row=2, column=0, columnspan=4, pady=10)

        # === Фильтрация ===
        filter_frame = ttk.LabelFrame(self.root, text="🔍 Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        # Фильтр по жанру
        ttk.Label(filter_frame, text="По жанру:").grid(row=0, column=0, sticky="w")
        self.genre_filter_entry = ttk.Entry(filter_frame, textvariable=self.filter_genre, width=20)
        self.genre_filter_entry.grid(row=0, column=1, padx=5)
        self.genre_filter_entry.bind("<KeyRelease>", lambda e: self.refresh_table())

        # Фильтр по страницам
        ttk.Label(filter_frame, text="По страницам:").grid(row=0, column=2, sticky="w", padx=(10,0))
        
        pages_filter_frame = ttk.Frame(filter_frame)
        pages_filter_frame.grid(row=0, column=3, padx=5)
        
        ttk.Radiobutton(pages_filter_frame, text="Все", variable=self.pages_threshold, 
                       value=0, command=self.refresh_table).pack(side="left", padx=2)
        ttk.Radiobutton(pages_filter_frame, text="Больше 100", variable=self.pages_threshold, 
                       value=100, command=self.refresh_table).pack(side="left", padx=2)
        ttk.Radiobutton(pages_filter_frame, text="Больше 200", variable=self.pages_threshold, 
                       value=200, command=self.refresh_table).pack(side="left", padx=2)
        ttk.Radiobutton(pages_filter_frame, text="Больше 300", variable=self.pages_threshold, 
                       value=300, command=self.refresh_table).pack(side="left", padx=2)
        ttk.Radiobutton(pages_filter_frame, text="Больше 500", variable=self.pages_threshold, 
                       value=500, command=self.refresh_table).pack(side="left", padx=2)

        # Кнопка сброса
        clear_filter_btn = ttk.Button(filter_frame, text="Сбросить фильтры", command=self.clear_filters)
        clear_filter_btn.grid(row=0, column=4, padx=10)

        # === Таблица книг ===
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("id", "title", "author", "genre", "pages")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        self.tree.heading("id", text="ID")
        self.tree.heading("title", text="Название книги")
        self.tree.heading("author", text="Автор")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("pages", text="Страниц")
        
        self.tree.column("id", width=40, anchor="center")
        self.tree.column("title", width=250)
        self.tree.column("author", width=180)
        self.tree.column("genre", width=150)
        self.tree.column("pages", width=80, anchor="center")

        scrollbar_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")

        # === Кнопки управления ===
        control_frame = ttk.Frame(self.root)
        control_frame.pack(fill="x", padx=10, pady=5)
        
        delete_btn = ttk.Button(control_frame, text="❌ Удалить выбранную книгу", command=self.delete_book)
        delete_btn.pack(side="left", padx=5)
        
        stats_btn = ttk.Button(control_frame, text="📊 Статистика", command=self.show_stats)
        stats_btn.pack(side="left", padx=5)
        
        total_label = ttk.Label(control_frame, text="", font=("Arial", 10))
        total_label.pack(side="right", padx=10)
        self.total_label = total_label

    def add_book(self):
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        genre = self.genre_entry.get().strip()
        pages_str = self.pages_entry.get().strip()

        # Проверка на пустые поля
        if not title:
            messagebox.showerror("Ошибка", "Введите название книги!")
            return
        if not author:
            messagebox.showerror("Ошибка", "Введите автора!")
            return
        if not genre:
            messagebox.showerror("Ошибка", "Введите жанр!")
            return
        if not pages_str:
            messagebox.showerror("Ошибка", "Введите количество страниц!")
            return

        # Проверка количества страниц
        try:
            pages = int(pages_str)
            if pages <= 0:
                messagebox.showerror("Ошибка", "Количество страниц должно быть положительным числом!")
                return
            if pages > 5000:
                if not messagebox.askyesno("Подтверждение", f"Вы уверены, что книга содержит {pages} страниц?"):
                    return
        except ValueError:
            messagebox.showerror("Ошибка", "Количество страниц должно быть числом!")
            return

        new_id = max([b["id"] for b in self.books], default=0) + 1
        self.books.append({
            "id": new_id,
            "title": title,
            "author": author,
            "genre": genre,
            "pages": pages
        })

        self.save_data()
        self.clear_inputs()
        self.refresh_table()
        messagebox.showinfo("Успех", f"Книга «{title}» добавлена!")

    def delete_book(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите книгу для удаления!")
            return

        item = self.tree.item(selected[0])
        book_id = item["values"][0]
        book_title = item["values"][1]
        
        if messagebox.askyesno("Подтверждение", f"Удалить книгу «{book_title}»?"):
            self.books = [b for b in self.books if b["id"] != book_id]
            self.save_data()
            self.refresh_table()
            messagebox.showinfo("Успех", "Книга удалена!")

    def refresh_table(self):
        # Очищаем таблицу
        for row in self.tree.get_children():
            self.tree.delete(row)

        # Фильтрация
        genre_filter = self.filter_genre.get().strip().lower()
        threshold = self.pages_threshold.get()
        
        filtered = self.books[:]
        
        # Фильтр по жанру
        if genre_filter:
            filtered = [b for b in filtered if genre_filter in b["genre"].lower()]
        
        # Фильтр по количеству страниц
        if threshold > 0:
            filtered = [b for b in filtered if b["pages"] > threshold]

        # Отображаем отфильтрованные книги
        for book in filtered:
            self.tree.insert("", "end", values=(
                book["id"],
                book["title"],
                book["author"],
                book["genre"],
                book["pages"]
            ))
        
        # Обновляем счётчик
        total_count = len(filtered)
        if threshold > 0:
            self.total_label.config(text=f"📚 Показано: {total_count} из {len(self.books)} книг (страниц > {threshold})")
        elif genre_filter:
            self.total_label.config(text=f"📚 Показано: {total_count} из {len(self.books)} книг (жанр: {genre_filter})")
        else:
            self.total_label.config(text=f"📚 Всего книг: {total_count}")

    def clear_filters(self):
        self.filter_genre.set("")
        self.pages_threshold.set(0)
        self.refresh_table()

    def clear_inputs(self):
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.pages_entry.delete(0, tk.END)

    def show_stats(self):
        if not self.books:
            messagebox.showinfo("Статистика", "Нет добавленных книг!")
            return
        
        total_books = len(self.books)
        total_pages = sum(b["pages"] for b in self.books)
        avg_pages = total_pages // total_books if total_books > 0 else 0
        
        # Жанровая статистика
        genres = {}
        for book in self.books:
            genres[book["genre"]] = genres.get(book["genre"], 0) + 1
        top_genre = max(genres, key=genres.get) if genres else "Нет"
        
        # Авторская статистика
        authors = {}
        for book in self.books:
            authors[book["author"]] = authors.get(book["author"], 0) + 1
        top_author = max(authors, key=authors.get) if authors else "Нет"
        
        stats_text = f"""
📊 Статистика библиотеки:

📚 Всего книг: {total_books}
📖 Всего страниц: {total_pages}
📏 Среднее число страниц: {avg_pages}
🏆 Самый популярный жанр: {top_genre} ({genres.get(top_genre, 0)} книг)
✍️ Самый читаемый автор: {top_author} ({authors.get(top_author, 0)} книг)
        """
        messagebox.showinfo("Статистика", stats_text)

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.books, f, indent=2, ensure_ascii=False)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.books = json.load(f)
            except json.JSONDecodeError:
                self.books = []

if __name__ == "__main__":
    root = tk.Tk()
    
    # Настройка стилей
    style = ttk.Style()
    style.theme_use('clam')
    style.configure("Accent.TButton", foreground="green")
    
    app = BookTracker(root)
    root.mainloop()