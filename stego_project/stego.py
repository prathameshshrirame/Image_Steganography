from tkinter import *
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
from cryptography.fernet import Fernet
import smtplib
from email.message import EmailMessage

# KEY
key = Fernet.generate_key()
f = Fernet(key)

image_path = ""

root = Tk()
root.title("Secure Steganography Tool")
root.geometry("500x550")

# LOGGING
def log_activity(action):
    with open("log.txt", "a") as file:
        file.write(action + "\n")

# CLEAR SCREEN
def clear():
    for widget in root.winfo_children():
        widget.destroy()

# ================= MAIN SCREEN =================
def show_main():
    clear()
    root.configure(bg="#1e1e2f")

    main_frame = Frame(root, bg="#1e1e2f")
    main_frame.place(relx=0.5, rely=0.5, anchor="center")

    Label(main_frame, text="Secure Image Steganography",
          font=("Arial", 18, "bold"),
          bg="#1e1e2f", fg="white").pack(pady=10)

    try:
        img = Image.open("lock.png")
        img = img.resize((90, 90))
        lock_img = ImageTk.PhotoImage(img)

        lbl = Label(main_frame, image=lock_img, bg="#1e1e2f")
        lbl.image = lock_img
        lbl.pack(pady=8)
    except:
        pass

    Button(main_frame, text="Project Info", width=22, height=2,
           bg="#4CAF50", fg="white",
           command=show_info).pack(pady=12)

    Button(main_frame, text="Hide Text", width=22, height=2,
           bg="#2196F3", fg="white",
           command=show_encode).pack(pady=12)

    Button(main_frame, text="Extract Text", width=22, height=2,
           bg="#FF5722", fg="white",
           command=show_decode).pack(pady=12)

# ================= PROJECT INFO =================
def show_info():
    clear()
    root.configure(bg="#1e1e2f")

    try:
        img = Image.open("info.png")

        # Maintain aspect ratio (NO BLUR)
        img.thumbnail((480, 400))  

        info_img = ImageTk.PhotoImage(img)

        label = Label(root, image=info_img, bg="#1e1e2f")
        label.image = info_img
        label.pack(pady=20)

    except:
        Label(root, text="Project Info Missing", fg="white", bg="#1e1e2f").pack()

    Button(root, text="Back", command=show_main).pack(pady=10)
# ================= SELECT IMAGE =================
def select_image():
    global image_path
    image_path = filedialog.askopenfilename(filetypes=[("PNG Files", "*.png")])
    label.config(text=image_path)

# ================= LIMIT TEXT =================
def limit_text(event):
    content = text.get("1.0", END)
    if len(content) > 50:
        text.delete("1.0", END)
        text.insert("1.0", content[:50])

# ================= ENCODE SCREEN =================
def show_encode():
    clear()
    root.configure(bg="#2c2c3e")

    Label(root, text="Hide Message", font=("Arial", 14, "bold"),
          bg="#2c2c3e", fg="white").pack(pady=10)

    Button(root, text="Browse Image", command=select_image).pack()
    global label
    label = Label(root, text="No image selected", bg="#2c2c3e", fg="white")
    label.pack()

    global text
    text = Text(root, height=4, width=40)
    text.pack(pady=10)

    text.bind("<KeyRelease>", limit_text)

    Label(root, text="Max 50 characters", bg="#2c2c3e", fg="white").pack()

    Label(root, text="Sender Email", bg="#2c2c3e", fg="white").pack()
    global sender
    sender = Entry(root, width=40)
    sender.pack()

    Label(root, text="App Password", bg="#2c2c3e", fg="white").pack()
    global password
    password = Entry(root, show="*", width=40)
    password.pack()

    Label(root, text="Receiver Email", bg="#2c2c3e", fg="white").pack()
    global receiver
    receiver = Entry(root, width=40)
    receiver.pack()

    Button(root, text="Encode", command=encode, bg="green", fg="white").pack(pady=6)
    Button(root, text="Send Email", command=send_email, bg="purple", fg="white").pack(pady=6)
    Button(root, text="Back", command=show_main).pack(pady=10)

# ================= DECODE SCREEN =================
def show_decode():
    clear()
    root.configure(bg="#2c2c3e")

    Label(root, text="Extract Message", font=("Arial", 14, "bold"),
          bg="#2c2c3e", fg="white").pack(pady=10)

    Button(root, text="Browse Image", command=select_image).pack()
    global label
    label = Label(root, text="No image selected", bg="#2c2c3e", fg="white")
    label.pack()

    global text
    text = Text(root, height=4, width=40)
    text.pack(pady=10)

    Label(root, text="Enter Key", bg="#2c2c3e", fg="white").pack()
    global key_entry
    key_entry = Entry(root, width=40)
    key_entry.pack()

    Button(root, text="Decode", command=decode, bg="blue", fg="white").pack(pady=6)
    Button(root, text="Back", command=show_main).pack(pady=10)

# ================= ENCODE FUNCTION =================
def encode():
    if image_path == "":
        messagebox.showerror("Error", "Select image")
        return

    msg = text.get("1.0", END).strip()

    if len(msg) > 50:
        messagebox.showerror("Error", "Max 50 characters allowed")
        return

    encrypted = f.encrypt(msg.encode()).decode() + "###"

    img = Image.open(image_path)
    data = list(img.getdata())

    binary = ''.join(format(ord(i), '08b') for i in encrypted)

    new_data = []
    index = 0

    for pixel in data:
        r, g, b = pixel

        if index < len(binary):
            r = r & ~1 | int(binary[index]); index += 1
        if index < len(binary):
            g = g & ~1 | int(binary[index]); index += 1
        if index < len(binary):
            b = b & ~1 | int(binary[index]); index += 1

        new_data.append((r, g, b))

    img.putdata(new_data)
    img.save("encoded.png")

    log_activity("Message encoded")

    messagebox.showinfo("Success", f"Encoded!\nKey:\n{key.decode()}")

# ================= DECODE FUNCTION =================
def decode():
    if image_path == "":
        messagebox.showerror("Error", "Select image")
        return

    try:
        user_key = key_entry.get().encode()
        f2 = Fernet(user_key)
    except:
        messagebox.showerror("Error", "Invalid Key")
        return

    img = Image.open(image_path)
    data = list(img.getdata())

    binary = ""
    for pixel in data:
        for value in pixel:
            binary += str(value & 1)

    chars = [binary[i:i+8] for i in range(0, len(binary), 8)]

    msg = ""
    for char in chars:
        letter = chr(int(char, 2))
        if msg.endswith("###"):
            break
        msg += letter

    try:
        decrypted = f2.decrypt(msg[:-3].encode()).decode()
    except:
        messagebox.showerror("Error", "Decryption failed")
        return

    log_activity("Message decoded")

    text.delete("1.0", END)
    text.insert(END, decrypted)

# ================= EMAIL FUNCTION =================
def send_email():
    try:
        msg = EmailMessage()
        msg['Subject'] = "Stego Image"
        msg['From'] = sender.get()
        msg['To'] = receiver.get()

        msg.set_content(f"""Encrypted image attached.

Decryption Key:
{key.decode()}
""")

        with open("encoded.png", "rb") as f_img:
            msg.add_attachment(f_img.read(), maintype="image", subtype="png", filename="encoded.png")

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender.get(), password.get())
            smtp.send_message(msg)

        log_activity("Email sent")

        messagebox.showinfo("Success", "Email sent successfully")

    except Exception as e:
        messagebox.showerror("Error", str(e))

# START
show_main()
root.mainloop()