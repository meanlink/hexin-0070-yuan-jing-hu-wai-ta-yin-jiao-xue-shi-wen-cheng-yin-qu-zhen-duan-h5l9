from core.errors import DomainError


def get(conn,key):
    row=conn.execute("SELECT * FROM rubbing_rounds WHERE id=%s",(key,)).fetchone()
    if not row:
        raise DomainError(404,"Rubbing scan round not found")
    return row


def detail(conn,key):
    return {**get(conn,key),"cells":conn.execute("SELECT * FROM contact_cells WHERE round_id=%s ORDER BY cell",
                                                (key,)).fetchall(),
            "samples":conn.execute("SELECT u.sample_id,g.sample_ref,g.withdrawn_at FROM rubbing_round_samples u "
                                   "JOIN approved_grain_cells g ON g.id=u.sample_id WHERE u.round_id=%s "
                                   "ORDER BY u.sample_id",(key,)).fetchall(),
            "patch":conn.execute("SELECT * FROM rubbing_patch_slips WHERE source_round=%s",(key,)).fetchone()}
