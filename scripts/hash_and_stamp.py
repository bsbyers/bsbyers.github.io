"""Hash every published essay.md exactly as served, then try to timestamp it with OpenTimestamps.

Writes src/data/generated/hashes.json   {path: sha256}
       src/data/generated/stamps.json   {path: {sha256, timestamp: "pending"|"submitted"|"complete", ...}}
       public/writing/<slug>/v<n>/proof.ots   when stamping succeeds

A proof is made once per file hash and kept (it is committed). If the hash changes, the old proof is replaced.
If the calendars are unreachable, or `ots` is not installed, the status is "pending" and the build continues.
Proofs start as "submitted" (calendar attestation); `ots upgrade` later adds the Bitcoin attestation.
"""
import hashlib, json, pathlib, shutil, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
GEN = ROOT / "src" / "data" / "generated"


def main():
    old = json.loads((GEN / "stamps.json").read_text()) if (GEN / "stamps.json").exists() else {}
    hashes, stamps = {}, {}
    ots = shutil.which("ots")
    for md in sorted((PUBLIC / "writing").glob("*/v*/essay.md")):
        rel = "/" + str(md.relative_to(PUBLIC))
        sha = hashlib.sha256(md.read_bytes()).hexdigest()
        hashes[rel] = sha
        proof = md.with_name("proof.ots")
        prev = old.get(rel, {})
        entry = {"sha256": sha, "timestamp": "pending"}
        if proof.exists() and prev.get("sha256") == sha and prev.get("timestamp") in ("submitted", "complete"):
            entry = prev
            if ots and prev["timestamp"] == "submitted":
                tmp = md.with_name("essay.md.ots")
                shutil.copy(proof, tmp)
                r = subprocess.run([ots, "upgrade", str(tmp)], capture_output=True, text=True, timeout=120)
                if r.returncode == 0 and "Success" in (r.stdout + r.stderr):
                    shutil.copy(tmp, proof)
                    entry = {**entry, "timestamp": "complete"}
                tmp.unlink(missing_ok=True)
                for b in md.parent.glob("essay.md.ots.bak"):
                    b.unlink()
        elif ots:
            proof.unlink(missing_ok=True)
            try:
                r = subprocess.run([ots, "stamp", str(md)], capture_output=True, text=True, timeout=120)
                made = md.with_name("essay.md.ots")
                if r.returncode == 0 and made.exists():
                    made.rename(proof)
                    entry = {"sha256": sha, "timestamp": "submitted", "note": "submitted to OpenTimestamps calendars; Bitcoin attestation follows after `ots upgrade`"}
                else:
                    entry["error"] = (r.stderr or r.stdout).strip()[:200]
            except Exception as e:
                entry["error"] = f"{e.__class__.__name__}"
        else:
            entry["error"] = "ots client not installed"
        stamps[rel] = entry
    (GEN / "hashes.json").write_text(json.dumps(hashes, indent=1))
    (GEN / "stamps.json").write_text(json.dumps(stamps, indent=1))
    print("stamps:", {k: v["timestamp"] for k, v in stamps.items()})


if __name__ == "__main__":
    main()
