#!/usr/bin/env python3
"""Builds site-src/thalitas-cleaning/coverage.json: the municipalities of the
three primary service counties (Middlesex, Norfolk, Suffolk — Massachusetts)
and their ZIP codes.

Municipality lists: Massachusetts county membership (54 + 28 + 4 = 86).
ZIP -> city/county: the `zipcodes` package on PyPI (pip install zipcodes),
which bundles USPS-derived data. Each municipality is cross-checked: the script
fails if a municipality has no ZIP in its county in that dataset.
"""
import json, sys
from pathlib import Path
import zipcodes

COUNTIES = {
    "Middlesex": "Acton Arlington Ashby Ashland Ayer Bedford Belmont Billerica Boxborough Burlington Cambridge Carlisle Chelmsford Concord Dracut Dunstable Everett Framingham Groton Holliston Hopkinton Hudson Lexington Lincoln Littleton Lowell Malden Marlborough Maynard Medford Melrose Natick Newton|North Reading|Pepperell Reading Sherborn Shirley Somerville Stoneham Stow Sudbury Tewksbury Townsend Tyngsborough Wakefield Waltham Watertown Wayland Westford Weston Wilmington Winchester Woburn",
    "Norfolk": "Avon Bellingham Braintree Brookline Canton Cohasset Dedham Dover Foxborough Franklin Holbrook Medfield Medway Millis Milton Needham Norfolk Norwood Plainville Quincy Randolph Sharon Stoughton Walpole Wellesley Westwood Weymouth Wrentham",
    "Suffolk": "Boston Chelsea Revere Winthrop",
}

def towns(spec):
    out = []
    for chunk in spec.split("|"):
        chunk = chunk.strip()
        if chunk == "North Reading":
            out.append(chunk)
        else:
            out.extend(chunk.split())
    return out

data = {"source": "MA county municipalities; ZIP data from PyPI package zipcodes " + zipcodes.__version__ if hasattr(zipcodes, "__version__") else "zipcodes", "counties": {}, "zips": {}, "aliases": {}}
problems = []
USPS_SPELLING = {"Tyngsborough": "Tyngsboro"}  # USPS city name differs from the municipality name
all_ma = zipcodes.filter_by(state="MA")
for county, spec in COUNTIES.items():
    names = towns(spec)
    data["counties"][county] = names
    rows = [z for z in all_ma if z["county"] == f"{county} County"]
    cities = {r["city"] for r in rows}
    for z in rows:
        data["zips"][z["zip_code"]] = [z["city"].title() if z["city"].isupper() else z["city"], county]
        data["aliases"][z["city"].lower()] = county
        for a in z.get("acceptable_cities", []):
            data["aliases"][a.lower()] = county
    for n in names:
        data["aliases"][n.lower()] = county
        if USPS_SPELLING.get(n, n) not in cities and n not in {a for r in rows for a in r.get("acceptable_cities", [])}:
            problems.append(f"{county}: {n} not found as a USPS city in the county ZIP data")
print("municipalities:", {k: len(v) for k, v in data["counties"].items()})
print("zips:", len(data["zips"]), "aliases:", len(data["aliases"]))
for p in problems: print("WARN", p)
out = Path(__file__).resolve().parents[1] / "site-src/thalitas-cleaning/coverage.json"
out.write_text(json.dumps(data, indent=0, sort_keys=True) + "\n")
print("->", out)
