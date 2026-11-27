import time, pyperclip
from core.clipboard import ClipboardManager
from core.generator import generate_password

def run_tests():
    print("Testování generátoru hesel a mazání systémové schránky")

    #Testování generátoru hesel
    password = generate_password() 
    print(f"Helso: {password}, všechna kritéria")
    assert len(password)==16

    #Pouze čísla
    password = generate_password(length=10, use_lowercase=False, use_uppercase=False, use_symbols=False)
    print(f"Heslo {password}, pouze čísla {password.isdigit()}")

    #Nevybrané žádné kritérium
    try:
        password = generate_password(use_lowercase=False, use_uppercase=False,use_digits=False, use_symbols=False)
    except ValueError as e:
        print(f"Nastala chyba: {e}")

    #Testování Clipboardu

    #Kopírování hesla a automatické mazání
    clip = ClipboardManager(clear_delay=3)
    clip.copy_to_clipboard("TajneHeslo789")
    if pyperclip.paste() == "TajneHeslo789":
        print("Heslo se zkopírovalo")
    else:
        print("Nastala chyba, heslo se nezkopírovalo")
    time.sleep(4)

    if pyperclip.paste() == "":
        print("Heslo se vymazalo")
    else:
        print("Nastala chyba, heslo se nevymyzalo")

    #Přepisování hesla
    clip.copy_to_clipboard("BankovniHeslo")
    time.sleep(1)
    pyperclip.copy("PoznamkovyText")
    time.sleep(3)
    if pyperclip.paste() == "PoznamkovyText":
        print("Heslo zůstalo zkopírované")
    else:
        print("Nastala chyba, heslo bylo smazáno")

    #Okamžité mazání
    clip.copy_to_clipboard("DalsiHeslo")
    clip.clear_now()
    if pyperclip.paste() == "":
        print("Heslo se úspěšně smazalo")
    else:
        print("Nastala chyba, heslo se nesmazalo")


if __name__ == "__main__":
    run_tests()