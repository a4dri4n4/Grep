import sys
import re
import os


def citeste_argumente():
    argumente = sys.argv[1:]

    ignore_case = False
    if "-ignoreCase" in argumente:
        ignore_case = True
        argumente.remove("-ignoreCase")

    # if sys.argv[-1] == "-ignoreCase":
    #     ignore_case = True

    # trb sa ramana minim regex + cale
    if len(argumente) < 2:
        print("Utilizare: python grep.py \"regex\" fisier_sau_folder [-ignoreCase]")
        sys.exit(1)

    pattern = argumente[0]
    cale = argumente[1]
    return pattern, cale, ignore_case


def compileaza_regex(pattern, ignore_case):
    try:
        if ignore_case:
            r = re.compile(pattern, re.IGNORECASE)
        else:
            r = re.compile(pattern)
    except re.error as e:
        print("Eroare: expresia regulata nu e valida ->", e)
        sys.exit(2)
    return r


def cauta_in_fisier(regex, cale):
    gasite = 0
    try:
        with open(cale, "r", encoding="utf-8") as f:
            nr_linie = 0
            for linie in f:
                nr_linie += 1
                linie = linie.rstrip("\n")
                if regex.search(linie):
                    # print(cale + ":" + str(nr_linie) + ": " + linie)
                    print(f"{cale}:{nr_linie}: {linie}")
                    gasite += 1
    except UnicodeDecodeError:
        return -1
    except PermissionError:
        return -2

    return gasite


def cauta_in_folder(regex, folder):
    total = 0
    for radacina, subfoldere, fisiere in os.walk(folder):
        for nume in fisiere:
            # cale = radacina + "\\" + nume
            cale = os.path.join(radacina, nume)
            rez = cauta_in_fisier(regex, cale)
            if rez > 0:
                total += rez
    
    # for nume in os.listdir(folder):
    #     cale = os.path.join(folder, nume)
    #     if os.path.isfile(cale):
    #         total += cauta_in_fisier(regex, cale)

    return total


def main():
    pattern, cale, ignore_case = citeste_argumente()
    regex = compileaza_regex(pattern, ignore_case)

    if not os.path.exists(cale):
        print("Eroare: fisierul sau folderul", cale, "nu exista")
        sys.exit(3)

    if os.path.isfile(cale):
        nr = cauta_in_fisier(regex, cale)
        if nr == -1:
            print("Eroare: fisierul", cale, "nu pare sa fie fisier text")
            sys.exit(4)
        if nr == -2:
            print("Eroare: nu am drept de citire pe", cale)
            sys.exit(5)
    else:
        nr = cauta_in_folder(regex, cale)

    if nr == 0:
        print("Nu s-a gasit nicio linie.")


if __name__ == "__main__":
    main()