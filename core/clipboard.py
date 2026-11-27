import threading, pyperclip


class ClipboardManager:

    def __init__(self, clear_delay:int = 20,)->None:
      self.clear_delay = clear_delay
      self._timer: threading.Timer | None = None

    def copy_to_clipboard(self, text:str)->None:  
        
        if (self._timer is not None):  #resetování timeru
            self._timer.cancel()
        pyperclip.copy(text)
        self._timer = threading.Timer(self.clear_delay,self._clear_if_matches,args=[text])  #za určitý čas zavolá funkci s argumentem
        self._timer.daemon = True  #když vypnu program, tak se ukončí
        self._timer.start()

    def _clear_if_matches(self, expected_text:str)->None:
        try: #schránka může být blokovaná jinou aplikací
            if expected_text == pyperclip.paste():   
                pyperclip.copy("")
        except Exception:
            pass

    def clear_now(self)->None:
        if self._timer is not None: #vyčistí a nastaví timer na None
            self._timer.cancel()
            self._timer = None
    
        pyperclip.copy("")