import tkinter as tk
from interfata import AplicatieBancara


def main() -> None:
    root = tk.Tk()
    AplicatieBancara(root)
    root.mainloop()


if __name__ == "__main__":
    main()