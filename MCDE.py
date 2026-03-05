from tkinter import *
from tkinter import messagebox
import sqlite3
from tkinter import filedialog
import os
import sys

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

DB_PATH = os.path.join(os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.abspath("."), "history.db")

MORSE_CODE_DICT = {
    'A': '.-', 'B': '-...', 'C': '-.-.', 'D': '-..', 'E': '.',
    'F': '..-.', 'G': '--.', 'H': '....', 'I': '..', 'J': '.---',
    'K': '-.-', 'L': '.-..', 'M': '--', 'N': '-.', 'O': '---',
    'P': '.--.', 'Q': '--.-', 'R': '.-.', 'S': '...', 'T': '-',
    'U': '..-', 'V': '...-', 'W': '.--', 'X': '-..-', 'Y': '-.--',
    'Z': '--..',
    '1': '.----', '2': '..---', '3': '...--', '4': '....-', '5': '.....',
    '6': '-....', '7': '--...', '8': '---..', '9': '----.', '0': '-----',
    '.': '.-.-.-', ',': '--..--', '?': '..-..', "'": '.----.', '/': '-..-.',
    '(': '-.--.', ')': '-.--.-', '&': '.-...', ':': '---...', ';': '-.-.-.',
    '=': '-...-', '+': '.-.-.', '-': '-....-', '_': '..-.-', '"': '.-..-.',
    '$': '...-..-', '@': '.--.-.', ' ': '/'
}

window=Tk()


window.title("Morse Code De/Encrypter")
window.geometry('600x750')
try:
    icon = PhotoImage(file=resource_path('images.png'))
    window.iconphoto(True, icon)
except Exception as e:
    print(f"Icon load failed: {e}")
window.iconphoto(True, icon)
window.configure(bg='#363737')

label=Label(window, text="Morse Code De/Encrypter!", bg='#363737', fg='white', font=('Segoe UI', 20, 'bold'))
label.pack()

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS translations 
                      (id INTEGER PRIMARY KEY, original TEXT, result TEXT, mode TEXT)''')
    conn.commit()
    conn.close()


init_db()

selection=["Encrypt", "Decrypt"]
def encrypt():
    text = entry.get()
    cipher = ""
    for letter in text:
        if letter.upper() in MORSE_CODE_DICT:
            cipher += MORSE_CODE_DICT[letter.upper()] + " "
        else:
            cipher += letter + " "
    output_display.config(state=NORMAL)      
    output_display.delete(1.0, END)          
    output_display.insert(END, cipher.strip()) 
    output_display.config(state=DISABLED)
    save_to_db(text, cipher.strip(), "Encrypt")

def decrypt():
    text = entry.get()
    decipher = ""
    words = text.split(" / ")
    for word in words:
        letters = word.split()
        for letter in letters:
            for key, value in MORSE_CODE_DICT.items():
                if value == letter:
                    decipher += key
                    break
            else:
                decipher += letter
        decipher += " "

    output_display.config(state=NORMAL)      
    output_display.delete(1.0, END)          
    output_display.insert(END, decipher.strip()) 
    output_display.config(state=DISABLED)
    save_to_db(text, decipher.strip(), "Decrypt")

def translate():
    text = entry.get().strip()
    if not text:
        messagebox.showwarning("Input Error", "Please enter text/morse to translate.")
        return
    
    if var.get() == 0:
        invalid_chars = [char for char in text if char.upper() not in MORSE_CODE_DICT]
        if invalid_chars:
            unique_invalid = "".join(set(invalid_chars))
            messagebox.showerror("Invalid Characters", f"Symbols not supported: {unique_invalid}")
            return
        encrypt()
    elif var.get() == 1:
        allowed_morse = {'.', '-', '/', ' '}
        invalid_morse = [char for char in text if char not in allowed_morse]
        
        if invalid_morse:
            messagebox.showerror("Invalid Morse", "Decryption only accepts Morse symbols (dots '.', dashes '-', and slashes '/')")
            return
        decrypt()
    
def clear_output():
    output_display.config(state=NORMAL)
    output_display.delete(1.0, END)
    output_display.config(state=DISABLED)

def save_to_db(original, result, mode):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO translations (original, result, mode) VALUES (?, ?, ?)", 
                   (original, result, mode))
    conn.commit()
    conn.close()

def open_file():
    file_path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
    if file_path:
        with open(file_path, 'r') as file:
            content = file.read()
            entry.delete(0, END)
            entry.insert(0, content.strip())

def save_file():
    content = output_display.get(1.0, END).strip()
    if not content:
        messagebox.showwarning("Empty Result", "There is no result to save!")
        return
    
    file_path = filedialog.asksaveasfilename(defaultextension=".txt", 
                                            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
    if file_path:
        with open(file_path, 'w') as file:
            file.write(content)
        messagebox.showinfo("Success", "File saved successfully!")

main_frame = Frame(window, bg='#363737')
main_frame.pack(padx=20, fill=BOTH, expand=True)

var = IntVar(value=0) 
selection = ["Encrypt", "Decrypt"]

radio_frame = Frame(main_frame, bg='#363737')
radio_frame.pack(pady=10)

for index in range(len(selection)):
    radio=Radiobutton(radio_frame, text=selection[index], variable=var, value=index, bg='#363737', fg='white', font=('Arial', 20), selectcolor='black', activebackground='#363737', activeforeground='white', padx=10, pady=5, highlightthickness=2, highlightbackground='white')
    radio.pack(pady=5,side=LEFT)


Label(main_frame, text="INPUT:", bg='#121212', fg='#EEEEEE', font=('Segoe UI', 10, 'bold')).pack(anchor=NW, pady=5)

entry=Entry(main_frame, bg='#222831', fg='white', insertbackground='white',
              font=('Consolas', 14), bd=0, highlightthickness=2, highlightbackground='#393E46')
entry.pack(fill=X, ipady=10, pady=(5, 20))

button_frame = Frame(main_frame, bg='#363737')
button_frame.pack(fill=X, pady=15)

tbtn=Button(button_frame, text="Translate", command=translate, bg='blue', fg='white', font=('Segoe UI', 12, 'bold'))
tbtn.pack(side=LEFT, expand=True, fill=X, padx=5, ipady=5)

cbtn=Button(button_frame, text="Clear Output", command=clear_output, bg='red', fg='white', font=('Segoe UI', 12, 'bold'))
cbtn.pack(side=LEFT, expand=True, fill=X, padx=5, ipady=5)

open_btn = Button(button_frame, text="Open File", command=open_file, bg='#607D8B', fg='white', font=('Segoe UI', 10, 'bold'))
open_btn.pack(side=LEFT, expand=True, fill=X, padx=5, ipady=5)

Label(main_frame, text="RESULT", bg='#363737', fg='#AAAAAA', font=('Segoe UI', 9, 'bold')).pack(anchor=W, pady=(20, 5))
output_display = Text(main_frame, bg='#2b2c2c', fg='#00ADB5', font=('Consolas', 14), 
                      height=6, bd=0, padx=10, pady=10, state=DISABLED, wrap=WORD)
output_display.pack(fill=X)

result_action_frame = Frame(main_frame, bg='#363737')
result_action_frame.pack(fill=X, pady=10)

save_btn = Button(result_action_frame, text="💾 Save Result to File", command=save_file, 
                  bg='#4CAF50', fg='white', font=('Segoe UI', 11, 'bold'))
save_btn.pack(pady=5, ipady=5, fill=X)

def show_history_window():
    history_win = Toplevel(window)
    history_win.title("History")
    history_win.geometry("500x400")
    
    h_text = Text(history_win, bg='#222831', fg='white', font=('Consolas', 10))
    h_text.pack(expand=True, fill=BOTH, padx=10, pady=10)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT mode, original, result FROM translations ORDER BY id DESC")
    
    for row in cursor.fetchall():
        h_text.insert(END, f"[{row[0]}]\nInput: {row[1]}\nOutput: {row[2]}\n{'-'*20}\n")
    
    h_text.config(state=DISABLED)
    conn.close()

def delete_all_history():
    if messagebox.askyesno("Confirm Delete", "Are you sure you want to permanently erase all history?"):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM translations")
        
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "History has been cleared.")



history_btn = Button(button_frame, text="View History", command=show_history_window, bg='#00ADB5', fg='white', font=('Segoe UI', 10, 'bold'))
history_btn.pack(side=LEFT, expand=True, fill=X, padx=5, ipady=5)

clear_history_btn = Button(button_frame, text="Clear History", command=delete_all_history, bg='#FF5722', fg='white', font=('Segoe UI', 10, 'bold'))
clear_history_btn.pack(side=LEFT, expand=True, fill=X, padx=5, ipady=5)

window.mainloop()
