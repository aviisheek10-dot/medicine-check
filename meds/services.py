"""Look up a medicine in the openFDA drug label database."""
import json
import re
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

URL = "https://api.fda.gov/drug/label.json"
# Names used in Nepal and elsewhere that the US database lists differently
ALIASES = {"paracetamol": "acetaminophen", "salbutamol": "albuterol"}

SECTIONS = {
    "Components": ["active_ingredient", "inactive_ingredient"],
    "Purpose": ["purpose", "indications_and_usage"],
    "Side effects": ["adverse_reactions", "stop_use"],
    "Important warnings": ["boxed_warning", "warnings", "do_not_use", "contraindications",
                           "drug_interactions", "pregnancy_or_breast_feeding"],
}


def lookup(name):
    """Return a result dict, or None if not found. Raises OSError if the service fails."""
    term = re.sub(r"[^\w\s-]", "", name).strip().lower()
    if not term:
        return None
    term = ALIASES.get(term, term)
    query = f'openfda.generic_name:"{term}" openfda.brand_name:"{term}"'
    try:
        with urlopen(f"{URL}?{urlencode({'search': query, 'limit': 20})}", timeout=10) as res:
            results = json.load(res)["results"]
    except HTTPError as err:
        if err.code == 404:  # openFDA answers 404 when nothing matches
            return None
        raise

    def rank(label):  # prefer an exact, single-ingredient match over a combination
        info = label.get("openfda", {})
        names = info.get("generic_name", []) + info.get("brand_name", [])
        return (term not in [n.lower() for n in names], len(info.get("substance_name", [])) or 99)

    label = min(results, key=rank)
    info = label.get("openfda", {})
    sections = {title: [t for key in keys for t in label.get(key, [])] for title, keys in SECTIONS.items()}
    if info.get("substance_name"):
        sections["Components"].insert(0, "Active substance: " + ", ".join(info["substance_name"]))
    return {
        "name": ", ".join(info.get("brand_name", [])) or name,
        "generic": ", ".join(info.get("generic_name", [])),
        "sections": sections,
        "source": "US FDA drug label (openFDA)",
    }
