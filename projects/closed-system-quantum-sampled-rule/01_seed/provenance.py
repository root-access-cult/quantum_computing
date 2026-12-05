import hashlib, json, os, datetime, uuid

RO_CONTEXT = "https://w3id.org/ro/crate/1.1/context"
RO_PROFILE = "https://w3id.org/ro/crate/1.1"

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(65536), b""):
            h.update(c)
    return h.hexdigest()

def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()

def new_run_id():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")

def _file(rel, name, fmt, sha, size=None, gen=None, deriv=None):
    e = {"@id": rel, "@type": "File", "name": name, "encodingFormat": fmt, "sha256": sha}
    if size is not None: e["contentSize"] = size
    if gen:  e["wasGeneratedBy"] = {"@id": gen}
    if deriv: e["wasDerivedFrom"] = {"@id": deriv}
    return e

def _pv(name, value):
    return {"@type": "PropertyValue", "name": name, "value": value}

def build_rocrate(*, run_id, circuit_rel, circuit_sha, circuit_size,
                  counts_rel, counts_sha, kernels, source, software,
                  agent_name, description="",
                  license_id="https://spdx.org/licenses/Apache-2.0"):
    """kernels: list of dict(rel, sha, size, idx). source: dict(kind, backend, seed, shots, job_id?)."""
    g = [{"@id": "ro-crate-metadata.json", "@type": "CreativeWork",
          "conformsTo": {"@id": RO_PROFILE}, "about": {"@id": "./"}}]
    parts = [{"@id": circuit_rel}, {"@id": counts_rel}, {"@id": "qasm_to_thumb.py"}]
    parts += [{"@id": k["rel"]} for k in kernels]
    g.append({"@id": "./", "@type": "Dataset",
              "name": f"quantum-sampled-rule run {run_id}",
              "identifier": f"urn:uuid:{uuid.uuid4()}",
              "description": description,
              "datePublished": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "license": {"@id": license_id},
              "hasPart": parts,
              "mentions": [{"@id": "#sampling"}, {"@id": "#compilation"}]})
    g.append(_file(circuit_rel, "Circuito prior (OpenQASM 3)", "application/x-qasm",
                   circuit_sha, circuit_size))
    g.append(_file(counts_rel, "Bitstring grezzi campionati", "application/json",
                   counts_sha, gen="#sampling"))
    for k in kernels:
        g.append(_file(k["rel"], f"Kernel Thumb #{k['idx']}", "application/octet-stream",
                       k["sha"], k["size"], gen="#compilation", deriv=counts_rel))
    samp_props = [_pv("seed", source["seed"]), _pv("shots", source["shots"]),
                  _pv("source_kind", source["kind"])]
    if source.get("job_id"): samp_props.append(_pv("job_id", source["job_id"]))
    g.append({"@id": "#sampling", "@type": "CreateAction", "name": "Campionamento del circuito",
              "instrument": {"@id": "#device"}, "object": {"@id": circuit_rel},
              "result": {"@id": counts_rel}, "agent": {"@id": "#agent"},
              "additionalProperty": samp_props})
    g.append({"@id": "#compilation", "@type": "CreateAction",
              "name": "Mapping bitstring -> kernel Thumb + validazione whitelist",
              "instrument": {"@id": "qasm_to_thumb.py"}, "object": {"@id": counts_rel},
              "result": [{"@id": k["rel"]} for k in kernels],
              "additionalProperty": [_pv("mapping_version", software.get("mapping_version", "v1"))]})
    g.append({"@id": "#device", "@type": "IndividualProduct",
              "name": source.get("backend", "statevector simulator")})
    g.append({"@id": "qasm_to_thumb.py", "@type": "SoftwareSourceCode",
              "name": "qasm_to_thumb.py", "programmingLanguage": "Python",
              "version": software.get("commit", "dev")})
    g.append({"@id": "#agent", "@type": "Person", "name": agent_name})
    return {"@context": RO_CONTEXT, "@graph": g}

def write_rocrate(run_dir, crate):
    with open(os.path.join(run_dir, "ro-crate-metadata.json"), "w") as f:
        json.dump(crate, f, indent=2)
