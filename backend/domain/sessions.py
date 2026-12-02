from core.errors import DomainError

from domain import assets


def get(conn,key,*,lock=False):
    row=conn.execute("SELECT * FROM rubbing_sessions WHERE id=%s"+(" FOR UPDATE" if lock else ""),(key,)).fetchone()
    if not row:
        raise DomainError(404,"Rubbing sheet not found")
    return row


def open_sheet(conn,body,actor):
    assets.setup(conn,body.stone_id,body.paper_id)
    return conn.execute(
        "INSERT INTO rubbing_sessions(stone_id,paper_id,folio,operator_id) VALUES (%s,%s,%s,%s) RETURNING *",
        (body.stone_id,body.paper_id,body.folio,actor),
    ).fetchone()


def detail(conn,key):
    return {**get(conn,key),"rounds":conn.execute(
                "SELECT r.id,r.coverage,r.voided_at,r.void_reason,"
                "COALESCE((SELECT jsonb_agg(jsonb_build_object('sample_id',u.sample_id,'sample_ref',g.sample_ref) "
                "ORDER BY u.sample_id) FROM rubbing_round_samples u "
                "JOIN approved_grain_cells g ON g.id=u.sample_id WHERE u.round_id=r.id),'[]'::jsonb) AS samples "
                "FROM rubbing_rounds r WHERE r.session_id=%s ORDER BY r.id",(key,)).fetchall(),
            "signed":conn.execute("SELECT * FROM signed_rubbings WHERE session_id=%s",(key,)).fetchone()}
