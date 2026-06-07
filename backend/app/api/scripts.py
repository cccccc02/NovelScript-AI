from fastapi import APIRouter, HTTPException

from app.models.conversion import ExampleDemoConvertRequest, ExampleDemoConvertResponse
from app.services.example_demo_service import ExampleDemoService, ExampleLoadError, ExampleNotFoundError


router = APIRouter(prefix="/scripts", tags=["Scripts"])
example_demo_service = ExampleDemoService()


@router.post("/convert", response_model=ExampleDemoConvertResponse)
def convert_script(request: ExampleDemoConvertRequest) -> ExampleDemoConvertResponse:
    try:
        script = example_demo_service.convert(request.example_id)
    except ExampleNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ExampleLoadError as exc:
        raise HTTPException(status_code=500, detail="Example demo data could not be loaded.") from exc

    return ExampleDemoConvertResponse(
        status="success",
        mode=request.mode,
        example_id=request.example_id,
        script=script,
    )
