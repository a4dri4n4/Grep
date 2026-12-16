import sys
import re
import os
import argparse
import logging
import time


ROSU = "\033[1;31m"
VERDE = "\033[32m"
MOV = "\033[35m"
NORMAL = "\033[0m"

if not sys.stdout.isatty():
    ROSU = VERDE = MOV = NORMAL = ""

FISIER_LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "grep.log")
logging.basicConfig(filename=FISIER_LOG, level=logging.INFO, encoding="utf-8", format="%(asctime)s %(levelname)s %(message)s")

statistici = {"fisiere": 0, "sarite": 0, "linii": 0, "gasite": 0}


def citeste_argumente():
    parser = argparse.ArgumentParser(
        description="Cauta o expresie regulata in fisiere si foldere (recursiv).",
        epilog="exemple:\n"
               "  python grep.py \"mere\" test.txt\n"
               "  python grep.py \"test\" test_folder -ignoreCase\n"
               "  python grep.py \"test\" test.txt test_folder -count -not",
        formatter_class=argparse.RawDescriptionHelpFormatter)

    parser.add_argument("pattern", help="expresia regulata cautata")
    parser.add_argument("cai", nargs="+", help="unul sau mai multe fisiere / foldere")
    parser.add_argument("-ignoreCase", action="store_true", help="nu tine cont de litere mari/mici")
    parser.add_argument("-not", action="store_true", dest="invers", help="afiseaza liniile care NU se potrivesc")
    parser.add_argument("-count", action="store_true", help="afiseaza doar cate linii se potrivesc in fiecare fisier")

    args = parser.parse_args()

    # ignore_case = False
    # if "-ignoreCase" in argumente:
    #     ignore_case = True
    #     argumente.remove("-ignoreCase")

    # # if sys.argv[-1] == "-ignoreCase":
    # #     ignore_case = True

    # invers = False
    # if "-not" in argumente:
    #     invers = True
    #     argumente.remove("-not")

    # numara = False
    # if "-count" in argumente:
    #     numara = True
    #     argumente.remove("-count")

    return args.pattern, args.cai, args.ignoreCase, args.invers, args.count


def compileaza_regex(pattern, ignore_case):
    try:
        if ignore_case:
            r = re.compile(pattern, re.IGNORECASE)
        else:
            r = re.compile(pattern)
    except re.error as e:
        print(f"{ROSU}Eroare:{NORMAL} expresia regulata nu e valida -> {e}")
        logging.error(f"regex invalid '{pattern}': {e}")
        sys.exit(3)
    return r


def coloreaza(potrivire):
    return ROSU + potrivire.group(0) + NORMAL


def cauta_in_fisier(regex, cale, invers, numara):
    gasite = 0
    citite = 0
    try:
        with open(cale, "r", encoding="utf-8") as f:
            nr_linie = 0
            for linie in f:
                nr_linie += 1
                linie = linie.rstrip("\n")

                potrivire = regex.search(linie) is not None
                if invers:
                    potrivire = not potrivire

                if potrivire:
                    gasite += 1
                    if not numara:
                        linie_colorata = regex.sub(coloreaza, linie)
                        print(f"{MOV}{cale}{NORMAL}:{VERDE}{nr_linie}{NORMAL}: {linie_colorata}")
                        # print(f"{cale}:{nr_linie}: {linie}")
            citite = nr_linie
    except UnicodeDecodeError:
        return -1
    except PermissionError:
        return -2

    statistici["fisiere"] += 1
    statistici["linii"] += citite
    statistici["gasite"] += gasite

    if numara:
        print(f"{MOV}{cale}{NORMAL}: {VERDE}{gasite}{NORMAL}")

    return gasite


def cauta_in_folder(regex, folder, invers, numara):
    total = 0
    for radacina, subfoldere, fisiere in os.walk(folder):
        for nume in fisiere:
            cale = os.path.join(radacina, nume)
            rez = cauta_in_fisier(regex, cale, invers, numara)
            if rez > 0:
                total += rez
            elif rez < 0:
                statistici["sarite"] += 1
                if rez == -1:
                    logging.info(f"sarit (nu e fisier text): {cale}")
                else:
                    logging.warning(f"sarit (fara drept de citire): {cale}")
    return total


def cauta_in_cale(regex, cale, invers, numara):
    if not os.path.exists(cale):
        print(f"{ROSU}Eroare:{NORMAL} fisierul sau folderul {cale} nu exista")
        logging.error(f"nu exista: {cale}")
        return 0, True

    if os.path.isdir(cale):
        return cauta_in_folder(regex, cale, invers, numara), False

    nr = cauta_in_fisier(regex, cale, invers, numara)
    if nr == -1:
        print(f"{ROSU}Eroare:{NORMAL} fisierul {cale} nu pare sa fie fisier text")
        logging.error(f"nu e fisier text: {cale}")
        statistici["sarite"] += 1
        return 0, True
    if nr == -2:
        print(f"{ROSU}Eroare:{NORMAL} nu am drept de citire pe {cale}")
        logging.error(f"fara drept de citire: {cale}")
        statistici["sarite"] += 1
        return 0, True
    return nr, False


def main():
    pattern, cai, ignore_case, invers, numara = citeste_argumente()
    regex = compileaza_regex(pattern, ignore_case)

    logging.info(f"pornit: {' '.join(sys.argv[1:])}")
    start = time.perf_counter()

    total = 0
    au_fost_erori = False
    for cale in cai:
        nr, eroare = cauta_in_cale(regex, cale, invers, numara)
        total += nr
        if eroare:
            au_fost_erori = True

    durata = time.perf_counter() - start

    if total == 0 and not numara:
        print("Nu s-a gasit nicio linie.")

    logging.info(f"gata in {durata:.4f} s: {statistici['fisiere']} fisiere citite, "
                 f"{statistici['sarite']} sarite, {statistici['linii']} linii citite, "
                 f"{statistici['gasite']} linii gasite")

    if au_fost_erori:
        sys.exit(1)


if __name__ == "__main__":
    main()
