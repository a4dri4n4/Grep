# Grep
Melnițchi Adriana 3B1

## grep.py

O versiune simplă a comenzii `grep`: caută o expresie regulată (regex) în unul sau mai multe fișiere
și foldere (recursiv, inclusiv în subfoldere) și afișează liniile găsite, cu numele fișierului și
numărul liniei.

Merge cu Python 3.9 sau mai nou. Nu are nevoie de biblioteci instalate separat. Folosește doar module
din biblioteca standard (`sys`, `re`, `os`, `argparse`, `logging`, `time`).

## Utilizare

```
python grep.py "regex" cale1 [cale2 ...] [-ignoreCase] [-not] [-count]
```

| Argument | Ce face |
|---|---|
| `regex` | expresia regulată căutată |
| `cale1 cale2 ...` | unul sau mai multe fișiere / foldere; folderele sunt parcurse recursiv |
| `-ignoreCase` | nu ține cont de litere mari și mici |
| `-not` | afișează liniile care **nu** se potrivesc |
| `-count` | afișează doar câte linii se potrivesc în fiecare fișier |
| `-h` | afișează ajutorul |

Opțiunile pot fi puse în orice ordine și pot fi combinate.

## Exemple

Căutare simplă într-un fișier:
```
> python grep.py "mere" test.txt
test.txt:1: Ana are mere.
test.txt:2: Ion are pere si mere.
```

Regex: un număr de 10 cifre:
```
> python grep.py "[0-9]{10}" test.txt
test.txt:5: numar de telefon: 0722123456
```

Recursiv într-un folder, fără să conteze literele mari/mici:
```
> python grep.py "test" test_folder -ignoreCase
test_folder\a.txt:1: Primul TEST din folder
test_folder\a.txt:3: un test mic
test_folder\sub\b.txt:1: Test in subfolder
test_folder\sub\adanc\c.txt:2: test foarte adanc
```

Liniile care NU conțin tiparul:
```
> python grep.py "mere" test.txt -not
test.txt:3: python e un limbaj de programare
...
```

Câte linii se potrivesc în fiecare fișier, din mai multe căi deodată:
```
> python grep.py "test" test.txt test_folder -ignoreCase -count
test.txt: 2
test_folder\a.txt: 2
test_folder\sub\b.txt: 1
test_folder\sub\adanc\c.txt: 1
```

Toate opțiunile combinate:
```
> python grep.py "test" test_folder -ignoreCase -count -not
test_folder\a.txt: 1
test_folder\sub\b.txt: 1
test_folder\sub\adanc\c.txt: 1
```

## Afișare

În terminal, numele fișierului apare mov, numărul liniei verde, iar textul găsit roșu. Dacă rezultatul
e trimis într-un fișier (`python grep.py "mere" test.txt > rezultat.txt`), culorile sunt dezactivate
automat.

## Erori

- Fișierele care nu sunt text (poze, `.exe` etc.) găsite într-un folder sunt sărite automat.
- Dacă o cale nu există sau nu poate fi citită, se afișează o eroare și se continuă cu celelalte căi.

| Cod de ieșire | Când |
|---|---|
| 0 | totul a mers bine (cu sau fără rezultate) |
| 1 | cel puțin o cale nu există sau nu a putut fi citită |
| 2 | argumente greșite sau lipsă (dat de `argparse`) |
| 3 | expresia regulată nu e validă |

Dacă regexul începe cu `-`, se pune `--` înaintea lui, ca să nu fie luat drept opțiune:
`python grep.py -- "-abc" test.txt`.

## Log

Fiecare rulare este notată în `grep.log`. Comanda, erorile, fișierele sărite și
statistici de performanță (durata, câte fișiere și linii au fost citite, câte linii s-au găsit).

```
2026-12-15 23:43:38,742 INFO pornit: test test.txt test_folder -ignoreCase
2026-12-15 23:43:38,743 INFO sarit (nu e fisier text): test_folder\poza.png
2026-12-15 23:43:38,743 INFO gata in 0.0017 s: 4 fisiere citite, 1 sarite, 15 linii citite, 6 linii gasite
```

## Fișiere de test

- `test.txt`: un fișier mic cu diverse linii (mere, numere, email etc.)
- `test_folder/`: un folder cu subfoldere (`sub/`, `sub/adanc/`) și o „poză” (`poza.png`) care nu e fișier text
