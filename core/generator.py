import secrets, string

def generate_password(length:int = 16, use_lowercase: bool = True, use_uppercase: bool = True, use_digits: bool = True, use_symbols:bool = True)->str: #základní hodnoty
    alphapet = ""
    password_chart = []

    if use_lowercase:        #do znaků se uloží jednotlivé sady znaků a rovnou se dají do finálního hesla
        alphapet += string.ascii_lowercase
        password_chart.append(secrets.choice(string.ascii_lowercase))
    if use_uppercase:
        alphapet += string.ascii_uppercase
        password_chart.append(secrets.choice(string.ascii_uppercase))
    if use_digits:
        alphapet += string.digits
        password_chart.append(secrets.choice(string.digits))
    if use_symbols:
        alphapet += string.punctuation
        password_chart.append(secrets.choice(string.punctuation))
    if password_chart == []:
        raise ValueError("Musí být vybrána alespoň jedna sada znaků.")
    
    if length < len(password_chart):
        raise ValueError("Délka hesla je příliš krátká pro zvolená kritéria.")

    remains = length - len(password_chart)

    for _ in range(remains):        #doplníme heslo na požadovanou délku
        password_chart.append(secrets.choice(alphapet))  

    secrets.SystemRandom().shuffle(password_chart)   #zamícháme heslo

    return "".join(password_chart)