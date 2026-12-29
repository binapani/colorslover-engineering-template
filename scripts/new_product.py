"""Bring the foundation into a product repository, or compare a product with it.

python scripts/new_product.py ../my-product --modules angular fastapi postgresql
python scripts/new_product.py ../my-product --modules angular --dry-run
python scripts/new_product.py ../my-product --compare

It never overwrites or deletes a file. Files that already exist are listed for you to merge.
"""

import argparse
import json
import re
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1]
SKIPPED_FOLDERS = {".git", ".state", "__pycache__", "tests"}
# These describe the template itself, so a product gets its own.
OWN_FILES = {
    "README.md": "# {name}\n\nDescribe the purpose, setup, run, test and release steps here.\n",
    "VERSION": "0.1.0\n",
    "CHANGELOG.md": "# Changelog\n\n## 0.1.0 - Unreleased\n- Engineering foundation {version}.\n",
}
# LICENSE too: every product decides about its own license.
NOT_COPIED = {"LICENSE", "TEMPLATE-MANIFEST.json", "scripts/new_product.py", "docs/ADOPTION.md"}


def modules() -> list[str]:
    return sorted(p.name for p in (TEMPLATE / "technology").iterdir() if p.is_dir())


def plan(selected: list[str], name: str) -> dict[str, bytes]:
    """Every file a product receives, with its content."""
    version = (TEMPLATE / "VERSION").read_text(encoding="utf-8").strip()
    result = {}
    for path in sorted(p for p in TEMPLATE.rglob("*") if p.is_file()):
        parts = path.relative_to(TEMPLATE).parts
        key = "/".join(parts)
        if SKIPPED_FOLDERS & set(parts) or key in NOT_COPIED:
            continue
        if parts[0] == "technology" and len(parts) > 2 and parts[1] not in selected:
            continue
        result[key] = path.read_bytes()
    for key, text in OWN_FILES.items():
        result[key] = text.format(name=name, version=version).encode()

    # The checks of the template are not the checks of the product.
    config = json.loads(result[".claude/hooks/project.json"])
    config["areas"] = []
    result[".claude/hooks/project.json"] = (json.dumps(config, indent=2) + "\n").encode()

    product = result["product/PRODUCT.yaml"].decode()
    product = re.sub(r'^product_name: ""', f"product_name: {json.dumps(name)}", product, flags=re.M)
    product = re.sub(
        r"^selected_modules: \[\]",
        f"selected_modules: [{', '.join(selected)}]",
        product,
        flags=re.M,
    )
    result["product/PRODUCT.yaml"] = product.encode()

    for module in selected:
        workflow = result.pop(f"technology/{module}/ci.yml", None)
        if workflow:  # GitHub runs workflows only from this folder.
            result[f".github/workflows/ci-{module}.yml"] = workflow
            guide = f"technology/{module}/GUIDE.md"
            link = f"(../../.github/workflows/ci-{module}.yml)".encode()
            result[guide] = result[guide].replace(b"(ci.yml)", link)
    return result


def same(left: bytes, right: bytes) -> bool:
    return left.replace(b"\r\n", b"\n") == right.replace(b"\r\n", b"\n")


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("target", type=Path, help="folder of the product repository")
    parser.add_argument("--name", help="product name; default: the folder name")
    parser.add_argument("--modules", nargs="+", default=[], choices=modules(), metavar="MODULE")
    parser.add_argument("--dry-run", action="store_true", help="show what would be created")
    parser.add_argument("--compare", action="store_true", help="list differences, change nothing")
    options = parser.parse_args(arguments)

    target = options.target.resolve()
    if target.is_relative_to(TEMPLATE) or TEMPLATE.is_relative_to(target):
        parser.error("The product needs its own folder, outside the template.")
    if options.compare and not target.is_dir():
        parser.error(f"{target} does not exist.")
    if not options.compare and not options.modules:
        parser.error(f"Choose --modules from: {', '.join(modules())}")
    selected = options.modules or [
        name for name in modules() if (target / "technology" / name).is_dir()
    ]

    wanted = plan(selected, options.name or target.name)
    missing = [key for key in wanted if not (target / key).exists()]
    existing = [key for key in wanted if key not in missing]
    different = [
        key
        for key in existing
        if not (target / key).is_file() or not same(wanted[key], (target / key).read_bytes())
    ]

    if options.compare:
        for title, keys in (("Missing", missing), ("Different", different)):
            print(f"{title}: {len(keys)}")
            print("".join(f" - {key}\n" for key in keys), end="")
        print(f"Same: {len(existing) - len(different)}")
        return 0

    for key in missing:
        if not options.dry_run:
            destination = target / key
            destination.parent.mkdir(parents=True, exist_ok=True)
            with destination.open("xb") as file:  # "x" refuses to replace a file.
                file.write(wanted[key])
    print(f"{'Would create' if options.dry_run else 'Created'}: {len(missing)} files in {target}")
    if different:
        print("Already there with other content, not changed. Merge these yourself:")
        print("\n".join(f" - {key}" for key in different))
    if not options.dry_run:
        print("Next: fill in product/, add the areas to .claude/hooks/project.json, then run")
        print("  python scripts/validate_setup.py --ready")
    return 0


if __name__ == "__main__":
    sys.exit(main())
