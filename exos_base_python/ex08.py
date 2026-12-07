def tous_differents(nombres):
    """Renvoie True si tous les nombres de la liste sont distincts."""
    return len(nombres) == len(set(nombres))


if __name__ == "__main__":
    print(tous_differents([1, 5, 7, 9]))
    print(tous_differents([2, 4, 5, 5, 7, 9]))