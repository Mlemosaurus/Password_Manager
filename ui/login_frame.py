import customtkinter as ctk
import threading
from storage.database import DatabaseManager

class LoginFrame(ctk.CTkFrame):

    def __init__(self, master, db: DatabaseManager, on_login_success)->None:
        super().__init__(master)
        self.db = db
        self.on_login_success = on_login_success
        self.is_initialized = self.db.is_vault_initialized()
        self._setup_ui()


    def _setup_ui(self)->None:

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        #Container na všechny widgety
        container = ctk.CTkFrame(self, corner_radius=12)
        container.grid(row = 0, column = 0, padx = 10, pady= 20)

        # Nadpis (row 0)
        title_text = "Odemknout trezor" if self.is_initialized else "Vytvořit nový trezor"
        title_label = ctk.CTkLabel(container, text = title_text, font=ctk.CTkFont(size=22, weight="bold"))
        title_label.grid(row = 0, column = 0, padx = 30, pady = (25, 15))

        #Heslo (row 1)
        self.password_entry = ctk.CTkEntry(container, width= 260, show = "*", placeholder_text= "Hlavní heslo")
        self.password_entry.grid(row = 1, column = 0, padx = 30, pady = 8, sticky = "ew")
        self.password_entry.bind("<Return>", lambda event: self._handle_submit())

        #Potvrzení hesla při prvním vytváření
        if not self.is_initialized:
            self.confirm_entry = ctk.CTkEntry(container, width=260, show = "*", placeholder_text= "Potvrďte heslo")
            self.confirm_entry.grid(row = 2, column = 0, padx = 30, pady = 8, sticky = "ew")
            self.confirm_entry.bind("<Return>", lambda event: self._handle_submit())

        #Button
        if not self.is_initialized:
            self.action_button = ctk.CTkButton(container, text= "Vytvořit trezor", command=self._handle_submit)
        else:
            self.action_button = ctk.CTkButton(container, text= "Odemknout trezor", command=self._handle_submit)
        self.action_button.grid(row=3, column = 0, padx = 30, pady =(0, 15), sticky = "ew")

        #Label na zprávy
        self.status_label = ctk.CTkLabel (container, text="")
        self.status_label.grid(row=4, column = 0, padx = 30, pady =(0, 15), sticky = "ew")

    def _handle_submit(self)->None:

        
        #Kontrola shody hesel při vytváření trezoru
        if not self.is_initialized:

            #Kontrola slabého hesla
            if len(self.password_entry.get().strip()) < 8:
                return self.status_label.configure(text = "Slabé heslo", text_color="red")

            if self.password_entry.get().strip() != self.confirm_entry.get().strip():
                return self.status_label.configure(text = "Hesla se neshodují", text_color="red")

        #Kontrola hesla
        self.action_button.configure(state="disabled")
        self.status_label.configure(text = "Ověřuji heslo ...", text_color = "gray")
        threading.Thread(target=self._process_auth, args=(self.password_entry.get().strip(),), daemon= True).start()


    def _process_auth(self, password: str)->None:

        #Odemykání / vytváření trezoru
        if self.is_initialized:
            success = self.db.unlock_vault(password)
        else:
            self.db.create_vault(password)
            success = True
        
        self.after(0, lambda: self._on_auth_finished(success))

    
    def _on_auth_finished(self, success: bool)->None:

        #Nastavení tlačítka zpátky
        self.action_button.configure(state = "normal")

        #Kontrola správnosti hesla
        if success == True:
            self.on_login_success()
        else:
            self.status_label.configure(text = "Nesprávné heslo", text_color="red")