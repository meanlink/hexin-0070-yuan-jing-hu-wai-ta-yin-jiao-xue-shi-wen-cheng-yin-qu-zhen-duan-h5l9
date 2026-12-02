from core.errors import DomainError

from domain import rounds, sessions


def latest_pixels(conn,session_id):
    row=conn.execute("SELECT pixels FROM rubbing_rounds WHERE session_id=%s ORDER BY id DESC LIMIT 1",
                     (session_id,)).fetchone()
    return row["pixels"]


def withdraw(conn,key,actor):
    sample=conn.execute("SELECT * FROM approved_grain_cells WHERE id=%s FOR UPDATE",(key,)).fetchone()
    if sample is None:
        raise DomainError(404,"Approved grain sample not found")
    if sample["withdrawn_at"] is not None:
        raise DomainError(409,"This grain sample has already been withdrawn")
    sample=conn.execute("UPDATE approved_grain_cells SET withdrawn_at=now(),withdrawn_by=%s WHERE id=%s RETURNING *",
                        (actor,key)).fetchone()
    reason=f"Paper texture sample {sample['sample_ref']} withdrawn"
    affected=conn.execute("SELECT id FROM rubbing_sessions WHERE paper_id=%s AND state NOT IN ('blank','signed') "
                          "ORDER BY id FOR UPDATE",(sample["paper_id"],)).fetchall()
    voided=0
    closed=0
    rejudged=[]
    for sheet in affected:
        stale=conn.execute(
            "SELECT r.id FROM rubbing_rounds r WHERE r.session_id=%s AND r.voided_at IS NULL AND ("
            "EXISTS (SELECT 1 FROM rubbing_round_samples u WHERE u.round_id=r.id AND u.sample_id=%s) "
            "OR NOT EXISTS (SELECT 1 FROM contact_cells c WHERE c.round_id=r.id)) ORDER BY r.id",
            (sheet["id"],key)).fetchall()
        if not stale:
            continue
        conn.execute("UPDATE rubbing_rounds SET voided_at=now(),void_reason=%s WHERE id = ANY(%s)",
                     (reason,[row["id"] for row in stale]))
        voided+=len(stale)
        closed+=conn.execute("UPDATE rubbing_patch_slips SET state='closed' WHERE session_id=%s AND state='pending'",
                             (sheet["id"],)).rowcount
        replacement=rounds.launch(conn,sheet["id"],latest_pixels(conn,sheet["id"]))
        rejudged.append({"session_id":sheet["id"],"round_id":replacement["id"],"job_id":replacement["job_id"]})
    return {"sample":sample,"void_reason":reason,"voided_rounds":voided,"closed_slips":closed,"rejudged":rejudged}


def rejudge(conn,key):
    sheet=sessions.get(conn,key,lock=True)
    if sheet["state"]!="scanning":
        raise DomainError(409,"Only a rubbing sheet stuck in scanning can be rejudged")
    latest=conn.execute("SELECT j.status AS job_status FROM rubbing_rounds r JOIN jobs j ON j.id=r.job_id "
                        "WHERE r.session_id=%s ORDER BY r.id DESC LIMIT 1",(key,)).fetchone()
    if latest is None or latest["job_status"]!="failed":
        raise DomainError(409,"The latest scan job has not failed")
    return rounds.launch(conn,key,latest_pixels(conn,key))
