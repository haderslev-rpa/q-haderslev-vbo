"""Enkelt, interaktivt teststop for processer. Ingen state-haandtering.
Der kommer et break, hvor man så skal tage stilling til hvad der skal ske. 
Hvis man vælger at indlæse testdata, så flettes de ind i item.data['box'].
"""

import json
import re
from pathlib import Path


def _merge(target: dict, changes: dict) -> None:
    for key, value in changes.items():
        if isinstance(value, dict) and isinstance(target.get(key), dict):
            _merge(target[key], value)
        else:
            target[key] = value


async def test_stop(name: str, item, *, test: bool = False,
                    test_dir: str | Path = "tests_local") -> bool:
    """True = fortsaet handlingen; False = spring den over.

    Ved valg 2 flettes <test_dir>/<name>.json ind i item.data['box'].
    Ingen states eller ATS-opdateringer foretages her.
    """
    if not test:
        return True
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", name):
        raise ValueError(f"Ugyldigt teststop-navn: {name!r}")
    path = Path(test_dir) / f"{name}.json"
    while True:
        print(f"\nTESTSTOP: {name}\n1. Fortsaet normalt\n2. Indlaes testdata og fortsaet\n3. Spring handlingen over")
        choice = input("Vaelg [1/2/3]: ").strip()
        if choice == "1":
            return True
        if choice == "3":
            return False
        if choice == "2":
            if not path.is_file():
                raise FileNotFoundError(f"Testfil mangler: {path.resolve()}")
            with path.open(encoding="utf-8") as stream:
                changes = json.load(stream)
            if not isinstance(changes, dict):
                raise ValueError("Testfilen skal indeholde et JSON-objekt med box-felter")
            box = item.data.setdefault("box", {})
            if not isinstance(box, dict):
                raise TypeError("item.data['box'] skal vaere en dictionary")
            _merge(box, changes)
            print(f"Indlaest testdata fra {path}")
            return True
        print("Vaelg 1, 2 eller 3.")
