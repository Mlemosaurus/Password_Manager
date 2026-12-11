import customtkinter as ctk
from storage.database import DatabaseManager
from core.generator import generate_password


class EntryDialog(ctk.CTkToplevel):
    """Modální dialogové okno pro přidání nového nebo úpravu existujícího záznamu."""

    def __init__(self, master, db: DatabaseManager, on_save, entry: dict | None = None) -> None:
        super().__init__(master)
        self.db = db
        self.on_save = on_save  # Callback funkce z VaultFrame (refresh_entries), která překreslí seznam
        self.entry = entry      # Pokud je None -> přidáváme; pokud je dict -> upravujeme existující záznam
        self._password_visible = False

        # Nastavení titulku a velikosti vyskakovacího okna
        self.title("Upravit záznam" if self.entry is not None else "Nový záznam")
        self.geometry("460x540")
        self.resizable(False, False)

        # Modální chování: okno zůstane nad hlavním oknem a zablokuje klikání mimo něj
        self.transient(master)
        self.grab_set()
        self.focus_force()

        self._setup_ui()

        # Pokud upravujeme existující záznam, předvyplníme jeho hodnoty do formuláře
        if self.entry is not None:
            self._fill_existing_data()

    def _setup_ui(self) -> None:
        """Vytvoří a rozmístí všechny ovládací prvky formuláře pomocí grid systému."""
        self.grid_columnconfigure(0, weight=1)

        # 1. Název služby
        ctk.CTkLabel(self, text="Název služby:", anchor="w").grid(
            row=0, column=0, padx=25, pady=(20, 2), sticky="ew"
        )
        self.service_entry = ctk.CTkEntry(self, placeholder_text="Např. Google, GitHub, Seznam...")
        self.service_entry.grid(row=1, column=0, padx=25, pady=(0, 10), sticky="ew")

        # 2. Uživatelské jméno / e-mail
        ctk.CTkLabel(self, text="Uživatelské jméno / E-mail:", anchor="w").grid(
            row=2, column=0, padx=25, pady=(5, 2), sticky="ew"
        )
        self.username_entry = ctk.CTkEntry(self, placeholder_text="Např. jan.novak@email.cz")
        self.username_entry.grid(row=3, column=0, padx=25, pady=(0, 10), sticky="ew")

        # 3. Heslo + tlačítka Zobrazit a Generovat v jednom řádku
        ctk.CTkLabel(self, text="Heslo:", anchor="w").grid(
            row=4, column=0, padx=25, pady=(5, 2), sticky="ew"
        )
        pwd_frame = ctk.CTkFrame(self, fg_color="transparent")
        pwd_frame.grid(row=5, column=0, padx=25, pady=(0, 8), sticky="ew")
        pwd_frame.grid_columnconfigure(0, weight=1)  # Vstupní pole zabere veškeré volné místo

        self.password_entry = ctk.CTkEntry(pwd_frame, show="*", placeholder_text="Zadejte nebo vygenerujte heslo")
        self.password_entry.grid(row=0, column=0, padx=(0, 6), sticky="ew")

        self.toggle_btn = ctk.CTkButton(
            pwd_frame, text="Zobrazit", width=75, command=self._toggle_password_visibility
        )
        self.toggle_btn.grid(row=0, column=1, padx=(0, 6))

        self.generate_btn = ctk.CTkButton(
            pwd_frame, text="Generovat", width=85, command=self._generate_new_password
        )
        self.generate_btn.grid(row=0, column=2)

        # 4. Nastavení generátoru (délka hesla a volba speciálních znaků)
        gen_frame = ctk.CTkFrame(self)
        gen_frame.grid(row=6, column=0, padx=25, pady=(2, 10), sticky="ew")
        gen_frame.grid_columnconfigure(1, weight=1)

        self.length_label = ctk.CTkLabel(gen_frame, text="Délka: 16")
        self.length_label.grid(row=0, column=0, padx=10, pady=8)

        self.length_slider = ctk.CTkSlider(
            gen_frame, from_=8, to=32, number_of_steps=24, command=self._on_slider_change
        )
        self.length_slider.set(16)
        self.length_slider.grid(row=0, column=1, padx=10, pady=8, sticky="ew")

        self.symbols_checkbox = ctk.CTkCheckBox(gen_frame, text="Symboly (!@#)")
        self.symbols_checkbox.select()  # Ve výchozím stavu zapnuto
        self.symbols_checkbox.grid(row=0, column=2, padx=10, pady=8)

        # 5. Poznámky (víceřádkové textové pole)
        ctk.CTkLabel(self, text="Poznámky (volitelné):", anchor="w").grid(
            row=7, column=0, padx=25, pady=(5, 2), sticky="ew"
        )
        self.notes_textbox = ctk.CTkTextbox(self, height=90)
        self.notes_textbox.grid(row=8, column=0, padx=25, pady=(0, 10), sticky="ew")

        # 6. Chybová hláška při neúplném vyplnění
        self.status_label = ctk.CTkLabel(self, text="", text_color="red")
        self.status_label.grid(row=9, column=0, padx=25, pady=(0, 5))

        # 7. Spodní tlačítka Uložit a Zrušit
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=10, column=0, padx=25, pady=(5, 20), sticky="ew")
        btn_frame.grid_columnconfigure((0, 1), weight=1)

        save_btn = ctk.CTkButton(btn_frame, text="Uložit", command=self._handle_save)
        save_btn.grid(row=0, column=0, padx=(0, 8), sticky="ew")

        cancel_btn = ctk.CTkButton(
            btn_frame, text="Zrušit", fg_color="gray40", hover_color="gray30", command=self.destroy
        )
        cancel_btn.grid(row=0, column=1, padx=(8, 0), sticky="ew")

    def _on_slider_change(self, value: float) -> None:
        """Aktualizuje textový popisek délky při pohybu posuvníkem."""
        self.length_label.configure(text=f"Délka: {int(value)}")

    def _toggle_password_visibility(self) -> None:
        """Přepíná maskování hesla hvězdičkami a odkrytým textem."""
        self._password_visible = not self._password_visible
        if self._password_visible:
            self.password_entry.configure(show="")
            self.toggle_btn.configure(text="Skrýt")
        else:
            self.password_entry.configure(show="*")
            self.toggle_btn.configure(text="Zobrazit")

    def _generate_new_password(self) -> None:
        """Vygeneruje nové bezpečné heslo pomocí modulu core.generator a vloží ho do pole."""
        length = int(self.length_slider.get())
        use_symbols = bool(self.symbols_checkbox.get())

        new_pwd = generate_password(length=length, use_symbols=use_symbols)
        self.password_entry.delete(0, "end")
        self.password_entry.insert(0, new_pwd)

        # Po vygenerování heslo rovnou odkryjeme, aby ho uživatel viděl
        if not self._password_visible:
            self._toggle_password_visibility()

    def _fill_existing_data(self) -> None:
        """Předvyplní formulář daty existujícího záznamu při jeho úpravě."""
        assert self.entry is not None
        self.service_entry.insert(0, self.entry["service"])
        self.username_entry.insert(0, self.entry["username"])
        self.password_entry.insert(0, self.entry["password"])
        if self.entry.get("notes"):
            self.notes_textbox.insert("1.0", self.entry["notes"])

    def _handle_save(self) -> None:
        """Zvaliduje vstupy, uloží záznam do databáze a zavře dialog."""
        service = self.service_entry.get().strip()
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        notes = self.notes_textbox.get("1.0", "end").strip()

        if not service or not username or not password:
            self.status_label.configure(text="Vyplňte službu, uživatelské jméno i heslo!")
            return

        if self.entry is None:
            # Přidání nového záznamu do SQLite databáze
            self.db.add_entry(service, username, password, notes)
        else:
            # Aktualizace existujícího záznamu podle jeho ID
            self.db.update_entry(self.entry["id"], service, username, password, notes)

        self.on_save()   # Zavolá refresh_entries() v hlavním okně trezoru
        self.destroy()   # Zavře a uvolní dialogové okno