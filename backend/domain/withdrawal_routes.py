from fastapi import APIRouter,Depends

from core.access import allow
from core.db import transaction
from domain import withdrawal

router=APIRouter(tags=["Grain sample withdrawal"])


@router.post("/grain-samples/{key}/withdraw",status_code=202)
def withdraw(key:int,user=Depends(allow("admin"))):
    with transaction() as conn:
        return withdrawal.withdraw(conn,key,user["id"])


@router.post("/rubbing-sessions/{key}/rejudge",status_code=202)
def rejudge(key:int,_user=Depends(allow("operator"))):
    with transaction() as conn:
        return withdrawal.rejudge(conn,key)
