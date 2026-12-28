import tkinter as tk

from tkinter import (
    scrolledtext,
    messagebox,
    simpledialog
)

from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

from src.config import OLLAMA_MODEL


class RAGChatbotGUI:

    BG = "#111827"
    SIDEBAR = "#182231"
    PANEL = "#1F2937"
    INPUT_BG = "#273449"

    TEXT = "#F1F5F9"
    MUTED = "#94A3B8"

    ACCENT = "#2563EB"
    ACCENT_HOVER = "#1D4ED8"

    USER_COLOR = "#93C5FD"
    BOT_COLOR = "#86EFAC"
    SOURCE_COLOR = "#94A3B8"

    ERROR_COLOR = "#FCA5A5"

    def __init__(self, root):

        self.root = root

        self.root.title(
            "Educational RAG Assistant"
        )

        self.root.geometry("1100x750")
        self.root.minsize(800, 550)

        self.root.configure(bg=self.BG)

        self.chatbot = None

        self.thread_id = str(uuid4())

        self.busy = False
        self.closing = False

        self.executor = ThreadPoolExecutor(
            max_workers=1
        )

        self.status_var = tk.StringVar(
            value="Initializing..."
        )

        self.session_var = tk.StringVar(
            value=""
        )

        self.build_interface()

        self.update_session_label()

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.on_close
        )

        self.set_busy(
            True,
            "Loading AI and retrieval system..."
        )

        self.append_system(
            "Initializing the educational assistant. "
            "Please wait."
        )

        future = self.executor.submit(
            self.initialize_chatbot
        )

        self.watch_future(
            future,
            self.on_initialized,
            self.on_initialization_error
        )

    # ---------------------------------------
    # Interface construction
    # ---------------------------------------

    def build_interface(self):

        self.root.grid_columnconfigure(
            1,
            weight=1
        )

        self.root.grid_rowconfigure(
            0,
            weight=1
        )

        self.build_sidebar()

        self.build_chat_area()

    def make_button(
        self,
        parent,
        text,
        command,
        primary=False
    ):

        background = (
            self.ACCENT
            if primary
            else self.PANEL
        )

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=background,
            fg=self.TEXT,
            activebackground=self.ACCENT_HOVER,
            activeforeground=self.TEXT,
            disabledforeground=self.MUTED,
            relief="flat",
            borderwidth=0,
            font=("Segoe UI", 10),
            padx=12,
            pady=10,
            cursor="hand2"
        )

    def build_sidebar(self):

        sidebar = tk.Frame(
            self.root,
            bg=self.SIDEBAR,
            width=235
        )

        sidebar.grid(
            row=0,
            column=0,
            sticky="ns"
        )

        sidebar.grid_propagate(False)

        tk.Label(
            sidebar,
            text="RAG Assistant",
            bg=self.SIDEBAR,
            fg=self.TEXT,
            font=("Segoe UI", 18, "bold")
        ).pack(
            anchor="w",
            padx=18,
            pady=(25, 3)
        )

        tk.Label(
            sidebar,
            text="Educational chatbot",
            bg=self.SIDEBAR,
            fg=self.MUTED,
            font=("Segoe UI", 10)
        ).pack(
            anchor="w",
            padx=18,
            pady=(0, 25)
        )

        self.new_button = self.make_button(
            sidebar,
            "+ New conversation",
            self.new_conversation,
            primary=True
        )

        self.new_button.pack(
            fill="x",
            padx=15,
            pady=5
        )

        self.resume_button = self.make_button(
            sidebar,
            "Resume conversation",
            self.resume_conversation
        )

        self.resume_button.pack(
            fill="x",
            padx=15,
            pady=5
        )

        self.history_button = self.make_button(
            sidebar,
            "Refresh history",
            self.load_history
        )

        self.history_button.pack(
            fill="x",
            padx=15,
            pady=5
        )

        self.copy_button = self.make_button(
            sidebar,
            "Copy conversation ID",
            self.copy_session_id
        )

        self.copy_button.pack(
            fill="x",
            padx=15,
            pady=5
        )

        tk.Frame(
            sidebar,
            height=1,
            bg="#374151"
        ).pack(
            fill="x",
            padx=15,
            pady=22
        )

        tk.Label(
            sidebar,
            text="CURRENT SESSION",
            bg=self.SIDEBAR,
            fg=self.MUTED,
            font=("Segoe UI", 9, "bold")
        ).pack(
            anchor="w",
            padx=18
        )

        tk.Label(
            sidebar,
            textvariable=self.session_var,
            bg=self.SIDEBAR,
            fg=self.TEXT,
            font=("Consolas", 9),
            wraplength=195,
            justify="left"
        ).pack(
            anchor="w",
            padx=18,
            pady=(8, 20)
        )

        tk.Label(
            sidebar,
            text="MODEL",
            bg=self.SIDEBAR,
            fg=self.MUTED,
            font=("Segoe UI", 9, "bold")
        ).pack(
            anchor="w",
            padx=18
        )

        tk.Label(
            sidebar,
            text=OLLAMA_MODEL,
            bg=self.SIDEBAR,
            fg=self.TEXT,
            font=("Segoe UI", 11)
        ).pack(
            anchor="w",
            padx=18,
            pady=(8, 20)
        )

        tk.Label(
            sidebar,
            text=(
                "FAISS retrieval\n"
                "LangGraph memory\n"
                "Grounding validation\n"
                "Educational response skill"
            ),
            bg=self.SIDEBAR,
            fg=self.MUTED,
            justify="left",
            font=("Segoe UI", 10)
        ).pack(
            anchor="w",
            padx=18,
            pady=5
        )

        tk.Label(
            sidebar,
            text="Local AI • NCERT",
            bg=self.SIDEBAR,
            fg=self.MUTED,
            font=("Segoe UI", 9)
        ).pack(
            side="bottom",
            pady=20
        )

    def build_chat_area(self):

        main = tk.Frame(
            self.root,
            bg=self.BG
        )

        main.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        main.grid_columnconfigure(
            0,
            weight=1
        )

        main.grid_rowconfigure(
            1,
            weight=1
        )

        header = tk.Frame(
            main,
            bg=self.PANEL
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew"
        )

        tk.Label(
            header,
            text="Educational RAG Assistant",
            bg=self.PANEL,
            fg=self.TEXT,
            font=("Segoe UI", 18, "bold")
        ).pack(
            anchor="w",
            padx=20,
            pady=(15, 3)
        )

        tk.Label(
            header,
            text=(
                "Document-grounded learning "
                "with persistent memory"
            ),
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Segoe UI", 10)
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 15)
        )

        self.chat_display = (
            scrolledtext.ScrolledText(
                main,
                wrap=tk.WORD,
                bg=self.BG,
                fg=self.TEXT,
                insertbackground=self.TEXT,
                relief="flat",
                borderwidth=0,
                padx=20,
                pady=20,
                font=("Segoe UI", 11),
                spacing1=4,
                spacing3=6
            )
        )

        self.chat_display.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=10,
            pady=10
        )

        self.chat_display.tag_configure(
            "user_header",
            foreground=self.USER_COLOR,
            font=("Segoe UI", 11, "bold")
        )

        self.chat_display.tag_configure(
            "bot_header",
            foreground=self.BOT_COLOR,
            font=("Segoe UI", 11, "bold")
        )

        self.chat_display.tag_configure(
            "body",
            foreground=self.TEXT
        )

        self.chat_display.tag_configure(
            "source",
            foreground=self.SOURCE_COLOR,
            font=("Segoe UI", 10)
        )

        self.chat_display.tag_configure(
            "system",
            foreground=self.MUTED,
            font=("Segoe UI", 10, "italic")
        )

        self.chat_display.tag_configure(
            "error",
            foreground=self.ERROR_COLOR
        )

        self.chat_display.configure(
            state="disabled"
        )

        input_frame = tk.Frame(
            main,
            bg=self.PANEL
        )

        input_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=15,
            pady=(0, 10)
        )

        input_frame.grid_columnconfigure(
            0,
            weight=1
        )

        self.question_input = tk.Text(
            input_frame,
            height=3,
            wrap=tk.WORD,
            bg=self.INPUT_BG,
            fg=self.TEXT,
            insertbackground=self.TEXT,
            relief="flat",
            borderwidth=0,
            font=("Segoe UI", 11),
            padx=12,
            pady=10
        )

        self.question_input.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

        self.question_input.bind(
            "<Return>",
            self.on_enter
        )

        self.question_input.bind(
            "<Shift-Return>",
            self.on_shift_enter
        )

        self.send_button = self.make_button(
            input_frame,
            "Send",
            self.send_question,
            primary=True
        )

        self.send_button.grid(
            row=0,
            column=1,
            padx=(0, 10),
            pady=10,
            sticky="ns"
        )

        status_frame = tk.Frame(
            main,
            bg=self.PANEL
        )

        status_frame.grid(
            row=3,
            column=0,
            sticky="ew"
        )

        tk.Label(
            status_frame,
            textvariable=self.status_var,
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Segoe UI", 10)
        ).pack(
            side="left",
            padx=15,
            pady=10
        )

        tk.Label(
            status_frame,
            text="Enter to send | Shift+Enter for new line",
            bg=self.PANEL,
            fg=self.MUTED,
            font=("Segoe UI", 9)
        ).pack(
            side="right",
            padx=15
        )

    # ---------------------------------------
    # Background processing
    # ---------------------------------------

    def initialize_chatbot(self):

        from src.rag_graph import RAGGraph

        self.chatbot = RAGGraph()

        return True

    def watch_future(
        self,
        future,
        on_success,
        on_error
    ):

        if self.closing:
            return

        if future.done():

            try:

                result = future.result()

            except Exception as error:

                on_error(error)

            else:

                on_success(result)

            return

        self.root.after(
            100,
            lambda: self.watch_future(
                future,
                on_success,
                on_error
            )
        )

    def on_initialized(self, result):

        self.clear_display()

        self.append_system(
            "Welcome! Ask a question about the "
            "available educational documents."
        )

        self.append_system(
            "Answers are grounded in textbook "
            "content and supplementary lesson plans."
        )

        self.set_busy(False, "Ready")

        self.question_input.focus_set()

    def on_initialization_error(self, error):

        self.append_error(
            f"Initialization failed: {error}"
        )

        self.set_busy(
            False,
            "Initialization failed"
        )

        messagebox.showerror(
            "Initialization error",
            str(error)
        )

    def set_busy(
        self,
        busy,
        status
    ):

        self.busy = busy

        self.status_var.set(status)

        available = (
            not busy
            and self.chatbot is not None
            and not self.closing
        )

        state = (
            "normal"
            if available
            else "disabled"
        )

        for widget in (
            self.send_button,
            self.new_button,
            self.resume_button,
            self.history_button,
            self.question_input
        ):

            widget.configure(state=state)

    # ---------------------------------------
    # Chat display
    # ---------------------------------------

    def append_text(
        self,
        text,
        tag="body"
    ):

        self.chat_display.configure(
            state="normal"
        )

        self.chat_display.insert(
            tk.END,
            text,
            tag
        )

        self.chat_display.configure(
            state="disabled"
        )

        self.chat_display.see(tk.END)

    def append_system(self, message):

        self.append_text(
            message + "\n\n",
            "system"
        )

    def append_error(self, message):

        self.append_text(
            message + "\n\n",
            "error"
        )

    def append_user(self, question):

        self.append_text(
            "You\n",
            "user_header"
        )

        self.append_text(
            question + "\n\n",
            "body"
        )

    def append_answer(self, answer):

        self.append_text(
            "Educational Assistant\n",
            "bot_header"
        )

        separator = "\n\nSources:\n"

        if separator in answer:

            body, sources = answer.split(
                separator,
                1
            )

            self.append_text(
                body + "\n\n",
                "body"
            )

            self.append_text(
                "Sources:\n" + sources + "\n\n",
                "source"
            )

        else:

            self.append_text(
                answer + "\n\n",
                "body"
            )

    def clear_display(self):

        self.chat_display.configure(
            state="normal"
        )

        self.chat_display.delete(
            "1.0",
            tk.END
        )

        self.chat_display.configure(
            state="disabled"
        )

    # ---------------------------------------
    # Sending questions
    # ---------------------------------------

    def on_enter(self, event):

        self.send_question()

        return "break"

    def on_shift_enter(self, event):

        self.question_input.insert(
            tk.INSERT,
            "\n"
        )

        return "break"

    def send_question(self):

        if (
            self.busy
            or self.chatbot is None
            or self.closing
        ):
            return

        question = self.question_input.get(
            "1.0",
            "end-1c"
        ).strip()

        if not question:
            return

        if len(question) > 4000:

            messagebox.showwarning(
                "Question too long",
                "Please enter fewer than "
                "4001 characters."
            )

            return

        self.question_input.delete(
            "1.0",
            tk.END
        )

        self.append_user(question)

        self.set_busy(
            True,
            "Retrieving documents and generating answer..."
        )

        current_thread = self.thread_id

        future = self.executor.submit(
            self.chatbot.answer,
            question,
            current_thread
        )

        self.watch_future(
            future,
            self.on_answer_received,
            self.on_answer_error
        )

    def on_answer_received(self, answer):

        self.append_answer(answer)

        self.set_busy(
            False,
            "Ready"
        )

        self.question_input.focus_set()

    def on_answer_error(self, error):

        self.append_error(
            f"Unable to generate response: {error}"
        )

        self.set_busy(
            False,
            "Error — you may try again"
        )

    # ---------------------------------------
    # Conversation management
    # ---------------------------------------

    def update_session_label(self):

        self.session_var.set(
            self.thread_id
        )

    def new_conversation(self):

        if self.busy or self.closing:
            return

        self.thread_id = str(uuid4())

        self.update_session_label()

        self.clear_display()

        self.question_input.delete(
            "1.0",
            tk.END
        )

        self.append_system(
            "New conversation started."
        )

        self.append_system(
            "Ask a question about the available "
            "educational documents."
        )

        self.status_var.set("Ready")

        self.question_input.focus_set()

    def resume_conversation(self):

        if self.busy or self.closing:
            return

        session_id = simpledialog.askstring(
            "Resume conversation",
            "Enter your previous conversation ID:",
            parent=self.root
        )

        if not session_id:
            return

        session_id = session_id.strip()

        if not session_id:
            return

        if len(session_id) > 200:

            messagebox.showwarning(
                "Invalid ID",
                "Conversation ID is too long."
            )

            return

        self.set_busy(
            True,
            "Loading conversation..."
        )

        future = self.executor.submit(
            self.chatbot.get_history,
            session_id
        )

        self.watch_future(
            future,
            lambda history: self.on_resume_loaded(
                session_id,
                history
            ),
            self.on_history_error
        )

    def on_resume_loaded(
        self,
        session_id,
        history
    ):

        if not history:

            self.set_busy(False, "Ready")

            messagebox.showinfo(
                "Conversation not found",
                "No saved messages were found "
                "for this conversation ID."
            )

            return

        self.thread_id = session_id

        self.update_session_label()

        self.display_history(history)

        self.set_busy(
            False,
            "Conversation restored"
        )

    def load_history(self):

        if (
            self.busy
            or self.chatbot is None
            or self.closing
        ):
            return

        self.set_busy(
            True,
            "Loading saved history..."
        )

        future = self.executor.submit(
            self.chatbot.get_history,
            self.thread_id
        )

        self.watch_future(
            future,
            self.on_history_loaded,
            self.on_history_error
        )

    def display_history(self, history):

        self.clear_display()

        if not history:

            self.append_system(
                "No saved messages in this conversation."
            )

            return

        for message in history:

            if message.type == "human":

                self.append_user(
                    str(message.content)
                )

            elif message.type == "ai":

                self.append_answer(
                    str(message.content)
                )

    def on_history_loaded(self, history):

        self.display_history(history)

        self.set_busy(
            False,
            "History loaded"
        )

    def on_history_error(self, error):

        self.append_error(
            f"Unable to load history: {error}"
        )

        self.set_busy(
            False,
            "History loading failed"
        )

    def copy_session_id(self):

        self.root.clipboard_clear()

        self.root.clipboard_append(
            self.thread_id
        )

        self.status_var.set(
            "Conversation ID copied"
        )

    # ---------------------------------------
    # Application shutdown
    # ---------------------------------------

    def close_chatbot(self):

        if self.chatbot is not None:

            self.chatbot.close()

    def on_close(self):

        if self.closing:
            return

        if self.busy:

            confirmed = messagebox.askyesno(
                "Processing in progress",
                "The assistant is currently processing "
                "a request. Close after it finishes?"
            )

            if not confirmed:
                return

        self.closing = True

        self.set_busy(
            True,
            "Closing after current operation..."
        )

        future = self.executor.submit(
            self.close_chatbot
        )

        self.wait_for_shutdown(future)

    def wait_for_shutdown(self, future):

        if not future.done():

            self.root.after(
                100,
                lambda: self.wait_for_shutdown(
                    future
                )
            )

            return

        try:

            future.result()

        except Exception as error:

            print(
                f"Shutdown error: {error}"
            )

        finally:

            self.executor.shutdown(
                wait=False
            )

            self.root.destroy()


def main():

    root = tk.Tk()

    RAGChatbotGUI(root)

    root.mainloop()


if __name__ == "__main__":

    main()