import customtkinter as ctk
from storage.database import DatabaseManager
from ui.login_frame import LoginFrame
from core.clipboard import ClipboardManager
from ui.vault_frame import VaultFrame
from pathlib import Path

class PasswordManagerApp(ctk.CTk):

    def __init__(self)->None:
        super().__init__()
        self.title("Správce hesel")
        self.geometry("800x600")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        #Nastavení cesty, aby to databázi vytvářelo v kořenové složce
        base_dir = Path(__file__).resolve().parent
        db_path = str(base_dir / "vault.db")
        self.db = DatabaseManager(db_path)

        
        self.clipboard = ClipboardManager()
        self.current_frame: ctk.CTkFrame | None = None
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
        self.show_login()

        
        


    def show_login(self)->None:

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        #Smaže aktuální obrazovku a nastaví aktuální jako přihlašovací
        if self.current_frame is not None:
            self.current_frame.destroy()

        self.current_frame =  LoginFrame(self, db=self.db, on_login_success=self.show_vault)
        self.current_frame.grid(row = 0, column = 0, padx = 0, pady = (0,0), sticky = "news")

    def show_vault(self)->None:

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        #Smaže aktuální obrazovku a nastaví aktuální jako trezor (zatím placeholder)
        if self.current_frame is not None:
            self.current_frame.destroy()

        self.current_frame = VaultFrame(self, db=self.db, clipboard=self.clipboard, on_logout=self.show_login)
        self.current_frame.grid(row=0, column=0, sticky="news")


    def _on_closing(self) -> None:
        self.clipboard.clear_now()
        self.destroy()


if __name__ == "__main__":
    app = PasswordManagerApp()
    app.mainloop()