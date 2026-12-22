"""Integration tests for 20-Field Zero-Background Dossiers, Cloud Workspace Sync,
Community Clarity Flags, Annotations, Enterprise Tiers & Export Audits."""


def test_list_and_get_all_20_field_dossiers(client):
    resp = client.get("/api/v1/dossiers")
    assert resp.status_code == 200
    body = resp.json()
    assert body["totalFields"] == 20
    assert body["totalCatalogFields"] == 20
    assert len(body["fields"]) == 20
    first = body["fields"][0]
    assert len(first["whyHardFiveWhys"]) == 5
    assert len(first["stateOfTheArt"]["solutions"]) == 3
    assert first["future3to5Years"]["horizon3To5Years"]
    assert first["commercialOpportunities"]["whoPaysAndWhy"]

    by_id = client.get(f"/api/v1/dossiers/{first['id']}")
    assert by_id.status_code == 200
    assert by_id.json()["id"] == first["id"]

    by_slug = client.get(f"/api/v1/dossiers/{first['slug']}")
    assert by_slug.status_code == 200
    assert by_slug.json()["id"] == first["id"]

    filtered = client.get("/api/v1/dossiers", params={"q": "robots"})
    assert filtered.status_code == 200
    assert filtered.json()["totalFields"] >= 1


def test_community_tiers_and_cors_headers(client):
    tiers = client.get("/api/v1/community/tiers")
    assert tiers.status_code == 200
    ids = [t["id"] for t in tiers.json()["tiers"]]
    assert ids == ["community", "pro", "enterprise"]

    preflight = client.options(
        "/api/v1/dossiers",
        headers={
            "Origin": "https://sd-index.onrender.com",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert preflight.status_code == 200
    assert preflight.headers.get("access-control-allow-origin") == "https://sd-index.onrender.com"


def test_workspace_sync_clarity_flags_annotations_and_exports_with_tenant_isolation(client):
    h_alpha = {"X-Tenant-ID": "tenant:alpha"}
    h_beta = {"X-Tenant-ID": "tenant:beta"}

    # 1. Workspace upsert + update + tenant isolation
    up = client.post(
        "/api/v1/community/workspace",
        json={
            "item_kind": "field",
            "target_id": "physical_ai_control_and_world_models",
            "note": "Review 3-5 year warehouse robotics milestones",
            "role_lens": "investor",
        },
        headers=h_alpha,
    )
    assert up.status_code == 201
    item_id = up.json()["id"]

    # Upsert same target updates note cleanly
    up2 = client.post(
        "/api/v1/community/workspace",
        json={
            "item_kind": "field",
            "target_id": "physical_ai_control_and_world_models",
            "note": "Updated note with payback period focus",
            "role_lens": "investor",
        },
        headers=h_alpha,
    )
    assert up2.status_code == 201
    assert up2.json()["id"] == item_id

    alpha_ws = client.get("/api/v1/community/workspace", headers=h_alpha).json()
    beta_ws = client.get("/api/v1/community/workspace", headers=h_beta).json()
    assert len(alpha_ws["items"]) == 1
    assert alpha_ws["items"][0]["note"] == "Updated note with payback period focus"
    assert len(beta_ws["items"]) == 0

    # 2. Clarity flag ("Flag Jargon / Too Complex")
    flag = client.post(
        "/api/v1/community/clarity-flags",
        json={
            "field_id": "ai_native_software_engineering",
            "section_key": "stateOfTheArt",
            "flagged_phrase": "static analysis",
            "suggested_plain_wording": "fixed rule-based code checks",
        },
        headers=h_alpha,
    )
    assert flag.status_code == 201
    flags = client.get(
        "/api/v1/community/clarity-flags",
        params={"field_id": "ai_native_software_engineering"},
        headers=h_alpha,
    ).json()
    assert len(flags["flags"]) == 1
    assert flags["flags"][0]["status"] == "open"

    # 3. Claim-anchored annotation / disproof challenge
    ann = client.post(
        "/api/v1/community/annotations",
        json={
            "field_id": "ai_for_science_bio_and_materials",
            "anchor_key": "future3to5Years",
            "kind": "disproof",
            "body": "Track Phase II trial hit rates across 2027-2029 AI-designed proteins.",
            "source_url": "https://example.org/clinical-tracker",
        },
        headers=h_alpha,
    )
    assert ann.status_code == 201
    anns = client.get(
        "/api/v1/community/annotations",
        params={"field_id": "ai_for_science_bio_and_materials"},
        headers=h_alpha,
    ).json()
    assert len(anns["annotations"]) == 1
    assert anns["annotations"][0]["kind"] == "disproof"

    # 4. Export kit audit log
    exp = client.post(
        "/api/v1/community/exports",
        json={
            "kit_kind": "investor_deck",
            "target_id": "signal-desk-2026",
            "format": "pdf",
            "branding_org": "Acme Ventures",
        },
        headers=h_alpha,
    )
    assert exp.status_code == 201
    exps = client.get("/api/v1/community/exports", headers=h_alpha).json()
    assert len(exps["exports"]) == 1
    assert exps["exports"][0]["branding_org"] == "Acme Ventures"

    # 5. Clean delete
    del_resp = client.delete(f"/api/v1/community/workspace/{item_id}", headers=h_alpha)
    assert del_resp.status_code == 200
    assert len(client.get("/api/v1/community/workspace", headers=h_alpha).json()["items"]) == 0
