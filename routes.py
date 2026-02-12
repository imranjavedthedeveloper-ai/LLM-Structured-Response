from fastapi import APIRouter
from models import Query
from llm import Llm_Classifier
query_router=APIRouter(
    prefix="/generate"
)

@query_router.post("/response")
async def retrieve_response(data:Query):
    classifier=Llm_Classifier(data=data)
    return await classifier.llm_call()
