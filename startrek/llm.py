from dataclasses import dataclass
from typing import TypeVar

import litellm
from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)

# Enable JSON schema validation
litellm.enable_json_schema_validation = True


@dataclass
class ExtractionResult[T]:
    data: T
    cost: float
    input_tokens: int
    output_tokens: int


async def extract(
    content: str,
    system_prompt: str,
    response_model: type[T],
    model: str = "gpt-5.2",
) -> ExtractionResult[T]:
    """Extract structured data from content using LiteLLM."""
    response = await litellm.acompletion(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": content},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "schema": response_model.model_json_schema(),
                "name": response_model.__name__,
                "strict": True,
            },
        },
    )

    # Parse response content into Pydantic model
    content_str = response.choices[0].message.content
    data = response_model.model_validate_json(content_str)

    # Extract cost info from response
    cost = getattr(response, "_hidden_params", {}).get("response_cost", 0.0)
    usage = response.usage
    input_tokens = usage.prompt_tokens if usage else 0
    output_tokens = usage.completion_tokens if usage else 0

    return ExtractionResult(
        data=data,
        cost=cost,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
    )
