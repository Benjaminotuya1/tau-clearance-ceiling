"""Append the verified Sato 2018 Neuron record to references.json.

Record was resolved against Crossref (DOI 10.1016/j.neuron.2018.02.015):
Sato C, Barthélemy NR, Mawuenyega KG, Patterson BW, Gordon BA, Jockel-Balsarotti J,
Crisp MJ, et al. Tau Kinetics in Neurons and the Human Central Nervous System.
Neuron 2018;97(6):1284-1298.e7. Human CNS tau t1/2 = 23.0 +/- 6.4 d.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P = os.path.join(ROOT, "results", "references.json")

rec = {
    "key": "sato2018",
    "role": "tau turnover kinetics",
    "doi": "10.1016/j.neuron.2018.02.015",
    "title": "Tau Kinetics in Neurons and the Human Central Nervous System",
    "journal": "Neuron",
    "year": 2018,
    "volume": "97",
    "issue": "6",
    "pages": "1284-1298.e7",
    "authors": "Sato C, Barthélemy NR, Mawuenyega KG, Patterson BW, Gordon BA, "
               "Jockel-Balsarotti J, Crisp MJ",
    "match": 1.0,
    "pinned": True,
}

d = json.load(open(P, encoding="utf-8"))
d["verified"] = [r for r in d["verified"] if r["key"] != "sato2018"]
d["verified"].append(rec)
json.dump(d, open(P, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("verified:", len(d["verified"]), "failed:", len(d["failed"]))
