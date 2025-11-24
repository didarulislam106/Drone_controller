from gui_controller import TelloController
import tkinter as tk

def main():
    root = tk.Tk()
    
    # Center window on screen
    window_width = 1200
    window_height = 700
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    
    app = TelloController(root)
    root.mainloop()

if __name__ == "__main__":
    main()