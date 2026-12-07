saisie = input("Température à convertir : ").strip()

if len(saisie) < 2:
    print("Entrée invalide")
else:
    unite = saisie[-1].upper()
    try:
        valeur = float(saisie[:-1])
    except ValueError:
        print("Valeur numérique invalide ")
    else:
        if unite == "C":
            cible = "Fahrenheit"
            resultat = valeur * 9 / 5 + 32
        elif unite == "F":
            cible = "Celsius"
            resultat = (valeur - 32) * 5 / 9
        else:
            cible = None
            print("Unité invalide")

        if cible is not None:
            affichage = int(resultat) if resultat.is_integer() else round(resultat, 2)
            print(f"La température en {cible} est de {affichage} degrés.")