chaine = input("Saisir une chaîne : ")

lettres = sum(1 for c in chaine if c.isalpha())
chiffres = sum(1 for c in chaine if c.isdigit())

print(f"Lettres {lettres}")
print(f"Chiffres {chiffres}")