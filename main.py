
import customtkinter as ctk
from tkinter import messagebox, filedialog
from tkinter import TclError
from threading import Thread
from docx import Document

from text_cleaner import basic_clean, smart_clean
from document_reader import read_document
from ai_refiner import refine_text, spell_check_text


# --------------------------------------------------
# APPLICATION SETTINGS
# --------------------------------------------------

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("TextRefine - AI Text Cleaner")
app.geometry("1250x900")
app.minsize(950, 750)
app.configure(fg_color="#FFF5F8")

# --------------------------------------------------
# COLOURS
# --------------------------------------------------

BACKGROUND = "#FFF5F8"
PINK = "#E8B4C8"
DARK_PINK = "#D99AB5"
LIGHT_PINK = "#F4D5E1"
HEADING = "#B76E8A"
WHITE = "#FFFFFF"
TEXT_COLOR = "#51404A"
BORDER = "#F2D5E0"

processing = False


# --------------------------------------------------
# TEXT FUNCTIONS
# --------------------------------------------------

def get_text(widget):
    return widget.get("1.0", "end-1c")


def display_result(text):
    output_box.delete("1.0", "end")
    output_box.insert("1.0", text)
    update_statistics()


def set_status(message):
    status_label.configure(text=message)


def update_statistics(event=None):
    original = get_text(input_box)
    refined = get_text(output_box)

    original_words = len(original.split())
    refined_words = len(refined.split())

    original_chars = len(original)
    refined_chars = len(refined)

    original_count.configure(
        text=f"Words: {original_words}  |  Characters: {original_chars}"
    )

    refined_count.configure(
        text=f"Words: {refined_words}  |  Characters: {refined_chars}"
    )

    word_difference = refined_words - original_words
    character_difference = refined_chars - original_chars

    comparison_label.configure(
        text=(
            f"Comparison: {word_difference:+} words  |  "
            f"{character_difference:+} characters"
        )
    )


# --------------------------------------------------
# BACKGROUND PROCESSING
# --------------------------------------------------

def run_in_background(function, success_message, error_title):
    global processing

    if processing:
        return

    text = get_text(input_box)

    if not text.strip():
        messagebox.showinfo(
            "TextRefine",
            "Please enter or upload some text first."
        )
        return

    processing = True
    set_status("Processing... Please wait.")

    for button in action_buttons:
        button.configure(state="disabled")

    def worker():
        try:
            result = function(text)

            app.after(
                0,
                lambda: finish_processing(
                    result,
                    success_message,
                    None,
                    error_title
                )
            )

        except Exception as error:
            error_message = str(error)

            app.after(
                0,
                lambda: finish_processing(
                    None,
                    success_message,
                    error_message,
                    error_title
                )
            )

    Thread(target=worker, daemon=True).start()


def finish_processing(result, success_message, error, error_title):
    global processing

    processing = False

    for button in action_buttons:
        button.configure(state="normal")

    if error:
        set_status("Processing failed.")

        messagebox.showerror(
            error_title,
            error
        )
        return

    display_result(result)
    set_status(success_message)


# --------------------------------------------------
# CLEANING FEATURES
# --------------------------------------------------

def run_basic_cleaning():
    run_in_background(
        basic_clean,
        "Basic cleaning completed successfully.",
        "Basic Cleaning Error"
    )


def run_smart_cleaning():
    run_in_background(
        smart_clean,
        "Smart cleaning completed successfully.",
        "Smart Cleaning Error"
    )


def run_spell_check():
    run_in_background(
        spell_check_text,
        "Spelling and grammar check completed.",
        "Spell Check Error"
    )


def run_ai_refinement():
    run_in_background(
        refine_text,
        "AI refinement completed successfully.",
        "AI Refinement Error"
    )


# --------------------------------------------------
# DOCUMENT UPLOAD
# --------------------------------------------------

def upload_document():
    file_path = filedialog.askopenfilename(
        title="Select a Document",
        filetypes=[
            ("Supported Documents", "*.txt *.docx *.pdf"),
            ("Text Files", "*.txt"),
            ("Word Documents", "*.docx"),
            ("PDF Documents", "*.pdf")
        ]
    )

    if not file_path:
        return

    try:
        content = read_document(file_path)

        input_box.delete("1.0", "end")
        input_box.insert("1.0", content)

        output_box.delete("1.0", "end")

        update_statistics()
        set_status("Document uploaded successfully.")

    except Exception as error:
        messagebox.showerror(
            "Document Upload Error",
            str(error)
        )


# --------------------------------------------------
# UNDO AND REDO
# --------------------------------------------------

def undo_text():
    try:
        input_box._textbox.edit_undo()
        update_statistics()
        set_status("Undo completed.")
    except TclError:
        set_status("Nothing to undo.")


def redo_text():
    try:
        input_box._textbox.edit_redo()
        update_statistics()
        set_status("Redo completed.")
    except TclError:
        set_status("Nothing to redo.")


def undo_output():
    try:
        output_box._textbox.edit_undo()
        update_statistics()
        set_status("Output undo completed.")
    except TclError:
        set_status("Nothing to undo in refined text.")


def redo_output():
    try:
        output_box._textbox.edit_redo()
        update_statistics()
        set_status("Output redo completed.")
    except TclError:
        set_status("Nothing to redo in refined text.")


# --------------------------------------------------
# REPLACE ORIGINAL TEXT
# --------------------------------------------------

def replace_original():
    refined = get_text(output_box)

    if not refined.strip():
        messagebox.showinfo(
            "TextRefine",
            "There is no refined text to replace the original."
        )
        return

    input_box.delete("1.0", "end")
    input_box.insert("1.0", refined)

    update_statistics()
    set_status("Original text replaced with refined text.")


# --------------------------------------------------
# COPY TEXT
# --------------------------------------------------

def copy_original():
    text = get_text(input_box)

    if not text.strip():
        messagebox.showinfo(
            "TextRefine",
            "There is no original text to copy."
        )
        return

    app.clipboard_clear()
    app.clipboard_append(text)

    set_status("Original text copied.")


def copy_refined():
    text = get_text(output_box)

    if not text.strip():
        messagebox.showinfo(
            "TextRefine",
            "There is no refined text to copy."
        )
        return

    app.clipboard_clear()
    app.clipboard_append(text)

    set_status("Refined text copied.")


# --------------------------------------------------
# SAVE TEXT
# --------------------------------------------------

def save_text():
    text = get_text(output_box)

    if not text.strip():
        messagebox.showinfo(
            "TextRefine",
            "There is no refined text to save."
        )
        return

    file_path = filedialog.asksaveasfilename(
        title="Save Refined Text",
        defaultextension=".txt",
        filetypes=[
            ("Text Files", "*.txt"),
            ("Word Documents", "*.docx")
        ]
    )

    if not file_path:
        return

    try:
        if file_path.lower().endswith(".docx"):
            document = Document()

            for paragraph in text.split("\n"):
                document.add_paragraph(paragraph)

            document.save(file_path)

        else:
            with open(
                file_path,
                "w",
                encoding="utf-8"
            ) as file:
                file.write(text)

        set_status("File saved successfully.")

        messagebox.showinfo(
            "TextRefine",
            "By Semilore O."
        )

    except Exception as error:
        messagebox.showerror(
            "Save Error",
            str(error)
        )


# --------------------------------------------------
# CLEAR
# --------------------------------------------------

def clear_text():
    if not get_text(input_box) and not get_text(output_box):
        set_status("Text boxes are already empty.")
        return

    confirm = messagebox.askyesno(
        "Clear Text",
        "Are you sure you want to clear both text boxes?"
    )

    if confirm:
        input_box.delete("1.0", "end")
        output_box.delete("1.0", "end")

        update_statistics()
        set_status("Text cleared.")


# --------------------------------------------------
# ABOUT
# --------------------------------------------------

def show_about():
    messagebox.showinfo(
        "About TextRefine",
        "TextRefine\n\n"
        "An AI-powered text cleaning and refinement application.\n\n"
        "Features:\n"
        "- Basic Cleaning\n"
        "- Smart Cleaning\n"
        "- Spell Check\n"
        "- AI Refinement\n"
        "- Document Upload\n"
        "- Word and Character Counts\n"
        "- Text Comparison\n"
        "- Undo and Redo\n"
        "- Copy and Save Text\n\n"
        "Powered by Groq AI."
    )


# --------------------------------------------------
# HEADER
# --------------------------------------------------

header_frame = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

header_frame.pack(
    fill="x",
    padx=25,
    pady=(20, 10)
)

title_label = ctk.CTkLabel(
    header_frame,
    text="TextRefine",
    font=("Georgia", 36, "bold"),
    text_color=HEADING
)

title_label.pack()

subtitle_label = ctk.CTkLabel(
    header_frame,
    text="Your intelligent AI text cleaning and refinement assistant",
    font=("Arial", 14),
    text_color=TEXT_COLOR
)

subtitle_label.pack(pady=5)


# --------------------------------------------------
# TOOLBAR
# --------------------------------------------------

toolbar = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

toolbar.pack(
    fill="x",
    padx=20,
    pady=10
)


def create_button(parent, label, command, color=PINK, hover=DARK_PINK):
    return ctk.CTkButton(
        parent,
        text=label,
        command=command,
        fg_color=color,
        hover_color=hover,
        text_color=TEXT_COLOR,
        font=("Arial", 12, "bold"),
        corner_radius=10,
        height=40
    )


toolbar_buttons = [
    ("Upload Document", upload_document),
    ("Basic Cleaning", run_basic_cleaning),
    ("Smart Cleaning", run_smart_cleaning),
    ("Spell Check", run_spell_check),
    ("AI Refinement", run_ai_refinement),
    ("Clear", clear_text)
]

action_buttons = []

for index, (label, command) in enumerate(toolbar_buttons):
    button = create_button(
        toolbar,
        label,
        command,
        LIGHT_PINK if label in ("Spell Check", "Clear") else PINK
    )

    button.grid(
        row=0,
        column=index,
        padx=4,
        pady=5,
        sticky="ew"
    )

    toolbar.grid_columnconfigure(index, weight=1)
    action_buttons.append(button)


# --------------------------------------------------
# UNDO AND REDO TOOLBAR
# --------------------------------------------------

history_frame = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

history_frame.pack(
    fill="x",
    padx=25,
    pady=(0, 5)
)

create_button(
    history_frame,
    "Undo Original",
    undo_text,
    LIGHT_PINK
).pack(side="left", padx=4)

create_button(
    history_frame,
    "Redo Original",
    redo_text,
    LIGHT_PINK
).pack(side="left", padx=4)

create_button(
    history_frame,
    "Undo Refined",
    undo_output,
    LIGHT_PINK
).pack(side="left", padx=4)

create_button(
    history_frame,
    "Redo Refined",
    redo_output,
    LIGHT_PINK
).pack(side="left", padx=4)


# --------------------------------------------------
# EDITOR AREA
# --------------------------------------------------

editor_frame = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

editor_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)

editor_frame.grid_columnconfigure(0, weight=1)
editor_frame.grid_columnconfigure(1, weight=1)
editor_frame.grid_rowconfigure(1, weight=1)


# --------------------------------------------------
# ORIGINAL TEXT AREA
# --------------------------------------------------

input_label = ctk.CTkLabel(
    editor_frame,
    text="Original Text",
    font=("Arial", 18, "bold"),
    text_color=HEADING
)

input_label.grid(
    row=0,
    column=0,
    sticky="w",
    padx=10,
    pady=5
)

input_box = ctk.CTkTextbox(
    editor_frame,
    fg_color=WHITE,
    text_color=TEXT_COLOR,
    border_color=BORDER,
    border_width=2,
    corner_radius=12,
    font=("Arial", 14),
    wrap="word",
    undo=True,
    autoseparators=True,
    maxundo=-1
)

input_box.grid(
    row=1,
    column=0,
    sticky="nsew",
    padx=8,
    pady=5
)

original_count = ctk.CTkLabel(
    editor_frame,
    text="Words: 0  |  Characters: 0",
    font=("Arial", 11),
    text_color=HEADING
)

original_count.grid(
    row=2,
    column=0,
    sticky="w",
    padx=10,
    pady=5
)


# --------------------------------------------------
# REFINED TEXT AREA
# --------------------------------------------------

output_label = ctk.CTkLabel(
    editor_frame,
    text="Refined Text",
    font=("Arial", 18, "bold"),
    text_color=HEADING
)

output_label.grid(
    row=0,
    column=1,
    sticky="w",
    padx=10,
    pady=5
)

output_box = ctk.CTkTextbox(
    editor_frame,
    fg_color=WHITE,
    text_color=TEXT_COLOR,
    border_color=BORDER,
    border_width=2,
    corner_radius=12,
    font=("Arial", 14),
    wrap="word",
    undo=True,
    autoseparators=True,
    maxundo=-1
)

output_box.grid(
    row=1,
    column=1,
    sticky="nsew",
    padx=8,
    pady=5
)

refined_count = ctk.CTkLabel(
    editor_frame,
    text="Words: 0  |  Characters: 0",
    font=("Arial", 11),
    text_color=HEADING
)

refined_count.grid(
    row=2,
    column=1,
    sticky="w",
    padx=10,
    pady=5
)


# --------------------------------------------------
# LIVE STATISTICS
# --------------------------------------------------

input_box.bind("<KeyRelease>", update_statistics)
output_box.bind("<KeyRelease>", update_statistics)

comparison_label = ctk.CTkLabel(
    app,
    text="Comparison: +0 words  |  +0 characters",
    font=("Arial", 13, "bold"),
    text_color=HEADING
)

comparison_label.pack(pady=8)


# --------------------------------------------------
# TEXT ACTION BUTTONS
# --------------------------------------------------

bottom_frame = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

bottom_frame.pack(
    fill="x",
    padx=25,
    pady=10
)

create_button(
    bottom_frame,
    "Copy Original",
    copy_original
).pack(side="left", padx=4)

create_button(
    bottom_frame,
    "Copy Refined",
    copy_refined
).pack(side="left", padx=4)

create_button(
    bottom_frame,
    "Replace Original",
    replace_original,
    LIGHT_PINK
).pack(side="left", padx=4)

create_button(
    bottom_frame,
    "Save Refined Text",
    save_text
).pack(side="left", padx=4)

create_button(
    bottom_frame,
    "About",
    show_about,
    LIGHT_PINK
).pack(side="right", padx=4)


# --------------------------------------------------
# STATUS BAR
# --------------------------------------------------

status_label = ctk.CTkLabel(
    app,
    text="Welcome to TextRefine.",
    font=("Arial", 12),
    text_color=HEADING
)

status_label.pack(pady=(5, 15))


# --------------------------------------------------
# KEYBOARD SHORTCUTS
# --------------------------------------------------

def handle_shortcut(event):
    if event.state & 0x4:
        key = event.keysym.lower()

        if key == "z":
            undo_text()
            return "break"

        if key == "y":
            redo_text()
            return "break"


input_box.bind("<Control-z>", handle_shortcut)
input_box.bind("<Control-y>", handle_shortcut)

# Initial statistics
update_statistics()


app.mainloop()
