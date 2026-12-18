#!/usr/bin/env python3
"""Provisionne des abonnés Free5GC en clonant un profil de référence.
Dry-run par défaut ; --apply pour écrire. N'écrase jamais un abonné existant."""
import argparse, copy, json, sys, urllib.request, urllib.error

API = "http://localhost:30500/api"
PLMN = "20893"
HDR = {"Token": "admin", "Content-Type": "application/json"}
TEMPLATES = {"sensors": "imsi-208930000000003", "agv": "imsi-208930000000004"}
RANGES = {"sensors": (101, 200), "agv": (201, 300)}
PROTECTED = set(TEMPLATES.values())
SQN = "000000000023"  # valeur initiale (défaut WebUI)

def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method, headers=HDR)
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

def imsi(n):
    return "imsi-" + PLMN + f"{n:010d}"

def existing():
    st, raw = call("GET", "/subscriber")
    if st != 200:
        sys.exit(f"Liste des abonnés inaccessible (HTTP {st}) : {raw[:200]}")
    return {s["ueId"] for s in json.loads(raw)}

def get_sub(ue):
    st, raw = call("GET", f"/subscriber/{ue}/{PLMN}")
    if st != 200:
        return None
    try:
        d = json.loads(raw)
    except ValueError:
        return None
    # Le WebUI renvoie un squelette (champs null) pour un abonné inexistant
    real = (d and d.get("ueId") == ue
            and (d.get("AuthenticationSubscription") or {}).get("permanentKey")
            and d.get("SessionManagementSubscriptionData"))
    return d if real else None

def check(ref, new, ue):
    """Compare le clone relu au modèle ; retourne la liste des écarts."""
    errs = []
    a, b = ref["AuthenticationSubscription"], new["AuthenticationSubscription"]
    if new.get("ueId") != ue: errs.append("ueId")
    if a["permanentKey"]["permanentKeyValue"] != b["permanentKey"]["permanentKeyValue"]: errs.append("K")
    if a["opc"]["opcValue"] != b["opc"]["opcValue"]: errs.append("OPc")
    if ref["AccessAndMobilitySubscriptionData"]["nssai"] != new["AccessAndMobilitySubscriptionData"]["nssai"]: errs.append("nssai")
    if ref["SessionManagementSubscriptionData"] != new["SessionManagementSubscriptionData"]: errs.append("session-mgmt (slice/DNN/5QI)")
    return errs

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--category", choices=TEMPLATES, required=True)
    p.add_argument("--start", type=int, required=True, help="dernier groupe de chiffres de l'IMSI, ex. 101")
    p.add_argument("--count", type=int, required=True)
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()

    lo, hi = RANGES[a.category]
    last = a.start + a.count - 1
    if a.count < 1 or a.start < lo or last > hi:
        sys.exit(f"Hors plage {a.category} : {lo}-{hi} (demandé {a.start}-{last})")

    tpl_id = TEMPLATES[a.category]
    ref = get_sub(tpl_id)
    if not ref:
        sys.exit(f"Modèle {tpl_id} introuvable")
    have = existing()
    print(f"Abonnés existants : {sorted(have)}")

    todo, skipped = [], []
    for n in range(a.start, last + 1):
        ue = imsi(n)
        if ue in PROTECTED or ue in have:
            skipped.append(ue)
        else:
            todo.append(ue)
    print(f"Catégorie {a.category} (modèle {tpl_id}) -> à créer : {len(todo)} | ignorés (déjà présents) : {len(skipped)}")
    if skipped: print("  ignorés :", skipped[:5], "..." if len(skipped) > 5 else "")
    if todo: print(f"  première cible : {todo[0]}   dernière : {todo[-1]}")

    def build(ue):
        d = copy.deepcopy(ref)
        d["ueId"] = ue
        d["AuthenticationSubscription"]["sequenceNumber"] = SQN
        return d

    if not a.apply:
        if todo:
            print("\n[DRY-RUN] Corps qui serait envoyé pour", todo[0], ":")
            print(json.dumps(build(todo[0]), indent=2)[:900], "\n  ...")
        print("\n[DRY-RUN] Rien n'a été écrit. Ajoute --apply pour créer.")
        return

    ok, ko = 0, []
    for ue in todo:
        st, raw = call("POST", f"/subscriber/{ue}/{PLMN}", build(ue))
        if st not in (200, 201, 204):
            ko.append((ue, f"POST HTTP {st} {raw[:150]}")); continue
        new = get_sub(ue)
        if not new:
            ko.append((ue, "relecture vide")); continue
        errs = check(ref, new, ue)
        if errs: ko.append((ue, "écarts : " + ",".join(errs)))
        else: ok += 1
    after = existing()
    print(f"\nCréés et vérifiés : {ok}/{len(todo)} | présents dans la liste : {sum(1 for u in todo if u in after)}")
    for ue, why in ko: print("ECHEC", ue, why)
    print("Abonnés de référence toujours présents :", PROTECTED <= after)
    sys.exit(1 if ko else 0)

main()
