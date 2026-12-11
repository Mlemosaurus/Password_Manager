import customtkinter as ctk
from core.clipboard import ClipboardManager
from storage.database import DatabaseManager
from ui.entry_dialog import EntryDialog


class VaultFrame(ctk.CTkFrame):

    def __init__(self, master, db: DatabaseManager, clipboard: ClipboardManager, on_logout)->None:
        super().__init__(master)
        self.db = db
        self.clipboard = clipboard
        self._on_logout = on_logout
        self.entries: list[dict] = []
        self._setup_ui()
        self.refresh_entries()

    def _setup_ui(self)->None:
        #Základní rozvržení obrazovky
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        #Horní lišta
        top_bar = ctk.CTkFrame(self)
        top_bar.grid(row =0, column = 0, pady= 10)

        self.search_entry = ctk.CTkEntry(top_bar, placeholder_text= "Hledat službu nebo uživatele...")
        self.search_entry.grid(row = 0, column = 0 , columnspan = 2)
        self.search_entry.bind("<KeyRelease>", lambda event: self._filter_entries())

        self.new_entry_button = ctk.CTkButton(top_bar, text = "+ Nový záznam", command= self._open_add_dialog) #dodelej
        self.new_entry_button.grid(row = 0, column = 2, padx = 10, pady = 20)

        self.lock_button = ctk.CTkButton(top_bar, text = "Zamknout", fg_color = "red", command= self._handle_logout) #dodelej
        self.lock_button.grid(row = 0, column =3 , padx = 10, pady = 20)

        #Scroll frame na záznamy
        self.scroll_frame = ctk.CTkScrollableFrame(self)
        self.scroll_frame.grid(row = 1, column = 0, padx = 10, pady = (10,10), sticky = "news")
        self.scroll_frame.grid_columnconfigure(0, weight=1)

        #Stavový řádek
        self.status_label = ctk.CTkLabel(self, text="Trezor je odemčen", text_color="gray")
        self.status_label.grid(row=2, column = 0, padx = 30, pady =(0, 15), sticky = "ew")

    def refresh_entries(self)->None:
        #Načte záznamy z databáze a obnoví jejich zobrazení
        self.entries = self.db.get_all_entries()
        self._render_entries(self.entries)

    def _render_entries(self, entries_to_show: list[dict])->None:
        #Vykreslí záznamy do scroll framu
        if self.scroll_frame:
            for widget in self.scroll_frame.winfo_children():
                widget.destroy()
                
        if entries_to_show == []:
            self.info_label = ctk.CTkLabel(self.scroll_frame, text = "Trezor odemčen", font=ctk.CTkFont(size=26, weight="bold"))
            self.info_label.grid(row=0, column=0, pady=20)
            return self.info_label

        #Vykreslení
        for i, entry in enumerate(entries_to_show):
            row_frame = ctk.CTkFrame(self.scroll_frame)
            row_frame.grid(row=i, column=0, padx=5, pady=5, sticky="ew")
            self.service_label = ctk.CTkLabel(row_frame, text = entry["service"] )
            self.service_label.grid(row = 0, column = 0, padx = 8, pady = 10, sticky = "w")
            self.username_label = ctk.CTkLabel(row_frame, text = entry["username"])
            self.username_label.grid(row = 0, column = 1, padx = 8, pady = 10, sticky = "w")

            self.copy_button = ctk.CTkButton (row_frame, text= "Kopírovat", command= lambda pwd = entry["password"]: self._copy_password(pwd))
            self.copy_button.grid(row = 0, column = 2, padx = 8, pady = 10, sticky = "w")
            self.update_button = ctk.CTkButton (row_frame, text= "Upravit", command= lambda e =entry: self._open_edit_dialog(e))
            self.update_button.grid(row = 0, column = 3, padx = 8, pady = 10, sticky = "w")
            self.delete_button = ctk.CTkButton (row_frame, text= "Smazat", command= lambda eid=entry["id"]: self._delete_entry(eid))
            self.delete_button.grid(row = 0, column = 4, padx = 8, pady = 10, sticky = "w")


    def _filter_entries(self)->None:
        #Filtruje záznamy podle vyhledávacího pole
        filter = self.search_entry.get().lower()
        filtered = []
        for entry in self.entries:
            if (filter in entry["username"].lower()) or (filter in entry["service"].lower()):
                filtered.append(entry)
        self._render_entries(filtered)

    def _copy_password(self, password: str) -> None:
        #Kopíruje heslo, které se pak samo smaže
        self.clipboard.copy_to_clipboard(password)
        self.status_label.configure(text = "Heslo zkopírováno do schránky (smaže se automaticky)")

    def _delete_entry(self, entry_id: int) -> None:
        #Trvale odstraní záznam z databáze
        self.db.delete_entry(entry_id)
        self.refresh_entries()

    def _handle_logout(self) -> None:
        #Zamče trezor, vymaže klíč a heslo ze schránky
        self.db.key = None
        self.clipboard.clear_now()
        self._on_logout()

    def _open_add_dialog(self):
        #otevře okno pro vytvoření záznamu
        EntryDialog(self, db=self.db, on_save=self.refresh_entries)

    def _open_edit_dialog(self, entry: dict) -> None:
        #Otevře okno pro úpravu záznamu
        EntryDialog(self, db=self.db, on_save=self.refresh_entries, entry=entry)