import argparse
import os
import random
from datetime import datetime
from pathlib import Path


WORDS = [
    "robot", "rohlík", "planeta", "želva", "klávesnice", "mrak",
    "vesmír", "kompas", "palačinka", "duha", "klobouk", "raketa",
    "knihovna", "ježek", "notebook", "bublina", "ostrov", "sendvič",
    "hodiny", "kaktus", "tramvaj", "drak", "hvězda", "ponožka",
]
ADJECTIVES = [
    "záhadný", "modrý", "veselý", "létající", "ospalý", "digitální",
    "chlupatý", "neviditelný", "rychlý", "podezřelý", "vesmírný",
]
PLACES = [
    "na Měsíci", "v knihovně", "u zastávky", "pod stolem",
    "na zahradě", "v jiné dimenzi", "za rohem", "v lednici",
]
COLORS = ["modrá", "zelená", "fialová", "oranžová", "stříbrná", "tyrkysová"]
STATUSES = ["v pohodě", "na cestě", "trochu zmatený", "připravený", "offline"]


def random_line():
    line_type = random.randrange(4)
    if line_type == 0:
        words = random.sample(WORDS, k=random.randint(5, 10))
        return f"{' '.join(words).capitalize()}{random.choice(['.', '!', '...'])}"
    if line_type == 1:
        thing = random.choice(WORDS)
        adjective = random.choice(ADJECTIVES)
        place = random.choice(PLACES)
        return f"{adjective.capitalize()} {thing} se objevil {place} a hledal číslo {random.randint(10, 9999)}."
    if line_type == 2:
        return (
            f"Záznam #{random.randint(100, 9999)} | "
            f"barva: {random.choice(COLORS)} | "
            f"objekt: {random.choice(WORDS)} | "
            f"stav: {random.choice(STATUSES)}"
        )

    moment = datetime.now().strftime("%H:%M:%S")
    return f"[{moment}] INFO: {random.choice(WORDS)} {random.choice(ADJECTIVES)} čeká {random.choice(PLACES)}."


def positive_integer(value):
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("Zadej celé číslo.") from error
    if number < 1:
        raise argparse.ArgumentTypeError("Počet řádků musí být alespoň 1.")
    return number


def main():
    parser = argparse.ArgumentParser(description="Přidá náhodný text do souboru text.txt.")
    parser.add_argument(
        "--lines",
        type=positive_integer,
        default=30,
        help="počet náhodných řádků (výchozí: 30)",
    )
    args = parser.parse_args()

    default_path = Path(__file__).with_name("text.txt")
    output_path = Path(os.environ.get("POZNAMKOVY_EDITOR_TEXT_PATH", default_path))
    with output_path.open("a", encoding="utf-8", newline="\n") as output_file:
        if output_path.stat().st_size:
            output_file.write("\n")
        for _ in range(args.lines):
            output_file.write(random_line() + "\n")

    print(f"Přidáno {args.lines} řádků do {output_path}")


if __name__ == "__main__":
    main()
