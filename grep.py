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

    invers = False
    if "-not" in argumente:
        invers = True
        argumente.remove("-not")

    numara = False
    if "-count" in argumente:
        numara = True
        argumente.remove("-count")

    # alternativa cu un dictionar, ca sa nu tot copiez acelasi if:
    # optiuni = {"-ignoreCase": False, "-not": False, "-count": False}
    # for opt in optiuni:
    #     if opt in argumente:
    #         optiuni[opt] = True
    #         argumente.remove(opt)

    # trb sa ramana minim regex + cale
    if len(argumente) < 2:
        print("Utilizare: python grep.py \"regex\" fisier_sau_folder [-ignoreCase] [-not] [-count]")
        sys.exit(1)

    pattern = argumente[0]
    cale = argumente[1]
    return pattern, cale, ignore_case, invers, numara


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


def cauta_in_fisier(regex, cale, invers, numara):
    gasite = 0
    try:
        with open(cale, "r", encoding="utf-8") as f:
            nr_linie = 0
            for linie in f:
                nr_linie += 1
                linie = linie.rstrip("\n")

                potrivire = regex.search(linie) is not None
                if invers:
                    potrivire = not potrivire
                # varianta scurta: potrivire = (regex.search(linie) is not None) != invers

                # GRESIT - asa -not nu mai merge, search da None sau Match, nu True/False
                # if regex.search(linie) == invers:

                if potrivire:
                    gasite += 1
                    if not numara:
                        # print(cale + ":" + str(nr_linie) + ": " + linie)
                        print(f"{cale}:{nr_linie}: {linie}")
    except UnicodeDecodeError:
        return -1
    except PermissionError:
        return -2

    # la -count afisam doar cate linii sunt, nu liniile
    # (abia aici, dupa ce am citit tot fisierul, ca sa nu afisam ceva la fisierele binare)
    if numara:
        print(f"{cale}: {gasite}")

    return gasite


def cauta_in_folder(regex, folder, invers, numara):
    total = 0
    for radacina, subfoldere, fisiere in os.walk(folder):
        for nume in fisiere:
            # cale = radacina + "\\" + nume
            cale = os.path.join(radacina, nume)
            rez = cauta_in_fisier(regex, cale, invers, numara)
            if rez > 0:
                total += rez

    # for nume in os.listdir(folder):
    #     cale = os.path.join(folder, nume)
    #     if os.path.isfile(cale):
    #         total += cauta_in_fisier(regex, cale, invers, numara)

    return total


def main():
    pattern, cale, ignore_case, invers, numara = citeste_argumente()
    regex = compileaza_regex(pattern, ignore_case)

    if not os.path.exists(cale):
        print("Eroare: fisierul sau folderul", cale, "nu exista")
        sys.exit(3)

    if os.path.isfile(cale):
        nr = cauta_in_fisier(regex, cale, invers, numara)
        if nr == -1:
            print("Eroare: fisierul", cale, "nu pare sa fie fisier text")
            sys.exit(4)
        if nr == -2:
            print("Eroare: nu am drept de citire pe", cale)
            sys.exit(5)
    else:
        nr = cauta_in_folder(regex, cale, invers, numara)

    # la -count se vede deja 0 langa fiecare fisier, nu mai scriem mesajul
    if nr == 0 and not numara:
        print("Nu s-a gasit nicio linie.")


if __name__ == "__main__":
    main()
