def lire_nombre(invite):
    valeur = input(invite)
    try:
        return int(valeur)
    except ValueError:
        return float(valeur)

a = lire_nombre("1er nombre : ")
b = lire_nombre("2nd nombre : ")
c = lire_nombre("3eme nombre : ")

mediane = sorted([a, b, c])[1]

print("Médiane des trois nombres :")
print(mediane)